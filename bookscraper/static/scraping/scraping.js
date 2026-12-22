async function startScraping() {
  const cats=[...S.selected].map(i=>S.categories[i]);
  if(!cats.length){toast('Select at least one category','err');return;}
  try {
    const d=await(await fetch('/api/scrape',{
      method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({categories:cats})
    })).json();
    if(d.error) throw new Error(d.error);
    // Reset all scraping guards for a clean run
    S.sseCompleted=false;
    S.polling=false;
    showView('progress');
    S.startTs=Date.now(); startTimer(); connectSSE(cats.length);
  } catch(e){toast('Error: '+e.message,'err');}
}

function startTimer(){
  if(S.timer) clearInterval(S.timer);
  S.timer=setInterval(()=>{
    const s=Math.floor((Date.now()-S.startTs)/1000);
    const el=document.getElementById('pc-time');
    if(el) el.textContent=s<60?s+'s':Math.floor(s/60)+'m'+(s%60)+'s';
  },1000);
}

function connectSSE(total){
  if(S.evtSrc) S.evtSrc.close();
  S.sseCompleted = false;  // reset guard
  S.evtSrc=new EventSource('/api/events');

  S.evtSrc.onmessage=e=>{
    let ev;
    try { ev=JSON.parse(e.data); } catch { return; }

    if(ev.type==='progress'){
      const pct=Math.round(ev.progress/total*100);
      document.getElementById('prog-fill').style.width=pct+'%';
      document.getElementById('prog-pct').textContent=`category ${ev.progress+1}/${total} — ${pct}%`;
      document.getElementById('prog-cur').innerHTML=`<span class="cur-key">scraping</span> &gt; <span class="cur-val">${esc(ev.current)}</span>`;
      document.getElementById('pc-cats').textContent=ev.progress;
      document.getElementById('pc-books').textContent=ev.books_found;
    }
    if(ev.type==='category_done'){
      const pct=Math.round(ev.progress/total*100);
      document.getElementById('prog-fill').style.width=pct+'%';
      document.getElementById('prog-pct').textContent=`✓ ${esc(ev.category)} — +${ev.books_in_category} books (${ev.total_books} total)`;
      document.getElementById('pc-cats').textContent=ev.progress;
      document.getElementById('pc-books').textContent=ev.total_books;
      const nb=document.getElementById('nav-badge');
      nb.textContent=ev.total_books+' books'; nb.classList.add('show');
    }
    if(ev.type==='done'){
      S.sseCompleted=true;   // mark as complete BEFORE closing
      clearInterval(S.timer);
      document.getElementById('prog-fill').style.width='100%';
      document.getElementById('prog-pct').textContent='complete.';
      document.getElementById('prog-cur').innerHTML=`<span class="cur-key">done</span> &gt; <span class="cur-val">${ev.total_books} books collected</span>`;
      S.evtSrc.close();
      toast(`${ev.total_books} books collected`,'ok');
      setTimeout(loadResults,900);
    }
    if(ev.type==='error'){
      S.sseCompleted=true;   // stop fallback polling too
      clearInterval(S.timer); S.evtSrc.close();
      toast('Error: '+ev.message,'err'); showView('setup');
    }
  };

  // onerror fires when server closes the SSE connection (incl. after 'done').
  // Guard with sseCompleted to avoid starting pollStatus unnecessarily.
  S.evtSrc.onerror=()=>{
    if(!S.sseCompleted) pollStatus(total);
  };
}

async function pollStatus(total){
  if(S.polling) return;   // prevent duplicate intervals
  S.polling=true;
  if(S.evtSrc) S.evtSrc.close();
  const pid=setInterval(async()=>{
    try {
      const d=await(await fetch('/api/status')).json();
      const pct=total>0?Math.round(d.progress/total*100):0;
      document.getElementById('prog-fill').style.width=pct+'%';
      document.getElementById('pc-books').textContent=d.books_found;
      document.getElementById('pc-cats').textContent=d.progress;
      if(d.current_category)
        document.getElementById('prog-cur').innerHTML=`<span class="cur-key">scraping</span> &gt; <span class="cur-val">${esc(d.current_category)}</span>`;
      if(d.completed){
        clearInterval(pid); clearInterval(S.timer); S.polling=false;
        toast(`${d.books_found} books collected`,'ok'); loadResults();
      }
      if(d.error){
        clearInterval(pid); S.polling=false;
        toast('Error: '+d.error,'err'); showView('setup');
      }
    } catch(e) {
      // Network error during polling — keep trying silently
    }
  },2000);
}


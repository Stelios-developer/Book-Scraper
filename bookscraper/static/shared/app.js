const S = {
  categories:[], selected:new Set(),
  page:1, pages:1, minRating:0,
  evtSrc:null, startTs:null, timer:null,
  dTmr:null, rChart:null, cChart:null,
  sseCompleted:false,   // guard: prevents pollStatus after normal SSE close
  polling:false         // guard: prevents duplicate pollStatus intervals
};

function showView(n) {
  document.querySelectorAll('.view').forEach(v=>v.classList.remove('active'));
  document.getElementById(n+'-view').classList.add('active');
}

function toast(msg,type='inf',ms=3500) {
  const shelf=document.getElementById('toasts');
  const t=document.createElement('div');
  const ic={ok:'·',err:'×',inf:'→'};
  t.className=`toast t-${type}`;
  t.innerHTML=`<span style="color:var(--gold);font-family:var(--mono)">${ic[type]||'·'}</span> ${msg}`;
  shelf.appendChild(t);
  setTimeout(()=>{t.classList.add('tOut');setTimeout(()=>t.remove(),260);},ms);
}

const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');


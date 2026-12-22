async function loadCategories() {
  const btn=document.getElementById('load-btn');
  btn.disabled=true; btn.textContent='Loading...';
  try {
    const d=await(await fetch('/api/categories')).json();
    if(d.error) throw new Error(d.error);
    S.categories=d.categories;
    document.getElementById('cat-total').textContent=d.count;
    renderCats();
    document.getElementById('cat-panel').style.display='';
    toast(`${d.count} categories found`,'ok');
    btn.textContent='Refresh →'; btn.disabled=false;
  } catch(e) {
    toast('Error: '+e.message,'err');
    btn.textContent='Load Categories →'; btn.disabled=false;
  }
}

function renderCats() {
  document.getElementById('cat-grid').innerHTML=S.categories.map((c,i)=>`
    <div class="cat-pill ${S.selected.has(i)?'on':''}" onclick="toggleCat(${i})">
      <div class="cat-check">${S.selected.has(i)?'✓':''}</div>
      <span class="cat-name">${esc(c.name)}</span>
    </div>`).join('');
  updSel();
}
function toggleCat(i){S.selected.has(i)?S.selected.delete(i):S.selected.add(i);renderCats();}
function selectAll(){S.categories.forEach((_,i)=>S.selected.add(i));renderCats();}
function deselectAll(){S.selected.clear();renderCats();}
function updSel(){
  const n=S.selected.size;
  document.getElementById('sel-count').textContent=n;
  document.getElementById('start-btn').disabled=n===0;
}


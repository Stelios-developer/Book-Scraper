async function loadBooks(){
  const grid=document.getElementById('books-grid');
  grid.innerHTML=Array(8).fill(0).map(()=>`
    <div class="sk-card">
      <div class="sk sk-img"></div>
      <div class="sk-body">
        <div class="sk sk-ln" style="width:45%;margin-bottom:6px"></div>
        <div class="sk sk-ln" style="width:90%;margin-bottom:6px"></div>
        <div class="sk sk-ln" style="width:65%"></div>
      </div>
    </div>`).join('');
  try {
    const p=new URLSearchParams({
      search:document.getElementById('f-search')?.value||'',
      category:document.getElementById('f-cat')?.value||'',
      min_price:document.getElementById('f-minp')?.value||0,
      max_price:document.getElementById('f-maxp')?.value||9999,
      min_rating:S.minRating,
      in_stock:document.getElementById('f-stock')?.checked||false,
      sort:document.getElementById('f-sort')?.value||'title',
      page:S.page,per_page:24
    });
    const d=await(await fetch('/api/books?'+p)).json();
    S.pages=d.pages;
    document.getElementById('f-count').textContent=d.total.toLocaleString();
    grid.innerHTML=d.books.length
      ?d.books.map(bookCard).join('')
      :`<div class="empty"><div class="ei">○</div><h3>No books found</h3><p>Try adjusting your filters.</p></div>`;
    buildPag();
  } catch(e) {
    grid.innerHTML=`<div class="empty"><div class="ei">⚠</div><h3>Failed to load books</h3><p>Check that the server is running.</p></div>`;
    toast('Failed to load books','err');
  }
}

function bookCard(b){
  const sc=b.in_stock?'st-in':'st-out',st=b.in_stock?'In Stock':'Out of Stock';
  return `<div class="book-card">
    <div class="book-img">
      <img src="${esc(b.image)}" alt="${esc(b.title)}" loading="lazy"
        onerror="this.style.display='none';this.nextElementSibling.style.display='flex'">
      <div class="book-img-ph">📖</div>
      <div class="book-star mono">★ ${b.rating}</div>
    </div>
    <div class="book-body">
      <div class="book-cat">${esc(b.category)}</div>
      <div class="book-title" title="${esc(b.title)}">${esc(b.title)}</div>
      <div class="book-ft">
        <span class="book-price">${esc(b.price_display)}</span>
        <span class="book-stock ${sc}">${st}</span>
      </div>
      <a href="${esc(b.url)}" target="_blank" rel="noopener" class="book-lnk">Open →</a>
    </div>
  </div>`;
}

function buildPag(){
  const p=document.getElementById('pag');
  if(S.pages<=1){p.innerHTML='';return;}
  const cur=S.page,tot=S.pages,lo=Math.max(1,cur-2),hi=Math.min(tot,cur+2);
  let pgs=[];
  if(lo>1){pgs.push(`<button class="pg-btn" onclick="goPage(1)">1</button>`);if(lo>2)pgs.push(`<span class="pg-dots">…</span>`);}
  for(let i=lo;i<=hi;i++)pgs.push(`<button class="pg-btn ${i===cur?'on':''}" onclick="goPage(${i})">${i}</button>`);
  if(hi<tot){if(hi<tot-1)pgs.push(`<span class="pg-dots">…</span>`);pgs.push(`<button class="pg-btn" onclick="goPage(${tot})">${tot}</button>`);}
  p.innerHTML=`<button class="pg-btn" onclick="goPage(${cur-1})" ${cur===1?'disabled':''}>←</button>`+pgs.join('')+`<button class="pg-btn" onclick="goPage(${cur+1})" ${cur===tot?'disabled':''}>→</button>`;
}
function goPage(n){if(n<1||n>S.pages)return;S.page=n;loadBooks();window.scrollTo({top:0,behavior:'smooth'});}

function debounce(){clearTimeout(S.dTmr);S.dTmr=setTimeout(()=>{S.page=1;loadBooks();},360);}
function applyFilters(){S.page=1;loadBooks();}
function setRating(r){
  S.minRating=r;
  document.querySelectorAll('.star-btn').forEach(b=>b.classList.toggle('on',+b.dataset.r===r));
  applyFilters();
}
function clearFilters(){
  document.getElementById('f-search').value='';
  document.getElementById('f-cat').value='';
  document.getElementById('f-minp').value='';
  document.getElementById('f-maxp').value='';
  document.getElementById('f-stock').checked=false;
  document.getElementById('f-sort').value='title';
  S.minRating=0;
  document.querySelectorAll('.star-btn').forEach(b=>b.classList.toggle('on',+b.dataset.r===0));
  S.page=1;loadBooks();
}


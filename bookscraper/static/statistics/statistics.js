async function loadResults(){
  showView('results'); S.page=1;
  await Promise.all([loadBooks(),loadStats()]);
}

async function loadStats(){
  try {
    const d=await(await fetch('/api/stats')).json();
    if(!d.total) return;
    document.getElementById('s-total').textContent=d.total.toLocaleString();
    document.getElementById('s-price').textContent='£'+d.avg_price;
    document.getElementById('s-rating').textContent=d.avg_rating+' / 5';
    document.getElementById('s-stock').textContent=d.in_stock.toLocaleString();
    // Use all_categories (full list) for the filter dropdown
    const sel=document.getElementById('f-cat');
    sel.innerHTML='<option value="">All categories</option>';
    (d.all_categories||d.top_categories||[]).forEach(([n,c])=>{
      sel.innerHTML+=`<option value="${esc(n)}">${esc(n)} (${c})</option>`;
    });
    buildCharts(d);
  } catch(e) {
    toast('Failed to load stats','err');
  }
}

function buildCharts(d){
  const tc='#6A6A58',gc='#232320';
  const rd=d.rating_distribution||{};
  if(S.rChart) S.rChart.destroy();
  S.rChart=new Chart(document.getElementById('rating-chart').getContext('2d'),{
    type:'bar',
    data:{
      labels:['1★','2★','3★','4★','5★'],
      datasets:[{
        data:['1','2','3','4','5'].map(k=>rd[k]||0),
        backgroundColor:['rgba(138,64,64,.7)','rgba(178,120,50,.7)','rgba(201,168,76,.55)','rgba(90,122,85,.7)','rgba(70,140,90,.7)'],
        borderColor:['#8A4040','#B27832','#C9A84C','#5A7A55','#46885A'],
        borderWidth:1,borderRadius:5
      }]
    },
    options:{responsive:true,plugins:{legend:{display:false}},
      scales:{x:{ticks:{color:tc},grid:{color:gc}},y:{ticks:{color:tc},grid:{color:gc}}}}
  });
  if(S.cChart) S.cChart.destroy();
  const cats=d.top_categories||[];
  S.cChart=new Chart(document.getElementById('cat-chart').getContext('2d'),{
    type:'bar',
    data:{
      labels:cats.map(([n])=>n.length>18?n.slice(0,16)+'…':n),
      datasets:[{
        data:cats.map(([,c])=>c),
        backgroundColor:'rgba(201,168,76,.55)',
        borderColor:'#C9A84C',borderWidth:1,borderRadius:5
      }]
    },
    options:{indexAxis:'y',responsive:true,plugins:{legend:{display:false}},
      scales:{x:{ticks:{color:tc},grid:{color:gc}},y:{ticks:{color:tc,font:{size:10}},grid:{display:false}}}}
  });
}


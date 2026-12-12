const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
const root=document.documentElement,id=Number(document.body.dataset.chapter);
$('#theme').onclick=()=>{root.dataset.theme=root.dataset.theme==='dark'?'light':'dark';try{localStorage.dfTheme=root.dataset.theme}catch{}};
const dialog=$('dialog'),q=$('#q');
function find(){
 const terms=q.value.trim().toLowerCase().split(/\s+/);
 const hits=book.filter(c=>terms.every(term=>[c.no,c.title,c.desc,c.words].join(' ').toLowerCase().includes(term)));
 $('#hits').replaceChildren(...hits.map(c=>{const a=document.createElement('a');a.href=c.url;a.textContent=c.no+'　'+c.title;return a}));
 if(!hits.length)$('#hits').textContent='没有找到相关章节，试试「工具」或「task」。';
}
$('#search').onclick=()=>{q.value='';find();dialog.showModal();q.focus()};
$('#close').onclick=()=>dialog.close();q.oninput=find;
dialog.onclick=e=>{if(e.target===dialog)dialog.close()};
document.addEventListener('keydown',e=>{
 if(e.key==='/'&&!dialog.open&&!e.metaKey&&!e.ctrlKey){e.preventDefault();$('#search').click()}
 if(e.key==='Enter'&&document.activeElement===q)$('#hits a')?.click();
});
if(!id){
 all('.filters button').forEach(b=>b.onclick=()=>{
  all('.filters button').forEach(el=>el.setAttribute('aria-pressed',el===b));
  all('.row,.part').forEach(a=>a.hidden=b.dataset.g!=='all'&&b.dataset.g!==a.dataset.g);
  $('.tabs sup').textContent=all('.row:not([hidden])').length;
 });
 try{const c=book[Number(localStorage.dfLast)-1];if(c){$('#start span').textContent='继续阅读 · '+c.no;$('#start').href=c.url}}catch{}
}else{
 try{localStorage.dfLast=id}catch{}
 const bar=()=>$('#progress').style.width=Math.min(100,scrollY/Math.max(1,root.scrollHeight-innerHeight)*100)+'%';
 addEventListener('scroll',bar,{passive:true});addEventListener('resize',bar);bar();
 const menu=$('aside'),here=$('aside [aria-current]');
 if(menu.clientHeight)menu.scrollTop=here.getBoundingClientRect().top-menu.getBoundingClientRect().top-menu.clientHeight/2;
}
if($('.calc')){
 const sliders=all('.calc input');
 const run=()=>{
 sliders[3].max=sliders[2].value;
 const [tasks,concurrent,total,prev]=sliders.map(el=>Number(el.nextElementSibling.value=el.value));
 const kept=Math.min(tasks,concurrent,Math.max(total-prev,0));
 $('#result').textContent='剩余额度 '+(total-prev)+'　·　保留 '+kept+' 项　·　裁掉 '+(tasks-kept)+' 项';
 };
 sliders.forEach(el=>el.oninput=run);run();
}
all('figure').forEach(fig=>{
 const btn=document.createElement('button'),block=fig.querySelector('pre');
 const update=wrapped=>{
  block.classList.toggle('wrapped',wrapped);
  btn.textContent=wrapped?'取消换行':'自动换行';
  btn.setAttribute('aria-pressed',wrapped);
 };
 btn.className='wrap';update(innerWidth<760);
 btn.onclick=()=>update(!block.classList.contains('wrapped'));fig.append(btn);
});

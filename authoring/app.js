const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
const root=document.documentElement,id=Number(document.body.dataset.chapter);
$('#theme').onclick=()=>{root.dataset.theme=root.dataset.theme==='dark'?'light':'dark';try{localStorage.dfTheme=root.dataset.theme}catch{}};
const dialog=$('dialog'),q=$('#q');
function find(){
 const terms=q.value.trim().toLowerCase().split(/\s+/);
 const hits=book.filter(c=>terms.every(term=>[c.no,c.title,c.desc,c.words].join(' ').toLowerCase().includes(term)));
 $('#hits').replaceChildren(...hits.map(c=>{const a=document.createElement('a');a.href=c.url;a.textContent=c.no+'　'+c.title;return a}));
 if(!hits.length)$('#hits').textContent='没有找到相关章节，试试「工具」或「StateGraph」。';
}
$('#search').onclick=()=>{q.value='';find();dialog.showModal();q.focus()};
$('#close').onclick=()=>dialog.close();q.oninput=find;
dialog.onclick=e=>{if(e.target===dialog)dialog.close()};
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'&&dialog.open){e.preventDefault();dialog.close();return}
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

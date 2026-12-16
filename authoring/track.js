if(!id){
 let tab=0;
 function show(){
  const {draft:d,brief:b}=samples[$('#choose').selectedIndex];
  $('#headline').textContent=d.title;
  $('#text').textContent=[d.article,d.post,d.shots.map((s,i)=>i*15+'–'+(i+1)*15+' 秒　'+s.visual+'\n'+s.voice).join('\n\n'),
   '[A] '+b.source_a+'\n'+(b.claim||('收到 '+b.arrived+' 本，带走 '+b.taken+' 本，剩下 '+(b.arrived-b.taken)+' 本。'))+'\n\n[B] '+b.source_b+'\n'+b.scene+'\n'+b.note][tab];
  all('.seg button').forEach((b,i)=>b.setAttribute('aria-pressed',i===tab));
 }
 all('.seg button').forEach((b,i)=>b.onclick=()=>{tab=i;show()});$('#choose').onchange=show;show();
}
if($('.lab')){
 const roles={writer:'writing',director:'direction'},buttons=all('.branches button');
 function refresh(){
  const done=buttons.filter(b=>b.disabled).map(b=>roles[b.dataset.role]);
  const wait=buttons.filter(b=>!b.disabled).map(b=>b.dataset.role);
  $('.lab output').textContent='已返回字段　'+(done.join(' + ')||'无')+'\ncombine　'+(wait.length?'还需等待 '+wait.join('、'):'稿件到齐，执行一次 audit()');
 }
 buttons.forEach(b=>b.onclick=()=>{b.disabled=true;refresh()});
 $('.reset').onclick=()=>{buttons.forEach(b=>b.disabled=false);refresh()};
 refresh();
}

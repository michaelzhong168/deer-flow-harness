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
if($('#next')){
 const states=['主编调用 dispatch，提交两份工作。','两位子 Agent 独立读取同一份简报。','分稿写入 SQLite，主编调用 check。','生成四份待审文件，等待编辑复核。'];
 let step=0;
 function render(){
  $('#caption').textContent=states[step];$('#step').textContent='0'+(step+1);
  $('#next').textContent=step===3?'重新演示 ↺':'下一步 →';
  all('.graph span').forEach((n,i)=>n.classList.toggle('active',i===Math.min(step,2)));
 }
 $('#next').onclick=()=>{step=(step+1)%4;render()};render();
}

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

if(!id){
 let tab=2;
 function show(){
  const s=samples[$('#choose').selectedIndex],p=s.plan,d=s.draft;
  $('#headline').textContent=d.title;
  $('#bundle').href='examples/'+s.key+'.zip';
  $('#platform').hidden=tab!==6;
  const content=[s.research,'读者　'+p.audience+'\n\n切入点　'+p.hook+'\n\n'+p.outline.map((x,i)=>(i+1)+'　'+x).join('\n')+'\n\n'+p.boundary,d.article,s.video,s.srt,'',s.publish[$('#platform').value],s.review];
  const area=$('#text');area.replaceChildren();
  for(const line of content[tab].split('\n')){
   const el=document.createElement(line.startsWith('#')&&!line.includes(' #')?'strong':'span');
   el.textContent=line.replace(/^#+ /,'');area.append(el,document.createTextNode('\n'));
  }
  const covers=$('#covers');covers.hidden=tab!==5;covers.replaceChildren();
  if(tab===5){
   for(const [key,name] of [['wide','横版 · 1600 × 900'],['note','图文 · 1080 × 1440'],['story','短视频 · 1080 × 1920']]){
    const a=document.createElement('a'),img=new Image();
    img.src=a.href='examples/'+s.key+'-'+key+'.png';a.download='';img.alt=name;
    a.append(img,document.createTextNode(name+' ↓'));covers.append(a);
   }
  }
  all('.seg button').forEach((b,i)=>b.setAttribute('aria-pressed',i===tab));
 }
 all('.seg button').forEach((b,i)=>b.onclick=()=>{tab=i;show()});$('#choose').onchange=$('#platform').onchange=show;show();
}
if($('.lab')){
 const roles={writer:'writing',video:'direction',designer:'design'},buttons=all('.branches button');
 function refresh(){
  const done=buttons.filter(b=>b.disabled).map(b=>roles[b.dataset.role]);
  const wait=buttons.filter(b=>!b.disabled).map(b=>b.dataset.role);
  $('.lab output').textContent='已返回字段　'+(done.join(' + ')||'无')+'\npublisher　'+(wait.length?'还需等待 '+wait.join('、'):'稿件到齐，开始编写四个平台的发布素材');
 }
 buttons.forEach(b=>b.onclick=()=>{b.disabled=true;refresh()});
 $('.reset').onclick=()=>{buttons.forEach(b=>b.disabled=false);refresh()};
 refresh();
}

all('.grab').forEach(b=>b.onclick=async()=>{
 const target=b.closest('figure').querySelector('code');
 try{await navigator.clipboard.writeText(target.textContent);b.textContent='已复制'}
 catch{const r=document.createRange();r.selectNodeContents(target);const sel=getSelection();sel.removeAllRanges();sel.addRange(r);b.textContent='已选中，请复制'}
 setTimeout(()=>b.textContent='复制',1800);
});
all('.fold').forEach(btn=>{
 const pre=btn.closest('figure').querySelector('pre');
 function wrap(value){
  pre.classList.toggle('soft',value);
  btn.setAttribute('aria-pressed',String(value));
  btn.textContent=value?'不换行':'换行';
 }
 wrap(innerWidth<760);
 btn.onclick=()=>wrap(!pre.classList.contains('soft'));
});

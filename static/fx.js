const $$=s=>document.querySelectorAll(s),calm=matchMedia('(prefers-reduced-motion: reduce)').matches;
if(!calm){const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('seen');io.unobserve(e.target)}}));$$('.pass,.layers,.row>div').forEach(x=>io.observe(x));
 $$('.pass,.card').forEach(c=>{c.onpointermove=e=>{const r=c.getBoundingClientRect();c.style.animation='none';c.style.transform=`perspective(700px) rotateY(${(e.clientX-r.left-r.width/2)/12}deg) rotateX(${-(e.clientY-r.top-r.height/2)/9}deg)`};c.onpointerleave=()=>{c.style.transform='';c.style.animation=''}})}
$$('[data-tab]').forEach(b=>b.onclick=()=>{$$('[data-tab]').forEach(x=>x.setAttribute('aria-pressed',x===b));$$('[data-panel]').forEach(p=>p.hidden=p.dataset.panel!==b.dataset.tab)});
$$('[data-copy]').forEach(b=>b.onclick=async()=>{await navigator.clipboard.writeText([...$$('[data-panel]')].find(p=>!p.hidden).textContent);b.textContent='Copied'});
const run=document.getElementById('run');
if(run)run.onclick=async()=>{const out=document.getElementById('out');try{const r=await fetch('/api/shop/orders',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(JSON.parse(document.getElementById('body').value))});
 out.textContent=r.status===401?'Sign in on the For shops page first.':JSON.stringify(await r.json(),null,2)}catch{out.textContent='That is not valid JSON.'}};

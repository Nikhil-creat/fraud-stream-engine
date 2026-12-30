const $=id=>document.getElementById(id),el=(t,s,c)=>{const e=document.createElement(t);if(s!==undefined)e.textContent=s;if(c)e.className=c;return e};
const seen=new Map();let key='';const clean=s=>s.replace(/\*\*|^#+ /gm,'');
async function api(u,o={}){return fetch(u,{...o,headers:{'Content-Type':'application/json','X-API-Key':key}})}
const why=s=>s===429?'Too many requests. Wait a minute.':s===401?'This action needs the admin key.':'Request failed ('+s+')';
const SIM={velocity:['Velocity spike','15 payments in seconds'],card_testing:['Card testing','Tiny probes, then cash-out'],travel:['Impossible travel','Two countries, 10 minutes'],takeover:['Account takeover','New device, big transfer'],ring:['Device ring','One device, many accounts']};
function pipe(){[...$('pipe').children].forEach((s,i)=>setTimeout(()=>{s.classList.add('on');setTimeout(()=>s.classList.remove('on'),600)},i*300))}
for(const [k,[l,d]] of Object.entries(SIM)){const b=el('button',l);b.append(el('small',d));b.onclick=async()=>{b.disabled=true;pipe();$('status').textContent='Injecting '+l.toLowerCase()+'…';
 const r=await api('/api/simulate/'+k,{method:'POST'});b.disabled=false;$('status').textContent=r.ok?l+' detected. Tap the alert below.':why(r.status);if(r.ok){const list=await(await fetch('/api/alerts')).json();list.forEach(add);stats();$('feed').scrollIntoView({behavior:'smooth',block:'center'})}};$('sim').append(b)}
function bars(id,v,names){const c=$(id),x=c.getContext('2d');c.width=c.clientWidth;c.height=180;x.font='11px sans-serif';
 if(!v.length){x.fillStyle='#9fb0a8';x.fillText('Run an attack to see data',8,90);return}
 const max=Math.max(...v),w=c.width/v.length;v.forEach((n,i)=>{const h=n/max*140,g=x.createLinearGradient(0,160-h,0,160);g.addColorStop(0,!names&&n>=80?'#e0566f':'#f0d9a4');g.addColorStop(1,'#d4af6a22');x.fillStyle=g;x.fillRect(i*w+3,160-h,Math.min(Math.max(w-6,3),60),h);
  if(names){x.fillStyle='#f3ecdd';x.fillText(names[i].slice(0,Math.floor(w/7)),i*w+3,175)}})}
function charts(){const a=[...seen.values()],n={};a.forEach(v=>v.rules.forEach(r=>n[r]=(n[r]||0)+1));const t=Object.entries(n).sort((p,q)=>q[1]-p[1]).slice(0,4);bars('risk',a.slice(-30).map(v=>v.risk));bars('rules',t.map(e=>e[1]),t.map(e=>e[0]))}
function show(a){const out=el('pre','The AI investigator is reading the evidence…'),m=el('meter');m.max=100;m.low=60;m.high=80;m.optimum=0;m.value=a.risk;
 $('report').replaceChildren(el('h2',a.account+', risk '+a.risk+' of 100'),m,el('p','Triggered: '+a.rules.join(', ').replaceAll('_',' ').toLowerCase()),out);$('drawer').showModal();
 api(`/api/alerts/${a.id}/investigate`,{method:'POST'}).then(async r=>{if(!r.ok){out.textContent=why(r.status);return}const d=await r.json();
  out.textContent=`Recommended: ${d.action.replaceAll('_',' ')}\nWritten by: ${d.source}\nPolicies: ${d.citations.join(', ')}\n\n${clean(d.report)}`})}
function add(a){if(seen.has(a.id))return;seen.set(a.id,a);const b=el('button',`${a.severity} ${a.risk}  ${a.account}`,'al '+a.severity);b.append(el('small',a.rules.join(', ').replaceAll('_',' ').toLowerCase()+'. Tap to investigate.'));b.onclick=()=>show(a);$('feed').prepend(b);$('empty').hidden=true;charts()}
async function stats(){const s=await(await fetch('/api/stats')).json();for(const k in s)$(k).textContent=Math.round(s[k]).toLocaleString('en-IN')}
async function ask(text){const q=(text||$('q').value).trim();if(q.length<2)return;$('q').value='';const wait=el('p','Thinking…');$('chat').append(el('p','You: '+q),wait);
 const r=await api('/api/copilot',{method:'POST',body:JSON.stringify({question:q})});wait.textContent=r.ok?clean((await r.json()).answer):why(r.status);$('chat').scrollTop=$('chat').scrollHeight}
for(const q of ['How should I handle card testing?','Summarise recent alerts','What is a mule ring?']){const b=el('button',q);b.onclick=()=>ask(q);$('chips').append(b)}
$('send').onclick=()=>ask();$('q').onkeydown=e=>{if(e.key==='Enter')ask()};$('close').onclick=()=>$('drawer').close();
function connect(){const w=new WebSocket(location.origin.replace('http','ws')+'/ws/alerts');w.onmessage=e=>{add(JSON.parse(e.data));stats()};w.onclose=()=>setTimeout(connect,2000)}
fetch('/api/alerts').then(r=>r.json()).then(a=>{a.forEach(add);charts()});stats();connect();

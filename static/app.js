const $=id=>document.getElementById(id),el=(t,s)=>{const e=document.createElement(t);if(s!==undefined)e.textContent=s;return e};
let key='';const seen=new Map();
function askKey(){return new Promise(done=>{const d=$('keybox');d.onclose=()=>{key=$('key').value.trim();done()};d.showModal()})}
async function api(u,o={}){const go=()=>fetch(u,{...o,headers:{'Content-Type':'application/json','X-API-Key':key}});let r=await go();if(r.status===401){await askKey();r=await go()}return r}
for(const [k,l] of Object.entries({velocity:'Velocity spike',card_testing:'Card testing',travel:'Impossible travel',takeover:'Account takeover',ring:'Device ring'})){
 const b=el('button',l);b.onclick=async()=>{b.disabled=true;const r=await api('/api/simulate/'+k,{method:'POST'});b.disabled=false;$('status').textContent=r.ok?l+' injected':'Request failed ('+r.status+')';stats()};$('sim').append(b)}
function bars(id,values,labels){const c=$(id),x=c.getContext('2d');c.width=c.clientWidth;c.height=190;
 if(!values.length){x.fillStyle='#8a9ab5';x.fillText('Run an attack to see data',12,95);return}
 const max=Math.max(...values),w=c.width/values.length;values.forEach((v,i)=>{const h=v/max*150;x.fillStyle=labels?'#a855f7':v>=80?'#ff2a5f':'#f59e0b';x.fillRect(i*w+2,170-h,Math.max(w-4,2),h);
  if(labels){x.fillStyle='#dbe4f0';x.font='10px sans-serif';x.fillText(labels[i].slice(0,Math.floor(w/6)),i*w+3,184);x.fillText(v,i*w+w/2-3,166-h)}})}
function charts(){const a=[...seen.values()];bars('risk',a.slice(-30).map(v=>v.risk));const n={};a.forEach(v=>v.rules.forEach(r=>n[r]=(n[r]||0)+1));
 const top=Object.entries(n).sort((p,q)=>q[1]-p[1]).slice(0,5);bars('rules',top.map(t=>t[1]),top.map(t=>t[0]))}
function open(a){const box=$('report');box.replaceChildren(el('h2',a.account+' scored '+a.risk+'/100'));const m=el('meter');m.max=100;m.low=60;m.high=80;m.optimum=0;m.value=a.risk;
 const out=el('pre','AI investigator is working…');box.append(m,el('p','Rules: '+a.rules.join(', ')),out);$('drawer').showModal();
 api(`/api/alerts/${a.id}/investigate`,{method:'POST'}).then(async r=>{if(!r.ok){out.textContent='Investigation failed ('+r.status+')';return}const d=await r.json();
  out.textContent=`Recommended: ${d.action}\nSource: ${d.source}\nPolicies: ${d.citations.join(', ')}\n\n${d.report}`;
  for(const [s,l] of [['CONFIRMED_FRAUD','Confirm fraud'],['FALSE_POSITIVE','False positive']]){const b=el('button',l);b.onclick=async()=>{const q=await api(`/api/alerts/${a.id}?status=${s}`,{method:'PATCH'});b.textContent=q.ok?'Saved':'Failed'};box.append(b,' ')}})}
function add(a){if(seen.has(a.id))return;seen.set(a.id,a);const b=el('button',`${a.severity}  ${a.risk}/100  ${a.account}  ${a.rules.join(', ')}`);b.className='al '+a.severity;b.onclick=()=>open(a);$('feed').prepend(b);charts()}
async function stats(){const s=await(await fetch('/api/stats')).json();for(const k in s)$(k).textContent=Math.round(s[k]).toLocaleString()}
async function ask(){const q=$('q').value.trim();if(!q)return;$('q').value='';$('chat').append(el('p','You: '+q));const r=await api('/api/copilot',{method:'POST',body:JSON.stringify({question:q})});
 $('chat').append(el('p',r.ok?'Copilot: '+(await r.json()).answer:'Request failed ('+r.status+')'))}
$('send').onclick=ask;$('q').onkeydown=e=>{if(e.key==='Enter')ask()};$('close').onclick=()=>$('drawer').close();
function connect(){const w=new WebSocket(location.origin.replace('http','ws')+'/ws/alerts');w.onmessage=e=>{add(JSON.parse(e.data));stats()};w.onclose=()=>setTimeout(connect,2000)}
fetch('/api/alerts').then(r=>r.json()).then(a=>{a.forEach(add);charts()});stats();connect();

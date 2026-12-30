const $=id=>document.getElementById(id);
let key='';
async function api(u,o={}){const go=()=>fetch(u,{...o,headers:{'X-API-Key':key}});let r=await go();
 if(r.status===401){key=prompt('API key')||'';r=await go()}return r}
for(const [k,l] of Object.entries({velocity:'Velocity spike',card_testing:'Card testing',travel:'Impossible travel',takeover:'Account takeover',ring:'Device ring'})){
 const b=document.createElement('button');b.textContent=l;b.onclick=async()=>{await api('/api/simulate/'+k,{method:'POST'});stats()};$('sim').append(b)}
function add(a){const b=document.createElement('button');b.className='al '+a.severity;
 b.textContent=`${a.severity} ${a.risk}/100, ${a.account}: ${a.rules.join(', ')}`;
 b.onclick=async()=>{$('report').textContent='Investigating…';
  const r=await api(`/api/alerts/${a.id}/investigate`,{method:'POST'});
  if(!r.ok){$('report').textContent='Investigation failed. The server may have restarted; reload the page.';return}
  const d=await r.json(),p=document.createElement('pre');
  p.textContent=`Recommended: ${d.action} (needs human approval)\nSource: ${d.source}\nPolicies: ${d.citations.join(', ')}\n\n${d.report}`;
  $('report').replaceChildren(p);
  for(const [s,l] of [['CONFIRMED_FRAUD','Confirm fraud'],['FALSE_POSITIVE','Mark false positive']]){
   const x=document.createElement('button');x.textContent=l;
   x.onclick=async()=>{const q=await api(`/api/alerts/${a.id}?status=${s}`,{method:'PATCH'});x.textContent=q.ok?'Saved':'Failed'};$('report').append(x,' ')}$('report').scrollIntoView({behavior:'smooth'})};
 $('feed').prepend(b)}
async function stats(){const s=await(await fetch('/api/stats')).json();for(const k in s)$(k).textContent=Math.round(s[k]).toLocaleString()}
function connect(){const w=new WebSocket(location.origin.replace('http','ws')+'/ws/alerts');w.onmessage=e=>{add(JSON.parse(e.data));stats()};w.onclose=()=>setTimeout(connect,2000)}
fetch('/api/alerts').then(r=>r.json()).then(x=>x.forEach(add));stats();connect();

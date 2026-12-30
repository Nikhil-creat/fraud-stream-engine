const $=id=>document.getElementById(id),el=(t,s)=>{const e=document.createElement(t);if(s!==undefined)e.textContent=s;return e};
const call=(u,method,body)=>fetch('/api/shop/'+u,{method,headers:{'Content-Type':'application/json'},body:body&&JSON.stringify(body)});
const vals=ids=>Object.fromEntries(ids.map(i=>[i,$(i).value.trim()]));
async function fail(r){const d=await r.json().catch(()=>({}));$('msg').textContent=typeof d.detail==='string'?d.detail:'Check the fields. Password needs 10 or more characters.'}
async function load(){const r=await call('orders','GET');$('auth').hidden=r.ok;$('panel').hidden=!r.ok;if(!r.ok)return;
 $('list').replaceChildren(...(await r.json()).map(o=>{const d=el('div');d.className='glass';d.append(el('h2',`${o.ref}: risk ${o.score}`),el('p',`${o.phone}, ₹${o.amount}, ${o.outcome.toLowerCase()}`),el('p',o.reasons.join('. ')||'No warning signs'));
  for(const s of ['DELIVERED','RETURNED']){const b=el('button','Mark '+s.toLowerCase());b.onclick=async()=>{await call(`orders/${encodeURIComponent(o.ref)}?status=${s}`,'PATCH');load()};d.append(b,' ')}return d}))}
async function enter(path,ids){$('msg').textContent='';const r=await call(path,'POST',vals(ids));if(!r.ok)return fail(r);const d=await r.json();if(d.api_key)$('key').textContent='Your API key (shown only now): '+d.api_key;load()}
$('signup').onclick=()=>enter('signup',['name','email','password']);$('login').onclick=()=>enter('login',['email','password']);
$('logout').onclick=async()=>{await call('logout','POST');$('key').textContent='';load()};
$('erase').onclick=async()=>{if($('erase').dataset.sure){await call('account','DELETE');load()}else{$('erase').dataset.sure=1;$('erase').textContent='Tap again to delete everything'}};
$('check').onclick=async()=>{const r=await call('orders','POST',vals(['ref','phone','address','pincode','amount']));if(!r.ok)return fail(r);const d=await r.json();$('msg').textContent='';$('result').textContent=`Risk ${d.score} of 100. ${d.advice}. ${d.reasons.join('. ')}`;load()};
load();
const COLS=['ref','phone','address','pincode','amount'];
async function extras(){const r=await call('summary','GET');if(!r.ok)return;const s=await r.json();for(const k in s)$(k).textContent=Math.round(s[k]).toLocaleString('en-IN')}
const reload=async()=>{await load();extras()};
$('check').addEventListener('click',()=>{const phone=$('phone').value.replace(/\D/g,'').slice(-10),ref=$('ref').value;setTimeout(extras,1200);
 if(phone.length===10){$('wa').hidden=false;$('wa').href=`https://wa.me/91${phone}?text=${encodeURIComponent(`Hello, please confirm your cash-on-delivery order ${ref} of ₹${$('amount').value}. Reply YES to ship.`)}`}});
$('csv').onchange=async e=>{const f=e.target.files[0];if(!f)return;const rows=(await f.text()).trim().split(/\r?\n/).map(l=>l.split(/,(?=(?:(?:[^"]*"){2})*[^"]*$)/).map(v=>v.trim().replace(/^"|"$/g,'').replace(/""/g,'"')));
 const head=rows.shift().map(h=>h.toLowerCase());if(!COLS.every(c=>head.includes(c))){$('msg').textContent='CSV needs columns: '+COLS.join(', ');return}
 const r=await call('orders/bulk','POST',{orders:rows.slice(0,100).map(v=>Object.fromEntries(COLS.map(c=>[c,v[head.indexOf(c)]||''])))});if(!r.ok)return fail(r);$('msg').textContent=(await r.json()).length+' orders checked';e.target.value='';reload()};
$('export').onclick=async()=>{const data=await(await call('orders','GET')).json(),safe=v=>'"'+String(v).replace(/^[=+\-@]/,"'$&").replace(/"/g,'""')+'"',keys=['ref','phone','amount','score','reasons','outcome'];
 const a=el('a');a.href=URL.createObjectURL(new Blob([[keys.join(','),...data.map(o=>keys.map(k=>safe(o[k])).join(','))].join('\n')],{type:'text/csv'}));a.download='orders.csv';a.click()};
$('newkey').onclick=async()=>{const r=await call('key','POST');if(r.ok)$('key').textContent='New API key (old one no longer works): '+(await r.json()).api_key};
$('askai').onclick=async()=>{$('answer').textContent='Thinking…';const r=await call('copilot','POST',{question:$('question').value||'What should I do today?'});$('answer').textContent=r.ok?(await r.json()).answer.replace(/\*\*/g,''):'Try again in a minute.'};
extras();

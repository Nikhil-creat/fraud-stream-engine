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

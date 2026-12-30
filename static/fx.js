const cv=document.getElementById('net'),x=cv.getContext('2d');
const size=()=>{cv.width=innerWidth;cv.height=innerHeight};size();addEventListener('resize',size);
const P=Array.from({length:55},()=>({x:Math.random()*innerWidth,y:Math.random()*innerHeight,a:Math.random()-.5,b:Math.random()*.4+.1}));
(function draw(){x.clearRect(0,0,cv.width,cv.height);
 P.forEach((p,i)=>{p.x=(p.x+p.a*.4+cv.width)%cv.width;p.y=(p.y+p.b)%cv.height;x.fillStyle=i%7?'#00f0ff88':'#ff2a5f';x.fillRect(p.x,p.y,2,2);
  for(const q of P.slice(i+1))if(Math.hypot(p.x-q.x,p.y-q.y)<110){x.strokeStyle='#00f0ff14';x.beginPath();x.moveTo(p.x,p.y);x.lineTo(q.x,q.y);x.stroke()}});
 if(!matchMedia('(prefers-reduced-motion: reduce)').matches)requestAnimationFrame(draw)})();

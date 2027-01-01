// Karten mit Strich nach unten wischen. Angefangene Eingaben gehen dabei nicht ohne Rückfrage verloren
{const d=$('dlg'),f=$('f'),q=$('vw');let g=null,neu=false,zuT=0;
 const merke=()=>{if(f.querySelector('.pri'))neu=true},
  los=()=>{d.style.translate='';d.style.transition='';d.style.removeProperty('--za');d.classList.remove('zieht')},
  fort=()=>{if(!d.open||zuT)return;q.hidden=true;if(matchMedia('(prefers-reduced-motion:reduce)').matches)return d.close();d.style.transition='translate .18s ease-in';d.style.translate='0 110%';d.style.setProperty('--za','0');zuT=setTimeout(()=>d.close(),180)},
  zurueck=()=>{d.style.transition='translate .25s cubic-bezier(.2,0,0,1)';d.style.translate='0 0';d.style.setProperty('--za','1')};
 f.addEventListener('input',e=>{if(!/^i-[my]$/.test(e.target.id))merke()});
 f.addEventListener('click',e=>{if(e.target.closest('[data-xi],[data-xplus],[data-xw],[data-xart]'))merke()});
 d.addEventListener('close',()=>{clearTimeout(zuT);zuT=0;neu=false;g=null;q.hidden=true;los()});
 d.addEventListener('touchstart',e=>{g=null;if(e.touches.length>1||zuT||q.contains(e.target)||getComputedStyle(f,'::before').display==='none'||e.target.closest('input,select,textarea'))return;
  const t=e.touches[0];g={x:t.clientX,y:t.clientY,kopf:!!e.target.closest('.dk,h2')||t.clientY-f.getBoundingClientRect().top<48,el:e.target,an:false,w:0,P:[]}},{passive:true});
 d.addEventListener('touchmove',e=>{if(!g)return;if(e.touches.length>1){if(g.an)zurueck();g=null;return}const t=e.touches[0],y=t.clientY-g.y,x=t.clientX-g.x;
  if(!g.an){if(Math.hypot(x,y)<3)return;let oben=d.scrollTop<=0;for(let n=g.el;n&&n!==d;n=n.parentElement)if(n.scrollTop>0)oben=false;
   if(y<=Math.abs(x)||!e.cancelable||!(g.kopf||oben)){g=null;return}g.an=true;d.classList.add('zieht')}
  e.preventDefault();g.w=Math.max(0,y);g.P.push([e.timeStamp,t.clientY]);while(g.P.length>2&&e.timeStamp-g.P[0][0]>90)g.P.shift();
  d.style.transition='none';d.style.translate=`0 ${g.w}px`;d.style.setProperty('--za',Math.max(.15,1-g.w/d.offsetHeight))},{passive:false});
 const ende=e=>{const a=g;g=null;if(!a?.an)return;const[p]=a.P,l=a.P.at(-1),v=e.timeStamp-l[0]<90&&l[0]>p[0]?(l[1]-p[1])/(l[0]-p[0]):0;
  if(e.type==='touchcancel'||busy||!(a.w>d.offsetHeight/4&&v>-.3||v>.5&&a.w>30))return zurueck();
  if(!neu)return fort();zurueck();q.hidden=false;q.querySelector('[data-vz]').focus({preventScroll:true})};
 d.addEventListener('touchend',ende);d.addEventListener('touchcancel',ende);
 q.addEventListener('click',e=>{if(e.target.closest('[data-vj]'))fort();else if(e.target.closest('[data-vz]'))q.hidden=true})}

/* Sichtbarer Bereich: Der Rahmen von Home Assistant kann höher sein als der Bildschirm. --ob und --ub sagen, wie viel oben und unten verdeckt ist. */
{
const R=document.documentElement;let F=null;try{F=window.frameElement}catch{}
const eltern=n=>n.assignedSlot||(n.parentNode instanceof parent.ShadowRoot?n.parentNode.host:n.parentNode),kette=[];
function messen(){if(!F)return;try{const c=parent.getComputedStyle(F),r=F.getBoundingClientRect(),p=k=>parseFloat(c[k])||0,o=r.top+p('borderTopWidth')+p('paddingTop'),u=o+innerHeight,w=parent.getComputedStyle(parent.document.documentElement),sb=parseFloat(w.getPropertyValue('--safe-area-inset-bottom'))||0;let a=0,b=parent.innerHeight-sb;
 for(let n=eltern(F);n&&n.nodeType===1&&n!==parent.document.body&&n!==parent.document.documentElement;n=eltern(n)){if(parent.getComputedStyle(n).overflowY==='visible')continue;const q=n.getBoundingClientRect();if(q.height<40)continue;a=Math.max(a,q.top);b=Math.min(b,q.bottom)}
 const ob=Math.max(0,Math.round(a-o)),ub=Math.max(0,Math.round(u-b)),ok=ob+ub<innerHeight*.5;R.style.setProperty('--ob',(ok?ob:0)+'px');R.style.setProperty('--ub',(ok?ub:0)+'px')}catch{}}
window.finSicht=messen;
if(F)try{for(let n=eltern(F);n&&n.nodeType===1;n=eltern(n))kette.push(n);for(const n of[parent,...kette])n.addEventListener('scroll',messen,{passive:true});parent.addEventListener('resize',messen);new parent.ResizeObserver(messen).observe(F);addEventListener('pagehide',()=>{for(const n of[parent,...kette])n.removeEventListener('scroll',messen);parent.removeEventListener('resize',messen)})}catch{}
addEventListener('resize',messen);messen();setTimeout(messen,600);
}

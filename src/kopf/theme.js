/* Theme von Home Assistant übernehmen. Ingress läuft auf derselben Adresse, daher sind die Theme-Variablen lesbar. */
{
const R=document.documentElement,V={'--t-bg':['--primary-background-color'],'--t-card':['--ha-card-background','--card-background-color'],'--t-ink':['--primary-text-color'],'--t-mut':['--secondary-text-color'],'--t-line':['--ha-card-border-color','--divider-color'],'--t-pri':['--primary-color'],'--t-on':['--text-primary-color'],'--t-r':['--ha-card-border-radius'],'--t-font':['--ha-font-family-body']};
let P=null;try{if(parent!==self)P=parent.document.documentElement}catch{}
try{localStorage.removeItem('fin-design')}catch{}
function anwenden(){for(const k in V)R.style.removeProperty(k);delete R.dataset.theme;if(!P)return;
 const c=getComputedStyle(P),g=k=>V[k].map(n=>c.getPropertyValue(n).trim()).find(Boolean);
 const t=document.createElement('i');t.style.color=g('--t-bg')||'';document.head.append(t);const x=Object.assign(document.createElement('canvas'),{width:1,height:1}).getContext('2d');x.fillStyle=getComputedStyle(t).color;x.fillRect(0,0,1,1);const m=x.getImageData(0,0,1,1).data;t.remove();
 if(g('--t-bg')&&m[3])R.dataset.theme=(m[0]*.299+m[1]*.587+m[2]*.114)<128?'dark':'light';
 for(const k in V){const v=g(k);if(v)R.style.setProperty(k,v)}}
anwenden();
if(P){let t;const spaeter=()=>{clearTimeout(t);t=setTimeout(anwenden,150)};new MutationObserver(spaeter).observe(P,{attributes:true});matchMedia('(prefers-color-scheme:dark)').addEventListener('change',spaeter);setTimeout(anwenden,1500)}
}

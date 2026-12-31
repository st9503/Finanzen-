/* Speicherschicht für Home Assistant: gleiche Schnittstelle wie in der Web-App, Daten liegen im Add-on */
{
let docs=null,rev='',fehler='',person='',nr=0,stapel=false,offen=false;const ls=new Set();
const snap=(p,o=docs)=>({id:p.split('/')[1],exists:!!o[p],data:()=>o[p],metadata:{fromCache:false}});
async function ruf(u,body){const r=await fetch(u,body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:{cache:'no-store'});let j={};try{j=await r.json()}catch{}if(!r.ok)throw Object.assign(new Error(j.fehler||'Keine Verbindung zu Home Assistant'),{code:r.status});return j}
function nimm(j){nr++;rev=j.rev;if(!j.docs)return;docs=j.docs;person=j.person;stapel=true;offen=false;try{ls.forEach(f=>f())}finally{stapel=false}if(offen)window.finRender()}
let laeuft=null;const hole=()=>laeuft??=(n=>ruf('api/daten?rev='+rev).then(j=>{if(n===nr)nimm(j)}))(nr).finally(()=>laeuft=null);
const doc=p=>({get:async()=>{await hole();return snap(p)},update:async d=>nimm(await ruf('api/merge',{pfad:p,daten:d})),set:async d=>nimm(await ruf('api/merge',{pfad:p,daten:d})),onSnapshot:n=>{const f=()=>n(snap(p));ls.add(f);f()}});
const db={doc,collection:c=>({onSnapshot:n=>{const f=()=>{const k=Object.keys(docs).filter(x=>x.startsWith(c+'/')).sort();n({docs:k.map(x=>snap(x)),empty:!k.length,metadata:{fromCache:false}})};ls.add(f);f()}})};
const warte=t=>new Promise(r=>setTimeout(r,t));
async function start(){for(;;){try{await hole();return db}catch(e){fehler=e.message;window.finFehler?.(fehler);if(e.code===403){window.fin.gesperrt=true;return null}await warte(4000)}}}
let s;window.claude={use:async n=>n==='db'?(s??=start()):null};
window.fin={ruf,nimm,warten(){if(!stapel)return false;return offen=true},get person(){return person},get leer(){return docs&&!Object.keys(docs).length},get fehler(){return fehler}};
const neu=()=>{if(docs&&!document.hidden)hole().catch(()=>{})};setInterval(neu,10000);document.addEventListener('visibilitychange',neu);
}

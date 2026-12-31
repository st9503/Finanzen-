// Kontoauszug: wird im Browser gelesen, gespeichert werden nur Datum, Händler, Betrag und Kategorie
let IMP=null,impFehler='';
const KN=Object.fromEntries(K.g),KI=k=>K.g.findIndex(x=>x[0]===k),BR=[
['dm',/\bdm[- ]?drogerie|^dm\b/],['amazon',/amazon|amzn/],
['katze',/fressnapf|zooplus|futterhaus|tierarzt|tieraerzt|tierklinik|katze/],
['supermarkt',/\b(aldi|rewe|lidl|edeka|kaufland|penny|netto|norma|tegut|globus|alnatura|denns|hit)\b|supermarkt|obst.*gemuese|metzgerei|getraenke|hofladen/],
['restaurant',/baecker|\bcafe\b|restaurant|ristorante|pizz|mcdonald|burger|lieferando|imbiss|eiscafe|gasthaus|brauhaus|sushi|doener/],
['sonstige',/apotheke|parkhaus|parkplatz|\bparke?n?\b|ladesaeule|tankstelle|\b(aral|shell|esso|jet)\b|schreibwaren|bofrost|baumarkt|\b(obi|bauhaus|hornbach|ikea|toom)\b/]];
const norm=s=>s.toLowerCase().replace(/ä/g,'ae').replace(/ö/g,'oe').replace(/ü/g,'ue').replace(/ß/g,'ss').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9-]+/g,' ').trim();
const hash=s=>{let a=0xdeadbeef,b=0x41c6ce57;for(let i=0;i<s.length;i++){const c=s.charCodeAt(i);a=Math.imul(a^c,2654435761);b=Math.imul(b^c,1597334677)}a=Math.imul(a^a>>>16,2246822507)^Math.imul(b^b>>>13,3266489909);b=Math.imul(b^b>>>16,2246822507)^Math.imul(a^a>>>13,3266489909);return(4294967296*(2097151&b)+(a>>>0)).toString(36)};
function text(buf){let t;try{t=new TextDecoder('utf-8',{fatal:true}).decode(buf)}catch{t=new TextDecoder('windows-1252').decode(buf)}
 if(/Ã[\u0080-\u00bf\u0152-\u2122]/.test(t)){// doppelt kodierte Umlaute reparieren
  const m={};new TextDecoder('windows-1252').decode(Uint8Array.from({length:256},(_,i)=>i)).split('').forEach((c,i)=>m[c]=i);
  const b=[...t].map(c=>c.charCodeAt(0)<256?c.charCodeAt(0):m[c]);if(b.every(x=>x!==undefined))try{t=new TextDecoder('utf-8',{fatal:true}).decode(Uint8Array.from(b))}catch{}}
 return t.replace(/\ufeff/g,'')}
function csv(t){const z=t.split(/\r?\n/).find(l=>/Buchungs(datum|tag)/i.test(l)&&/Betrag/i.test(l));if(!z)return null;const s=[';','\t',','].sort((a,b)=>z.split(b).length-z.split(a).length)[0],R=[];let r=[],f='',q=false;
 for(let i=0;i<t.length;i++){const c=t[i];if(q){if(c==='"'){if(t[i+1]==='"'){f+='"';i++}else q=false}else f+=c}else if(c==='"')q=true;else if(c===s){r.push(f);f=''}else if(c==='\n'){r.push(f.replace(/\r$/,''));R.push(r);r=[];f=''}else f+=c}
 r.push(f);R.push(r);const h=R.findIndex(r=>r.some(c=>/^Buchungs(datum|tag)/i.test(c.trim()))&&r.some(c=>/^Betrag/i.test(c.trim())));return h<0?null:{k:R[h],z:R.slice(h+1).filter(r=>r.length>3)}}
function lese(buf){const c=csv(text(buf));if(!c)throw new Error('In der Datei fehlen die Spalten „Buchungsdatum“ und „Betrag“. Bitte die Umsatzliste als CSV exportieren.');
 const sp=x=>c.k.findIndex(h=>x.test(h.trim())),i={d:sp(/^Buchungs(datum|tag)/i),s:sp(/^Status/i),v:sp(/^(Zahlungspfl|Auftraggeber)/i),e:sp(/^(Zahlungsempf|Empf|Beg)/i),z:sp(/^Verwendungszweck/i),a:sp(/^Betrag/i),r:sp(/^Kundenref/i)};
 if(sp(/^Transaktionstyp/i)>=0&&sp(/^Unterkategorie/i)>=0)throw new Error('Das ist ein C24-Export. Bitte unter „Eigene“ importieren.');if(i.e<0)throw new Error('In der Datei fehlt die Spalte mit dem Zahlungsempfänger.');
 const g=(r,k)=>i[k]<0?'':(r[i[k]]||'').trim(),A=[],zahl={};let vor=0,un=0;
 for(const r of c.z){const m=/^(\d\d)\.(\d\d)\.(\d{2}|\d{4})$/.exec(g(r,'d')),a=parse(g(r,'a'));if(!m||a===null||Number.isNaN(a)){un++;continue}if(/vorgemerkt/i.test(g(r,'s'))){vor++;continue}
  const y=m[3].length===2?'20'+m[3]:m[3],z=g(r,'z'),karte=/debitkarte|kartenumsatz|visa/i.test(z),pp=/paypal/i.test(g(r,'e'))||/paypal/i.test(g(r,'v'));let h=g(r,'e');
  if(pp){const q=/Ihr Einkauf bei (.+)$/i.exec(z);h=q?q[1]:'PayPal'}
  else if(a>0&&!karte&&g(r,'v'))h=g(r,'v');
  h=h.replace(/\/[^/]*$/,'').replace(/\.+/g,' ').replace(/\s+/g,' ').trim()||'Unbekannt';if(pp&&/^paypal/i.test(h))h='PayPal';
  const base=[y,m[2],m[1],a,h,g(r,'r')].join('|');zahl[base]=(zahl[base]||0)+1;
  A.push({id:hash(base+'|'+zahl[base]),d:`${y}-${m[2]}-${m[1]}`,h,pp,a:r2(-a),z,karte})}
 if(!A.length)throw new Error('In der Datei wurden keine Buchungen gefunden.');return{A,vor,un}}
const schluessel=b=>norm(b.h).replace(/\b(gmbh|co|kg|ag|eg|se|ohg|mbh|sarl|sagt danke)\b/g,'').replace(/\s+/g,' ').trim().slice(0,40),allg=b=>/^(paypal|unbekannt)$/i.test(b.h)||/\b(volksbank|sparkasse|bank|atm|geldautomat)\b/.test(norm(b.h));
function vorschlag(b){const s=norm(b.h),x=norm(b.h+' '+b.z),r=D.r?.r?.[schluessel(b)],kat=()=>r&&KN[r]?r:BR.find(q=>q[1].test(s))?.[0];
 if(b.a<0){const k=kat();return k?{k}:{k:'h',g:'ein'}}
 if(r==='h')return{k:'h',g:'fix'};if(r&&KN[r])return{k:r};let verm=null;const gel=D.r?.f?.[schluessel(b)];
 for(const[pid,p0]of roh()){const bt=umTag(p0,b.d);if(!bt.length)continue;const p={...p0,betrag:bt.find(x=>Math.abs(x-b.a)<.006)??bt.at(-1)};const w=norm(p.name||''),nm=w.length>2&&new RegExp(`\\b${w}\\b`).test(x),gl=Math.abs(n(p.betrag)-b.a)<.006;if(nm&&(!b.karte||w.includes(' ')||gl)||(gl||gel===pid)&&!b.karte){const x={k:'h',g:'fix',f:p.name,fid:pid,pid:gl||p.holz||p.kredite?null:pid};if(nm||gel===pid)return x;verm??={...x,u:true}}}
 if(verm&&!BR.some(q=>q[1].test(s)))return verm;
 const k=kat();return k?{k}:{k:'sonstige',u:true}}
function lade(buf){const L=lese(buf),alt={};for(const m of Object.values(D.b||{}))for(const b of m?.b||[])alt[b.id]=b.k;
 for(const b of L.A){Object.assign(b,vorschlag(b));if(alt[b.id]){b.k=alt[b.id];b.u=false;b.alt=true}}
 versorger(L.A);for(const b of L.A){b.o=!!b.u;b.oh=b.k==='h'&&!b.u}
 const M=[...new Set(L.A.map(b=>b.d.slice(0,7)))].sort(),z=m=>L.A.filter(b=>b.d.startsWith(m)).length;
 L.A.sort((a,b)=>!!b.u-!!a.u||(a.d<b.d?1:a.d>b.d?-1:0));IMP={...L,M,m:M.reduce((a,b)=>z(b)>=z(a)?b:a),modus:'neu',auf:{}}}
const altM=()=>{const[y,m]=IMP.m.split('-').map(Number);return mon('g',y,m)};
function rechne(){const X=IMP.A.filter(b=>b.d.startsWith(IMP.m)),ids=new Set(IMP.A.map(b=>b.id)),dok=D.b?.[IMP.m],fremd=(dok?.b||[]).filter(b=>!ids.has(b.id)),a=altM(),basis={},s={};
 for(const[k]of K.g){basis[k]=dok?.b?n(dok.basis?.[k]):IMP.modus==='dazu'?n(a?.[k]):0;s[k]=r2(basis[k]+[...X,...fremd].reduce((t,b)=>b.k===k?t+b.a:t,0))}return{X,fremd,basis,s,dok:!!dok?.b,a}}
const wahlK=(b)=>`<select data-kat="${esc(b.id)}" aria-label="Kategorie für ${esc(b.h)}">${[...K.g,['x','Nicht gemeinsam'],['h','Ausgeblendet']].map(([k,l])=>`<option value="${k}"${b.k===k?' selected':''}>${l}</option>`).join('')}</select>`;
const tag=d=>`${+d.slice(8)}. ${MN[+d.slice(5,7)-1].slice(0,3)}`,kIc=k=>KN[k]?tile(k,CI.g[KI(k)]):tile(k==='x'?'x':'doc','c4');
const bz=(b,info)=>`<div class="bu${b.k==='x'||b.k==='h'?' aus':''}">${kIc(b.k)}<div><b>${esc(b.h)}</b><small>${tag(b.d)}${b.pp&&b.h!=='PayPal'?', PayPal':''}${info?', '+info:''}</small></div><div class="br"><b>${b.a<0?'−':''}${eur(Math.abs(b.a))}</b>${wahlK(b)}</div></div>`;
function importseite(){$('years').innerHTML='';$('yrow').hidden=true;$('add').hidden=true;
 if(!IMP){$('head').innerHTML='<p>Gemeinsame Ausgaben</p><p class="big">Importieren</p><p>Der Auszug verlässt dein Gerät nicht. Im Add-on gespeichert werden nur Datum, Händler, Betrag und Kategorie.</p>';
  $('out').innerHTML=`<section class="card"><h2>Umsatzliste als CSV</h2><p class="mut" style="margin:4px 0 14px">Zum Beispiel aus dem DKB-Banking. Am besten einen ganzen Monat exportieren.</p><label class="pill" style="width:max-content;cursor:pointer">${ic('aus')}Datei auswählen<input id="i-csv" type="file" accept=".csv,text/csv,text/comma-separated-values,application/vnd.ms-excel" style="position:absolute;width:1px;height:1px;opacity:0"></label><p class="neg" role="alert" style="margin-top:12px">${esc(impFehler)}</p></section>`;return}
 const{X,fremd,s,dok,a}=rechne(),V=X.filter(b=>b.k!=='h'),H=X.filter(b=>b.oh),u=X.filter(b=>b.o),r=X.filter(b=>!b.o&&!b.oh&&!b.alt),S0=X.filter(b=>b.alt&&!b.oh),nz=u.length+r.length,T=r2(Object.values(s).reduce((p,v)=>p+v,0)),[y,m]=IMP.m.split('-').map(Number),ab=H.filter(b=>b.k==='h'&&(b.pid||b.abr)).map(b=>{const i=b.pid||b.abr,p=D.f?.p?.[i];return p?{...b,i,n:p.name,fertig:abrL(p).some(([,a])=>a.bid===b.id),soll:b.pid?am(p,'betrag',b.d)?.[1]?.b:null}:null}).filter(b=>b&&!b.fertig&&(b.abr||b.soll!=null&&Math.abs(b.soll-b.a)>.004)),[cy,cm]=now();
 $('head').innerHTML=`<p>${MN[m-1]} ${y}</p><p class="big">${eur(T)}</p><p>${S0.length?`${nz?`${nz} neue ${nz>1?'Buchungen':'Buchung'}`:'Keine neuen Buchungen'}, ${S0.length} bereits importiert`:`${V.filter(b=>b.k!=='x').length} Buchungen gezählt, ${X.length-V.length} ausgeblendet`}</p>${y===cy&&m===cm?'<p class="per">Der Monat läuft noch. Du kannst den Auszug später erneut importieren.</p>':''}`;
 const uo=u.filter(b=>!b.c).length;leiste(`${MN[m-1]} übernehmen`,uo?`${uo} ${uo>1?'Buchungen':'Buchung'} noch prüfen`:'');
 const neg=Object.values(s).some(v=>v<0),diff=a&&K.g.some(([k])=>Math.abs(n(a[k])-s[k])>.004);
 $('out').innerHTML=`<section class="card">${IMP.M.length>1?`<div class="tf" style="margin:8px 0 16px"><label for="i-mon" style="background:var(--card)">Monat</label><select id="i-mon">${IMP.M.map(x=>`<option value="${x}"${x===IMP.m?' selected':''}>${MN[+x.slice(5)-1]} ${x.slice(0,4)}</option>`).join('')}</select></div>`:''}<h2>Summen</h2>${K.g.map(([k,l],i)=>`<div class="li">${tile(k,CI.g[i])}<div><b>${l}</b>${a&&Math.abs(n(a[k])-s[k])>.004?`<small>bisher ${eur(n(a[k]))}</small>`:''}</div><b>${eur(s[k])}</b></div>`).join('')}
 ${a?`<p class="mut" style="margin-top:8px">${diff?dok?'Beim Übernehmen werden die bisherigen Werte ersetzt.':'Für diesen Monat gibt es schon Werte.':'Stimmt genau mit den bisherigen Werten überein.'}</p>`:''}${a&&!dok&&diff?`<div class="seg" style="margin:10px 0 0"><button data-mod="neu" aria-pressed="${IMP.modus==='neu'}">Ersetzen</button><button data-mod="dazu" aria-pressed="${IMP.modus==='dazu'}">Dazurechnen</button></div>`:''}${fremd.length?`<p class="mut" style="margin-top:8px">Enthält ${fremd.length} Buchungen aus einem früheren Import.</p>`:''}${neg?'<p class="neg" style="margin-top:8px">Mindestens eine Summe ist negativ. Bitte die Rückerstattungen prüfen.</p>':''}</section>
 ${ab.length?`<section class="card"><h2>Fixkosten prüfen</h2>${ab.map(b=>`<div class="fp"><p>${esc(b.n)}: ${b.a<0?`Eingang von ${eur(-b.a)}`:b.pid?`abgebucht ${eur(b.a)}, in der App ${eur(b.soll)}`:`zusätzliche Abbuchung von ${eur(b.a)}`} am ${tag(b.d)}</p><div>${b.pid?`<button class="pill" data-fneu="${esc(b.i)}" data-b="${b.a}">Neuer Betrag</button>`:''}<button class="pill" data-aneu="${esc(b.i)}" data-b="${b.a}" data-bid="${esc(b.id)}">${b.a<0?'Als Erstattung eintragen':'Abrechnung'}</button></div></div>`).join('')}</section>`:''}
 ${u.length?`<section class="card"><h2>Bitte prüfen (${u.length})</h2><p class="mut">Diese Zahlungen kennt die App noch nicht. Beim Übernehmen merkt sie sich deine Auswahl.</p>${u.map(b=>bz(b,b.fid?`gleicher Betrag wie ${esc(b.f)}`:'')).join('')}</section>`:''}
 ${r.length||!S0.length?`<section class="card"><h2>${S0.length?'Neu zugeordnet':'Zugeordnet'} (${r.length})</h2>${r.map(b=>bz(b,b.a<0?'Rückerstattung':'')).join('')||'<p class="mut">Keine Buchungen.</p>'}</section>`:''}
 ${S0.length?`<details class="card" id="schon"${IMP.auf.schon?' open':''}><summary>Bereits importiert (${S0.length})</summary><p class="mut">Mit deinen gespeicherten Kategorien. Du musst nichts prüfen, kannst sie hier aber ändern.</p>${S0.map(b=>bz(b,b.a<0?'Rückerstattung':'')).join('')}</details>`:''}
 ${H.length?`<details class="card" id="aus"${IMP.auf.aus?' open':''}><summary>Ausgeblendet (${H.length})</summary><p class="mut">Fixkosten und Zahlungseingänge. Zum Zurückholen eine Kategorie wählen.</p>${H.map(b=>bz(b,b.f?esc(b.f):b.a<0?'Eingang':'')).join('')}</details>`:''}
 <p class="mut" style="padding:0 4px 8px">${IMP.vor?`${IMP.vor} vorgemerkte Umsätze ausgelassen. `:''}${IMP.un?`${IMP.un} Zeilen nicht lesbar. `:''}</p>`}
async function uebernehmen(){if(!IMP||busy)return;const{X,fremd,basis,s}=rechne(),[y,m]=IMP.m.split('-').map(Number),a=D.g?.[y]?.m?.[pad(m)]||{},dok=D.b?.[IMP.m],reg={};
 for(const b of IMP.A)if(b.d.startsWith(IMP.m)&&(b.c||b.u)&&b.k!=='x'&&!allg(b)&&!(b.a<0&&b.k==='h')&&!(b.fid&&b.k==='h'))reg[schluessel(b)]=b.k;
 const ver={};for(const b of X)if(b.fid&&b.k==='h'&&!b.karte&&!b.pp&&!b.pid)ver[schluessel(b)]=b.fid;
 const bu=[...X.filter(b=>b.k!=='h'||b.alt||b.c&&!b.oh).map(({id,d,h,a,k})=>({id,d,h,a,k})),...fremd],w=(werte,b,bs)=>[{pfad:'gemeinsam/'+y,daten:{jahr:y,m:{[pad(m)]:werte}}},{pfad:'buchungen/'+IMP_m,daten:{b,basis:bs}}],IMP_m=IMP.m;
 const zur=w(Object.fromEntries(K.g.map(([k])=>[k,a[k]??null])),dok?.b||null,dok?.basis||null);
 const weg=(neu,alt)=>Object.fromEntries(Object.keys(neu).map(k=>[k,alt?.[k]??null]));zur.push({pfad:'fix/regeln',daten:{r:weg(reg,D.r?.r),f:weg(ver,D.r?.f)}});
 busy=true;try{window.fin.nimm(await window.fin.ruf('api/merge',{aenderungen:[...w(s,bu,basis),{pfad:'fix/regeln',daten:{r:reg,f:ver}}]}));IMP=null;S.y=y;S.m=m;S.sub='v';view('');try{location.replace('#gemeinsame')}catch{}
  toast(`${MN[m-1]} ${y} übernommen`,async()=>{try{window.fin.nimm(await window.fin.ruf('api/merge',{aenderungen:zur}));toast('Rückgängig gemacht')}catch(e){toast(e.message)}})}
 catch(e){toast(e.message)}finally{busy=false}}
function openBuch(id){const[y,m]=id.split('-').map(Number),L=(D.b?.[id]?.b||[]).filter(b=>b.k!=='h'),G=[...K.g,['x','Nicht gemeinsam']].map(([k,l])=>{const Q=L.filter(b=>b.k===k);return{k,l,Q,s:r2(Q.reduce((t,b)=>t+b.a,0))}}).filter(g=>g.Q.length).sort((a,b)=>(a.k==='x')-(b.k==='x')||b.s-a.s),mx=Math.max(1,...G.map(g=>g.s)),Z=G.filter(g=>g.k!=='x');D_={k:'d'};
 $('f').innerHTML=`${dKopf(`Buchungen im ${MN[m-1]} ${y}`,dEu(Z.reduce((t,g)=>t+g.s,0)),dAnz(Z.reduce((t,g)=>t+g.Q.length,0)))}<div style="margin-top:12px">${G.map(g=>dZeile(g.k==='x'?'x':g.k,g.k==='x'?'c4':CI.g[KI(g.k)],g.l,g.s,mx,dNamen(g.Q,1,marke))).join('')}</div>${dZu}`;show()}
document.addEventListener('change',async e=>{const t=e.target;
 if(t.id==='i-csv'&&t.files[0]){impFehler='';try{if(t.files[0].size>5e6)throw new Error('Die Datei ist zu groß.');lade(await t.files[0].arrayBuffer())}catch(x){IMP=null;impFehler=x.message}render();scrollTo(0,0)}
 else if(t.dataset.kat){const b=IMP.A.find(b=>b.id===t.dataset.kat);b.k=t.value;b.c=true;b.u=false;const o=scrollY;render();scrollTo(0,o)}
 else if(t.id==='i-mon'){IMP.m=t.value;render()}});
document.addEventListener('toggle',e=>{if(IMP&&/^(aus|schon)$/.test(e.target.id))IMP.auf[e.target.id]=e.target.open},true);
document.addEventListener('click',e=>{const q=s=>e.target.closest(s);let b;if(q('[data-imp]')){IMP=null;impFehler='';view('i');try{location.hash='kontoauszug'}catch{}}else if(b=q('[data-mod]')){IMP.modus=b.dataset.mod;render()}else if(b=q('[data-buch]'))openBuch(b.dataset.buch)});
// Kategorie antippen: Ausgaben je Händler
const MARKEN=['Aldi','REWE','Lidl','Edeka','Kaufland','Penny','Netto','Norma','Amazon','Rossmann','Fressnapf','Zooplus','IKEA'];
function marke(b){const s=norm(b.h);if(BR[0][1].test(s))return'dm';return MARKEN.find(m=>new RegExp(`\\b${m.toLowerCase()}\\b`).test(s))||b.h}
function openKat(k,id){const[y,m]=id.split('-').map(Number),L=(D.b?.[id]?.b||[]).filter(b=>b.k===k),ges=n(mon('g',y,m)?.[k]),G=Object.create(null);
 for(const b of L){const l=marke(b),q=l===b.h?schluessel(b)||norm(l):norm(l);(G[q]??={l,b:[],s:0}).b.push(b);G[q].s=r2(G[q].s+b.a)}
 const Q=Object.values(G).sort((a,b)=>b.s-a.s),of=r2(ges-L.reduce((t,b)=>t+b.a,0)),mx=Math.max(1,...Q.map(g=>g.s),of),c=CI.g[KI(k)];D_={k:'d'};
 $('f').innerHTML=`${dKopf(`${KN[k]} im ${MN[m-1]} ${y}`,dEu(ges),L.length?`${dAnz(L.length)} bei ${Q.length} ${Q.length>1?'Händlern':'Händler'}`:'')}<div style="margin-top:12px">${Q.map(g=>dZeile(k,c,g.l,g.s,mx,dTage(g.b,1,'Rückerstattung'))).join('')}${Math.abs(of)>.004?`<div class="kv" style="margin-top:8px"><span>Von Hand eingetragen</span><span>${dEu(of)}</span></div>`:''}</div>${L.length?'':'<p class="mut">Sobald du den Kontoauszug für diesen Monat importierst, siehst du hier die einzelnen Händler.</p>'}${dZu}`;show()}
document.addEventListener('click',e=>{const b=e.target.closest('[data-katd]');if(b)openKat(b.dataset.katd,S.y+'-'+pad(S.m))});

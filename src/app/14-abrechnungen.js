// Abrechnungen: p.a = {id: {von, bis, b, bid}}. b > 0 Nachzahlung, b < 0 Erstattung. Verteilt auf den Verbrauchszeitraum.
const abrL=p=>Object.entries(p?.a||{}).filter(([,a])=>a&&istT(a.von)&&istT(a.bis)).sort((x,y)=>x[1].bis<y[1].bis?1:-1),TM=M=>new Date(+M.slice(0,4),+M.slice(5,7),0).getDate();
// Gewicht je Monat: Anteil der Tage, ein ganzer Monat zählt 1
function monG(von,bis){const G={};for(let M=von.slice(0,7);M<=bis.slice(0,7);){const T=TM(M),a=M===von.slice(0,7)?+von.slice(8):1,z=M===bis.slice(0,7)?+bis.slice(8):T;G[M]=(z-a+1)/T;const[y,m]=M.split('-').map(Number);M=m===12?ymS(y+1,1):ymS(y,m+1)}return G}
function abrTeil(p,Ms){let s=0;for(const[,a]of abrL(p)){const G=monG(a.von,a.bis),g=Object.values(G).reduce((x,y)=>x+y,0);for(const M of Ms)if(G[M])s+=a.b*G[M]/g}return s}
function abrIst(p,a){const V=vl(p,'betrag');let g=0,s=0,i=0;for(let d=a.von;d<=a.bis&&i<1500;d=tP(d,1),i++){let e=null;for(const x of V)if(x[0]<=d)e=x[1];const w=1/TM(d);g+=w;if(e&&!e.e)s+=w*(e.t==='jahr'?e.b/12:e.b)}return{vor:s/g,ist:(s+a.b)/g}}
const abrZ=p=>{const a=abrL(p)[0]?.[1];return a?`<br>tatsächlich ${eur(abrIst(p,a).ist)} pro Monat`:''},abrW=b=>b<0?'Erstattung':'Nachzahlung';
function openAbr(id,vor){const p=D.f.p[id],L=abrL(p),y=now()[0]-1,von=L.length?tP(L[0][1].bis,1):`${y}-01-01`,bis=L.length?tP(`${+von.slice(0,4)+1}${von.slice(4)}`,-1):`${y}-12-31`;D_={k:'a',id,art:vor&&vor.b<0?'er':'na',bid:vor?.bid||null};
 $('f').innerHTML=`${top_('Abrechnungen '+esc(p.name))}${L.map(([i,a])=>{const x=abrIst(p,a);return`<div class="li" style="cursor:default"><div><b>${abrW(a.b)} ${eur(Math.abs(a.b))}</b><small>${tT(a.von)} bis ${tT(a.bis)}<br>tatsächlich ${eur(x.ist)} pro Monat, Abschlag ${eur(x.vor)}</small></div><button type="button" class="wk" data-aweg="${esc(i)}" aria-label="Abrechnung löschen">${ic('trash')}</button></div>`}).join('')}<h2 style="font-size:16px;font-weight:500;margin:12px 0 14px">Neue Abrechnung</h2><div class="seg" style="max-width:none">${[['na','Nachzahlung'],['er','Erstattung']].map(([k,l])=>`<button type="button" data-aart="${k}" aria-pressed="${D_.art===k}">${l}</button>`).join('')}</div>${money('ab','Betrag',vor?Math.abs(vor.b):null,'doc')}<div class="two" style="grid-template-columns:1fr 1fr">${tagW('i-av',von,'Zeitraum von')}${tagW('i-az',bis,'bis')}</div><p class="mut">Der Zeitraum steht auf der Abrechnung. Der Betrag wird darauf verteilt und zählt in der Jahresaufstellung, nicht im Banner.</p><p class="neg" id="er" role="alert"></p><div class="act"><button type="button" data-x>Schließen</button><button class="pri">Hinzufügen</button></div>`;show()}
function saveAbr(er){const id=D_.id,p=D.f.p[id],b=parse($('i-ab').value),von=$('i-av').value,bis=$('i-az').value;if(!(b>0))return er('Bitte einen Betrag über 0 eingeben.');if(!istT(von)||!istT(bis))return er('Bitte den Zeitraum angeben.');if(von>bis)return er('Der Zeitraum endet vor seinem Beginn.');if(tP(von,1100)<bis)return er('Der Zeitraum ist länger als drei Jahre.');
 if(abrL(p).some(([,a])=>a.von<=bis&&a.bis>=von))return er('Für diesen Zeitraum gibt es schon eine Abrechnung.');const i='a'+Date.now().toString(36),w=D_.art==='er'?-b:b;save('fix/posten',{p:{[id]:{a:{[i]:{von,bis,b:w,bid:D_.bid}}}}},{p:{[id]:{a:{[i]:null}}}},{},`${abrW(w)} bei ${p.name} gespeichert`)}
document.addEventListener('click',e=>{const q=s=>e.target.closest(s);let b;
 if(q('[data-abr]'))openAbr(D_.id);
 else if(b=q('[data-aart]')){D_.art=b.dataset.aart;b.parentNode.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b))}
 else if(b=q('[data-aweg]')){const id=D_.id,i=b.dataset.aweg,o=D.f.p[id].a[i];save('fix/posten',{p:{[id]:{a:{[i]:null}}}},{p:{[id]:{a:{[i]:{...o}}}}},{},'Abrechnung gelöscht')}
 else if(b=q('[data-aneu]'))openAbr(b.dataset.aneu,{b:+b.dataset.b,bid:b.dataset.bid})});
// Versorger wiedererkennen, auch wenn der Name bei Erstattungen etwas anders lautet
const ALLW=new Set('germany deutschland europe european energy energie sales service services versicherung versicherungen vertrieb vertriebs stadtwerke amazon paypal gmbh kundenservice sagt danke bankverbindung monat'.split(' ')),worte=s=>s.split(/[ -]+/).filter(w=>w.length>4&&!ALLW.has(w)&&!/\d/.test(w));
function versorger(A){const R=[...Object.entries(D.r?.f||{}).map(([s,p])=>[s,p]),...A.filter(b=>b.fid&&!b.karte&&!b.pp).map(b=>[schluessel(b),b.fid])].filter(([,p])=>D.f?.p?.[p]).map(([s,p])=>[worte(s),p]);
 for(const b of A){if(b.karte||b.pp||b.fid||b.alt||D.r?.r?.[schluessel(b)]||b.a>0&&!b.u)continue;const w=worte(schluessel(b)),t=R.find(([v])=>v.some(x=>w.includes(x)));if(t){b.abr=t[1];b.k='h';b.u=false;b.g='abr'}}}
// Bleibt bei einem Update der Seite erhalten
const vals=()=>Object.fromEntries([...$('f').querySelectorAll('input,select')].map(i=>[i.id,i.type==='checkbox'?i.checked:i.value]));
{let t=setInterval(()=>{if(window.fin.gesperrt)clearInterval(t);if(window.fin.person){clearInterval(t);if(window.fin.leer&&!S.v&&!$('dlg').open&&!$('am').open)openDaten()}},300)}
window.claude?.hot?.snapshot?.(()=>({S,d:D_&&{...D_,v:vals()}}));
let pend=null;
function restore(){if(!pend||!D[pend.t||'g']||!D.f&&pend.k==='f'||!D.k&&pend.k==='l'||!D.w&&pend.k==='w')return;const p=pend;pend=null;p.k==='m'?openMonth(p.t,p.y,p.m):p.k==='l'?openLoan(p.id):p.k==='w'?openHolz(p.y,p.c):openFix(p.id);for(const[i,v]of Object.entries(p.v)){const x=$(i);if(x)typeof v==='boolean'?x.checked=v:x.value=v}total()}
function start(h){if(h?.S)S={...S,...h.S};else if(hashView())S={...S,t:hashView()==='z'?S.t:'pa'.includes(hashView())?'e':'g',sub:'ipza'.includes(hashView())?'v':'f',v:hashView()};pend=h?.d||null;render();boot()}
async function boot(){const tm=setTimeout(()=>{dead=window.fin.fehler||'Die Daten sind gerade nicht erreichbar. Es wird weiter versucht.';if(!D[S.t])render()},10000);
 db=await window.claude?.use?.('db').catch(()=>null)??null;
 if(!db){clearTimeout(tm);dead=window.fin.fehler||'Kein Zugriff auf die Daten.';return render()}
 const bad=()=>{clearTimeout(tm);dead='Die Verbindung zu den Daten ist abgebrochen. Bitte die Seite neu öffnen.';toast(dead);render()};
 for(const t of['e','g','h'])db.collection(COL[t]).onSnapshot(s=>{if(s.metadata.fromCache&&s.empty)return;clearTimeout(tm);D[t]=Object.fromEntries(s.docs.map(d=>[d.id,d.data()]));render();restore()},bad);
 db.doc('fix/holz').onSnapshot(s=>{if(s.metadata.fromCache&&!s.exists)return;D.w=s.data()||{};render();restore()},bad);
 db.collection('privat').onSnapshot(s=>{D.p=Object.fromEntries(s.docs.map(d=>[d.id,d.data()]));render()},bad);db.collection('buchungen').onSnapshot(s=>{D.b=Object.fromEntries(s.docs.map(d=>[d.id,d.data()]));render()},bad);db.doc('fix/regeln').onSnapshot(s=>{D.r=s.data()||{}},bad);
 db.doc('fix/urlaub').onSnapshot(s=>{D.u=s.data()||{};render()},bad);
 db.collection('anlage').onSnapshot(s=>{D.an=Object.fromEntries(s.docs.map(d=>[d.id,d.data()]));render()},bad);
 db.doc('fix/einmalig').onSnapshot(s=>{D.x=s.data()||{};render()},bad);
 db.doc('fix/kredite').onSnapshot(s=>{if(s.metadata.fromCache&&!s.exists)return;D.k=s.data()||{};render();restore()},bad);
 db.doc('fix/posten').onSnapshot(s=>{if(s.metadata.fromCache&&!s.exists)return;D.f=s.data()||{p:{}};render();restore()},bad)}
window.claude?.hot?.ready?window.claude.hot.ready(start):start(window.claude?.hot?.data);
}

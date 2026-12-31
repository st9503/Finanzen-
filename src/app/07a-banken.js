// Umsatzlisten der Banken: jede Bank hat einen Leser, der dieselbe Form liefert. Die Bereiche kennen nur diese Form.
// Buchung: id, d Datum, a Betrag (Eingang positiv), h Name, hg Händler, z Zweck, s Kennung und e4 Ende der Gegen-IBAN,
// intern Aufladung vom eigenen Konto, selbst Überweisung an oder von sich selbst (beides zählt nicht),
// karte, pp PayPal, ub Überweisung, ls Lastschrift, kc Kategorie der Bank, lohn, anl Geldanlage
// Die id darf sich für eine Bank nie ändern: An ihr erkennt die App schon importierte Buchungen.
const norm=s=>s.toLowerCase().replace(/ä/g,'ae').replace(/ö/g,'oe').replace(/ü/g,'ue').replace(/ß/g,'ss').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9-]+/g,' ').trim();
const hash=s=>{let a=0xdeadbeef,b=0x41c6ce57;for(let i=0;i<s.length;i++){const c=s.charCodeAt(i);a=Math.imul(a^c,2654435761);b=Math.imul(b^c,1597334677)}a=Math.imul(a^a>>>16,2246822507)^Math.imul(b^b>>>13,3266489909);b=Math.imul(b^b>>>16,2246822507)^Math.imul(a^a>>>13,3266489909);return(4294967296*(2097151&b)+(a>>>0)).toString(36)};
function text(buf){let t;try{t=new TextDecoder('utf-8',{fatal:true}).decode(buf)}catch{t=new TextDecoder('windows-1252').decode(buf)}
 if(/Ã[\u0080-\u00bf\u0152-\u2122]/.test(t)){// doppelt kodierte Umlaute reparieren
  const m={};new TextDecoder('windows-1252').decode(Uint8Array.from({length:256},(_,i)=>i)).split('').forEach((c,i)=>m[c]=i);
  const b=[...t].map(c=>c.charCodeAt(0)<256?c.charCodeAt(0):m[c]);if(b.every(x=>x!==undefined))try{t=new TextDecoder('utf-8',{fatal:true}).decode(Uint8Array.from(b))}catch{}}
 return t.replace(/\ufeff/g,'')}
// Kopfzeile: deutsche Banken oder Revolut auf Deutsch und Englisch
const KOPF=z=>/Buchungs(datum|tag)/i.test(z)&&/Betrag/i.test(z)||/Datum des Abschlusses|Completed Date/i.test(z)&&/Betrag|Amount/i.test(z);
function csv(t){const z=t.split(/\r?\n/).find(KOPF);if(!z)return null;const s=[';','\t',','].sort((a,b)=>z.split(b).length-z.split(a).length)[0],R=[];let r=[],f='',q=false;
 for(let i=0;i<t.length;i++){const c=t[i];if(q){if(c==='"'){if(t[i+1]==='"'){f+='"';i++}else q=false}else f+=c}else if(c==='"')q=true;else if(c===s){r.push(f);f=''}else if(c==='\n'){r.push(f.replace(/\r$/,''));R.push(r);r=[];f=''}else f+=c}
 r.push(f);R.push(r);const h=R.findIndex(r=>r.some(c=>/^(Buchungs(datum|tag)|Datum des Abschlusses|Completed Date)/i.test(c.trim()))&&r.some(c=>/^(Betrag|Amount)/i.test(c.trim())));return h<0?null:{kopf:R.slice(0,h),k:R[h],z:R.slice(h+1).filter(r=>r.length>3)}}
const spalte=(k,x)=>k.findIndex(h=>x.test(h.trim())),datD=s=>{const m=/^(\d\d)\.(\d\d)\.(\d{2}|\d{4})$/.exec(s);return m?`${m[3].length===2?'20'+m[3]:m[3]}-${m[2]}-${m[1]}`:''};
const ppName=(h,z)=>{const q=/Ihr Einkauf bei (.+)$/i.exec(z);return q?q[1]:'PayPal'},hName=(h,pp)=>{h=h.replace(/\/[^/]*$/,'').replace(/\.+/g,' ').replace(/\s+/g,' ').trim()||'Unbekannt';return pp&&/^paypal/i.test(h)?'PayPal':h};
const istLohn=(a,z)=>a>0&&/\b(lohn|gehalt|bezuege|entgelt)\b/.test(norm(z).replace(/-/g,' '));
// DKB und Umsatzlisten mit ähnlichen Spalten
function liesUmsatz(c){const sp=x=>spalte(c.k,x),i={d:sp(/^Buchungs(datum|tag)/i),s:sp(/^Status/i),v:sp(/^(Zahlungspfl|Auftraggeber)/i),e:sp(/^(Zahlungsempf|Empf|Beg)/i),z:sp(/^Verwendungszweck/i),a:sp(/^Betrag/i),r:sp(/^Kundenref/i),i:sp(/^IBAN$/i),g:sp(/^Gl.{1,2}ubiger/i)};
 const g=(r,k)=>i[k]<0?'':(r[i[k]]||'').trim(),A=[],zahl={};let vor=0,un=0;
 for(const r of c.z){const d=datD(g(r,'d')),a=parse(g(r,'a'));if(!d||a===null||Number.isNaN(a)){un++;continue}if(/vorgemerkt/i.test(g(r,'s'))){vor++;continue}
  const z=g(r,'z'),karte=/debitkarte|kartenumsatz|visa/i.test(z),pp=/paypal/i.test(g(r,'e'))||/paypal/i.test(g(r,'v'));let h=g(r,'e');
  if(pp)h=ppName(h,z);else if(a>0&&!karte&&g(r,'v'))h=g(r,'v');h=hName(h,pp);
  const base=[...d.split('-'),a,h,g(r,'r')].join('|'),ib=karte||pp?'':g(r,'i').replace(/\s/g,''),ls=!karte&&!!g(r,'g');zahl[base]=(zahl[base]||0)+1;
  A.push({id:hash(base+'|'+zahl[base]),d,h,pp,a,z,karte,s:ib?'i'+hash(ib):'',e4:ib.slice(-4),ub:!karte&&!pp&&!ls,ls,kc:'',lohn:istLohn(a,z),anl:ANL.test(norm(h+' '+z)),ich:!karte&&!!g(r,'v')&&norm(g(r,'v'))===norm(g(r,'e'))})}
 return{A,vor,un}}
function liesC24(c){const sp=x=>spalte(c.k,x),i={t:sp(/^Transaktionstyp/i),d:sp(/^Buchungsdatum/i),kd:sp(/^Karteneinsatz/i),a:sp(/^Betrag/i),h:sp(/^Zahlungsempf/i),i:sp(/^IBAN$/i),z:sp(/^Verwendungszweck/i),k:sp(/^Kategorie/i),u:sp(/^Unterkategorie/i),n:sp(/^Kontonummer/i)},g=(r,k)=>i[k]<0?'':(r[i[k]]||'').trim(),A=[],zahl={};let un=0,nr='';
 for(const r of c.z){const m=/^\d\d\.\d\d\.\d{4}$/.test(g(r,'d')),a=parse(g(r,'a'));if(!m||a===null||Number.isNaN(a)){un++;continue}
  const ib=g(r,'i').replace(/\s/g,''),d=datD(g(r,'d')),h=g(r,'h')||'Unbekannt',z=g(r,'z'),base=[d,a,h,ib,z,g(r,'kd')].join('|'),pp=/paypal/i.test(h),t=g(r,'t');zahl[base]=(zahl[base]||0)+1;nr||=g(r,'n').replace(/\s/g,'');
  A.push({id:hash(base+'|'+zahl[base]),d,h,hg:hName(pp?ppName(h,z):h,pp),pp,a,z,karte:/karten/i.test(t),s:ib?'i'+hash(ib):'',e4:ib.slice(-4),ub:/überweisung|dauerauftrag/i.test(t),ls:/lastschrift/i.test(t),kc:g(r,'k'),lohn:istLohn(a,z)||a>0&&/lohn|gehalt/i.test(g(r,'u')),anl:/geldanlage/i.test(g(r,'k'))||ANL.test(norm(h+' '+z))})}
 return{A,vor:0,un,nr}}
// Revolut: ohne IBAN und Kontonummer. Die Kennung hängt nur an Startzeit und Betrag, die Texte wechseln mit der App-Sprache
function liesRevolut(c){const sp=x=>spalte(c.k,x),i={t:sp(/^(Art|Type)$/i),p:sp(/^(Produkt|Product)$/i),s:sp(/^(Datum des Beginns|Started Date)/i),d:sp(/^(Datum des Abschlusses|Completed Date)/i),h:sp(/^(Beschreibung|Description)/i),a:sp(/^(Betrag|Amount)/i),f:sp(/^(Geb|Fee)/i),w:sp(/^(W.{1,2}hrung|Currency)/i),st:sp(/^(Status|State)$/i)},g=(r,k)=>i[k]<0?'':(r[i[k]]||'').trim(),A=[],zahl={},ich=norm(window.fin.person||'').split(' ')[0];let vor=0,un=0;
 for(const r of c.z){const st=g(r,'st');if(/ausstehend|pending/i.test(st)){vor++;continue}const d=/^(\d{4}-\d\d-\d\d)/.exec(g(r,'d')||g(r,'s'))?.[1],a=r2(Number(g(r,'a')||NaN)-Number(g(r,'f')||0));
  if(!d||!Number.isFinite(a)||!a||!/^(abgeschlossen|completed)$/i.test(st)||g(r,'w')!=='EUR'||!/^(giro|current|)$/i.test(g(r,'p'))){un++;continue}
  const t=g(r,'t'),z=g(r,'h'),lade=/(einzahlung von|top-?up by) *\*/i.test(z),h=lade?'Aufladung per Karte':z.replace(/^(To|From|Zahlung von|Payment from|Überweisung an|Transfer (to|from)) +/i,'').trim()||'Unbekannt',karte=/^(kart|card)/i.test(t),base=['rev',g(r,'s').replace(/ (\d):/,' 0$1:'),g(r,'a'),g(r,'w')].join('|');zahl[base]=(zahl[base]||0)+1;
  A.push({id:hash(base+'|'+zahl[base]),d,h,pp:false,a,z:lade?z:'',karte,s:karte?'':'r'+hash(norm(h)),e4:'',ub:!karte,ls:false,kc:'',lohn:istLohn(a,z),anl:/digital assets/i.test(z)||ANL.test(norm(h)),intern:lade,selbst:!karte&&!lade&&!!ich&&norm(h).split(' ').includes(ich)})}
 return{A,vor,un}}
// Neue Bank: hier eintragen. passt prüft die Spalten, die erste passende gewinnt. nur: einziger erlaubter Bereich
const BANKEN=[{id:'c24',n:'C24',passt:k=>spalte(k,/^Transaktionstyp/i)>=0&&spalte(k,/^IBAN$/i)>=0,lies:liesC24},
{id:'dkb',n:'DKB',passt:k=>spalte(k,/^Zahlungspfl/i)>=0&&spalte(k,/^Zahlungsempf/i)>=0,lies:liesUmsatz},
{id:'revolut',n:'Revolut',passt:k=>spalte(k,/^(Datum des Abschlusses|Completed Date)/i)>=0&&spalte(k,/^(Beschreibung|Description)/i)>=0,lies:liesRevolut},
{id:'csv',n:'Andere Bank',nur:'g',passt:k=>spalte(k,/^(Zahlungsempf|Empf|Beg)/i)>=0,lies:liesUmsatz}],ZUNB='Diese Datei kennt die App nicht. Sie liest die Umsatzlisten von DKB, C24 und Revolut als CSV und die Kreditkarte von Bank Norwegian als Excel.';
function bankLese(buf,name=''){const c=csv(text(buf)),bank=c&&BANKEN.find(b=>b.passt(c.k));if(!bank)throw new Error(ZUNB);const L=bank.lies(c);if(!L.A.length)throw new Error('In der Datei wurden keine Buchungen gefunden.');
 // Eigenes Konto: steht bei der DKB über der Tabelle oder im Dateinamen
 const nr=L.nr||/[A-Z]{2}\d{20}/.exec(c.kopf.flat().join(' ').replace(/\s/g,'')+' '+name)?.[0]||'';return{...L,bank,konto:nr?'k'+hash(bank.id+'|'+nr):'',k4:nr.slice(-4)}}

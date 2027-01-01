// Kaminholz: Käufe pro Jahr, der Jahresschnitt geht in die Fixkosten ein.
// Das laufende Jahr zählt erst nach Jahresende oder wenn es als abgeschlossen markiert ist.
const holz=()=>Object.entries(D.w?.j||{}).filter(([,j])=>j?.kaeufe?.length).map(([y,j])=>({y:+y,k:j.kaeufe.map(n),v:j.kaeufe.reduce((a,b)=>a+n(b),0),ok:+y<now()[0]||j.fertig===true})).sort((a,b)=>b.y-a.y);
const holzAvg=()=>{const a=holz().filter(o=>o.ok);return a.length?a.reduce((s,o)=>s+o.v,0)/a.length:null};
function holzseite(){const H=holz(),a=holzAvg()??0,C=H.filter(o=>o.ok).map(o=>o.y).reverse(),mx=Math.max(1,...H.map(o=>o.v)),all=H.reduce((s,o)=>s+o.v,0);
 $('head').innerHTML=`<p>Im Schnitt pro Jahr</p><p class="big">${eur(a)}</p><p>${eur(a/12)} pro Monat in den Fixkosten</p>${C.length?`<p class="per">Schnitt aus ${C.length>1?`${C.length} Jahren: ${C.slice(0,-1).join(', ')} und ${C.at(-1)}`:C[0]}</p>`:''}`;
 $('out').innerHTML=`<section class="card"><h2 style="margin-bottom:8px">Ausgaben pro Jahr</h2>${H.map(o=>`<button class="li" data-holz="${o.y}">${tile('flame','c0')}<div><span class="hd"><b>${o.y}</b><b style="font-weight:500;white-space:nowrap">${eur(o.v)}</b></span><small>${o.k.length>1?`${o.k.length} Käufe: ${o.k.map(v=>nv.format(v)).join(' + ')}`:'1 Kauf'}${o.ok?'':', zählt ab Jahresende'}</small><span class="tr"><i style="width:${pc(o.v/mx*100)};background:var(--${o.ok?'c0':'c4'})"></i></span></div></button>`).join('')||'<p class="mut">Noch keine Käufe eingetragen.</p>'}${H.length?`<p class="sum"><span>Insgesamt</span><span>${eur(all)}</span></p>`:''}</section>`}
const kf=(i,v)=>money('kauf'+i,'Kauf '+(i+1),v,'flame');
function openHolz(y,cnt=0){const j=D.w?.j?.[y],k=j?.kaeufe||[],cy=now()[0],ys=[...new Set([...holz().map(o=>o.y),cy-1,cy,cy+1,y])].sort();D_={k:'w',y,c:Math.max(k.length+1,cnt)};
 $('f').innerHTML=`${top_('Kaminholz')}<div class="tf"><label for="i-hy">Jahr</label><select id="i-hy">${ys.map(v=>`<option${v===y?' selected':''}>${v}</option>`).join('')}</select></div><div id="kfs">${Array.from({length:D_.c},(_,i)=>kf(i,k[i])).join('')}</div>${y>=cy?`<label class="sw">Jahr schon in den Schnitt einrechnen<input type="checkbox" id="i-fertig"${j?.fertig?' checked':''}></label>`:''}<p class="mut" id="ht"></p><p class="neg" id="er" role="alert"></p><div class="act">${no}<button class="pri">Speichern</button></div>`;show();holzSum()}
const kvals=()=>Array.from({length:D_.c},(_,i)=>parse($('i-kauf'+i).value));
function holzSum(){const v=kvals();$('ht').textContent=v.some(Number.isNaN)?'':`Summe ${D_.y}: ${eur(v.reduce((a,b)=>a+n(b),0))}`}
$('f').addEventListener('input',e=>{if(D_?.k!=='w'||!e.target.id.startsWith('i-kauf'))return;if(e.target.id==='i-kauf'+(D_.c-1)&&e.target.value){$('kfs').insertAdjacentHTML('beforeend',kf(D_.c));D_.c++}holzSum()});
$('f').addEventListener('change',e=>{if(e.target.id==='i-hy')openHolz(+e.target.value)});
function saveHolz(er){const v=kvals(),y=D_.y,old=D.w?.j?.[y];if(v.some(Number.isNaN))return er('Bitte nur gültige Beträge eingeben.');const k=v.filter(x=>x);
 const o=k.length?{kaeufe:k,fertig:$('i-fertig')?$('i-fertig').checked:old?.fertig===true}:null;save('fix/holz',{j:{[y]:o}},{j:{[y]:old?{...old}:null}},{},`Kaminholz ${y} gespeichert`)}
document.addEventListener('click',e=>{const b=e.target.closest('[data-holz]');if(b)openHolz(+b.dataset.holz)});
async function put(path,patch,full){if(!db)throw 0;const r=db.doc(path),s=await r.get();if(s.exists)return r.update(patch);if(s.metadata?.fromCache)throw 0;return r.set({...full,...patch})}
function toast(msg,un){undo=un||null;$('toast').firstChild.textContent=msg;$('toast').lastChild.hidden=!un;$('toast').hidden=false;clearTimeout(tt);tt=setTimeout(()=>$('toast').hidden=true,8000)}
const fail='Speichern hat nicht geklappt. Bitte Verbindung prüfen und nochmal versuchen.';
let busy=false;
async function save(path,patch,back,full,msg){if(busy)return;busy=true;try{await put(path,patch,full);$('dlg').close();D_=null;toast(msg,async()=>{try{await put(path,back,full);toast('Rückgängig gemacht')}catch{toast(fail)}})}catch{const e=$('er');e?e.textContent=fail:toast(fail)}finally{busy=false}}
$('f').addEventListener('submit',e=>{e.preventDefault();const er=t=>$('er').textContent=t;
 if(D_.k==='m'){const{t,y,m}=D_,old=D[t]?.[y]?.m?.[pad(m)]||{},a={},b={};for(const[k,l]of K[t]){const v=parse($('i-'+k).value);if(Number.isNaN(v))return er(`„${l}“ ist kein gültiger Betrag.`);if(v!==(old[k]??null)){a[k]=v;b[k]=old[k]??null}}
  if(!Object.keys(a).length){$('dlg').close();return}
  if(!D[t])return er('Die Daten sind noch nicht geladen.');
  S.t=t;S.y=y;S.m=m;if(t==='g')S.sub='v';render();save(`${COL[t]}/${y}`,{m:{[pad(m)]:a}},{m:{[pad(m)]:b}},{jahr:y},`${MN[m-1]} ${y} gespeichert`)}
 else if(D_.k==='l')saveLoan(er);
 else if(D_.k==='w')saveHolz(er);
 else if(D_.k==='u')saveUrl(er);
 else if(D_.k==='f')saveFix(er);else if(D_.k==='v')saveFrueher(er);else if(D_.k==='e')saveEnde(er);else if(D_.k==='a')saveAbr(er)});
$('f').addEventListener('input',e=>{if(D_?.k==='m'&&!/^i-[my]$/.test(e.target.id)){(D_.hand??={})[e.target.id]=e.target.value;total()}});
$('f').addEventListener('change',e=>{if(/^i-[my]$/.test(e.target.id)&&D_.k==='m'){D_.m=+$('i-m').value;D_.y=+$('i-y').value;{const hand=D_.hand||{};fill(mon(D_.t,D_.y,D_.m));for(const k in hand)$(k).value=hand[k]}total()}});
$('dlg').addEventListener('close',()=>{if(!$('dlg').open)D_=null});$('dlg').addEventListener('click',e=>{if(e.target.closest('#dx'))$('dlg').close()});
document.addEventListener('click',e=>{const q=s=>e.target.closest(s);let b;
 if(q('[data-x]'))$('dlg').close();
 else if(b=q('[data-m]')){S.m=+b.dataset.m;render();$('out').querySelector(`[data-m="${S.m}"]`)?.focus({preventScroll:true})}
 else if(b=q('[data-ed]')){const[y,m]=b.dataset.ed.split('-').map(Number);openMonth(S.t,y,m)}
 else if(b=q('[data-y]')){S.y=+b.dataset.y;S.m=0;render();if(q('.li'))scrollTo({top:0,behavior:'smooth'})}
 else if(b=q('[data-sub]')){S.sub=b.dataset.sub;render()}
 else if(b=q('[data-fx]'))openFix(b.dataset.fx);
 else if(q('#toast button')){if(busy)return;$('toast').hidden=true;undo?.()}});
const tab=t=>{S.t=t;S.v='';if(hashView())try{location.replace('#start')}catch{}S.m=0;const Y=yrs(t);if(Y.length&&S.y<Y[0])S.y=Y.at(-1);render();scrollTo(0,0)};$('te').onclick=()=>tab('e');$('tg').onclick=()=>tab('g');$('th').onclick=()=>tab('h');
$('ib').querySelector('button').onclick=()=>S.v==='z'||S.v==='p'&&!PI||S.v==='i'&&!IMP||S.v==='a'&&!AI?zWeiter():S.v==='a'?aUeber():S.v==='p'?pUeber():uebernehmen();$('add').onclick=()=>menuAn()?openMenu():vonHand();
const vonHand=()=>{if(!D[S.t])return toast('Die Daten sind noch nicht geladen.');if(S.t==='e'&&S.es==='a')return aAkt()?openAh():openAe('');if(S.t==='g'&&S.v==='w')return openHolz(now()[0]);if(S.t==='g'&&S.v==='k')return openLoan('');if(S.t==='g'&&S.sub==='u')return openUrl('');if(S.t==='g'&&S.sub==='f')return openFix('');const[y,m]=now();if(S.m&&!mon(S.t,S.y,S.m))return openMonth(S.t,S.y,S.m);S.y===y?openMonth(S.t,y,m):openMonth(S.t,S.y,list(S.t,S.y).find(a=>!a[1])?.[0]||S.m)};

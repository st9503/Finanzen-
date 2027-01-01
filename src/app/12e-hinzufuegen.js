// Knopf unten rechts: Wo auch ein Import möglich ist, öffnet er erst ein Menü. Sonst direkt das Formular
function menuAn(){return!S.v&&!!D[S.t]&&(S.t==='e'?S.es!=='a'||!!aAkt():S.t==='g'&&S.sub==='v')}
// Der große Knopf steht nur da, solange es in dem Bereich noch keine Daten gibt
const impKnopf=daten=>daten?'':`<button class="pill imp" data-zimp>${ic('doc')}Umsätze importieren</button>`;
function openMenu(){window.finSicht?.();const r=$('add').getBoundingClientRect(),m=$('am'),h=document.documentElement;
 // Das Kreuz liegt genau auf dem Plus
 m.style.setProperty('--ar',Math.max(0,h.clientWidth-r.right)+'px');m.style.setProperty('--au',Math.max(0,innerHeight-r.bottom)+'px');
 m.innerHTML=`<button type="button" class="am" data-zimp>${ic('doc')}Umsätze importieren</button><button type="button" class="am" data-hand>${ic('edit')}Von Hand eintragen</button><button type="button" class="ax" aria-label="Schließen">${ic('plus')}</button>`;
 m.classList.remove('zu');m.showModal();$('add').style.visibility='hidden'}
function zuMenu(){const m=$('am');if(!m.open||m.classList.contains('zu'))return;if(matchMedia('(prefers-reduced-motion:reduce)').matches)return m.close();m.classList.add('zu');setTimeout(()=>m.close(),130)}
$('am').addEventListener('close',()=>{$('add').style.visibility=''});
// Auswahl: erst schließen, dann handeln. Den Import startet der Klick auf data-zimp selbst
$('am').addEventListener('click',e=>{const b=e.target.closest('.am');if(!b)return zuMenu();$('am').close();if('hand'in b.dataset)vonHand()});

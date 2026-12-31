// Formulare
const money=(k,l,v,i,u='€')=>`<div class="tf m" data-u="${u}">${ic(i)}<label for="i-${k}">${l}</label><input id="i-${k}" type="text" inputmode="decimal" autocomplete="off" value="${esc(v==null?'':(u==='€'?f2:nv).format(v))}" placeholder="0,00"></div>`;
const top_=t=>`<div class="dk"><h2 id="dt">${t}</h2><button type="button" id="dx" aria-label="Schließen">${ic('x')}</button></div>`,no='<button type="button" data-x>Abbrechen</button>';
const fill=x=>{for(const[k]of K[D_.t])$('i-'+k).value=x?.[k]==null?'':(D_.t==='h'?nv:f2).format(x[k])};
const show=()=>{window.finSicht?.();if(!$('dlg').open)$('dlg').showModal();$('dlg').scrollTop=0;const h=$('dt');if(h){h.tabIndex=-1;h.focus({preventScroll:true})}};
function openMonth(t,y,m){D_={k:'m',t,y,m};const cy=now()[0],ys=[...new Set([...yrs(t),...[0,1,2,3,4,5].map(i=>cy+i),y])].sort();
 $('f').innerHTML=`${top_(t==='e'?'Eigene Ausgaben':t==='h'?'Gas und Solar':'Gemeinsame Ausgaben')}<div class="two"><div class="tf"><label for="i-m">Monat</label><select id="i-m">${MN.map((l,i)=>`<option value="${i+1}"${i+1===m?' selected':''}>${l}</option>`).join('')}</select></div><div class="tf"><label for="i-y">Jahr</label><select id="i-y">${ys.map(v=>`<option${v===y?' selected':''}>${v}</option>`).join('')}</select></div></div>${K[t].map(([k,l])=>money(k,l,mon(t,y,m)?.[k],k,t==='h'?EN[k][1]:'€')).join('')}<p class="mut" id="tot" ></p><p class="neg" id="er" role="alert"></p><div class="act">${no}<button class="pri">Speichern</button></div>`;
 show();total()}
function total(){if(D_?.k!=='m'||D_.t==='h')return;const x={};for(const[k]of K[D_.t])x[k]=parse($('i-'+k).value);const bad=Object.values(x).some(Number.isNaN);$('tot').textContent=bad?'':D_.t==='e'?'Bleibt übrig: '+eur(rest(x)):`Summe: ${eur(sum('g',x))}, pro Person ${eur(sum('g',x)/2)}`}
// Material-Ripple und Verhalten beim Scrollen
document.addEventListener('pointerdown',e=>{const b=e.target.closest('button');if(!b||b.disabled)return;const q=b.getBoundingClientRect(),d=Math.hypot(q.width,q.height)*2,i=document.createElement('i');i.className='rip';i.style.cssText=`width:${d}px;height:${d}px;left:${e.clientX-q.left-d/2}px;top:${e.clientY-q.top-d/2}px`;b.append(i);setTimeout(()=>i.remove(),500)});
const up=()=>document.body.classList.toggle('up',scrollY>8);addEventListener('scroll',up,{passive:true});

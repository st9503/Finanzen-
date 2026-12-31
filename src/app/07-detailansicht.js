// Gemeinsame Bausteine der Detailansichten in „Eigene“ und „Gemeinsame“
const dEu=v=>(v<0?'−':'')+eur(Math.abs(v)),dAnz=n=>`${n} ${n===1?'Buchung':'Buchungen'}`;
const dZeile=(ic_,c,l,s,mx,inhalt,b=s)=>`<details class="hae"><summary><span class="hd"><span class="kl">${tile(ic_,c)}<b>${esc(l)}</b></span><b>${dEu(s)}</b></span><span class="tr"><i style="width:${pc(b/mx*100)};background:var(--${c})"></i></span></summary>${inhalt}</details>`;
const dKopf=(t,s,u)=>`${top_(t)}<p style="font-size:32px;line-height:40px;margin-top:-12px">${s}</p>${u?`<p class="mut">${u}</p>`:''}`,dZu='<div class="act"><button type="button" data-x>Schließen</button></div>';
// Buchungen je Name zusammengefasst, darunter die Tage. f dreht das Vorzeichen
const dNamen=(L,f,name=b=>b.h)=>{const H={};for(const b of L){const l=name(b),h=H[norm(l)]??={l,b:[],s:0};h.b.push(b);h.s=r2(h.s+f*b.a)}return Object.values(H).sort((a,b)=>b.s-a.s).map(h=>`<div class="kv"><span>${esc(h.l)}<small>${h.b.sort((a,b)=>a.d<b.d?-1:1).map(b=>tag(b.d)).join(', ')}</small></span><span>${dEu(h.s)}</span></div>`).join('')};
const dTage=(L,f,minus)=>`${L.length>1?`<p class="mut dt">${dAnz(L.length)}, im Schnitt ${dEu(L.reduce((t,b)=>t+f*b.a,0)/L.length)}</p>`:''}${L.slice().sort((a,b)=>a.d<b.d?1:-1).map(b=>`<div class="kv"><span>${tag(b.d)}${f*b.a<0&&minus?', '+minus:''}</span><span>${dEu(f*b.a)}</span></div>`).join('')}`;

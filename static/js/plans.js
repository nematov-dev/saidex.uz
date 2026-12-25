// Tariflar va chegirma soati. Ma'lumot: T[lang].plans (matn, tariflar) va SAIDEX.promo (tugash vaqti, serverdan).
(()=>{
const S=window.SAIDEX||{},P=S.promo,$=id=>document.getElementById(id);
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const L=()=>T[window.saidexLang()].plans;
if(!S.hasPlans)return;
// soat serverniki bilan yuradi: kompyuter vaqti noto'g'ri bo'lsa ham to'g'ri sanaydi
const skew=P?P.now-Date.now():0,left=()=>P?Math.max(0,P.end-Date.now()-skew):0;
let on=left()>0;
const main=()=>{const it=L().items;return it.find(p=>p.main)||it[it.length-1]};
const priceOf=p=>on?p.price:(p.old||p.price);
const list=(a,c)=>a.length?`<ul class="${c}">${a.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`:'';

function cards(){
 const l=L();
 $('plgrid').innerHTML=l.items.map((p,i)=>`<article class="pl${p.main?' main':''}"><h3>${esc(p.name)}</h3><p class="pl-tag">${esc(p.tag)}</p>
 <div class="pl-price">${on&&p.old?`<s>${esc(p.old)}</s>`:''}<b>${esc(priceOf(p))}</b>${p.note?`<span>${esc(p.note)}</span>`:''}</div>
 ${list(p.features,'pl-yes')}${list(p.limits,'pl-no')}${on&&p.perks.length?`<div class="pl-perks"><h4>${esc(l.perks)}</h4>${list(p.perks,'')}</div>`:''}
 <button type="button" class="btn ${p.main?'white':'sec'}" data-plan="${i}">${esc(l.btn)}</button></article>`).join('');
 const m=main();
 if($('cpn')){$('cpn').hidden=!on;$('cpnPrice').textContent=priceOf(m);$('cpnName').textContent=m.name}
 if($('hpr')){$('hprPrice').textContent=priceOf(m);$('hprName').textContent=m.name;$('hprPerks').innerHTML=m.perks.slice(0,2).map(x=>`<li>${esc(x)}</li>`).join('')}
 if(side){side.setAttribute('aria-label',`${l.sale}: ${m.name} ${priceOf(m)}`);side.querySelector('b').textContent=`${m.name} ${priceOf(m)}`;$('psideX').setAttribute('aria-label',l.close)}
}

// siferblat: 60 ta chiziq, logodagi "x" tig'i esa soat millari yo'nalishiga TESKARI yuradi
const dial=()=>`<svg class="dial" viewBox="0 0 120 120" aria-hidden="true"><circle class="d-bg" cx="60" cy="60" r="57"/><circle class="d-left" cx="60" cy="60" r="55" pathLength="1" transform="rotate(-90 60 60)"/>${Array.from({length:60},(_,i)=>`<path class="d-t${i%5?'':' b'}" d="M60 ${i%5?14:12}V20" transform="rotate(${i*6} 60 60)"/>`).join('')}<g class="d-hand"><path class="d-trail" d="M60 60 60 23A37 37 0 0 1 92 41.5Z"/><path class="d-blade" d="M56.5 72 63.5 72 60 21Z"/></g><circle class="d-pin" cx="60" cy="60" r="4"/></svg>`;

// bosh ekrandagi katta soat: tig' halqa bo'ylab teskari yuradi, o'rtada narx turadi
const bigDial=()=>`<svg class="dial big" viewBox="0 0 400 400" aria-hidden="true"><circle class="d-bg" cx="200" cy="200" r="196"/><circle class="d-left" cx="200" cy="200" r="194" pathLength="1" transform="rotate(-90 200 200)"/><circle class="d-orb" cx="200" cy="200" r="132"/>${Array.from({length:60},(_,i)=>`<path class="d-t${i%5?'':' b'}" d="M200 ${i%5?28:20}V44" transform="rotate(${i*6} 200 200)"/>`).join('')}<g class="d-hand"><path class="d-trail" d="M200 16A184 184 0 0 1 330.1 69.9L298.3 101.7A139 139 0 0 0 200 61Z"/><path class="d-blade" d="M191 74 209 74 200 8Z"/></g></svg>`;

let side=null;
if(P&&P.side&&on){
 let gone=false;try{gone=sessionStorage.getItem('saidex-promo-x')==='1'}catch(e){}
 if(!gone){
  const w=document.createElement('div');w.className='pside';w.id='pside';
  w.innerHTML=`<a href="#tariflar"><span data-dial></span><span class="pside-tx"><b></b><em data-clock="line"></em></span></a><button type="button" id="psideX">×</button>`;
  document.body.appendChild(w);side=w.querySelector('a');
  $('psideX').addEventListener('click',()=>{w.remove();side=null;try{sessionStorage.setItem('saidex-promo-x','1')}catch(e){}});
  // kupon, tariflar yoki forma ekranda turganda yon soat xalaqit bermaydi
  const seen=new Set(),upd=()=>w.classList.toggle('in',!seen.size);
  const io=new IntersectionObserver(es=>{es.forEach(e=>e.isIntersecting?seen.add(e.target):seen.delete(e.target));upd()});
  [document.querySelector('.hero'),$('tariflar'),$('aloqa')].forEach(e=>e&&io.observe(e));
 }
}

const pad=n=>String(n).padStart(2,'0');
function cell(e,v){ // raqam yuqoridan tushib almashadi
 if(e.dataset.v===v)return;const old=e.dataset.v;e.dataset.v=v;
 e.innerHTML=old===undefined||RM?`<i>${v}</i>`:`<i class="o">${old}</i><i class="n">${v}</i>`;
}
function build(){
 const l=L();
 document.querySelectorAll('[data-dial]:empty').forEach(e=>e.innerHTML=e.dataset.dial==='big'?bigDial():dial());
 document.querySelectorAll('[data-clock=full]').forEach(e=>e.innerHTML=['d','hr','m','s'].map(k=>`<div><span class="cells" data-u="${k}"></span><small>${esc(l[k])}</small></div>`).join(''));
}
let turn0=null;
function draw(ms){
 const s=Math.ceil(ms/1000),u={d:pad(Math.floor(s/86400)),hr:pad(Math.floor(s/3600)%24),m:pad(Math.floor(s/60)%60),s:pad(s%60)};
 document.querySelectorAll('.cells').forEach(c=>{const v=u[c.dataset.u];if(c.children.length!==v.length)c.innerHTML='<span></span>'.repeat(v.length);[...c.children].forEach((e,i)=>cell(e,v[i]))});
 const line=`${+u.d} ${L().d} ${u.hr}:${u.m}:${u.s}`;document.querySelectorAll('[data-clock=line]').forEach(e=>e.textContent=line);
 if(turn0===null)turn0=s-s%60;
 document.querySelectorAll('.dial').forEach(d=>{d.querySelector('.d-hand').style.transform=`rotate(${(s-turn0)*6}deg)`;d.querySelector('.d-left').style.strokeDashoffset=1-Math.min(1,ms/P.total);d.querySelectorAll('.d-t').forEach((t,i)=>t.classList.toggle('on',i<=s%60))});
}
// sahifa ochiq turganda chegirma tugasa: soat va bonuslar yo'qoladi, narx chegirmasiz holatga qaytadi
function finish(){
 on=false;side=null;document.querySelectorAll('.pside,.pclock').forEach(e=>e.remove());
 Object.values(T).forEach(l=>l.plans.items.forEach(p=>{p.now=p.old||p.price}));cards();
 const o=$('sv').options,it=L().items;it.forEach((p,i)=>{o[o.length-it.length+i].textContent=`${p.name} (${p.now})`});
 window.dispatchEvent(new CustomEvent('saidex:promo-end'));
}
function tick(){const ms=left();if(!ms)return finish();draw(ms);setTimeout(tick,ms%1000||1000)}
function render(){cards();build();if(on)draw(left())}
render();if(on)tick();
window.addEventListener('saidex:lang',render);

// tarif tanlansa forma shu tarif bilan ochiladi
$('plgrid').addEventListener('click',e=>{const b=e.target.closest('[data-plan]');if(!b)return;const sv=$('sv'),n=L().items.length;sv.selectedIndex=sv.options.length-n+ +b.dataset.plan;$('aloqa').scrollIntoView({behavior:RM?'auto':'smooth'});setTimeout(()=>$('nm').focus({preventScroll:true}),RM?0:700)});
})();

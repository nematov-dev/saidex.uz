// Tashriflar analitikasi: qayerdan keldi, qaysi bo'limda qancha turdi, nimani bosdi. Hisobot: admin > Analitika.
// site.js dan OLDIN yuklanadi: site.js til almashganda manzildagi utm belgilarini olib tashlaydi.
(()=>{try{
const S=window.SAIDEX||{},url=S.api&&S.api.stat;
if(!url||navigator.webdriver)return;
const id=()=>{const a=new Uint8Array(16);crypto.getRandomValues(a);return [...a].map(b=>b.toString(16).padStart(2,'0')).join('')};
const load=(st,k)=>{try{return JSON.parse(st().getItem(k))}catch(e){return null}},save=(st,k,v)=>{try{st().setItem(k,JSON.stringify(v))}catch(e){}};
const LS=()=>localStorage,SS=()=>sessionStorage,GAP=30*60000;
let who=load(LS,'saidex-vid');if(typeof who!=='string'){who=id();save(LS,'saidex-vid',who)}
// bir oynada sahifa yangilansa tashrif davom etadi; 30 daqiqa tanaffus yoki yangi reklama havolasi yangi tashrif
const q=/[?&](utm_|fbclid|gclid|igsh)/.test(location.search)?location.search.slice(0,1500):'';
let v=load(SS,'saidex-visit');
const fresh=()=>({k:id(),q,r:document.referrer.slice(0,500),t:0,d:0,s:{},a:{},at:Date.now()});
if(!v||!v.k||Date.now()-v.at>GAP||(q&&q!==v.q))v=fresh();
const mark=()=>{document.cookie='sx_v='+v.k+';path=/;max-age=1800;samesite=lax'+(location.protocol==='https:'?';secure':'')};mark();
let sent='';
const send=()=>{const body={k:v.k,v:who,q:v.q,r:v.r,t:v.t,d:v.d,s:v.s,a:v.a,l:document.documentElement.lang},j=JSON.stringify(body);
 if(j===sent)return;sent=j;save(SS,'saidex-visit',v);mark();
 const b=new Blob([j],{type:'application/json'});
 if(!(navigator.sendBeacon&&navigator.sendBeacon(url,b)))fetch(url,{method:'POST',body:b,keepalive:true,credentials:'same-origin'}).catch(()=>{})};
send();
// faol vaqt: sahifa ko'rinib turgan va oxirgi 60 soniyada harakat bo'lgan soniyalar
let act=Date.now(),n=0;const alive=()=>{act=Date.now()};
['pointerdown','pointermove','keydown','scroll','touchmove','wheel'].forEach(e=>addEventListener(e,alive,{passive:true,capture:true}));
setInterval(()=>{const now=Date.now();if(document.hidden||now-act>60000)return;
 if(now-v.at>GAP){v=fresh();v.r='';sent=''}
 v.at=now;v.t++;n++;const h=innerHeight,m=h/2,doc=document.documentElement;
 for(const e of document.querySelectorAll('header.hero[id],section.band[id]')){const r=e.getBoundingClientRect();if(r.top<=m&&r.bottom>m){v.s[e.id]=(v.s[e.id]||0)+1;break}}
 v.d=Math.max(v.d,Math.min(100,Math.round((scrollY+h)*100/doc.scrollHeight)));
 if(n===3||n===8||n%15===0)send()},1000);
const hit=k=>{v.a[k]=(v.a[k]||0)+1;send()};
const uz=(f)=>{try{return f(T.uz)}catch(e){return ''}};
document.addEventListener('click',e=>{const t=e.target.closest&&e.target.closest('a[href],button,.wk');if(!t)return;
 if(['heroVisit','visitBtn','playBtn'].includes(t.id))return hit('visit3d');
 if(t.id==='cbBtn'){if(t.getAttribute('aria-expanded')==='true')hit('chat');return}
 if(t.closest('#cbQ'))return hit('chat_msg');
 if(t.dataset.plan!==undefined){const p=uz(L=>L.plans.items[t.dataset.plan].name);return p&&hit('plan:'+p)}
 if(t.matches('.wk')){const p=uz(L=>L.work.items[t.dataset.i][1]);return p&&hit('project:'+p.slice(0,100))}
 const h=t.getAttribute('href')||'';
 const k=/^tel:/.test(h)?'phone':/^mailto:/.test(h)?'email':/t\.me\//.test(h)?'telegram':/instagram\.com/.test(h)?'instagram':/wa\.me/.test(h)?'whatsapp':'';
 if(k)hit(k)});
document.addEventListener('submit',e=>{if(e.target.id==='cbF')hit('chat_msg')},true);
document.addEventListener('input',e=>{if(!v.a.form&&e.target.closest&&e.target.closest('#f'))hit('form')});
document.addEventListener('visibilitychange',()=>{if(document.hidden)send();else alive()});
addEventListener('pagehide',send);
}catch(e){}})();

{
// Saidex sayti: window.T (matnlar) va window.SAIDEX (sozlamalar) shablondan keladi.
const S=window.SAIDEX||{},ST=S.static||'/static/',PROD=!!S.showProducts;
const svc=(S.media&&S.media.services)||[],kindOf=i=>((svc[i]&&svc[i].kind)||i%4+1)-1;
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const ic=[
 '<svg viewBox="0 0 44 44" fill="none"><rect x="3" y="7" width="38" height="26" rx="5" stroke="#8DB4FF" stroke-width="2.2"/><path d="M3 14h38" stroke="#8DB4FF" stroke-width="2.2"/><path d="M15 39h14M22 33v6" stroke="#8DB4FF" stroke-width="2.2" stroke-linecap="round"/><rect x="9" y="19" width="12" height="8" rx="2" fill="#3D6BFF"/></svg>',
 '<svg viewBox="0 0 44 44" fill="none"><circle cx="22" cy="22" r="18" stroke="#8DB4FF" stroke-width="2.2"/><path d="M31 14 12 21.5c-.9.4-.9.9 0 1.2l4.7 1.5 1.8 5.6c.2.6.5.7 1 .3l2.5-2.4 4.9 3.6c.6.4 1.1.2 1.3-.6L32.2 15c.2-.9-.4-1.3-1.2-1Z" fill="#3D6BFF"/></svg>',
 '<svg viewBox="0 0 44 44" fill="none"><rect x="3" y="6" width="14" height="12" rx="3" stroke="#8DB4FF" stroke-width="2.2"/><rect x="27" y="6" width="14" height="12" rx="3" stroke="#8DB4FF" stroke-width="2.2"/><rect x="15" y="27" width="14" height="12" rx="3" fill="#3D6BFF"/><path d="M17 12h10M10 18v6a3 3 0 0 0 3 3h2M34 18v6a3 3 0 0 1-3 3h-2" stroke="#8DB4FF" stroke-width="2.2" stroke-linecap="round"/></svg>',
 '<svg viewBox="0 0 44 44" fill="none"><path d="M22 6c1.6 7.6 8.4 14.4 16 16-7.6 1.6-14.4 8.4-16 16-1.6-7.6-8.4-14.4-16-16 7.6-1.6 14.4-8.4 16-16Z" stroke="#8DB4FF" stroke-width="2.2" stroke-linejoin="round"/><circle cx="22" cy="22" r="4" fill="#3D6BFF"/></svg>'
];
const pv=['<i class="b"></i><i style="width:80%"></i><div class="g"><i></i><i></i><i></i></div><i style="width:65%"></i><i style="width:90%"></i>',
 '<div class="g"><i></i><i></i><i></i><i></i><i></i><i></i></div><i class="b"></i><i style="width:70%"></i>',
 '<i class="b" style="width:30%"></i><div class="g" style="grid-template-columns:2fr 1fr"><i style="height:62px"></i><i style="height:62px;background:#3D6BFF"></i></div><i style="width:55%"></i>',
 '<i style="width:60%"></i><i class="b" style="width:70%;margin-left:auto"></i><i style="width:50%"></i><div class="g"><i></i><i></i><i></i></div>'];
const shot=(h)=>`<svg viewBox="0 0 320 200" width="100%" height="100%" preserveAspectRatio="xMidYMid slice"><rect width="320" height="200" fill="#183168"/>${h}</svg>`;
const shots=[
 shot('<rect x="24" y="22" width="272" height="160" rx="10" fill="#f5f7fc"/><rect x="24" y="22" width="56" height="160" rx="10" fill="#0A1430"/><rect x="92" y="36" width="60" height="30" rx="5" fill="#dfe6f7"/><rect x="160" y="36" width="60" height="30" rx="5" fill="#dfe6f7"/><rect x="228" y="36" width="56" height="30" rx="5" fill="#3D6BFF"/><rect x="92" y="76" width="192" height="92" rx="5" fill="#e9eefa"/><path d="M100 150 130 128 160 138 190 108 220 118 250 92 276 100" stroke="#3D6BFF" stroke-width="3" fill="none"/>'),
 shot('<rect x="70" y="16" width="84" height="172" rx="16" fill="#0A1430"/><rect x="76" y="22" width="72" height="160" rx="12" fill="#f5f7fc"/><rect x="76" y="22" width="72" height="28" rx="12" fill="#3D6BFF"/><rect x="82" y="58" width="60" height="40" rx="6" fill="#dfe6f7"/><rect x="82" y="104" width="28" height="28" rx="6" fill="#cbd8fb"/><rect x="114" y="104" width="28" height="28" rx="6" fill="#cbd8fb"/><rect x="172" y="40" width="84" height="148" rx="16" fill="#0A1430"/><rect x="178" y="46" width="72" height="136" rx="12" fill="#f5f7fc"/><rect x="184" y="56" width="60" height="10" rx="4" fill="#3D6BFF"/><rect x="184" y="74" width="60" height="50" rx="6" fill="#dfe6f7"/>'),
 shot('<rect x="104" y="14" width="112" height="180" rx="18" fill="#0A1430"/><rect x="110" y="20" width="100" height="168" rx="13" fill="#e9eefa"/><rect x="110" y="20" width="100" height="26" rx="13" fill="#2a3d72"/><rect x="118" y="56" width="40" height="40" rx="6" fill="#cbd8fb"/><rect x="162" y="56" width="40" height="40" rx="6" fill="#cbd8fb"/><rect x="118" y="102" width="40" height="40" rx="6" fill="#cbd8fb"/><rect x="162" y="102" width="40" height="40" rx="6" fill="#cbd8fb"/><rect x="118" y="152" width="84" height="22" rx="8" fill="#3D6BFF"/>'),
 shot('<g fill="#1f3b7a"><rect x="24" y="24" width="84" height="40" rx="7"/><rect x="24" y="72" width="84" height="40" rx="7"/><rect x="24" y="120" width="84" height="40" rx="7"/><rect x="120" y="24" width="84" height="40" rx="7"/><rect x="216" y="24" width="84" height="40" rx="7"/><rect x="216" y="72" width="84" height="40" rx="7"/></g><rect x="120" y="72" width="84" height="40" rx="7" fill="#3D6BFF"/><g fill="#8DB4FF"><rect x="32" y="36" width="50" height="5" rx="2"/><rect x="32" y="84" width="40" height="5" rx="2"/><rect x="32" y="132" width="56" height="5" rx="2"/><rect x="128" y="36" width="44" height="5" rx="2"/><rect x="224" y="36" width="52" height="5" rx="2"/><rect x="224" y="84" width="38" height="5" rx="2"/></g><rect x="128" y="84" width="50" height="5" rx="2" fill="#fff"/>'),
 shot('<rect x="24" y="22" width="272" height="160" rx="10" fill="#f5f7fc"/><rect x="24" y="22" width="272" height="18" rx="8" fill="#0A1430"/><rect x="40" y="58" width="110" height="12" rx="4" fill="#0A1430"/><rect x="40" y="76" width="84" height="12" rx="4" fill="#0A1430"/><rect x="40" y="98" width="100" height="6" rx="3" fill="#a8b4d6"/><rect x="40" y="114" width="56" height="18" rx="6" fill="#3D6BFF"/><rect x="170" y="54" width="110" height="84" rx="8" fill="#cbd8fb"/><path d="M170 138 210 98 238 122 258 106 280 128V138Z" fill="#3D6BFF"/>'),
 shot('<rect x="40" y="30" width="160" height="110" rx="10" fill="#f5f7fc"/><rect x="52" y="44" width="70" height="8" rx="3" fill="#0A1430"/><g fill="#e9eefa"><rect x="52" y="62" width="136" height="14" rx="3"/><rect x="52" y="82" width="136" height="14" rx="3"/><rect x="52" y="102" width="136" height="14" rx="3"/></g><rect x="140" y="122" width="48" height="12" rx="4" fill="#3D6BFF"/><rect x="214" y="58" width="70" height="104" rx="8" fill="#0A1430"/><rect x="222" y="68" width="54" height="34" rx="4" fill="#8DB4FF"/><g fill="#2a3d72"><rect x="222" y="110" width="16" height="12" rx="2"/><rect x="241" y="110" width="16" height="12" rx="2"/><rect x="260" y="110" width="16" height="12" rx="2"/><rect x="222" y="126" width="16" height="12" rx="2"/><rect x="241" y="126" width="16" height="12" rx="2"/><rect x="260" y="126" width="16" height="12" rx="2"/></g>')
];
const q='<svg viewBox="0 0 34 26" fill="#8DB4FF"><path d="M0 26V15C0 6 5 1 13 0l1 4c-4 1-7 4-7 9h6v13H0Zm20 0V15c0-9 5-14 13-15l1 4c-4 1-7 4-7 9h6v13H20Z"/></svg>';
const $=id=>document.getElementById(id);
const csrf=()=>(document.cookie.match(/(?:^|; )csrftoken=([^;]+)/)||[])[1]||(document.querySelector('[name=csrfmiddlewaretoken]')||{}).value||'';
const post=(url,data)=>fetch(url,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-CSRFToken':csrf()},body:JSON.stringify(data)});
const get=(o,k)=>k.split('.').reduce((a,b)=>a&&a[b],o);
let lang=T[S.lang]?S.lang:'uz',slide=0;
function apply(l){
 lang=l;const L=T[l];document.documentElement.lang=l;
 try{localStorage.setItem('saidex-lang',l)}catch(e){}
 if(S.langUrls&&S.langUrls[l]&&location.pathname!==S.langUrls[l])history.replaceState(null,'',S.langUrls[l]+location.hash);
 document.querySelectorAll('[data-t]').forEach(e=>{const v=get(L,e.dataset.t);if(typeof v!=='string')return;if(e.tagName==='H2'){const w=v.split(' ');const n=w.length>3?2:1;e.innerHTML=w.slice(0,-n).join(' ')+' <em class="hl">'+w.slice(-n).join(' ')+'</em>'}else e.textContent=v});
 document.querySelectorAll('[data-tp]').forEach(e=>e.placeholder=get(L,e.dataset.tp)||'');
 document.querySelectorAll('.lang button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.l===l));
 {const secs=[['tashrif','visit'],...(PROD?[['mahsulotlar','prod']]:[]),['ishlab-chiqish','dev'],['jarayon','proc'],...(S.hasProjects?[['loyihalar','work']]:[]),...(S.hasReviews?[['fikrlar','rev']]:[]),['aloqa','contact']];
  $('mgrid').innerHTML=`<ol class="mlist"><li><a class="mi" href="#top" style="transition-delay:.04s"><small>01</small><b>${L.nav.home}</b><span>${L.nav.homeP}</span><i>→</i></a></li>${secs.map(([id,k],i)=>`<li><a class="mi" href="#${id}" style="transition-delay:${.09+i*.05}s"><small>${String(i+2).padStart(2,'0')}</small><b>${L[k].eb}</b><span>${L[k].h}</span><i>→</i></a></li>`).join('')}</ol>
  <div class="mside"><a class="mcard" href="#tashrif"><small>3D</small><h5>${L.visit.h}</h5><p>${L.visit.btn} →</p><svg class="cube" viewBox="0 0 100 100" fill="none" stroke="#8DB4FF" stroke-width="2"><path d="M50 8 88 30v40L50 92 12 70V30z"/><path d="M12 30l38 22 38-22M50 52v40"/></svg></a>
  <a class="mcard go" href="#aloqa"><small>${L.contact.eb}</small><h5>${L.visit.free}</h5><p>${L.contact.h}</p></a></div>`}
 $('kb').innerHTML=L.mock.kb.map(c=>`<span>${c}</span>`).join('');
 $('tabs3').innerHTML=L.mock.tabs.map((c,i)=>`<button type="button" role="tab" aria-selected="${i===slide}" data-i="${i}">${c}<i></i></button>`).join('');
 if($('prods'))$('prods').innerHTML=L.prod.items.map((p,i)=>`<article class="pc"><div class="pv">${pv[i]}</div><div class="tx"><h3>${p[0]}</h3><p>${p[1]}</p><ul>${p[2].map(x=>`<li>${x}</li>`).join('')}</ul><a href="#aloqa">${L.prod.demo} →</a></div></article>`).join('');
  $('devs').innerHTML=L.dev.items.map((d,i)=>`<div class="dl">${ic[kindOf(i)]}<div><h3>${d[0]}</h3><p>${d[1]}</p></div></div>`).join('');
 $('vlist').innerHTML=(PROD?L.visit.list:L.visit.listNp).map((c,i)=>`<li><b>${i+1}</b>${c}</li>`).join('');
 $('steps').innerHTML=L.proc.steps.map((s,k)=>`<div class="step"><div class="n">${k+1}</div><h3>${s[0]}</h3><p>${s[1]}</p><small>${s[2]}</small></div>`).join('');
 if($('works')){const md=(S.media&&S.media.projects)||[];$('works').innerHTML=L.work.items.map((p,i)=>{const m=md[i]||{},pic=m.img?`<img src="${esc(m.img)}" alt="${esc(p[1])}" loading="lazy" style="width:100%;height:100%;object-fit:cover">`:shots[((m.ill||i+1)-1)%shots.length],tag=m.url?'a':'article',hr=m.url?` href="${esc(m.url)}" target="_blank" rel="noopener" style="text-decoration:none"`:'';return `<${tag} class="wk"${hr}><div class="shot">${pic}</div><div class="tx"><span class="tag">${esc(p[0])}</span><h3>${esc(p[1])}</h3><p>${esc(p[2])}</p></div></${tag}>`}).join('')}
 if($('reviews')){const rv=L.rev.items||[],ra=(S.media&&S.media.reviews)||[];const cards=rv.map((r,i)=>`<figure class="q" style="border-style:solid">${q}<blockquote>${esc(r[0])}</blockquote><figcaption class="who">${ra[i]&&ra[i].img?`<img class="av" src="${esc(ra[i].img)}" alt="${esc(r[1])}" style="object-fit:cover;border-style:solid">`:`<div class="av" style="border-style:solid;display:grid;place-items:center;font-weight:700;color:#8DB4FF;background:rgba(61,107,255,.18)">${esc((r[1]||'?').trim().charAt(0).toUpperCase())}</div>`}<div><b>${esc(r[1])}</b><span>${esc(r[2])}</span></div></figcaption></figure>`);let set=[];if(cards.length){while(set.length<6)set=set.concat(cards)}const el=$('reviews');el.classList.add('rmq');el.innerHTML=`<div class="rtrack" style="--rdur:${set.length*7}s">${set.join('')}${set.join('').replace(/<figure /g,'<figure aria-hidden="true" ')}</div>`}
 const sv=$('sv'),si=sv.selectedIndex;sv.innerHTML=(PROD?L.contact.opts:L.contact.opts.slice(1)).map(o=>`<option>${o}</option>`).join('');sv.selectedIndex=Math.max(0,si);
 $('fs').innerHTML=PROD?L.foot.s.map(s=>`<li><a href="#mahsulotlar">${esc(s)}</a></li>`).join(''):L.dev.items.map(d=>`<li><a href="#ishlab-chiqish">${esc(d[0])}</a></li>`).join('');
 window.dispatchEvent(new CustomEvent('saidex:lang',{detail:l}));
}
window.saidexLang=()=>lang;
document.querySelectorAll('.lang button').forEach(b=>b.addEventListener('click',()=>apply(b.dataset.l)));
{const nav=document.querySelector('nav'),mb=$('mbtn'),sh=$('mshade');const set=o=>{nav.classList.toggle('open',o);sh.classList.toggle('on',o);mb.setAttribute('aria-expanded',o)};
 mb.addEventListener('click',()=>set(!nav.classList.contains('open')));
 document.querySelector('.brand').addEventListener('click',e=>{e.preventDefault();set(false);scrollTo({top:0,behavior:'smooth'});history.replaceState(null,'',location.pathname+location.search)});
 $('mgrid').addEventListener('click',e=>{const a=e.target.closest('a[href="#top"]');if(a){e.preventDefault();scrollTo({top:0,behavior:'smooth'})}});sh.addEventListener('click',()=>set(false));
 $('mgrid').addEventListener('click',e=>{if(e.target.closest('a'))set(false)});addEventListener('keydown',e=>{if(e.key==='Escape')set(false)})}
apply(lang);
// rotating hero slides
const sls=[...document.querySelectorAll('.sl')],stage=$('stage');let timer=null,el=0;const D=[3000,5000,5000];
function show(i){slide=(i+sls.length)%sls.length;sls.forEach((e,k)=>e.classList.toggle('on',k===slide));document.querySelectorAll('#tabs3 button').forEach((b,k)=>{b.setAttribute('aria-selected',k===slide);const bar=b.querySelector('i');bar.style.animation='none';bar.offsetWidth;bar.style.animation='';bar.style.animationDuration=D[k]/1000+'s'});el=0}
function start(){clearInterval(timer);if(!matchMedia('(prefers-reduced-motion: reduce)').matches)timer=setInterval(()=>{if(stage.classList.contains('paused'))return;el+=100;if(el>=D[slide])show(slide+1)},100)}
$('tabs3').addEventListener('click',e=>{const b=e.target.closest('button');if(b){show(+b.dataset.i);start()}});
stage.addEventListener('pointerenter',()=>stage.classList.add('paused'));stage.addEventListener('pointerleave',()=>stage.classList.remove('paused'));
show(slide);start();
// scene scripts
const CODE='<span class="t">&lt;header&gt;</span>\n  <span class="t">&lt;b&gt;</span>Uyim<span class="t">&lt;/b&gt;</span>\n  <span class="t">&lt;nav</span> <span class="a">class</span>=<span class="s">"menu"</span><span class="t">&gt;</span>\n<span class="t">&lt;/header&gt;</span>\n<span class="t">&lt;section</span> <span class="a">class</span>=<span class="s">"hero"</span><span class="t">&gt;</span>\n  <span class="t">&lt;img</span> <span class="a">src</span>=<span class="s">"sofa.jpg"</span><span class="t">&gt;</span>\n  <span class="t">&lt;h1&gt;</span>...<span class="t">&lt;/h1&gt;</span>\n<span class="t">&lt;/section&gt;</span>\n<span class="t">&lt;div</span> <span class="a">class</span>=<span class="s">"grid"</span><span class="t">&gt;</span>';
let sceneTok=0;const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
function typeHTML(el,html,ms,tok,each){const parts=html.split(/(<[^>]+>)/).filter(Boolean);let out='',k=0,ch=0;const step=()=>{if(tok!==sceneTok)return;while(k<parts.length&&parts[k].startsWith('<'))out+=parts[k++];if(k>=parts.length){el.innerHTML=out;return}const p=parts[k];let c=p[ch];if(c==='&'){const e=p.indexOf(';',ch);c=p.slice(ch,e+1)}out+=c;ch+=c.length;if(ch>=p.length){k++;ch=0}el.innerHTML=out+'<span class="cur"></span>';each&&each(out);setTimeout(step,ms)};if(RM){el.innerHTML=html;each&&each(html+'\n\n\n\n\n\n\n\n');return}step()}
function runScene(i){const tok=++sceneTok,L=T[lang];
 if(i===0){const code=$('dcode'),pv=[...document.querySelectorAll('.pv2>*')];pv.forEach(e=>e.classList.remove('show'));
  typeHTML(code,CODE,12,tok,o=>{const n=(o.match(/\n/g)||[]).length;pv[0].classList.toggle('show',n>=3);pv[1].classList.toggle('show',n>=7);pv[2].classList.toggle('show',n>=8)})}
 if(i===1){$('dkb').innerHTML=L.mock.kb.map(c=>`<span>${c}</span>`).join('')}
 if(i===2){$('dlog').innerHTML=L.dev.sc.log.map(x=>`<li><span>${x}</span><b>✓</b></li>`).join('')}
 if(i===3){const q=$('dq'),r=$('dres');q.textContent='';r.innerHTML=[['chair','Nord','1 350 000',96],['table','Kedr','2 900 000',88],['lamp','Luna','640 000',81]].map(([im,n,p,m])=>`<div class="rr"><img src="${ST}img/mock/${im}.svg" alt=""><div><b>${n}</b><small>${p} ${L.mock.cur}</small></div><span>${m}% ${L.dev.sc.match}</span></div>`).join('');
  const txt=L.dev.sc.q;let c=0;const go=()=>{if(tok!==sceneTok)return;q.textContent=txt.slice(0,++c);if(c<txt.length)setTimeout(go,RM?0:45);else [...r.children].forEach((d,k)=>setTimeout(()=>tok===sceneTok&&d.classList.add('show'),RM?0:250+k*220))};go()}
}

// chatbot
{const cb=$('cb'),win=$('cbWin'),btn=$('cbBtn'),msgs=$('cbMsgs');let started=false;
 const addM=(txt,who,go)=>{const d=document.createElement('div');d.className='cb-m '+who;d.textContent=txt;if(go){const a=document.createElement('a');a.textContent=T[lang].bot.go[go]+' →';a.addEventListener('click',()=>{if(go==='visit'){openSet(false);document.getElementById('heroVisit')?.click()}else{openSet(false);document.getElementById(go==='cons'?'aloqa':(PROD?'mahsulotlar':'ishlab-chiqish')).scrollIntoView({behavior:'smooth'})}});d.appendChild(document.createElement('br'));d.appendChild(a)}msgs.appendChild(d);msgs.scrollTop=msgs.scrollHeight};
 const intent=q=>{q=q.toLowerCase();if(/narx|цен|стоим|price|cost|qancha|сколько/.test(q))return['price','cons'];if(/3d|ofis|офис|office|tashrif/.test(q))return['visit','visit'];if(/konsult|консульт|consult|ariza|заявк|aloqa|контакт|contact|bog'lan|tel/.test(q))return['cons','cons'];if(/crm|ombor|склад|kassa|касс|pos|inventory|tayyor|готов|ready|mahsulot|продукт|product/.test(q))return PROD?['prod','prod']:['dev','cons'];if(/sayt|сайт|web|bot|бот|integr|интегр|ilova|прилож|app/.test(q))return['dev','cons'];return['def','cons']};
 const answer=q=>{const ty=document.createElement('div');ty.className='cb-m b cb-typing';ty.innerHTML='<i></i><i></i><i></i>';msgs.appendChild(ty);msgs.scrollTop=msgs.scrollHeight;const t0=Date.now(),done=(k,go)=>setTimeout(()=>{ty.remove();addM(T[lang].bot.a[k]||T[lang].bot.a.def,'b',go)},Math.max(0,900-(Date.now()-t0)));
  if(S.api&&S.api.chat)post(S.api.chat,{q,lang}).then(r=>r.ok?r.json():Promise.reject()).then(d=>done(d.key,d.go)).catch(()=>done(...intent(q)));else done(...intent(q))};
 const quick=()=>{const keys=[PROD?'prod':'dev','price','visit','cons'];$('cbQ').innerHTML='';T[lang].bot.q.map((t,i)=>i===0&&!PROD?T[lang].bot.qDev:t).forEach((t,i)=>{const b=document.createElement('button');b.type='button';b.textContent=t;b.addEventListener('click',()=>{addM(t,'u');const k=keys[i];const ty=document.createElement('div');ty.className='cb-m b cb-typing';ty.innerHTML='<i></i><i></i><i></i>';msgs.appendChild(ty);setTimeout(()=>{ty.remove();addM(T[lang].bot.a[k],'b',k==='price'||k==='dev'?'cons':k)},800)});$('cbQ').appendChild(b)})};
 const openSet=o=>{win.hidden=!o;cb.classList.toggle('open',o);btn.setAttribute('aria-expanded',o);if(o&&!started){started=true;addM(T[lang].bot.greet,'b');quick()}if(o)setTimeout(()=>$('cbIn').focus(),50)};
 btn.addEventListener('click',()=>openSet(win.hidden));$('cbX').addEventListener('click',()=>openSet(false));
 $('cbHi').addEventListener('click',e=>{if(e.target.id==='cbHiX'){$('cbHi').classList.add('gone');return}openSet(true)});
 $('cbF').addEventListener('submit',e=>{e.preventDefault();const v=$('cbIn').value.trim();if(!v)return;$('cbIn').value='';addM(v,'u');answer(v)});
 window.addEventListener('saidex:lang',quick);
}
// section reveal
document.documentElement.classList.add('js');
if('IntersectionObserver' in window&&!RM){const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('seen');io.unobserve(e.target)}}),{threshold:.15});document.querySelectorAll('.band,footer').forEach(b=>io.observe(b))}else document.querySelectorAll('.band,footer').forEach(b=>b.classList.add('seen'));
// dev list cycle
let dI=0,dEl=0;const DD=5000,dlist=$('devs'),dss=[...document.querySelectorAll('#dshow .ds')];
function dShow(i){const rows=[...dlist.querySelectorAll('.dl')];dI=(i+rows.length)%rows.length;rows.forEach((r,k)=>{r.classList.toggle('on',k===dI);r.style.setProperty('--dur',DD/1000+'s')});const sc=kindOf(dI);dss.forEach((d,k)=>d.classList.toggle('on',k===sc));dEl=0;runScene(sc)}
dlist.addEventListener('click',e=>{const r=e.target.closest('.dl');if(r)dShow([...dlist.children].indexOf(r))});
dlist.addEventListener('pointerover',e=>{const r=e.target.closest('.dl');dlist.classList.add('paused');if(r&&!r.classList.contains('on'))dShow([...dlist.children].indexOf(r))});
dlist.addEventListener('pointerleave',()=>dlist.classList.remove('paused'));
window.addEventListener('saidex:lang',()=>dShow(dI));
dShow(0);
if(!matchMedia('(prefers-reduced-motion: reduce)').matches)setInterval(()=>{if(dlist.classList.contains('paused')||document.hidden)return;dEl+=100;if(dEl>=DD)dShow(dI+1)},100);
const f=$('f'),ok=$('ok');
f.addEventListener('submit',e=>{e.preventDefault();const btn=f.querySelector('button[type=submit]'),fd=Object.fromEntries(new FormData(f));fd.lang=lang;
 btn.disabled=true;btn.textContent=T[lang].contact.sending;ok.style.display='none';
 post(S.api.lead,fd).then(r=>r.json().then(d=>({r,d}))).then(({r,d})=>{if(!r.ok||!d.ok)throw 0;ok.dataset.t='contact.ok';ok.textContent=T[lang].contact.ok;ok.style.display='block';f.reset()})
  .catch(()=>{ok.dataset.t='contact.err';ok.textContent=T[lang].contact.err;ok.style.display='block'})
  .finally(()=>{btn.disabled=false;btn.textContent=T[lang].contact.send})});
}

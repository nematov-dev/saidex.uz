// Saidex 3D office visit (three.js r160)
(()=>{
const $=id=>document.getElementById(id);
const box=$('scene');
const lng=()=>window.saidexLang?window.saidexLang():'uz';
const L=()=>T[lng()];
const SX=window.SAIDEX||{},ST=SX.static||'/static/',PROD=!!SX.showProducts;
const fail=()=>{const d=document.createElement('div');d.className='nogl';d.textContent=L().visit.noGL;box.appendChild(d);$('playBtn').remove();$('visitBtn').disabled=true;$('heroVisit').disabled=true};
if(!window.THREE){fail();return}
let renderer;
try{renderer=new THREE.WebGLRenderer({antialias:true,powerPreference:'high-performance'})}catch(e){fail();return}
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1;
box.prepend(renderer.domElement);
const PI=Math.PI;

const scene=new THREE.Scene();
const SKY='#9cb8e8';
scene.background=new THREE.Color(SKY);
{const t=document.createElement('canvas');t.width=1024;t.height=512;const x=t.getContext('2d');const g=x.createLinearGradient(0,0,0,512);g.addColorStop(0,'#4f7fd0');g.addColorStop(.42,'#8fb3ea');g.addColorStop(.5,'#cfdcf2');g.addColorStop(1,'#cfdcf2');x.fillStyle=g;x.fillRect(0,0,1024,512);
 const rr=()=>Math.random();for(let i=0;i<70;i++){const cx=rr()*1024,cy=60+rr()*170,r=18+rr()*46;const cg=x.createRadialGradient(cx,cy,0,cx,cy,r);cg.addColorStop(0,'rgba(255,255,255,.75)');cg.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=cg;x.beginPath();x.ellipse(cx,cy,r*2.2,r*.7,0,0,7);x.fill()}
 const st=new THREE.CanvasTexture(t);st.colorSpace=THREE.SRGBColorSpace;const sky=new THREE.Mesh(new THREE.SphereGeometry(200,48,24),new THREE.MeshBasicMaterial({map:st,side:THREE.BackSide,fog:false,depthWrite:false}));sky.renderOrder=-1;scene.add(sky)}
scene.fog=new THREE.Fog(SKY,45,140);
const camera=new THREE.PerspectiveCamera(55,1.6,0.05,300);

// ---------- environment for reflections ----------
{
 const env=new THREE.Scene();
 const g=new THREE.SphereGeometry(50,32,16),cols=[];
 const p=g.attributes.position;for(let i=0;i<p.count;i++){const y=p.getY(i)/50,c=new THREE.Color().lerpColors(new THREE.Color('#5d6a84'),new THREE.Color('#dfe9ff'),Math.max(0,Math.min(1,y*.9+.45)));cols.push(c.r,c.g,c.b)}
 g.setAttribute('color',new THREE.Float32BufferAttribute(cols,3));
 env.add(new THREE.Mesh(g,new THREE.MeshBasicMaterial({vertexColors:true,side:THREE.BackSide})));
 const soft=new THREE.MeshBasicMaterial({color:'#ffffff'});
 [[0,40,0,60,1,60],[-35,12,0,1,14,40],[35,10,10,1,10,30],[0,12,-35,40,10,1]].forEach(([x,y,z,w,h,d])=>{const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),soft);m.position.set(x,y,z);env.add(m)});
 const pm=new THREE.PMREMGenerator(renderer);scene.environment=pm.fromScene(env,.04).texture;pm.dispose();
}

// ---------- lights ----------
scene.add(new THREE.HemisphereLight('#ffffff','#8a96b4',.9));
const sun=new THREE.DirectionalLight('#fff1dc',2.6);
sun.position.set(-20,32,28);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.0004;
Object.assign(sun.shadow.camera,{left:-22,right:22,top:22,bottom:-22,near:1,far:100});
scene.add(sun);
[[0,3.3,-3,40],[-4,3.3,-9,30],[5,3.3,-11,34],[0,3.3,-14,22]].forEach(([x,y,z,i])=>{const l=new THREE.PointLight('#fff6ea',i,0,2);l.position.set(x,y,z);scene.add(l)});

// ---------- helpers ----------
const M=(c,o={})=>new THREE.MeshStandardMaterial(Object.assign({color:c,roughness:.7,metalness:0},o));
const P=(c,o={})=>new THREE.MeshPhysicalMaterial(Object.assign({color:c},o));
function add(geo,mat,x=0,y=0,z=0,parent=scene,shadow=true){const m=new THREE.Mesh(geo,mat);m.position.set(x,y,z);if(shadow){m.castShadow=true;m.receiveShadow=true}parent.add(m);return m}
const B=(w,h,d,mat,x,y,z,parent)=>add(new THREE.BoxGeometry(w,h,d),mat,x,y,z,parent);
function rbox(w,h,d,r,mat,x,y,z,parent){const s=new THREE.Shape(),a=w/2-r,b=d/2-r;s.moveTo(-a,-d/2);s.lineTo(a,-d/2);s.absarc(a,-b,r,-PI/2,0);s.lineTo(w/2,b);s.absarc(a,b,r,0,PI/2);s.lineTo(-a,d/2);s.absarc(-a,b,r,PI/2,PI);s.lineTo(-w/2,-b);s.absarc(-a,-b,r,PI,PI*1.5);const g=new THREE.ExtrudeGeometry(s,{depth:h,bevelEnabled:true,bevelThickness:Math.min(.02,h/4),bevelSize:Math.min(.02,r/2),bevelSegments:2,curveSegments:10});g.rotateX(-PI/2);g.translate(0,-h/2,0);return add(g,mat,x,y,z,parent)}
function canvasTex(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return {c,x:c.getContext('2d'),t}}
const rr=(x,a,b,w,h,r)=>{x.beginPath();x.roundRect(a,b,w,h,r)};
function wrapText(x,txt,a,b,maxW,lh){let line='';for(const w of txt.split(' ')){const t=line?line+' '+w:w;if(x.measureText(t).width>maxW&&line){x.fillText(line,a,b);b+=lh;line=w}else line=t}x.fillText(line,a,b);return b}
let seed=7;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;

// materials
const mNavy=M('#0A1430',{roughness:.5});
const mWhite=M('#f3f5f9',{roughness:.45});
const mMetal=M('#c9ced8',{metalness:.9,roughness:.25});
const mDarkMetal=M('#2b2f38',{metalness:.7,roughness:.35});
const oak=(()=>{const t=canvasTex(512,512),x=t.x;x.fillStyle='#b98a5a';x.fillRect(0,0,512,512);for(let i=0;i<220;i++){x.strokeStyle=`rgba(${90+rnd()*40|0},${55+rnd()*30|0},${30+rnd()*20|0},${.08+rnd()*.12})`;x.lineWidth=1+rnd()*3;x.beginPath();const y=rnd()*512;x.moveTo(0,y);x.bezierCurveTo(170,y+rnd()*12-6,340,y+rnd()*12-6,512,y+rnd()*8-4);x.stroke()}t.t.wrapS=t.t.wrapT=THREE.RepeatWrapping;return t.t})();
const mOak=M('#ffffff',{map:oak,roughness:.55});
const mFabric=M('#2a4590',{roughness:.95});
const glass=P('#d8e6ff',{transparent:true,opacity:.18,roughness:.03,metalness:0,side:THREE.DoubleSide,envMapIntensity:1.5});

// logo image
let logo=null;
fetch(ST+'img/logo.svg').then(r=>r.text()).then(s=>{s=s.replace('<svg ','<svg width="951" height="325" ');const img=new Image();img.onload=()=>{logo=img;redraw()};img.src=URL.createObjectURL(new Blob([s],{type:'image/svg+xml'}))}).catch(()=>{});

// ---------- outside ----------
const pave=(()=>{const t=canvasTex(512,512),x=t.x;x.fillStyle='#c4cad6';x.fillRect(0,0,512,512);for(let r=0;r<8;r++)for(let c=0;c<8;c++){const v=190+rnd()*22|0;x.fillStyle=`rgb(${v},${v+4},${v+12})`;x.fillRect(c*64+1,r*64+1,62,62)}t.t.wrapS=t.t.wrapT=THREE.RepeatWrapping;t.t.repeat.set(40,40);return t.t})();
const ground=add(new THREE.PlaneGeometry(240,240),M('#ffffff',{map:pave,roughness:.85}),0,0,0);ground.rotation.x=-PI/2;ground.castShadow=false;
const asphalt=M('#3c4459',{roughness:.92});
const road=add(new THREE.PlaneGeometry(240,10),asphalt,0,.01,17);road.rotation.x=-PI/2;road.castShadow=false;
const drive=add(new THREE.PlaneGeometry(26,5.5),M('#545c70',{roughness:.6}),0,.012,8.4);drive.rotation.x=-PI/2;drive.castShadow=false;
for(let i=-12;i<=12;i++){const s=add(new THREE.PlaneGeometry(2.4,.18),M('#eef1f7'),i*6,.02,17);s.rotation.x=-PI/2;s.castShadow=false}
B(240,.14,.3,M('#d7dce6'),0,.07,11.9);B(240,.14,.3,M('#d7dce6'),0,.07,22.1);
// building
const curtain=(()=>{const t=canvasTex(512,512),x=t.x;x.fillStyle='#ffffff';x.fillRect(0,0,512,512);x.fillStyle='#1d2b4c';for(let i=0;i<=4;i++){x.fillRect(i*128-4,0,8,512);x.fillRect(0,i*128-5,512,10)}t.t.wrapS=t.t.wrapT=THREE.RepeatWrapping;t.t.repeat.set(6,3.5);return t.t})();
const upperMat=P('#6f8cc2',{map:curtain,metalness:.6,roughness:.12,envMapIntensity:1.2});
const sideM=M('#e4e8ef');
const upper=add(new THREE.BoxGeometry(22,13,18),[sideM,sideM,sideM,sideM,upperMat,sideM],0,10.9,-8.2);upper.castShadow=false;
B(22.6,.5,18.6,M('#e9ecf2'),0,4.15,-8.2).castShadow=false;
B(22.6,.4,18.6,M('#e9ecf2'),0,17.6,-8.2).castShadow=false;
B(.6,4,.6,M('#e9ecf2'),-10.8,2,-.1);B(.6,4,.6,M('#e9ecf2'),10.8,2,-.1);
// sign
const sign=canvasTex(1024,330);
add(new THREE.PlaneGeometry(6.2,2),new THREE.MeshStandardMaterial({map:sign.t,emissive:'#ffffff',emissiveMap:sign.t,emissiveIntensity:.5,roughness:.4}),0,5.6,.83,scene,false);
// glass ground floor
const frameM=M('#1c2235',{metalness:.6,roughness:.35});
[[-5.7,8.6],[5.7,8.6]].forEach(([x,w])=>{add(new THREE.PlaneGeometry(w,3.9),glass,x,1.95,0,scene,false)});
for(const x of[-10.3,-7.4,-4.5,-1.4,1.4,4.5,7.4,10.3])B(.09,3.9,.12,frameM,x,1.95,0);
B(20.7,.1,.14,frameM,0,.05,0);B(20.7,.12,.16,frameM,0,3.86,0);B(2.8,.1,.14,frameM,0,3.05,0);
rbox(4.8,.14,2.4,.1,mNavy,0,3.45,1.2);
const doorL=add(new THREE.BoxGeometry(1.36,2.98,.03),glass,-.69,1.52,.04,scene,false);
const doorR=add(new THREE.BoxGeometry(1.36,2.98,.03),glass,.69,1.52,.04,scene,false);
[[doorL,.66],[doorR,-.66]].forEach(([d,x])=>{B(.05,2.98,.05,frameM,x,0,0,d);B(.02,.6,.04,mMetal,x*.92,0,.04,d)});
// greenery and street furniture
function tree(x,z,s=1){add(new THREE.CylinderGeometry(.09*s,.13*s,2*s,8),M('#5c4636'),x,s,z);for(let i=0;i<7;i++){const r=(.7+rnd()*.5)*s;add(new THREE.IcosahedronGeometry(r,1),M(i%2?'#4d8a64':'#5b9a70',{roughness:.9,flatShading:true}),x+(rnd()-.5)*1.1*s,(2.3+rnd()*1.1)*s,z+(rnd()-.5)*1.1*s)}}
[-15,-9,9,15].forEach(x=>tree(x,12.6,1.1));[-22,22].forEach(x=>tree(x,5,1.2));
function planter(x,z){rbox(1.2,.6,1.2,.08,M('#3b4152',{roughness:.6}),x,.3,z);for(let i=0;i<6;i++)add(new THREE.IcosahedronGeometry(.32,1),M('#4f8f6a',{flatShading:true}),x+(rnd()-.5)*.6,.75+rnd()*.3,z+(rnd()-.5)*.6)}
planter(-2.6,1.4);planter(2.6,1.4);
function lamp(x,z){add(new THREE.CylinderGeometry(.05,.07,4.2,10),frameM,x,2.1,z);B(.9,.06,.16,frameM,x+.35,4.2,z);add(new THREE.BoxGeometry(.36,.03,.12),new THREE.MeshBasicMaterial({color:'#fff8e6'}),x+.6,4.16,z,scene,false)}
lamp(-6.5,11.5);lamp(6.5,11.5);
[-1.8,1.8].forEach(x=>add(new THREE.CylinderGeometry(.08,.08,.8,12),frameM,x,.4,11.3));
function facade(kind,cols,rows){const t=canvasTex(512,1024),x=t.x;const base={stone:'#d9d2c4',brick:'#a8664c',glass:'#5f7fae',white:'#eceff4',dark:'#3a4357'}[kind];x.fillStyle=base;x.fillRect(0,0,512,1024);
 if(kind==='brick'){for(let y=0;y<1024;y+=8){x.fillStyle='rgba(0,0,0,.06)';x.fillRect(0,y,512,1)}}
 const cw=512/cols,rh=1024/rows;for(let r=0;r<rows;r++)for(let c=0;c<cols;c++){const lit=rnd()<.12;
  if(kind==='glass'){x.fillStyle=`rgba(${150+rnd()*60|0},${180+rnd()*50|0},${225+rnd()*30|0},${.25+rnd()*.3})`;x.fillRect(c*cw+2,r*rh+2,cw-4,rh-4);x.fillStyle='rgba(20,30,55,.55)';x.fillRect(c*cw,r*rh,cw,3);x.fillRect(c*cw,r*rh,3,rh)}
  else{const wx=c*cw+cw*.2,wy=r*rh+rh*.22,ww=cw*.6,wh=rh*.56;x.fillStyle=kind==='dark'?'#22293a':'#f4f1ea';x.fillRect(wx-3,wy-3,ww+6,wh+8);const g=x.createLinearGradient(wx,wy,wx+ww,wy+wh);g.addColorStop(0,lit?'#ffe7b0':'#7d97c4');g.addColorStop(1,lit?'#f3c675':'#3b4c70');x.fillStyle=g;x.fillRect(wx,wy,ww,wh);x.fillStyle='rgba(255,255,255,.18)';x.fillRect(wx,wy,ww*.45,wh);x.fillStyle='rgba(0,0,0,.25)';x.fillRect(wx+ww/2-1,wy,2,wh)}}
 x.fillStyle='rgba(0,0,0,.18)';x.fillRect(0,1024-rh*.6,512,rh*.6);t.t.wrapS=THREE.RepeatWrapping;return t.t}
function bldg(x,z,w,h,d,kind,cols,rows,ry=0){const tex=facade(kind,cols,rows);const fm=(kind==='glass'?P:M)('#ffffff',kind==='glass'?{map:tex,metalness:.5,roughness:.15,envMapIntensity:1.3}:{map:tex,roughness:.8});const sm=M({stone:'#cfc7b7',brick:'#9a5c44',glass:'#c9d2e2',white:'#e2e6ee',dark:'#353d50'}[kind],{roughness:.85});
 const b=add(new THREE.BoxGeometry(w,h,d),[sm,sm,M('#8a90a0'),sm,fm,fm],x,h/2,z);b.rotation.y=ry;b.castShadow=false;B(w+.3,.4,d+.3,M('#c8ccd6'),x,h+.2,z).castShadow=false;return b}
bldg(-24,-9,12,11,15,'stone',6,7);bldg(-36.5,-10,11,17,15,'brick',5,11);bldg(24,-9,12,15,15,'white',6,9);bldg(36.5,-10,11,9,15,'brick',5,5);
bldg(-49,-11,12,24,16,'glass',6,14);bldg(49,-11,12,21,16,'stone',6,12);
[[-30,-48,14,38],[-10,-55,16,52],[12,-52,14,44],[34,-46,12,30],[-52,-44,14,28],[56,-42,14,34]].forEach(([x,z,w,h],i)=>bldg(x,z,w,h,12,['glass','dark','glass','white','stone','glass'][i],7,Math.round(h/2.6)));
// across the street (seen while walking in)
bldg(-20,34,16,12,12,'stone',7,7,PI);bldg(0,36,18,16,12,'glass',8,10,PI);bldg(22,34,16,10,12,'brick',7,6,PI);
// crosswalk + parked bollards
for(let i=0;i<8;i++){const c=add(new THREE.PlaneGeometry(.6,8),M('#f2f4f8'),-3.2+i*.9,.021,17);c.rotation.x=-PI/2;c.castShadow=false}

// ---------- the car: black luxury sedan, plate 206 SDX ----------
const car=new THREE.Group();car.position.set(-4.4,0,8.3);scene.add(car);
{
 const paint=P('#030305',{metalness:.2,roughness:.35,clearcoat:1,clearcoatRoughness:.03,envMapIntensity:.9});
 const tint=P('#05070c',{metalness:.9,roughness:.04,envMapIntensity:1.8});
 const chrome=M('#e8ecf2',{metalness:1,roughness:.08});
 const s=new THREE.Shape();
 s.moveTo(-2.62,.3);s.lineTo(-2.08,.3);s.absarc(-1.62,.37,.45,PI,0,true);s.lineTo(-1.17,.3);s.lineTo(1.17,.3);s.absarc(1.62,.37,.45,PI,0,true);s.lineTo(2.07,.3);s.lineTo(2.62,.33);
 s.quadraticCurveTo(2.76,.46,2.72,.64);s.quadraticCurveTo(2.64,.8,2.3,.83);s.lineTo(1.02,.96);s.lineTo(-1.86,.99);s.quadraticCurveTo(-2.46,.99,-2.63,.92);s.quadraticCurveTo(-2.76,.76,-2.71,.56);s.quadraticCurveTo(-2.69,.37,-2.62,.3);
 const bg=new THREE.ExtrudeGeometry(s,{depth:1.84,bevelEnabled:true,bevelThickness:.1,bevelSize:.09,bevelSegments:5,curveSegments:28});bg.translate(0,0,-.92);
 add(bg,paint,0,0,0,car);
 const gs=new THREE.Shape();gs.moveTo(1.08,.94);gs.quadraticCurveTo(.62,1.2,.26,1.37);gs.quadraticCurveTo(-.45,1.47,-1.16,1.43);gs.quadraticCurveTo(-1.62,1.31,-1.98,.98);gs.lineTo(1.08,.94);
 const gg=new THREE.ExtrudeGeometry(gs,{depth:1.6,bevelEnabled:true,bevelThickness:.06,bevelSize:.08,bevelSegments:4,curveSegments:24});gg.translate(0,0,-.8);
 add(gg,tint,0,0,0,car);
 [-1,1].forEach(side=>{
  B(2.95,.025,.02,chrome,-.42,.985,side*1.012,car);
  B(3.2,.03,.02,chrome,0,.42,side*1.012,car);
  rbox(.22,.12,.1,.03,paint,.82,1.02,side*1.08,car);
  [-.4,.55].forEach(x=>B(.18,.03,.03,chrome,x,.82,side*1.02,car));
 });
 const tire=M('#141518',{roughness:.85}),rim=M('#cfd4dc',{metalness:1,roughness:.18});
 [[1.62,.92],[1.62,-.92],[-1.62,.92],[-1.62,-.92]].forEach(([x,z])=>{const w=new THREE.Group();w.position.set(x,.37,z);car.add(w);
  add(new THREE.CylinderGeometry(.37,.37,.25,32),tire,0,0,0,w).rotation.x=PI/2;
  add(new THREE.CylinderGeometry(.27,.27,.26,32),rim,0,0,0,w).rotation.x=PI/2;
  const hub=add(new THREE.CylinderGeometry(.27,.27,.262,32),M('#24272e',{metalness:.6,roughness:.4}),0,0,0,w);hub.rotation.x=PI/2;hub.scale.set(.86,1,.86);
  for(let k=0;k<5;k++){const sp=B(.05,.5,.27,rim,0,0,0,w);sp.rotation.z=k*PI*2/5}
  add(new THREE.CylinderGeometry(.06,.06,.28,16),chrome,0,0,0,w).rotation.x=PI/2;});
 const head=new THREE.MeshStandardMaterial({color:'#f4f8ff',emissive:'#eaf2ff',emissiveIntensity:1.4,roughness:.2});
 const tail=new THREE.MeshStandardMaterial({color:'#5a0006',emissive:'#ff1a2a',emissiveIntensity:1.2,roughness:.3});
 [-1,1].forEach(side=>{rbox(.42,.06,.2,.03,head,2.62,.72,side*.68,car).rotation.y=side*.15;B(.06,.06,.48,tail,-2.7,.84,side*.6,car)});
 B(.03,.02,.7,tail,-2.71,.84,0,car);
 rbox(.12,.36,.78,.05,chrome,2.71,.56,0,car);
 B(.1,.3,.7,M('#0b0c10',{metalness:.5,roughness:.3}),2.73,.56,0,car);
 for(let k=-3;k<=3;k++)B(.11,.3,.016,chrome,2.735,.56,k*.1,car);
 B(.06,.1,1.5,M('#101114',{roughness:.5}),2.74,.36,0,car);
 const plate=canvasTex(520,112);{const x=plate.x;x.fillStyle='#ffffff';rr(x,0,0,520,112,12);x.fill();x.strokeStyle='#111';x.lineWidth=6;rr(x,4,4,512,104,10);x.stroke();
  x.fillStyle='#111';x.font='700 78px "Arial Narrow",Arial,sans-serif';x.textBaseline='middle';x.textAlign='center';x.fillText('206 SDX',215,60);
  const fx=430,fy=20;x.fillStyle='#1eb5e8';x.fillRect(fx,fy,62,14);x.fillStyle='#fff';x.fillRect(fx,fy+14,62,14);x.fillStyle='#1fae4b';x.fillRect(fx,fy+28,62,14);x.fillStyle='#d2232a';x.fillRect(fx,fy+13,62,2);x.fillRect(fx,fy+27,62,2);
  x.fillStyle='#1e5fbf';x.font='700 30px Arial,sans-serif';x.fillText('UZ',461,86);plate.t.needsUpdate=true}
 const pm=new THREE.MeshStandardMaterial({map:plate.t,roughness:.4});
 add(new THREE.PlaneGeometry(.52,.112),pm,2.775,.36,0,car,false).rotation.y=PI/2;
 add(new THREE.PlaneGeometry(.52,.112),pm,-2.79,.6,0,car,false).rotation.y=-PI/2;
 const sh=canvasTex(256,128);{const x=sh.x,g=x.createRadialGradient(128,64,8,128,64,124);g.addColorStop(0,'rgba(0,0,0,.6)');g.addColorStop(1,'rgba(0,0,0,0)');x.fillStyle=g;x.fillRect(0,0,256,128)}
 add(new THREE.PlaneGeometry(6.2,2.8),new THREE.MeshBasicMaterial({map:sh.t,transparent:true,depthWrite:false}),0,.015,0,car,false).rotation.x=-PI/2;
}

{const kids=car.children.slice(0,-1);kids.forEach(k=>k.visible=false);
 const tl=new THREE.TextureLoader();const ct=tl.load(ST+'img/office/car.png');ct.colorSpace=THREE.SRGBColorSpace;
 const carImg=new THREE.Mesh(new THREE.PlaneGeometry(5.0,5.0*270/575),new THREE.MeshBasicMaterial({map:ct,transparent:true,alphaTest:.05,color:'#e6e6e6'}));carImg.position.set(0,5.0*270/575/2-.02,.2);car.add(carImg);car.userData.img=carImg}
// ---------- inside ----------
const tile=(()=>{const t=canvasTex(1024,1024),x=t.x;x.fillStyle='#cfcbc4';x.fillRect(0,0,1024,1024);
 for(let r=0;r<4;r++)for(let c=0;c<2;c++){const v=200+rnd()*16|0;const ox=c*512+(r%2?256:0);for(const dx of [0,-1024])
  {const X=ox+dx;const g=x.createLinearGradient(X,r*256,X+512,r*256+256);g.addColorStop(0,`rgb(${v+8},${v+5},${v})`);g.addColorStop(1,`rgb(${v-4},${v-6},${v-9})`);x.fillStyle=g;x.fillRect(X+1.5,r*256+1.5,509,253);
  for(let k=0;k<6;k++){x.strokeStyle=`rgba(255,255,255,${.05+rnd()*.07})`;x.lineWidth=.6+rnd()*1.4;x.beginPath();let px=X+rnd()*512,py=r*256+rnd()*256;x.moveTo(px,py);for(let q=0;q<5;q++){px+=40+rnd()*60;py+=(rnd()-.5)*60;x.lineTo(px,py)}x.stroke()}}}
 x.fillStyle='rgba(120,112,100,.55)';for(let r=0;r<=4;r++)x.fillRect(0,r*256-1,1024,2);t.t.wrapS=t.t.wrapT=THREE.RepeatWrapping;t.t.repeat.set(6,5);t.t.anisotropy=8;return t.t})();
const floor=add(new THREE.PlaneGeometry(20.6,16),P('#ffffff',{map:tile,roughness:.18,clearcoat:.6,clearcoatRoughness:.12,envMapIntensity:.9}),0,.02,-8);floor.rotation.x=-PI/2;floor.castShadow=false;
add(new THREE.PlaneGeometry(20.6,16),M('#f2f3f5',{emissive:'#e9ebef',emissiveIntensity:.18,roughness:.95}),0,3.6,-8,scene,false).rotation.x=PI/2;
const panelM=new THREE.MeshBasicMaterial({color:'#ffffff'});
{const led=new THREE.MeshBasicMaterial({color:'#ffffff'}),trim=M('#1a1d24',{metalness:.6,roughness:.4});
 // recessed linear LED lines across the open office
 [-8.2,-4.6,4.6,8.2].forEach(x=>{B(.09,.03,14.6,trim,x,3.585,-8.6).castShadow=false;add(new THREE.PlaneGeometry(.05,14.4),led,x,3.568,-8.6,scene,false).rotation.x=PI/2});
 for(const z of[-9.6,-12.6,-15.2]){B(15.4,.03,.09,trim,0,3.585,z).castShadow=false;add(new THREE.PlaneGeometry(15.2,.05),led,0,3.568,z,scene,false).rotation.x=PI/2}
 // oak slat baffle ceiling over reception and entrance
 for(let i=0;i<26;i++)B(.06,.16,6.2,mOak,-3.75+i*.3,3.5,-4.2).castShadow=false;
 B(7.9,.02,6.4,M('#0A1430'),0,3.585,-4.2).castShadow=false;
 // black track spots along the walls
 [-9.6,9.6].forEach(x=>{B(.05,.04,12,trim,x,3.57,-8).castShadow=false;for(let z=-3;z>-14;z-=2.2){const sp=add(new THREE.CylinderGeometry(.045,.055,.16,14),trim,x,3.47,z,scene,false);sp.rotation.z=x>0?-.5:.5;add(new THREE.CircleGeometry(.04,14),led,x+(x>0?.05:-.05),3.4,z,scene,false).rotation.set(PI/2,0,0)}});
}
B(20.6,.42,16,M('#eef0f4'),0,3.82,-8).castShadow=false;
const plaster=M('#f1f2f5',{roughness:.9});
B(.2,3.6,16,plaster,-10.3,1.8,-8);B(.2,3.6,16,plaster,10.3,1.8,-8);B(20.6,3.6,.2,plaster,0,1.8,-16.1);
B(.04,.1,16,mNavy,-10.18,.05,-8);B(.04,.1,16,mNavy,10.18,.05,-8);
// reception feature wall
const slatW=new THREE.Group();slatW.position.set(0,0,-7.4);scene.add(slatW);
B(7.4,3.6,.12,mNavy,0,1.8,0,slatW);
for(let i=0;i<34;i++)B(.07,3.5,.07,mOak,-3.6+i*.218,1.78,.1,slatW);
const back=canvasTex(1024,360);
add(new THREE.PlaneGeometry(3.4,1.2),new THREE.MeshBasicMaterial({map:back.t,transparent:true,toneMapped:false}),0,2.25,.16,slatW,false);
// reception desk
const desk=new THREE.Group();desk.position.set(0,0,-5);scene.add(desk);
rbox(3.8,1.02,.82,.38,mWhite,0,.51,0,desk);
rbox(3.95,.05,.98,.42,mOak,0,1.045,0,desk);
rbox(3.82,.06,.84,.38,M('#3D6BFF',{emissive:'#3D6BFF',emissiveIntensity:.6}),0,.05,0,desk);
const deskTex=canvasTex(1024,280);
add(new THREE.PlaneGeometry(1.9,.52),new THREE.MeshStandardMaterial({map:deskTex.t,emissive:'#ffffff',emissiveMap:deskTex.t,emissiveIntensity:.25,roughness:.4}),0,.62,.432,desk,false);
B(.56,.34,.03,mNavy,-.9,1.33,-.2,desk);B(.04,.22,.04,mDarkMetal,-.9,1.16,-.2,desk);
add(new THREE.PlaneGeometry(.52,.3),new THREE.MeshBasicMaterial({color:'#8DB4FF'}),-.9,1.33,-.217,desk,false).rotation.y=PI;
add(new THREE.CylinderGeometry(.09,.07,.18,16),M('#ffffff'),.9,1.16,.1,desk);
// plants
function plant(x,z,s=1){add(new THREE.CylinderGeometry(.24*s,.18*s,.55*s,20),M('#e9e6df',{roughness:.6}),x,.275*s,z);for(let i=0;i<14;i++){const l=add(new THREE.SphereGeometry(.16*s,10,6),M(i%3?'#3f7f58':'#56996d',{roughness:.8}),x+(rnd()-.5)*.5*s,(.7+rnd()*.9)*s,z+(rnd()-.5)*.5*s);l.scale.set(1,.35,2.2);l.rotation.set(rnd()*2,rnd()*6,rnd()*.8)}}
plant(-9.5,-.8);plant(9.5,-.8);plant(-2.9,-6.9,.9);plant(2.9,-6.9,.9);plant(9.5,-15.3);plant(-3,-15.4,.8);
// lounge
const lounge=new THREE.Group();lounge.position.set(-6.6,0,-1.6);scene.add(lounge);
rbox(2.8,.24,.9,.12,mFabric,0,.34,0,lounge);rbox(2.8,.5,.22,.1,mFabric,0,.62,-.36,lounge);rbox(.2,.38,.9,.08,mFabric,-1.4,.5,0,lounge);rbox(.2,.38,.9,.08,mFabric,1.4,.5,0,lounge);
[-1.2,1.2].forEach(x=>B(.05,.22,.05,mDarkMetal,x,.11,.3,lounge));
add(new THREE.CylinderGeometry(.5,.5,.04,32),mOak,0,.42,1.1,lounge);add(new THREE.CylinderGeometry(.04,.04,.4,10),mDarkMetal,0,.2,1.1,lounge);
const rug=add(new THREE.PlaneGeometry(3.6,2.6),M('#c9cfdb',{roughness:1}),-6.6,.025,-1.2);rug.rotation.x=-PI/2;rug.castShadow=false;
// modern furnishing
{const blk=M('#1a1d24',{metalness:.6,roughness:.35}),brass=M('#c9a46a',{metalness:.9,roughness:.25}),boucle=M('#ece8e0',{roughness:1}),leather=M('#7a4b2e',{roughness:.55});
 // pendant lights over reception
 [-1.2,0,1.2].forEach(x=>{add(new THREE.CylinderGeometry(.006,.006,.9,6),blk,x,3.15,-5,scene,false);const sh=add(new THREE.SphereGeometry(.22,24,12,0,PI*2,0,PI/2),M('#111318',{metalness:.5,roughness:.3,side:THREE.DoubleSide}),x,2.7,-5,scene,false);add(new THREE.SphereGeometry(.09,16,10),new THREE.MeshBasicMaterial({color:'#fff3d6'}),x,2.66,-5,scene,false);const pl=new THREE.PointLight('#ffe9c4',3,4,2);pl.position.set(x,2.5,-5);scene.add(pl)});
 // lounge armchairs (boucle) + side table + arc floor lamp
 const arm=(x,z,ry)=>{const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;scene.add(g);rbox(.8,.36,.78,.3,boucle,0,.3,0,g);rbox(.8,.42,.24,.12,boucle,0,.62,-.3,g);[-.38,.38].forEach(sx=>rbox(.14,.3,.7,.07,boucle,sx,.52,0,g));[[-.3,-.28],[.3,-.28],[-.3,.28],[.3,.28]].forEach(([a,b])=>add(new THREE.CylinderGeometry(.02,.015,.12,8),brass,a,.06,b,g));return g};
 arm(-8.4,-.2,PI*.75);arm(-4.8,-.2,-PI*.75);
 add(new THREE.CylinderGeometry(.24,.24,.03,28),M('#20242c',{roughness:.2,metalness:.3}),-8.6,.55,-1.4);add(new THREE.CylinderGeometry(.03,.03,.54,10),brass,-8.6,.27,-1.4);
 add(new THREE.CylinderGeometry(.03,.05,2,10),blk,-9.5,1,-2.4);const arc=add(new THREE.TorusGeometry(.9,.018,8,40,PI*.6),blk,-8.9,1.95,-2.4,scene,false);arc.rotation.z=PI*.25;add(new THREE.SphereGeometry(.2,20,10,0,PI*2,0,PI/2),M('#e9e3d6',{side:THREE.DoubleSide}),-8.05,2.15,-2.4,scene,false);
 // coffee bar with stools (right front)
 const bar=new THREE.Group();bar.position.set(6.8,0,-1.6);scene.add(bar);rbox(2.6,1.0,.62,.05,M('#2a2f3a',{roughness:.4}),0,.5,0,bar);rbox(2.8,.05,.75,.04,M('#f4f2ee',{roughness:.15}),0,1.03,0,bar);
 for(let i=0;i<34;i++)B(.03,.94,.02,mOak,-1.27+i*.077,.48,.32,bar);
 B(.4,.42,.36,M('#b8bec9',{metalness:.8,roughness:.25}),-.8,1.27,-.1,bar);add(new THREE.CylinderGeometry(.05,.05,.12,12),M('#ffffff'),.2,1.11,-.05,bar);add(new THREE.CylinderGeometry(.05,.05,.12,12),M('#ffffff'),.4,1.11,-.12,bar);
 [-.8,0,.8].forEach(x=>{add(new THREE.CylinderGeometry(.19,.19,.06,24),leather,x,.78,.62,bar);add(new THREE.CylinderGeometry(.025,.025,.74,8),blk,x,.4,.62,bar);add(new THREE.TorusGeometry(.17,.012,6,24),blk,x,.28,.62,bar,false).rotation.x=PI/2;add(new THREE.CylinderGeometry(.18,.2,.02,24),blk,x,.01,.62,bar)});
 // shelving with decor on the back wall near dev area
 const sh=new THREE.Group();sh.position.set(-1.6,0,-15.85);scene.add(sh);
 [0,.75,1.5,2.25,3].forEach(y=>B(2.6,.04,.4,mOak,0,y+.1,0,sh));[-1.3,-.43,.43,1.3].forEach(x=>B(.04,3.04,.4,blk,x,1.62,0,sh));
 for(let i=0;i<14;i++){const y=[.12,.87,1.62,2.37][i%4],x=-1.1+(i*0.61)%2.2;if(i%3===0)add(new THREE.SphereGeometry(.09,14,10),M(['#e9e3d6','#3D6BFF','#c46a45'][i%3]),x,y+.09,0,sh);else B(.05+rnd()*.06,.22+rnd()*.12,.26,M(['#1c2235','#8DB4FF','#e9ecf2','#2a4590'][i%4]),x,y+.14,0,sh)}
 // big rug in reception
 const rug2=add(new THREE.CircleGeometry(2.6,48),M('#d9d4ca',{roughness:1}),0,.024,-3.2);rug2.rotation.x=-PI/2;rug2.castShadow=false;
 // wall art
 const art=canvasTex(512,640),ax=art.x;const ag=ax.createLinearGradient(0,0,512,640);ag.addColorStop(0,'#0A1430');ag.addColorStop(1,'#2753E8');ax.fillStyle=ag;ax.fillRect(0,0,512,640);ax.strokeStyle='rgba(141,180,255,.6)';ax.lineWidth=6;for(let i=0;i<7;i++){ax.beginPath();ax.arc(256,640,80+i*60,PI,0);ax.stroke()}art.t.needsUpdate=true;
 [[-10.18,1.9,-11],[10.18,1.9,-11.8]].forEach(([x,y,z],i)=>{const f=add(new THREE.PlaneGeometry(1.2,1.5),new THREE.MeshStandardMaterial({map:art.t,roughness:.6}),x,y,z,scene,false);f.rotation.y=i?-PI/2:PI/2;B(.04,1.58,1.28,blk,x+(i?.03:-.03),y,z).castShadow=false});
}
// wall screens
function screen(w,h,x,z,ry,y=1.85){const t=canvasTex(900,Math.round(900*h/w));const g=new THREE.Group();g.position.set(x,y,z);g.rotation.y=ry;scene.add(g);rbox(w+.08,.05,h+.08,.02,M('#111522',{roughness:.3,metalness:.4}),0,0,-.03,g).rotation.x=PI/2;add(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({map:t.t,toneMapped:false}),0,0,.03,g,false);return t}
const prodScr=PROD?[-8.9,-6.7,-4.5,-2.3].map(z=>screen(1.9,1.2,10.17,z,-PI/2)):[]; // "Tayyor mahsulotlar" devori
const projScr=[-2.6,-5.3,-8].map(z=>screen(2.3,1.42,-10.17,z,PI/2));
// meeting room (glass)
const meet=new THREE.Group();meet.position.set(-6.7,0,-13.3);scene.add(meet);
add(new THREE.PlaneGeometry(6.4,3.6),glass,0,1.8,2.7,meet,false);
add(new THREE.PlaneGeometry(5.4,3.6),glass,3.2,1.8,0,meet,false).rotation.y=PI/2;
B(6.4,.05,.06,frameM,0,3.57,2.7,meet);B(.06,3.6,.06,frameM,3.2,1.8,2.7,meet);B(.05,.05,5.4,frameM,3.2,3.57,0,meet);
add(new THREE.PlaneGeometry(6.4,.5),M('#ffffff',{transparent:true,opacity:.55}),0,1.2,2.71,meet,false);
rbox(3.4,.06,1.3,.5,mOak,0,.76,0,meet);B(.12,.72,.8,mDarkMetal,-1,.37,0,meet);B(.12,.72,.8,mDarkMetal,1,.37,0,meet);
const mtv=canvasTex(800,450);
add(new THREE.PlaneGeometry(2.2,1.24),new THREE.MeshBasicMaterial({map:mtv.t,toneMapped:false}),0,1.8,-2.66,meet,false);
B(2.28,1.32,.05,M('#111522'),0,1.8,-2.7,meet);
function chair(parent,x,z,ry,col='#1c2235'){const c=new THREE.Group();c.position.set(x,0,z);c.rotation.y=ry;parent.add(c);rbox(.5,.08,.48,.06,M(col,{roughness:.9}),0,.47,0,c);rbox(.46,.55,.06,.05,M(col,{roughness:.9}),0,.82,-.24,c);add(new THREE.CylinderGeometry(.03,.03,.4,8),mDarkMetal,0,.25,0,c);for(let k=0;k<5;k++){const l=B(.04,.03,.3,mDarkMetal,0,.05,0,c);l.rotation.y=k*PI*2/5;l.translateZ(.15)}return c}
[[-1.1,.95,PI],[0,.95,PI],[1.1,.95,PI],[-1.1,-.95,0],[0,-.95,0],[1.1,-.95,0]].forEach(([x,z,r])=>chair(meet,x,z,r,'#2a4590'));
// development team area
const dev=new THREE.Group();dev.position.set(5.6,0,-12);scene.add(dev);
function codeTex(sv){const t=canvasTex(320,190),x=t.x;x.fillStyle='#0d1530';x.fillRect(0,0,320,190);const cols=['#8DB4FF','#c792ea','#82d9a8','#ffcb6b','#e6edff'];let y=16;for(let i=0;i<13;i++){let xx=12+((i*7+sv)%4)*14;const n=1+((i+sv)%4);for(let k=0;k<n;k++){const w=20+((i*13+k*31+sv*7)%60);x.fillStyle=cols[(i+k+sv)%5];x.fillRect(xx,y,w,6);xx+=w+8}y+=13}t.t.needsUpdate=true;return t.t}
const seats=[];
[[-1.9,0],[0,1],[1.9,2]].forEach(([dx,k])=>[-1,1].forEach((side,j)=>{
 const ws=new THREE.Group();ws.position.set(dx,0,side*.75);ws.rotation.y=side>0?PI:0;dev.add(ws);
 B(1.6,.04,.75,mOak,0,.74,0,ws);[-.75,.75].forEach(x=>B(.04,.72,.65,mWhite,x,.36,0,ws));
 B(1.6,.4,.03,M('#c9cfdb',{roughness:1}),0,.95,-.38,ws);
 [-.3,.3].forEach((mx,mi)=>{const g=new THREE.Group();g.position.set(mx,1.08,-.2);g.rotation.y=mx>0?-.2:.2;ws.add(g);B(.56,.33,.025,M('#151a26'),0,0,0,g);add(new THREE.PlaneGeometry(.52,.29),new THREE.MeshBasicMaterial({map:codeTex(k*4+j*2+mi),toneMapped:false}),0,0,.014,g,false);B(.04,.2,.04,mDarkMetal,0,-.25,-.02,g)});
 B(.42,.015,.14,M('#e7eaf0'),0,.765,.08,ws);
 chair(ws,0,.62,PI);seats.push(ws);
}));
B(.05,1.2,4.6,M('#c9cfdb',{roughness:1}),-2.9,.6,0,dev);

// ---------- people ----------
const skinTones=['#e8bd9b','#d9a582','#c48b67','#b77b58'];
const people=[];
function person(o){
 const g=new THREE.Group(),mS=M(o.top,{roughness:.85}),mP=M(o.pants,{roughness:.8}),mK=M(o.skin,{roughness:.6}),mH=M(o.hair,{roughness:.7}),mJ=o.jacket?M(o.jacket,{roughness:.75}):mS;
 const limb=(r,l,mat,parent,y)=>{const p=new THREE.Group();p.position.y=y;parent.add(p);add(new THREE.CapsuleGeometry(r,l,4,10),mat,0,-l/2-r*.3,0,p);return p};
 const hips=new THREE.Group();hips.position.y=.94;g.add(hips);
 const legs=[-1,1].map(s=>{const th=limb(.08,.36,mP,hips,0);th.position.x=s*.1;const kn=limb(.066,.36,mP,th,-.46);{const sm=M(o.shoes||'#14161c',{roughness:.35,metalness:.1});const sh=add(new THREE.CapsuleGeometry(.055,.16,4,10),sm,0,-.475,.055,kn);sh.rotation.x=PI/2;sh.scale.set(1.05,1,.75);B(.11,.02,.26,M('#0a0a0b'),0,-.515,.05,kn)}return {th,kn}});
 add(new THREE.CapsuleGeometry(.155,.1,4,12),mP,0,.03,0,hips).scale.set(1.02,1,.72);
 const torso=add(new THREE.CapsuleGeometry(.19,.34,6,14),mS,0,1.25,0,g);torso.scale.set(1.05,1,.62);
 {const shl=add(new THREE.CapsuleGeometry(.07,.3,6,12),mJ,0,1.425,0,g);shl.rotation.z=PI/2;shl.scale.set(1,1,.9)}
 {const hem=add(new THREE.CapsuleGeometry(.175,.12,6,14),mS,0,1.05,0,g);hem.scale.set(1.08,1,.68)}
 if(o.jacket){add(new THREE.CapsuleGeometry(.2,.32,6,14),mJ,0,1.23,-.005,g).scale.set(1.08,1,.64);
  const shirtV=new THREE.Shape();shirtV.moveTo(-.075,.2);shirtV.lineTo(.075,.2);shirtV.lineTo(0,-.12);shirtV.closePath();add(new THREE.ShapeGeometry(shirtV),mS,0,1.3,.128,g,false);
  const tieM=M(o.tie||'#3D6BFF',{roughness:.45});const ts=new THREE.Shape();ts.moveTo(-.016,.17);ts.lineTo(.016,.17);ts.lineTo(.026,-.08);ts.lineTo(0,-.11);ts.lineTo(-.026,-.08);ts.closePath();add(new THREE.ShapeGeometry(ts),tieM,0,1.3,.131,g,false);B(.034,.03,.02,tieM,0,1.475,.128,g);
  [-1,1].forEach(sd=>{const lp=B(.05,.26,.012,mJ,sd*.06,1.36,.132,g);lp.rotation.z=sd*.32});
  [1.2,1.11].forEach(y=>add(new THREE.SphereGeometry(.009,8,6),M('#0b0b0d'),0,y,.133,g,false));
  B(.07,.012,.01,mS,-.1,1.4,.128,g)}
 add(new THREE.CylinderGeometry(.05,.055,.1,12),mK,0,1.56,0,g);
 if(!o.jacket){const rib=add(new THREE.TorusGeometry(.06,.014,8,24),M(o.top,{roughness:.95}),0,1.505,.005,g,false);rib.rotation.x=PI/2;rib.scale.set(1.1,1,1)}
 add(new THREE.SphereGeometry(.115,28,20),mK,0,1.7,0,g).scale.set(.9,1.1,.98);
 add(new THREE.SphereGeometry(.075,20,14),mK,0,1.632,.008,g).scale.set(.95,.85,.9);
 [-1,1].forEach(sd=>add(new THREE.SphereGeometry(.026,10,8),mK,sd*.104,1.695,-.005,g).scale.set(.45,1,.75));
 add(new THREE.BoxGeometry(.045,.008,.01),M('#b5675c',{roughness:.5}),0,1.632,.099,g,false);
 add(new THREE.SphereGeometry(.123,28,14,0,PI*2,0,PI*.36),mH,0,1.722,-.008,g).scale.set(.95,1.05,1.05);
 if(o.long){add(new THREE.CapsuleGeometry(.11,.26,4,12),mH,0,1.56,-.055,g).scale.set(1.18,1,.6);[-1,1].forEach(sd=>add(new THREE.CapsuleGeometry(.035,.2,4,8),mH,sd*.098,1.6,.0,g).scale.set(1,1,1.2))}

 {const bk=add(new THREE.SphereGeometry(.122,24,14,PI*1.05,PI*.9,PI*.2,PI*.45),mH,0,1.705,-.004,g);bk.scale.set(.95,1.1,1.03)}
 const eyeM=new THREE.MeshBasicMaterial({color:'#2a1d14'}),scl=new THREE.MeshBasicMaterial({color:'#f4f1ec'});[-.038,.038].forEach(x=>{add(new THREE.SphereGeometry(.014,10,8),scl,x,1.712,.111,g,false).scale.set(1.3,.75,.5);add(new THREE.SphereGeometry(.008,8,6),eyeM,x,1.712,.118,g,false);const br=B(.036,.009,.012,mH,x,1.744,.109,g);br.rotation.z=x>0?-.12:.12});
 add(new THREE.ConeGeometry(.014,.04,8),mK,0,1.69,.11,g,false).rotation.x=PI/2;
 const arms=[-1,1].map(s=>{const sh=new THREE.Group();sh.position.set(s*.25,1.46,0);g.add(sh);const up=limb(.052,.24,mJ,sh,0);const el=limb(.045,.22,mJ,up,-.31);{const hd=add(new THREE.SphereGeometry(.045,12,10),mK,0,-.31,.005,el);hd.scale.set(.75,1.35,.55);add(new THREE.CapsuleGeometry(.012,.03,4,6),mK,s*-.03,-.29,.02,el).rotation.z=s*.5;if(o.jacket)add(new THREE.CylinderGeometry(.048,.048,.025,12),mS,0,-.255,0,el)}up.rotation.z=s*.06;return {up,el}});
 scene.add(g);
 const p={g,legs,arms,walk:0,phase:0,wave:0,sit:false,type:false,t:rnd()*9};people.push(p);return p;
}
function sitAt(p,parent,x,z,ry,typing){parent.add(p.g);p.g.position.set(x,-.44,z);p.g.rotation.y=ry;p.sit=true;p.type=typing}
const host=person({top:'#24407f',pants:'#2b3140',skin:skinTones[1],hair:'#1d1612',shoes:'#f2f2f0'});
function photoPerson(p,front,back,label,h=.62,ar=472/589){const tl=new THREE.TextureLoader();const ft=tl.load(front),bt=back?tl.load(back):null;[ft,bt].forEach(t=>t&&(t.colorSpace=THREE.SRGBColorSpace));
 p.g.children.forEach(c=>{if(c.type==='Mesh'||(c.type==='Group'&&c.position.y>1.2))c.visible=false});
 const jm=M('#15171c',{roughness:.75});add(new THREE.CapsuleGeometry(.19,.16,6,14),jm,0,1.1,0,p.g).scale.set(1.15,1,.65);
 const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:ft,color:'#f2f2f2'}));sp.center.set(.5,0);sp.scale.set(h*ar,h,1);sp.position.y=1.82-h;p.g.add(sp);
 if(label){const lt=canvasTex(320,90),x=lt.x;x.fillStyle='rgba(10,20,48,.88)';rr(x,4,8,312,74,37);x.fill();x.strokeStyle='#3D6BFF';x.lineWidth=4;rr(x,4,8,312,74,37);x.stroke();x.fillStyle='#ffffff';x.font='700 40px Onest, sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillText(label,160,46);lt.t.needsUpdate=true;
 const ls=new THREE.Sprite(new THREE.SpriteMaterial({map:lt.t,depthTest:false}));ls.scale.set(.56,.16,1);ls.position.y=2.06;ls.renderOrder=5;p.g.add(ls)}
 p.photo={sp,ft,bt};}
{const lt=canvasTex(320,90),x=lt.x;x.fillStyle='rgba(10,20,48,.88)';rr(x,4,8,312,74,37);x.fill();x.strokeStyle='#3D6BFF';x.lineWidth=4;rr(x,4,8,312,74,37);x.stroke();x.fillStyle='#ffffff';x.font='700 40px Onest, sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillText('Manager',160,46);lt.t.needsUpdate=true;
 const ls=new THREE.Sprite(new THREE.SpriteMaterial({map:lt.t,depthTest:false}));ls.scale.set(.56,.16,1);ls.position.y=2.06;ls.renderOrder=5;host.g.add(ls);document.fonts&&document.fonts.ready.then(()=>{x.clearRect(0,0,320,90);x.fillStyle='rgba(10,20,48,.88)';rr(x,4,8,312,74,37);x.fill();x.stroke();x.fillStyle='#ffffff';x.fillText('Manager',160,46);lt.t.needsUpdate=true})}
const recep=person({top:'#8DB4FF',pants:'#1c2235',skin:skinTones[0],hair:'#3b2a1f',long:true});
recep.g.position.set(.7,0,-5.75);
const devs=[['#3D6BFF','#2a2f3d',2,'#1d1714'],['#e9ecf2','#3a4152',0,'#4a3424'],['#1c2235','#2a2f3d',3,'#121212'],['#6b7fa8','#232837',1,'#2b1f18',1],['#f2f4f8','#1f2433',2,'#3d2b20'],['#2a4590','#2a2f3d',0,'#191512',1]];
seats.forEach((ws,i)=>{const d=devs[i];sitAt(person({top:d[0],pants:d[1],skin:skinTones[d[2]],hair:d[3],long:!!d[4]}),ws,0,.55,PI,true)});
[[-1.1,.87,PI],[1.1,-.87,0]].forEach(([x,z,r],i)=>sitAt(person({top:i?'#e9ecf2':'#1c2235',jacket:null,pants:'#2a2f3d',skin:skinTones[i?3:1],hair:i?'#2b1f18':'#141414',long:!!i}),meet,x,z,r,false));

// ---------- language-dependent textures ----------
function drawLogo(x,w,h,bg,scale=.72){if(bg){x.fillStyle=bg;x.fillRect(0,0,w,h)}else x.clearRect(0,0,w,h);if(logo){const lw=w*scale,lh=lw*325/951;x.drawImage(logo,(w-lw)/2,(h-lh)/2,lw,lh)}}
const PIMG={};function projImg(i){const m=((SX.media||{}).projects||[])[i];if(!m||!m.img)return null;if(PIMG[i]===undefined){PIMG[i]=null;const im=new Image();im.onload=()=>{PIMG[i]=im;redraw()};im.src=m.img}return PIMG[i]}
function redraw(){
 const V=L(),W=T[lng()];
 drawLogo(sign.x,1024,330,'#0A1430');sign.t.needsUpdate=true;
 {const x=deskTex.x;x.fillStyle='#0A1430';x.fillRect(0,0,1024,280);if(logo){const lw=520,lh=lw*325/951;x.drawImage(logo,(1024-lw)/2,26,lw,lh)}x.fillStyle='#8DB4FF';x.font='600 46px Onest, sans-serif';x.textAlign='center';x.fillText('saidex.uz',512,250);deskTex.t.needsUpdate=true}
 {const x=back.x;x.clearRect(0,0,1024,360);if(logo){const lw=760,lh=lw*325/951;x.shadowColor='rgba(141,180,255,.9)';x.shadowBlur=24;x.drawImage(logo,(1024-lw)/2,6,lw,lh);x.shadowBlur=0}x.fillStyle='#dbe5ff';x.font='500 44px Onest, sans-serif';x.textAlign='center';x.fillText(V.visit.sign,512,330);back.t.needsUpdate=true}
 drawLogo(mtv.x,800,450,'#0A1430',.5);mtv.t.needsUpdate=true;
 prodScr.forEach((s,i)=>{const it=W.prod.items[i];if(!it){drawLogo(s.x,s.c.width,s.c.height,'#0A1430',.5);s.t.needsUpdate=true;return}const x=s.x,w=s.c.width,h=s.c.height;x.fillStyle='#13285c';x.fillRect(0,0,w,h);x.fillStyle='#1f3b7a';rr(x,w*.6,36,w*.34,h-72,16);x.fill();x.fillStyle='rgba(141,180,255,.35)';for(let k=0;k<5;k++){rr(x,w*.63,64+k*52,w*.28*(k%2?.6:1),26,8);x.fill()}x.fillStyle='#3D6BFF';rr(x,w*.63,64+5*52,w*.16,30,8);x.fill();
  x.textAlign='left';x.fillStyle='#ffffff';x.font='700 52px Onest, sans-serif';x.fillText(it[0],40,96);x.fillStyle='#b0c0e6';x.font='400 27px Onest, sans-serif';let y=wrapText(x,it[1],40,150,w*.52,36);x.fillStyle='#8DB4FF';x.font='500 25px Onest, sans-serif';it[2].forEach(f=>{y+=40;x.fillText('•  '+f,40,y)});s.t.needsUpdate=true});
 projScr.forEach((s,i)=>{const it=W.work.items[i];if(!it){drawLogo(s.x,s.c.width,s.c.height,'#0A1430',.5);s.t.needsUpdate=true;return}const x=s.x,w=s.c.width,h=s.c.height;x.fillStyle='#f5f7fc';x.fillRect(0,0,w,h);x.fillStyle='#0A1430';x.fillRect(0,0,w,46);x.fillStyle='#3D6BFF';[0,1,2].forEach(k=>{x.beginPath();x.arc(26+k*22,23,6,0,7);x.fill()});
  x.fillStyle='#e6edff';rr(x,w*.58,80,w*.36,h-120,14);x.fill();const pim=projImg(i,s);if(pim){x.save();rr(x,w*.58,80,w*.36,h-120,14);x.clip();const r=Math.max(w*.36/pim.width,(h-120)/pim.height),iw=pim.width*r,ih=pim.height*r;x.drawImage(pim,w*.58+(w*.36-iw)/2,80+(h-120-ih)/2,iw,ih);x.restore()}else{x.fillStyle='#3D6BFF';rr(x,w*.62,110,w*.28,24,8);x.fill();x.fillStyle='#cbd8fb';for(let k=0;k<4;k++){rr(x,w*.62,150+k*44,w*.28*(k%2?.7:1),22,7);x.fill()}}
  x.textAlign='left';x.fillStyle='#2753E8';x.font='600 28px Onest, sans-serif';x.fillText(it[0],40,110);x.fillStyle='#0f1d40';x.font='700 42px Onest, sans-serif';const y=wrapText(x,it[1],40,166,w*.5,50);x.fillStyle='#4b5a80';x.font='400 25px Onest, sans-serif';wrapText(x,it[2],40,y+46,w*.5,33);s.t.needsUpdate=true});
}
redraw();document.fonts&&document.fonts.ready.then(redraw);
addEventListener('saidex:lang',()=>{redraw();if(cur.say)showSay(...cur.say)});

// ---------- animation system ----------
let tweens=[],token=0;
const ease=k=>k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2;
const S=s=>reduce?Math.min(s,.25):s;
function tween(dur,fn){return new Promise(res=>{tweens.push({t:0,d:Math.max(.001,S(dur)),fn,res})})}
const wait=s=>tween(s,()=>{});
const look=new THREE.Vector3(0,3,0);let bob=0;
function moveCam(p,l,dur,walking){const p0=camera.position.clone(),l0=look.clone(),Pv=new THREE.Vector3(...p),Lk=new THREE.Vector3(...l);return tween(dur,k=>{const e=ease(k);camera.position.lerpVectors(p0,Pv,e);look.lerpVectors(l0,Lk,e);bob=walking&&k<1?Math.sin(k*dur*8.5)*.03:0})}
function face(ch,x,z){ch.g.rotation.y=Math.atan2(x-ch.g.position.x,z-ch.g.position.z)}
function moveChar(ch,x,z,dur){face(ch,x,z);const x0=ch.g.position.x,z0=ch.g.position.z;ch.walk=1;return tween(dur,k=>{ch.g.position.x=x0+(x-x0)*k;ch.g.position.z=z0+(z-z0)*k;if(k>=1)ch.walk=0})}
function door(open,dur){const a=doorL.position.x,b=open?-2.05:-.69;return tween(dur,k=>{const e=ease(k);doorL.position.x=a+(b-a)*e;doorR.position.x=-doorL.position.x})}

// ---------- dialogue ----------
const say=$('say'),sayWho=$('sayWho'),sayText=$('sayText'),opts=$('opts');
const cur={say:null};
function showSay(who,key,menu){cur.say=[who,key,menu];const V=L().visit;sayWho.textContent=V[who];say.classList.toggle('host',who==='host');sayText.textContent=V[key];opts.innerHTML='';(menu||[]).forEach(([lab,fn,main])=>{const b=document.createElement('button');b.type='button';b.textContent=typeof lab==='number'?V.menu[lab]:V[lab];if(main)b.className='main';b.addEventListener('click',fn);opts.appendChild(b)});say.classList.add('on')}
function hideSay(){cur.say=null;say.classList.remove('on')}
const readTime=key=>S(Math.max(2.4,L().visit[key].length*.045));

// ---------- tour ----------
let mode='idle',idleT=0;
const RECEPTION=[[-.35,1.62,-1.5],[.5,1.3,-5]];
function reset(){tweens=[];doorL.position.x=-.69;doorR.position.x=.69;host.g.position.set(0,0,-3.2);host.g.rotation.y=0;host.walk=0;host.wave=0;recep.g.rotation.y=0;hideSay()}
function atReception(){host.g.position.set(1.5,0,-3.9);face(host,-.35,-1.5);host.walk=0;doorL.position.x=-2.05;doorR.position.x=2.05}
function menu(){showSay('host',PROD?'d3':'d3np',[...(PROD?[[0,()=>go('prod')]]:[]),...(SX.hasProjects?[[1,()=>go('proj')]]:[]),[2,()=>go('dev')],[3,()=>go('cons')],[4,close]])}
const VIEWS={prod:[[3.6,1.65,-5.6],[10.2,1.75,-5.6],'sProd',[10,-5.6]],proj:[[-4.4,1.65,-5.3],[-10.2,1.75,-5.3],'sProj',[-10,-5.3]],dev:[[8.6,2.1,-7.8],[5,.9,-12.4],'sDev',[5.6,-12]],cons:[[-4.7,1.62,-8.3],[-6.9,1.1,-13.4],'sCons',[-6.7,-13.3]]};
async function go(where){
 const my=++token;tweens=[];hideSay();
 const backOpt=['back',async()=>{const m=++token;tweens=[];hideSay();face(host,-.35,-1.5);await moveCam(...RECEPTION,2,true);if(m===token)menu()}];
 const V=VIEWS[where];
 face(host,V[3][0],V[3][1]);
 if(camera.position.z<-2.5){await moveCam(RECEPTION[0],V[1],1.6,true);if(my!==token)return}
 await moveCam(V[0],V[1],2.4,true);if(my!==token)return;
 if(where==='cons')showSay('host','sCons',[['consBtn',()=>{close();document.getElementById('aloqa').scrollIntoView()},1],backOpt]);
 else showSay('host',V[2],[backOpt,[3,()=>go('cons')]]);
}
async function tour(){
 const my=++token;reset();
 camera.position.set(1.2,1.65,24);look.set(0,1.8,0);
 const hostIn=wait(1.4).then(()=>my===token&&moveChar(host,0,-1,2.6));
 await moveCam([0,1.65,4.2],[0,1.7,0],5,true);if(my!==token)return;
 await hostIn;if(my!==token)return;
 host.wave=1;await door(true,1.1);if(my!==token)return;
 showSay('host','d1');await wait(readTime('d1'));if(my!==token)return;
 host.wave=0;
 hideSay();
 const hm=moveChar(host,1.5,-3.9,3);
 await wait(.5);if(my!==token)return;
 await moveCam([0,1.65,1],[0,1.55,-3],1.8,true);if(my!==token)return;
 await moveCam(...RECEPTION,2,true);if(my!==token)return;
 await hm;face(host,-.35,-1.5);
 recep.wave=1;setTimeout(()=>recep.wave=0,1600);
 menu();
}
function skip(){++token;tweens=[];atReception();camera.position.set(...RECEPTION[0]);look.set(...RECEPTION[1]);bob=0;menu()}
function open(){if(mode==='tour')return;mode='tour';box.classList.add('full');document.body.style.overflow='hidden';fit();tour();$('closeBtn').focus({preventScroll:true})}
function close(){++token;tweens=[];mode='idle';box.classList.remove('full');document.body.style.overflow='';hideSay();reset();idleT=0;fit()}
$('playBtn').addEventListener('click',open);
$('visitBtn').addEventListener('click',open);
$('heroVisit').addEventListener('click',()=>{document.getElementById('tashrif').scrollIntoView();open()});
$('skipBtn').addEventListener('click',skip);
$('closeBtn').addEventListener('click',close);
addEventListener('keydown',e=>{if(e.key==='Escape'&&mode==='tour')close()});

// ---------- loop ----------
function fit(){const w=box.clientWidth,h=box.clientHeight;if(!w||!h)return;renderer.setSize(w,h,false);camera.aspect=w/h;camera.fov=w/h<1?72:55;camera.updateProjectionMatrix()}
const ro=new ResizeObserver(fit);ro.observe(box);
let visible=true;const io=new IntersectionObserver(es=>{visible=es[0].isIntersecting});io.observe(box);
reset();
function pose(p,dt){
 p.t+=dt;
 const [l,r]=p.legs,[al,ar]=p.arms;
 if(p.sit){l.th.rotation.x=r.th.rotation.x=-PI/2+.08;l.kn.rotation.x=r.kn.rotation.x=PI/2-.1;
  if(p.type){const j=Math.sin(p.t*14)*.04;al.up.rotation.x=-.45+j;ar.up.rotation.x=-.45-j;al.el.rotation.x=ar.el.rotation.x=-1.05}else{al.up.rotation.x=ar.up.rotation.x=-.35;al.el.rotation.x=ar.el.rotation.x=-1.2}
  return}
 if(p.walk)p.phase+=dt*7.5;else p.phase*=.85;
 const s=Math.sin(p.phase)*(p.walk?.5:0);
 l.th.rotation.x=-s;r.th.rotation.x=s;
 l.kn.rotation.x=p.walk?Math.max(0,Math.sin(p.phase+1.2))*.7:0;r.kn.rotation.x=p.walk?Math.max(0,Math.sin(p.phase+1.2+PI))*.7:0;
 al.up.rotation.x=s*.7;al.el.rotation.x=-.15;
 if(p.wave){ar.up.rotation.x=-.2;ar.up.rotation.z=2.5;ar.el.rotation.x=-.4+Math.sin(p.t*9)*.3}else{ar.up.rotation.x=-s*.7;ar.up.rotation.z=.06;ar.el.rotation.x=-.15}
}
let last=performance.now();
function frame(now){
 requestAnimationFrame(frame);
 const dt=Math.min(.1,Math.max(0,(now-last)/1000));last=now;
 if(!visible&&mode!=='tour')return;
 for(const tw of tweens.slice()){tw.t+=dt;const k=Math.min(1,tw.t/tw.d);tw.fn(k);if(k>=1){tweens.splice(tweens.indexOf(tw),1);tw.res()}}
 people.forEach(p=>pose(p,dt));
 people.forEach(p=>{if(!p.photo)return;const a=p.g.rotation.y,dx=camera.position.x-p.g.position.x,dz=camera.position.z-p.g.position.z;const front=Math.sin(a)*dx+Math.cos(a)*dz>=0;const want=front||!p.photo.bt?p.photo.ft:p.photo.bt;if(p.photo.sp.material.map!==want){p.photo.sp.material.map=want;p.photo.sp.material.needsUpdate=true}});
 {const ci=car.userData.img;if(ci){const wp=car.position;ci.rotation.y=Math.atan2(camera.position.x-wp.x,camera.position.z-wp.z)-car.rotation.y}}
 if(mode==='idle'){idleT+=reduce?0:dt*.1;camera.position.set(4+Math.sin(idleT)*8,3.2+Math.sin(idleT*.7)*.5,22+Math.cos(idleT)*2);look.set(-1.5,2.2,2)}
 camera.position.y+=bob;camera.lookAt(look);
 renderer.render(scene,camera);
 camera.position.y-=bob;
}
requestAnimationFrame(frame);
})();

// «شو بيساع هالدكّان؟» — مشهدان: الطاولة (الدكّان على الهاتف) والسوق. كل شيء دالة في الزمن t.
import * as THREE from './lib/three.module.min.js';
import {RoundedBoxGeometry} from './lib/RoundedBoxGeometry.js';
const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(1080,1920);document.getElementById('gl').appendChild(R.domElement);
R.toneMapping=THREE.ACESFilmicToneMapping;R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;
const cam=new THREE.PerspectiveCamera(34,1080/1920,.1,300);
const cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),pr=(t,a,d)=>cl((t-a)/d),sm=x=>x*x*(3-2*x),eo=x=>1-(1-x)**3,back=x=>{const c=1.8;x-=1;return 1+x*x*((c+1)*x+c)},lerp=(a,b,x)=>a+(b-a)*x;
function path(keys,t){if(t<=keys[0][0])return keys[0].slice(1);for(let i=1;i<keys.length;i++)if(t<=keys[i][0]){const a=keys[i-1],b=keys[i],x=sm((t-a[0])/(b[0]-a[0]));return a.slice(1).map((v,j)=>lerp(v,b[j+1],x))}return keys.at(-1).slice(1)}
let seed=5;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
function ctex(w,h,draw){const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');draw&&draw(g,w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;t.userData.g=g;return t}
const wood=ctex(1024,1024,(g,w,h)=>{g.fillStyle='#5a351b';g.fillRect(0,0,w,h);for(let i=0;i<900;i++){g.strokeStyle=`rgba(${rnd()>.5?'170,110,60':'30,14,4'},${.1+rnd()*.22})`;g.lineWidth=1+rnd()*3;const y=rnd()*h;g.beginPath();g.moveTo(0,y);for(let x=0;x<=w;x+=64)g.lineTo(x,y+Math.sin(x/190+y/70)*9);g.stroke()}for(let x=0;x<w;x+=256){g.fillStyle='#241206';g.fillRect(x,0,5,h)}});
const stone=ctex(512,512,(g,w,h)=>{g.fillStyle='#b9a385';g.fillRect(0,0,w,h);for(let r=0;r<8;r++)for(let c=-1;c<5;c++){const x=c*128+(r%2)*64,y=r*64;g.fillStyle=r%2?'#6a605c':'#c8b291';g.fillRect(x+3,y+3,122,58)}for(let i=0;i<6000;i++){g.fillStyle=`rgba(0,0,0,${rnd()*.18})`;g.fillRect(rnd()*w,rnd()*h,2,2)}});stone.wrapS=stone.wrapT=THREE.RepeatWrapping;
const M=(color,o={})=>new THREE.MeshStandardMaterial({color,roughness:.6,...o});
const stoneM=M('#fff',{map:stone,roughness:.85}),copper=M('#c98048',{metalness:.8,roughness:.34}),navy=M('#0A3156',{metalness:.5,roughness:.45}),woodM=M('#fff',{map:wood,roughness:.5}),cyan=M('#22D3EE',{emissive:'#22D3EE',emissiveIntensity:1.5}),white=M('#F8FAFC',{roughness:.7}),warm=M('#ffd28a',{emissive:'#ffb347',emissiveIntensity:1.6});
const add=(geo,mat,x,y,z,p)=>{const m=new THREE.Mesh(geo,mat);m.position.set(x,y,z);m.castShadow=m.receiveShadow=true;p.add(m);return m};
const box=(w,h,d,r=.06)=>new RoundedBoxGeometry(w,h,d,2,Math.min(r,w/2,h/2,d/2));
const group=(p,x=0,y=0,z=0)=>{const g=new THREE.Group();g.position.set(x,y,z);p.add(g);return g};
const loader=new THREE.TextureLoader(),jobs=[];
const load=src=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=no;i.src='../../output/dukkan/'+src});
// لوحة منتج: صورة من المتجر بإطار نحاسي (crop بوحدات 300)
function panel(p,src,w,x,y,z,crop){const g=group(p,x,y,z);add(box(w+.24,w+.24,.18,.1),copper,0,0,-.1,g);
 const mat=new THREE.MeshBasicMaterial({color:'#223',toneMapped:false});const m=new THREE.Mesh(new THREE.PlaneGeometry(w,w),mat);m.position.z=.01;g.add(m);
 jobs.push(load(src).then(i=>{const u=i.width/300,c=crop?crop.map(v=>v*u):[0,0,i.width,i.height];const t=ctex(600,600,(c2,W,H)=>{c2.fillStyle=src.startsWith('ai_')?(src.includes('Gemini')?'#e9f2ff':src.includes('Claude')?'#d97757':'#14a37f'):'#0a1230';c2.fillRect(0,0,W,H);const s=src.startsWith('ai_')?Math.min(W/c[2],H/c[3]):Math.max(W/c[2],H/c[3]);c2.drawImage(i,c[0],c[1],c[2],c[3],(W-c[2]*s)/2,(H-c[3]*s)/2,c[2]*s,c[3]*s)});mat.map=t;mat.color.set('#ffffff');mat.needsUpdate=true}));g.userData.mat=mat;return g}
// قوس حجري شامي
function arch(p,x,z,w=8.6,h=10.6,r=3.7){const s=new THREE.Shape();s.moveTo(-w/2,0);s.lineTo(w/2,0);s.lineTo(w/2,h);s.lineTo(-w/2,h);const o=new THREE.Path();o.moveTo(-r,.01);o.lineTo(-r,h-r-1.1);o.absarc(0,h-r-1.1,r,Math.PI,0,true);o.lineTo(r,.01);s.holes.push(o);
 const geo=new THREE.ExtrudeGeometry(s,{depth:.7,bevelEnabled:false,curveSegments:40});geo.attributes.uv.array.forEach((v,i,a)=>a[i]=v*.22);add(geo,stoneM,x,0,z,p);
 for(let i=0;i<=16;i++){const a=Math.PI*i/16,m=add(box(.5,.62,.3,.06),i%2?M('#6a605c'):M('#d8c3a1'),x+Math.cos(a)*(r+.28),h-r-1.1+Math.sin(a)*(r+.28),z+.75,p);m.rotation.z=a+Math.PI/2}
 add(box(w+.2,.28,.9),copper,x,h+.1,z+.35,p)}
const lantern=(p,x,y,z)=>{const g=group(p,x,y,z);add(new THREE.CylinderGeometry(.02,.02,2),copper,0,1.2,0,g);add(new THREE.ConeGeometry(.42,.36,8),copper,0,.36,0,g);add(new THREE.SphereGeometry(.3,20,16),warm,0,0,0,g);return g};
const sky=()=>{const s=new THREE.Scene();s.background=new THREE.Color('#061B33');s.fog=new THREE.Fog('#061B33',38,85);s.add(new THREE.HemisphereLight('#a8d4ff','#2a160a',.9));return s};
const sun=(s,c,i,x,y,z,sh)=>{const l=new THREE.DirectionalLight(c,i);l.position.set(x,y,z);if(sh){l.castShadow=true;l.shadow.mapSize.set(1536,1536);Object.assign(l.shadow.camera,{left:-12,right:12,top:14,bottom:-10});l.shadow.bias=-.0005}s.add(l);s.add(l.target);return l};

/* ——— الطاولة والهاتف والدكّان ——— */
const T=sky();
add(box(60,1,60,.1),woodM,0,-.9,0,T);
add(box(7.6,.45,12.6,.22),M('#1a1d24',{metalness:.8,roughness:.25}),0,-.18,1.2,T);
const glass=new THREE.MeshPhysicalMaterial({color:'#02040a',roughness:.07,metalness:.4,clearcoat:1});add(box(7.15,.06,12.1,.03),glass,0,.07,1.2,T);
const screen=ctex(1080,1830),scrMat=new THREE.MeshBasicMaterial({map:screen,transparent:true,opacity:0,toneMapped:false});
const scr=new THREE.Mesh(new THREE.PlaneGeometry(7.0,11.86),scrMat);scr.rotation.x=-Math.PI/2;scr.position.set(0,.115,1.2);T.add(scr);
const shop=group(T,0,.1,-.4),front=group(shop),sideL=group(shop,-2.4,0,0),sideR=group(shop,2.4,0,0),top=group(shop,0,4.55,0);
{const s=new THREE.Shape();s.moveTo(-2.5,0);s.lineTo(2.5,0);s.lineTo(2.5,4.4);s.lineTo(-2.5,4.4);const h=new THREE.Path();h.moveTo(-1.25,.02);h.lineTo(-1.25,2.1);h.absarc(0,2.1,1.25,Math.PI,0,true);h.lineTo(1.25,.02);s.holes.push(h);
 const g=new THREE.ExtrudeGeometry(s,{depth:.5,bevelEnabled:false,curveSegments:48});g.attributes.uv.array.forEach((v,i,a)=>a[i]=v*.38);add(g,stoneM,0,0,0,front)}
add(box(.4,4.4,2.6),stoneM,0,2.2,-1.2,sideL);add(box(.4,4.4,2.6),stoneM,0,2.2,-1.2,sideR);add(box(5.4,.35,3.4),copper,0,0,-1,top);
for(let i=0;i<=12;i++){const a=Math.PI*i/12,m=add(box(.34,.4,.22,.04),i%2?M('#6a605c'):M('#d8c3a1'),Math.cos(a)*1.45,2.1+Math.sin(a)*1.45,.55,front);m.rotation.z=a+Math.PI/2}
const shutter=group(front,0,3.4,0);
for(let i=0;i<17;i++){const y=.14+i*.2,half=y<2.1?1.24:Math.sqrt(Math.max(0,1.24**2-(y-2.1)**2));if(half>.1)add(box(half*2,.19,.12,.05),navy,0,y-3.4,.22,shutter)}
add(box(.5,.09,.1),copper,0,.5-3.4,.34,shutter);
const portal=ctex(256,384,(g,w,h)=>{const r=g.createRadialGradient(w/2,h*.62,10,w/2,h*.6,h*.6);r.addColorStop(0,'#d9fbff');r.addColorStop(.35,'#22D3EE');r.addColorStop(1,'#061B33');g.fillStyle=r;g.fillRect(0,0,w,h)});
const pm=new THREE.Mesh(new THREE.PlaneGeometry(2.6,3.5),new THREE.MeshBasicMaterial({map:portal,toneMapped:false}));pm.position.set(0,1.7,-.05);front.add(pm);
for(let i=0;i<10;i++){const m=add(box(.52,.06,1.15,.02),i%2?white:navy,-2.34+i*.52,3.98,.88,front);m.rotation.x=.34}
add(box(2.3,1.55,.16,.14),copper,0,.95,-.2,top);
{const p=new THREE.Mesh(new THREE.PlaneGeometry(2.1,1.38),new THREE.MeshBasicMaterial({color:'#0A3156',toneMapped:false}));p.position.set(0,.95,-.11);top.add(p);
 jobs.push(load('logo.png').then(i=>{p.material.map=ctex(640,420,(g,w,h)=>{g.fillStyle='#0A3156';g.fillRect(0,0,w,h);g.drawImage(i,115,5,410,410)});p.material.color.set('#fff');p.material.needsUpdate=true}))}
const lamps=[-2.05,2.05].map(x=>{add(new THREE.CylinderGeometry(.015,.015,.7),copper,x,3.25,.75,front);add(new THREE.SphereGeometry(.2,20,14),warm,x,2.75,.75,front);add(new THREE.ConeGeometry(.27,.22,8),copper,x,3,.75,front);const l=new THREE.PointLight('#ffb968',5,7,2);l.position.set(x,2.7,1.1);front.add(l);return l});
const jars=[-2.2,2.2].map(x=>add(new THREE.LatheGeometry([[0,0],[.28,0],[.4,.25],[.36,.55],[.16,.72],[.22,.86],[0,.86]].map(p=>new THREE.Vector2(...p)),32),copper,x,0,1.05,shop));
// الإصبع
const skin=M('#d9a07c',{roughness:.55}),finger=group(T),fg=group(finger);
add(new THREE.CapsuleGeometry(1.3,6,10,24),skin,0,-4.3,0,fg);const nail=add(new THREE.SphereGeometry(.85,32,22),M('#f6d3c6',{roughness:.18}),0,-1.2,-.98,fg);nail.scale.set(.95,1.45,.34);
for(const [y,r] of [[-3.3,1.3],[-3.62,1.29],[-6.1,1.3]])add(new THREE.TorusGeometry(r,.045,8,48),M('#b97a5c',{roughness:.7}),0,y,0,fg).rotation.x=Math.PI/2;
fg.rotation.set(Math.PI*.5,0,0);finger.rotation.set(-.12,1.12,0);
sun(T,'#ffe1bd',2.4,7,12,9,true);sun(T,'#22D3EE',1.3,-8,5,-6);
const glow=new THREE.PointLight('#22D3EE',5,7,2);glow.position.set(0,.4,1.1);T.add(glow);

// شاشة الهاتف: لقطات حقيقية من الموقع
let shots={};for(const n of ['pk','order','q0'])jobs.push(load(n+'.png').then(i=>shots[n]=i));
function drawScreen(t){const g=screen.userData.g,W=1080,H=1830;g.fillStyle='#14082e';g.fillRect(0,0,W,H);
 const step=t<36.6?0:t<37.75?1:2;
 if(t<35.6){g.drawImage(shots.pk,0,0,1075,620,0,130,1080,623);g.drawImage(shots.q0,0,1170,1075,900,0,760,1080,904)}
 else if(step===0){g.drawImage(shots.q0,0,800,1075,1560,0,130,1080,1567)}
 else if(step===1){g.drawImage(shots.pk,0,640,1075,1520,0,130,1080,1527)}
 else{g.fillStyle='#1b0d3d';g.fillRect(0,130,W,H);g.drawImage(shots.order,90,330,900,1042)}
 g.fillStyle='#061B33';g.fillRect(0,0,W,130);g.fillStyle='#0A3156';g.beginPath();g.roundRect(140,24,800,84,42);g.fill();g.fillStyle='#F8FAFC';g.font='52px T';g.textAlign='center';g.direction='ltr';g.fillText('syrimarket.com',540,84);
 const taps=[[36.15,900,740],[37.3,935,1010]];for(const [at,x,y] of taps){const u=(t-at)/.45;if(u>0&&u<1){g.strokeStyle='#22D3EE';g.lineWidth=14;g.globalAlpha=1-u;g.beginPath();g.arc(x,y,30+110*u,0,7);g.stroke();g.globalAlpha=1}if(t>at-.4&&t<at+.35){g.fillStyle='rgba(248,250,252,.55)';g.beginPath();g.arc(x,y,40,0,7);g.fill()}}
 if(step===2){const u=(t*1.7)%1;g.strokeStyle='#22D3EE';g.lineWidth=16;g.globalAlpha=1-u*.6;g.beginPath();g.roundRect(120-u*30,1230-u*22,420+u*60,130+u*44,70);g.stroke();g.globalAlpha=1}
 screen.needsUpdate=true}

/* ——— السوق ——— */
const S=sky();
const tiles=ctex(512,512,(g,w,h)=>{for(let y=0;y<4;y++)for(let x=0;x<4;x++){g.fillStyle=(x+y)%2?'#3a2f2b':'#8d7a63';g.fillRect(x*128,y*128,128,128);g.strokeStyle='#22130a';g.lineWidth=4;g.strokeRect(x*128,y*128,128,128)}});tiles.wrapS=tiles.wrapT=THREE.RepeatWrapping;tiles.repeat.set(26,12);
const fl=new THREE.Mesh(new THREE.PlaneGeometry(160,70),M('#fff',{map:tiles,roughness:.38,metalness:.15}));fl.rotation.x=-Math.PI/2;fl.position.set(-36,0,-8);fl.receiveShadow=true;S.add(fl);
const X=[0,-16,-32,-48,-62,-72];
// رواق عميق خلف المحطة المركزية
for(let k=0;k<5;k++){const z=-5-k*6;arch(S,0,z,11,12.5,4.2);add(box(7.8,.08,.1),cyan,0,.08,z+.8,S);lantern(S,-2.8,7.4,z+1.5);lantern(S,2.8,7.4,z+1.5)}
for(const x of X.slice(1)){arch(S,x,.2);add(box(8,11,.4),M('#0A3156',{roughness:.8}),x,5,-1.2,S);add(box(7.4,.07,.1),cyan,x,.08,.95,S);for(let y=1.1;y<2;y+=.5)add(box(6.8,.16,.9),woodM,x,y-.5,-.2,S)}
add(box(6,8,.4),M('#0A3156'),-80,4,-1.2,S);
for(const x of [-8,-24,-40,-55.5,-67]){add(new THREE.CylinderGeometry(.55,.62,16,24),stoneM,x,7,7.5,S);for(const y of [.3,9.8])add(new THREE.CylinderGeometry(.8,.8,.4,24),copper,x,y,7.5,S)}
// لافتة سوريا ماركت
const sign=group(S,0,6.4,0);add(box(6.4,4.6,.3,.25),copper,0,0,-.2,sign);
{const m=new THREE.Mesh(new THREE.PlaneGeometry(6.1,4.3),new THREE.MeshBasicMaterial({color:'#0A3156',toneMapped:false}));m.position.z=.02;sign.add(m);
 jobs.push(load('logo.png').then(i=>{m.material.map=ctex(1220,860,(g,w,h)=>{g.fillStyle='#0A3156';g.fillRect(0,0,w,h);g.drawImage(i,340,0,540,540);g.fillStyle='#F8FAFC';g.font='190px T';g.textAlign='center';g.direction='rtl';g.fillText('سوريا ماركت',610,750);g.strokeStyle='#22D3EE';g.lineWidth=12;g.strokeRect(24,24,w-48,h-48)});m.material.color.set('#fff');m.material.needsUpdate=true}))}
// الألعاب
const pubg=panel(S,'pubg.png',3.15,X[1]+1.72,4.5,.9,[35,112,230,188]),ff=panel(S,'ff.png',3.15,X[1]-1.72,4.5,.9,[35,118,230,182]);
const gem=add(new THREE.OctahedronGeometry(1.05,0),new THREE.MeshPhysicalMaterial({color:'#7ff0ff',metalness:.55,roughness:.08,emissive:'#0b6f8a',emissiveIntensity:.6,flatShading:true,clearcoat:1}),X[1],7.6,1.4,S);gem.scale.y=1.25;
// الدردشة
const gift=(p,s,x,y,z)=>{const g=group(p,x,y,z),b=add(box(s,s*.8,s),M('#22D3EE',{roughness:.3}),0,0,0,g);add(box(s*.16,s*.82,s*1.03),white,0,0,0,g);const lid=group(g,0,s*.5,-s/2);add(box(s*1.12,s*.22,s*1.12),white,0,0,s/2,lid);add(new THREE.TorusGeometry(s*.16,s*.05,8,20),white,0,s*.22,s/2,lid);return {g,lid}};
const hang=[-3,-1.5,0,1.5,3].map((x,i)=>{add(new THREE.CylinderGeometry(.012,.012,1.3),copper,X[2]+x,9.3-(i%2)*.3,1.2,S);return gift(S,.5,X[2]+x,8.5-(i%2)*.4,1.2)});
const big=gift(S,1.35,X[2],1.9,1.9);
const bars=Array.from({length:25},(_,i)=>add(box(.13,1,.13,.05),cyan,X[2]+(i-12)*.27,3.4,1.7,S));
const soul=panel(S,'soul.png',3.0,X[2]+1.68,5.8,.9,[20,20,260,240]),taka=panel(S,'taka.png',3.0,X[2]-1.68,5.8,.9,[20,20,260,240]);
// الذكاء الاصطناعي
const paper=ctex(700,500);const pap=new THREE.Mesh(new THREE.PlaneGeometry(3.4,2.4),new THREE.MeshStandardMaterial({map:paper,roughness:.9}));pap.position.set(X[3]-.3,3.0,2);pap.rotation.x=-.55;S.add(pap);
const pen=group(S);add(new THREE.CylinderGeometry(.09,.09,1.8,12),navy,0,.95,0,pen);add(new THREE.ConeGeometry(.09,.26,12),copper,0,-.08,0,pen).rotation.x=Math.PI;
function bulbPath(u){if(u<.6){const a=Math.PI*.75+u/.6*Math.PI*1.5;return [350+Math.cos(a)*120,200+Math.sin(a)*120]}const v=(u-.6)/.4,k=[[435,285],[400,345],[400,420],[300,420],[300,345],[265,285]],i=Math.min(4,Math.floor(v*5)),f=v*5-i;return [lerp(k[i][0],k[i+1][0],f),lerp(k[i][1],k[i+1][1],f)]}
function drawPaper(u){const g=paper.userData.g;g.fillStyle='#F8FAFC';g.fillRect(0,0,700,500);g.strokeStyle='#0A3156';g.lineWidth=14;g.lineCap='round';g.beginPath();for(let i=0;i<=100*u;i++){const q=bulbPath(i/100);i?g.lineTo(...q):g.moveTo(...q)}g.stroke();paper.needsUpdate=true;
 const q=bulbPath(u);pen.position.set(X[3]-.3+(q[0]-350)/700*3.4,3.0+(250-q[1])/500*2.4*Math.cos(.55),2.1-(250-q[1])/500*2.4*Math.sin(.55));pen.rotation.z=-.6}
const lampM=M('#c9d6e6',{emissive:'#ffcf6a',emissiveIntensity:0,roughness:.25});
add(new THREE.CylinderGeometry(.02,.02,2),copper,X[3],9.6,1.4,S);add(new THREE.SphereGeometry(.62,28,20),lampM,X[3],8.1,1.4,S);add(new THREE.CylinderGeometry(.28,.32,.45,20),copper,X[3],8.75,1.4,S);
const lampL=new THREE.PointLight('#ffcf6a',0,12,1.6);lampL.position.set(X[3],7.6,3);S.add(lampL);
const ais=[['ai_chatgpt.png',2.3],['ai_Gemini.png',0],['ai_Claude.png',-2.3]].map(([s,x])=>panel(S,s,2.05,X[3]+x,5.1,.9,s.includes('Gemini')?[60,0,190,154]:null));
// الرصيد والبطاقات
const phoneG=group(S,X[4],8.2,1.5);add(new THREE.CylinderGeometry(.02,.02,2.4),copper,0,1.7,0,phoneG);const hs=add(new THREE.TorusGeometry(1.15,.22,14,40,Math.PI),M('#13233f',{roughness:.25,metalness:.4}),0,-.4,0,phoneG);for(const x of [-1.15,1.15]){const c=add(new THREE.CylinderGeometry(.52,.42,.55,24),M('#13233f',{roughness:.25}),x,-.55,0,phoneG);add(new THREE.TorusGeometry(.43,.05,8,24),copper,x,-.84,0,phoneG).rotation.x=Math.PI/2}
const syr=panel(S,'syriatel.png',3.7,X[4],4.6,.9);
const raz=panel(S,'razer.png',3.05,X[5]+1.68,4.8,.9,[20,40,260,200]),stm=panel(S,'steam.png',3.05,X[5]-1.68,4.8,.9,[20,50,260,200]);
const key=sun(S,'#ffe1bd',1.9,6,14,14,true),rim=sun(S,'#22D3EE',.8,-10,6,4);
const follow=[['#ffb968',-3.2],['#22D3EE',3.2]].map(([c,dx])=>{const l=new THREE.PointLight(c,14,14,1.7);l.userData.dx=dx;S.add(l);return l});
// مسار الكاميرا: الزمن، x y z، نقطة النظر
const SOUK=[[2.2,0,2.4,34,0,4.2,0],[2.9,0,3.2,28,0,4.8,0],[4.6,0,8.4,25,0,5.6,0],[6.0,0,7.6,24,0,5.6,0],
 [7.3,X[1],5.9,22.6,X[1],5.4,0],[11.7,X[1],5.7,21.6,X[1],5.3,0],[13.0,X[2],5.9,22.6,X[2],5.4,0],[18.0,X[2],5.7,21.6,X[2],5.3,0],
 [19.3,X[3],5.9,22.6,X[3],5.3,0],[25.4,X[3],5.7,21.4,X[3],5.2,0],[26.6,X[4],5.9,22.4,X[4],5.4,0],[28.9,X[4],5.8,22,X[4],5.3,0],[30.0,X[5],5.7,21.8,X[5],5.2,0],[31.7,X[5],5.7,21.4,X[5],5.2,0],[32.2,X[5],6.5,34,X[5],4.5,0]];

window.init=async()=>{await document.fonts.load('52px T');await Promise.all(jobs)};
window.draw=t=>{
 if(t<2.2||t>=32.2){ // الطاولة
  glow.intensity=5;const fold=sm(pr(t,33.0,.9));
  // طيّ الدكّان كمجسّم ورقي
  front.rotation.x=-Math.PI/2*fold;sideL.rotation.z=Math.PI/2*fold;sideR.rotation.z=-Math.PI/2*fold;top.position.set(0,4.55*(1-fold),-fold*3);top.rotation.x=-Math.PI/2*fold;shop.scale.y=1-.6*sm(pr(t,33.7,.4));shop.visible=t<34.05;
  finger.visible=t<1.55;
  const knock=Math.max(Math.sin(Math.PI*pr(t,.52,.34)),Math.sin(Math.PI*pr(t,.9,.34))),inn=eo(pr(t,.05,.45)),out=sm(pr(t,1.24,.3));
  finger.position.set(lerp(11,.75,inn)+out*9+(1-knock)*1.6,1.2-out*1.5,lerp(2.6,.45,inn)+(1-knock)*.7+out*1.5);
  const open=t<32?eo(pr(t,1.4,.35)):1-sm(pr(t,32.2,.5))*0;shutter.scale.y=t<32?1-open*.97:.03;
  let c,u=[0,1,0];
  if(t<2.2){c=path([[0,3.6,7.6,21,0,2.7,0],[1.4,2.9,6.4,19,0,2.4,0],[1.75,.5,2.4,9,0,1.6,0],[2.2,0,1.6,1.2,0,1.6,-4]],t);
   const sh=t>.7&&t<1.25?Math.sin(t*90)*.025*knock:0;c[0]+=sh}
  else{c=path([[32.2,.4,2.2,5,0,1.8,-1],[33.0,5,13,26,0,2,.8],[34.1,0,24,1.25,0,0,1.19],[38.7,0,23,1.25,0,0,1.19],[39.6,0,39,9,0,0,5.0],[44,0,37,8.5,0,0,4.9]],t);
   const m=sm(pr(t,33.5,.7));u=[0,1-m,-m]}
  scrMat.opacity=sm(pr(t,33.4,.6));if(t>=33.3)drawScreen(t);
  cam.position.set(c[0],c[1],c[2]);cam.up.set(...u);cam.lookAt(c[3],c[4],c[5]);R.toneMappingExposure=1.05;R.render(T,cam)}
 else{const c=path(SOUK,t);cam.up.set(0,1,0);cam.position.set(c[0],c[1],c[2]);cam.lookAt(c[3],c[4],c[5]);
  key.position.set(c[0]+7,14,15);key.target.position.set(c[0],3,0);rim.position.set(c[0]-10,6,4);rim.target.position.set(c[0],3,0);
  for(const l of follow)l.position.set(c[0]+l.userData.dx,8,6);
  gem.rotation.y=t*1.5;gem.position.y=7.6+Math.sin(t*2)*.14;
  for(const [g,at] of [[pubg,8.9],[ff,10.05]])g.scale.setScalar(1+.07*Math.sin(Math.PI*pr(t,at,.7)));
  big.lid.rotation.x=-2*back(pr(t,13.4,.6));big.g.rotation.y=Math.sin(t*2)*.2*(1-pr(t,13,.4));
  hang.forEach((h,i)=>{h.g.rotation.z=Math.sin(t*1.8+i)*.12;h.g.rotation.y=.5+Math.sin(t+i)*.2});
  bars.forEach((b,i)=>{const on=sm(pr(t,13.7+Math.abs(i-12)*.05,.3));b.scale.y=Math.max(.001,on*(.25+Math.abs(Math.sin(t*9+i*.7))*.9*(1-Math.abs(i-12)/16)));b.visible=on>0});
  for(const [g,at] of [[soul,15.1],[taka,15.95]]){const on=sm(pr(t,at,.35));g.userData.mat.color.setScalar(g.userData.mat.map?.25+.75*on:.1);g.scale.setScalar(1+.06*Math.sin(Math.PI*pr(t,at,.6)))}
  drawPaper(sm(pr(t,18.6,2.4)));
  const lit=sm(pr(t,21.1,.5));lampM.emissiveIntensity=2.2*lit;lampL.intensity=22*lit;
  ais.forEach((g,i)=>{const at=[23.0,23.95,24.65][i],on=sm(pr(t,at,.3));if(g.userData.mat.map)g.userData.mat.color.setScalar(.2+.8*on);g.scale.setScalar(1+.09*Math.sin(Math.PI*pr(t,at,.6)))});
  const ring=t>25.9&&t<27.1?Math.sin(t*70)*.09:0;phoneG.rotation.z=ring+Math.sin(t*1.3)*.04;
  syr.userData.mat.map&&syr.userData.mat.color.setScalar(.3+.7*sm(pr(t,26.2,.4)));
  for(const [g,at] of [[raz,29.85],[stm,30.55]])g.scale.setScalar(1+.08*Math.sin(Math.PI*pr(t,at,.6)));
  R.toneMappingExposure=1.05;R.render(S,cam)}
};

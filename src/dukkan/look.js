// لقطة تجريبية: دكّان مصغّر على شاشة هاتف فوق طاولة خشب
import * as THREE from './lib/three.module.min.js';
import {RoundedBoxGeometry} from './lib/RoundedBoxGeometry.js';
const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(1080,1920);document.body.appendChild(R.domElement);
R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;R.toneMapping=THREE.ACESFilmicToneMapping;R.toneMappingExposure=1.05;
const S=new THREE.Scene();S.background=new THREE.Color('#061B33');S.fog=new THREE.Fog('#061B33',30,70);
const cam=new THREE.PerspectiveCamera(30,1080/1920,.1,200);cam.position.set(5.2,12.5,25);cam.lookAt(0,2.5,.6);
let seed=5;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
function canvasTex(w,h,draw){const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t}
const wood=canvasTex(1024,1024,(g,w,h)=>{g.fillStyle='#4a2a14';g.fillRect(0,0,w,h);for(let i=0;i<900;i++){g.strokeStyle=`rgba(${rnd()>.5?'150,95,50':'30,14,4'},${.1+rnd()*.25})`;g.lineWidth=1+rnd()*3;const y=rnd()*h;g.beginPath();g.moveTo(0,y);for(let x=0;x<=w;x+=64)g.lineTo(x,y+Math.sin(x/190+y/70)*9);g.stroke()}for(let x=0;x<w;x+=256){g.fillStyle='#1d0e05';g.fillRect(x,0,5,h)}});
const stone=canvasTex(512,512,(g,w,h)=>{g.fillStyle='#b9a385';g.fillRect(0,0,w,h);for(let r=0;r<8;r++)for(let c=-1;c<5;c++){const x=c*128+(r%2)*64,y=r*64;g.fillStyle=r%2?'#5b5250':'#c3ad8c';g.fillRect(x+3,y+3,122,58)}for(let i=0;i<6000;i++){g.fillStyle=`rgba(0,0,0,${rnd()*.18})`;g.fillRect(rnd()*w,rnd()*h,2,2)}});stone.wrapS=stone.wrapT=THREE.RepeatWrapping;
const M=(color,o={})=>new THREE.MeshStandardMaterial({color,roughness:.6,...o});
const add=(geo,mat,x,y,z,p=S)=>{const m=new THREE.Mesh(geo,mat);m.position.set(x,y,z);m.castShadow=m.receiveShadow=true;p.add(m);return m};
const box=(w,h,d,r=.06)=>new RoundedBoxGeometry(w,h,d,3,r);
const stoneM=M('#fff',{map:stone,roughness:.85}),copper=M('#c47a43',{metalness:.85,roughness:.32}),navy=M('#0A3156',{metalness:.6,roughness:.4}),woodM=M('#8a5a32',{roughness:.55}),cyan=M('#22D3EE',{emissive:'#22D3EE',emissiveIntensity:1.6});
add(box(40,1,40,.1),M('#fff',{map:wood,roughness:.42}),0,-.9,0);
// الهاتف
add(box(7.6,.45,12.4,.2),M('#1a1d24',{metalness:.8,roughness:.25}),0,-.18,1.2);
add(box(7.1,.06,11.9,.03),new THREE.MeshPhysicalMaterial({color:'#02040a',roughness:.06,metalness:.4,clearcoat:1}),0,.07,1.2);
// الدكّان
const shop=new THREE.Group();shop.position.set(0,.1,-.4);S.add(shop);
function wall(){const s=new THREE.Shape();s.moveTo(-2.5,0);s.lineTo(2.5,0);s.lineTo(2.5,4.4);s.lineTo(-2.5,4.4);const h=new THREE.Path();h.moveTo(-1.25,0.02);h.lineTo(-1.25,2.1);h.absarc(0,2.1,1.25,Math.PI,0,true);h.lineTo(1.25,.02);s.holes.push(h);const g=new THREE.ExtrudeGeometry(s,{depth:.5,bevelEnabled:true,bevelSize:.04,bevelThickness:.04,curveSegments:48});g.attributes.uv.array.forEach((v,i,a)=>a[i]=v*.38);return g}
add(wall(),stoneM,0,0,0,shop);
add(box(.4,4.4,2.6),stoneM,-2.4,2.2,-1.2,shop);add(box(.4,4.4,2.6),stoneM,2.4,2.2,-1.2,shop);add(box(5.4,.35,3.4),copper,0,4.55,-1,shop);
// أحجار القوس
for(let i=0;i<=12;i++){const a=Math.PI*i/12,m=add(box(.34,.4,.22,.04),i%2?M('#5b5250'):M('#d2bd9b'),Math.cos(a)*1.45,2.1+Math.sin(a)*1.45,.55,shop);m.rotation.z=a+Math.PI/2}
// مصراع كحلي
for(let i=0;i<17;i++){const y=.14+i*.2,half=y<2.1?1.24:Math.sqrt(Math.max(0,1.24**2-(y-2.1)**2));if(half>.1)add(box(half*2,.19,.12,.05),navy,0,y,.22,shop)}
add(box(.5,.09,.1),copper,0,.5,.34,shop);
// ضوء يتسرّب من تحت المصراع
add(box(2.4,.05,.05,.01),cyan,0,.03,.42,shop);
// مظلّة
for(let i=0;i<10;i++){const m=add(box(.52,.06,1.15,.02),M(i%2?'#F8FAFC':'#0A3156',{roughness:.8}),-2.34+i*.52,3.98,.88,shop);m.rotation.x=.34}
// اللافتة بالشعار الأصلي
add(box(2.3,1.55,.16,.14),copper,0,5.5,-.2,shop);
new THREE.TextureLoader().load('../../output/rasid/logo.png',t=>{t.colorSpace=THREE.SRGBColorSpace;add(new THREE.PlaneGeometry(2.1,1.35),M('#0A3156',{emissive:'#0A3156',emissiveIntensity:.6}),0,5.5,-.11,shop);const p=new THREE.Mesh(new THREE.PlaneGeometry(1.35,1.35),new THREE.MeshBasicMaterial({map:t,transparent:true,toneMapped:false}));p.position.set(0,5.5,-.1);shop.add(p);R.render(S,cam);window.ready=true});
// فوانيس وجرار
for(const x of [-2.05,2.05]){add(new THREE.CylinderGeometry(.015,.015,.7),copper,x,3.25,.75,shop);add(new THREE.SphereGeometry(.22,24,18),M('#ffd28a',{emissive:'#ffb347',emissiveIntensity:1.8}),x,2.75,.75,shop);add(new THREE.ConeGeometry(.27,.22,8),copper,x,3.0,.75,shop);const l=new THREE.PointLight('#ffb968',5,7,2);l.position.set(x,2.7,1.1);shop.add(l);
 const pts=[[0,0],[.28,0],[.4,.25],[.36,.55],[.16,.72],[.22,.86],[0,.86]].map(p=>new THREE.Vector2(...p));add(new THREE.LatheGeometry(pts,32),copper,x*1.08,0,1.05,shop)}
S.add(new THREE.HemisphereLight('#8fc8ff','#241208',.55));
const key=new THREE.DirectionalLight('#ffe1bd',2.4);key.position.set(6,11,8);key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-9,right:9,top:11,bottom:-9});key.shadow.bias=-.0004;S.add(key);
const rim=new THREE.DirectionalLight('#22D3EE',1.4);rim.position.set(-8,5,-6);S.add(rim);
const glow=new THREE.PointLight('#22D3EE',4,6,2);glow.position.set(0,.35,1.1);S.add(glow);

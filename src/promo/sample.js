const {chromium}=require('playwright'),fs=require('fs');
(async()=>{const out='output/promo/v2/ov';fs.rmSync(out,{recursive:true,force:true});fs.mkdirSync(out,{recursive:true});
const font='file://'+process.cwd()+'/fonts/';
const html=`<html dir="rtl"><style>@font-face{font-family:T;src:url(${font}Tajawal-Bold.ttf)}@font-face{font-family:M;src:url(${font}Tajawal-Medium.ttf)}
body{margin:0;width:1080px;height:1920px;overflow:hidden;font-family:T}div{position:absolute;left:0;width:1080px;text-align:center;white-space:nowrap}
#a{top:150px;font-family:M;font-size:70px;color:#fff;text-shadow:0 4px 24px #000}
#b{top:225px;font-size:178px;line-height:1.5;background:linear-gradient(180deg,#fff3c4 25%,#e8b64c 55%,#9c6b1f 80%);-webkit-background-clip:text;color:transparent;filter:drop-shadow(0 10px 24px rgba(0,0,0,.8))}
#l{top:505px;left:390px;width:300px;height:3px;background:linear-gradient(90deg,transparent,#e8b64c,transparent)}</style><body><div id=a></div><div id=b></div><div id=l></div></body></html>`;
fs.writeFileSync(out+'/p.html',html);
const br=await chromium.launch({args:['--allow-file-access-from-files']});const p=await br.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+process.cwd()+'/'+out+'/p.html');await p.evaluate(()=>document.fonts.ready);
for(let i=0;i<120;i++){await p.evaluate(t=>{const c=v=>Math.max(0,Math.min(1,v)),e=x=>1-Math.pow(1-x,4);
 const [s,big,at]=t<1.66?['تبغى فيديو','يوقّف الإصبع؟',.12]:['لعطرك… لمنتجك…','شوف هذا',1.68];
 const k=e(c((t-at)/.6)),m=e(c((t-at-.18)/.7));a.textContent=s;b.textContent=big;b.style.fontSize=(big.length>10?140:178)+'px';
 a.style.opacity=k;a.style.transform=`translateY(${(1-k)*40}px)`;a.style.letterSpacing='0px';
 b.style.clipPath=`inset(0 0 0 ${(1-m)*100}%)`;b.style.transform=`scale(${1.12-.12*m+.02*c((t-at)/2)})`;
 l.style.transform=`scaleX(${m})`},i/30);await p.screenshot({path:`${out}/${String(i).padStart(4,'0')}.png`,omitBackground:true})}
await br.close()})();

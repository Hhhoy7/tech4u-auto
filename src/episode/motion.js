// طبقة الحركة: لون لكل قسم، خلفية حية، شخصية «بيت» (روبوت القناة)، ملصقات تفاعلية، وكاميرا تقفز مع الكلام.
// كل شيء دالة للزمن وحده حتى يبقى الإطار نفسه في كل رسم.
(() => {
  const ACCENTS = ['#22d3ee','#22d3ee','#34d399','#fb923c','#2dd4bf','#60a5fa','#c084fc','#f472b6','#facc15','#a3e635','#fb7185'];
  const MOOD = {question:['think','❓'], notice:['warn','⚠️'], compare:['wow','👀'], rtl:['think','👀'], intro:['wave','🚀'],
    end:['wave','🔔'], chat:['point','💬'], search:['point','🔎'], list:['happy','✅'], cards:['wow','✨'], flow:['point','🎯'],
    upload:['point','📂'], cite:['think','📌'], folders:['happy','🗂️'], slides:['wow','🎬'], canvas:['happy','🎨'],
    wave:['happy','🎙️'], rename:['wow','🔁'], calendar:['warn','⏰']};
  const clamp = x => Math.max(0, Math.min(1, x));
  const back = x => 1 + 2.7*(x-1)**3 + 1.7*(x-1)**2;          // تجاوز خفيف ثم استقرار
  const rnd = n => { const x = Math.sin(n*127.1)*43758.5453; return x - Math.floor(x); };
  let S = null, els = {};

  const bot = () => `<svg viewBox="0 0 240 270" width="230" height="260">
    <g id="bArmL"><rect x="28" y="168" width="26" height="62" rx="13" fill="var(--a)"/><circle cx="41" cy="232" r="17" fill="#eef4ff"/></g>
    <g id="bArmR"><rect x="186" y="168" width="26" height="62" rx="13" fill="var(--a)"/><circle cx="199" cy="232" r="17" fill="#eef4ff"/></g>
    <rect x="62" y="162" width="116" height="92" rx="34" fill="#1c2948" stroke="var(--a)" stroke-width="6"/>
    <circle cx="120" cy="206" r="15" fill="var(--a)"/>
    <g id="bHead">
      <rect x="116" y="14" width="8" height="32" rx="4" fill="#eef4ff"/><circle id="bTip" cx="120" cy="14" r="12" fill="var(--a)"/>
      <rect x="38" y="40" width="164" height="126" rx="52" fill="#eef4ff"/>
      <rect x="54" y="58" width="132" height="88" rx="34" fill="#0b1224"/>
      <g id="bEyes" fill="var(--a)"><ellipse id="bEL" cx="92" cy="92" rx="13" ry="16"/><ellipse id="bER" cx="148" cy="92" rx="13" ry="16"/></g>
      <path id="bBrow" d="" stroke="var(--a)" stroke-width="6" stroke-linecap="round" fill="none"/>
      <ellipse id="bMouth" cx="120" cy="124" rx="18" ry="4" fill="var(--a)"/>
    </g></svg>`;

  window.motion = {
    build(s){
      const layout = s.visual && s.visual.layout;
      const [mood, emoji] = MOOD[layout] || ['happy','✨'];
      S = {...s, mood};
      document.documentElement.style.setProperty('--a', ACCENTS[(s.sec||0) % ACCENTS.length]);
      let html = `<div id="bot">${bot()}</div><div id="prog"><i></i></div>`;
      if(!s.overlay){
        html += `<div id="fx">${Array.from({length:4},(_,i)=>`<b class="blob" id="bl${i}"></b>`).join('')}${
          Array.from({length:22},(_,i)=>`<b class="bit" id="p${i}"></b>`).join('')}</div>
          <div id="sticker">${emoji}</div><div id="burst">${Array.from({length:18},(_,i)=>`<b id="c${i}"></b>`).join('')}</div>`;
        const h = document.querySelector('.head h1');
        if(h) h.innerHTML = h.textContent.split(' ').map((w,i)=>`<span class="hw" style="animation-delay:${.12+i*.11}s">${w.replace(/</g,'&lt;')}</span>`).join(' ');
        // دخول العناصر بالتناوب من الجانبين مع دوران
        document.querySelectorAll('.stage .item, .stage .card, .stage .panel:not(.win)').forEach((el,i)=>{
          el.style.animationName = i%2 ? 'flyL' : 'flyR';
          el.style.animationDuration = '.55s';
        });
      }
      document.body.insertAdjacentHTML('beforeend', html);
      els = {}; for(const e of document.querySelectorAll('[id]')) els[e.id] = e;
    },
    render(t){
      if(!S) return;
      const T = (S.start||0) + t, words = S.words || [];
      // الشخصية: تدخل بقفزة، تتنفس، ترمش، وفمها يتحرك مع الكلمات المنطوقة
      const talk = words.some(([a,b]) => t>=a && t<b);
      const k = S.first ? back(clamp(t/.55)) : 1;   // يدخل أول القسم فقط ثم يبقى
      const hop = Math.abs(Math.sin(T*2.3))*-9;
      els.bot.style.transform = `translate(${(1-k)*-300}px, ${hop}px) rotate(${Math.sin(T*1.7)*2.5}deg)`;
      const blink = (T % 3.1) < .13 ? .12 : 1, wide = S.mood==='wow' ? 1.3 : S.mood==='happy' ? .75 : 1;
      for(const e of [els.bEL, els.bER]) e.setAttribute('ry', 16*blink*wide);
      els.bMouth.setAttribute('ry', talk ? 4 + Math.abs(Math.sin(T*17))*13 : (S.mood==='wow'?11:4));
      els.bMouth.setAttribute('rx', talk ? 16 + Math.sin(T*11)*4 : (S.mood==='wow'?11:19));
      els.bBrow.setAttribute('d', S.mood==='think' ? 'M78 70 L106 76 M134 68 L162 62' : S.mood==='warn' ? 'M78 66 L106 76 M134 76 L162 66' : '');
      const g = clamp((t-.45)/.35), sw = Math.sin(T*9);
      const armR = {wave:-140+sw*22, point:-105+Math.sin(T*4)*6, wow:-150+sw*8, warn:-160+sw*5, think:-35, happy:-30+Math.sin(T*3)*14}[S.mood]*g;
      const armL = {wow:150-sw*8, happy:30-Math.sin(T*3)*14, think:150, warn:0, wave:12, point:8}[S.mood]*g;
      els.bArmR.setAttribute('transform', `rotate(${armR} 199 178)`);
      els.bArmL.setAttribute('transform', `rotate(${armL} 41 178)`);
      els.bHead.setAttribute('transform', `rotate(${(S.mood==='think'?9:0)*g + (talk?Math.sin(T*6)*3:0)} 120 150)`);
      els.bTip.setAttribute('r', 12 + (talk?Math.abs(Math.sin(T*12))*5:0));
      els.prog.firstChild.style.width = `${100*clamp(T/(S.total||T+1))}%`;
      if(!els.fx) return;
      for(let i=0;i<4;i++){
        const e = els['bl'+i];
        e.style.transform = `translate(${[120,1300,900,200][i]+Math.sin(T*(.35+i*.09)+i*2)*170}px, ${[80,60,620,600][i]+Math.cos(T*(.29+i*.07)+i)*130}px)`;
      }
      for(let i=0;i<22;i++){
        const e = els['p'+i], y = 1100 - ((T*(30+rnd(i)*70) + rnd(i+9)*1200) % 1200);
        e.style.transform = `translate(${rnd(i+3)*1900 + Math.sin(T+i)*30}px, ${y}px) rotate(${T*40*(i%2?1:-1)+i*30}deg)`;
      }
      // الملصق والانفجار: عند أول عنصر يُنطق، أو بعد بداية المشهد بقليل
      const at = Math.min(S.cues && S.cues.length ? S.cues[0] : .8, S.dur*.5);
      const p = clamp((t-at)/.45);
      els.sticker.style.transform = `scale(${p?back(p):0}) rotate(${-12+Math.sin(T*3)*9}deg)`;
      const q = clamp((t-at)/.8);
      for(let i=0;i<18;i++){
        const a = i/18*Math.PI*2, r = (90+rnd(i)*190)*(1-(1-q)**3), e = els['c'+i];
        e.style.transform = `translate(${Math.cos(a)*r}px, ${Math.sin(a)*r + q*q*90}px) rotate(${q*360}deg)`;
        e.style.opacity = q>0 && q<1 ? 1-q*q : 0;
      }
    },
    // الكاميرا: قفزة تقريب كل ~2.4 ث على بداية كلمة، مع ميلان خفيف يتبدل
    camera(s, t){
      const beats = [0];
      for(const [a] of s.words||[]) if(a - beats[beats.length-1] > 2.4 && a < s.dur-.6) beats.push(a);
      let n = 0; while(n+1 < beats.length && beats[n+1] <= t) n++;
      const from = [1,1.07,1.02,1.1,1.04], to = from[n%5], prev = n ? from[(n-1)%5] : .9;
      const k = back(clamp((t-beats[n])/.35));
      const z = prev + (to-prev)*k + .025*clamp(t/s.dur);
      return `translate(0, ${Math.sin(t*1.6)*6}px) scale(${z}) rotate(${(n%2?.6:-.6)*(n?1:0)}deg)`;
    },
  };
})();

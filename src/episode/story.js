// مشاهد القصة: شخصيات مرسومة بملامح تتغير، هاتف يرن، مقلّد الصوت، ونص ضخم متحرك.
(() => {
  const esc = s => String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
  const d = i => `animation-delay:${i}s`;
  const PEOPLE = {
    mom:     {skin:'#f0c3a0', body:'#7c3aed', veil:'#4c1d95'},
    you:     {skin:'#e8b48c', body:'#0ea5e9', hair:'#20150f'},
    dad:     {skin:'#dca57d', body:'#0f766e', hair:'#9ca3af', beard:'#d1d5db'},
    kid:     {skin:'#f3cbaa', body:'#f97316', hair:'#3b2416'},
    scammer: {skin:'#c99d84', body:'#111827', hood:'#1f2937'},
  };
  // ملامح: ميل الحاجبين، فتحة العين، شكل الفم، عرق ودموع
  const FACE = {
    calm:    {brow:[0,0],   eye:13, mouth:'M168 268 Q200 290 232 268'},
    happy:   {brow:[-6,-6], eye:11, mouth:'M160 262 Q200 312 240 262 Z', blush:1},
    worried: {brow:[-14,-14],eye:15, mouth:'M170 282 Q200 262 230 282', sweat:1},
    scared:  {brow:[-18,-18],eye:20, mouth:'M178 278 Q200 250 222 278 Q200 312 178 278 Z', sweat:1, tear:1},
    think:   {brow:[8,-12], eye:12, mouth:'M175 278 L228 272'},
    relieved:{brow:[-4,-4], eye:3,  mouth:'M164 264 Q200 302 236 264', blush:1},
    sly:     {brow:[14,14], eye:8,  mouth:'M166 276 Q205 292 238 258'},
    angry:   {brow:[16,16], eye:12, mouth:'M170 284 Q200 262 230 284'},
  };
  function person(who, mood, h=540, delay=0){
    const p = PEOPLE[who], f = FACE[mood] || FACE.calm;
    const brow = (x, a) => `<path d="M${x-24} 176 L${x+24} 176" stroke="#2a1a12" stroke-width="9" stroke-linecap="round" transform="rotate(${a} ${x} 176)"/>`;
    const eye = x => `<g class="blink" style="transform-origin:${x}px 212px"><ellipse cx="${x}" cy="212" rx="15" ry="${f.eye}" fill="#fff"/><circle class="look" cx="${x}" cy="212" r="${Math.min(9,f.eye)}" fill="#1b120c"/></g>`;
    return `<div class="who pop" style="${d(delay)}"><div class="${mood==='scared'?'tremble':'breathe'}"><svg viewBox="0 0 400 470" height="${h}" width="${h*400/470}">
      ${p.veil?`<path d="M200 40 C70 40 62 190 66 280 C70 360 40 390 40 420 L360 420 C360 390 330 360 334 280 C338 190 330 40 200 40Z" fill="${p.veil}"/>`:''}
      ${p.hood?`<path d="M200 30 C60 40 55 250 85 360 L315 360 C345 250 340 40 200 30Z" fill="${p.hood}"/>`:''}
      <path d="M50 470 C55 370 120 340 200 340 C280 340 345 370 350 470Z" fill="${p.body}"/>
      <rect x="172" y="300" width="56" height="60" rx="24" fill="${p.skin}"/>
      <ellipse cx="200" cy="214" rx="104" ry="${p.veil?120:126}" fill="${p.skin}"/>
      ${p.veil?`<path d="M96 196 C100 60 300 60 304 196 C270 120 130 120 96 196Z" fill="${p.veil}"/>`:''}
      ${p.hair?`<path d="M94 206 C76 70 180 62 204 80 C300 60 330 130 308 210 C290 150 260 134 200 136 C140 134 110 150 94 206Z" fill="${p.hair}"/>`:''}
      ${p.hood?`<path d="M96 150 C130 60 270 60 304 150 C260 118 140 118 96 150Z" fill="${p.hood}"/><rect x="96" y="150" width="208" height="120" rx="60" fill="#000" opacity=".28"/>`:''}
      ${brow(158,f.brow[0])}${brow(242,-f.brow[1])}${eye(158)}${eye(242)}
      ${p.beard?`<path d="M104 240 C110 330 160 352 200 352 C240 352 290 330 296 240 C270 300 130 300 104 240Z" fill="${p.beard}"/>`:''}
      <path d="${f.mouth}" fill="${/Z$/.test(f.mouth)?'#7f1d1d':'none'}" stroke="#7f1d1d" stroke-width="9" stroke-linecap="round"/>
      ${f.blush?'<circle cx="126" cy="252" r="20" fill="#f43f5e" opacity=".3"/><circle cx="274" cy="252" r="20" fill="#f43f5e" opacity=".3"/>':''}
      ${f.sweat?'<path class="drip" d="M320 150 q22 34 0 46 q-22 -12 0 -46Z" fill="#7dd3fc"/>':''}
      ${f.tear?'<path class="drip" style="animation-delay:.5s" d="M140 232 q12 22 0 30 q-12 -8 0 -30Z" fill="#7dd3fc"/>':''}
    </svg></div></div>`;
  }
  const PHONE = (inner, shake) => `<div class="phone pop ${shake?'ring':''}"><div class="scr">${inner}</div></div>`;
  const PROP = {
    phone: () => PHONE('<div style="font-size:120px">📞</div>', true),
    bank:  () => PHONE('<div style="font-size:90px">🏦</div><b>تحويل أموال</b><div class="amount">5,000</div><div class="send pulse">أرسل الآن</div>'),
    laptop:() => `<div class="laptop pop"><div class="scr">${Array.from({length:26},(_,i)=>`<i class="eq" style="animation-delay:${-i*.09}s"></i>`).join('')}</div><u></u></div>`,
    social:() => PHONE('<b>منشوراتك</b><div class="post">▶️ فيديو</div><div class="post">🎤 رسالة صوتية</div><div class="post">▶️ قصة</div>'),
    none:  () => '',
  };
  window.STORY = {
    // cast:[[who,mood]] ، prop، bubble، clock
    act(v){
      const h = v.cast.length > 2 ? 400 : 520;
      return `<div class="scene2">${v.cast.map(([w,m],i)=>person(w,m,h,.1+i*.25)).join('')}${PROP[v.prop||'none']()}
        ${v.bubble?`<div class="say pop" style="${d(.6)}">${esc(v.bubble)}</div>`:''}
        ${v.clock?`<div class="clock pop" style="${d(.4)}">🕚 ${esc(v.clock)}</div>`:''}</div>`;
    },
    // مكالمة واردة
    call(v){
      return `<div class="scene2">${v.cast?v.cast.map(([w,m],i)=>person(w,m,500,.3+i*.2)).join(''):''}<div class="waves">${PHONE(`<div class="ava">${esc(v.icon||'👦')}</div><b>${esc(v.name)}</b><span>مكالمة واردة…</span><div class="btns"><i class="no">✖</i><i class="yes pulse">✔</i></div>`, true)}<s></s><s style="animation-delay:.5s"></s><s style="animation-delay:1s"></s></div>${v.bubble?`<div class="say pop" style="${d(.9)}">${esc(v.bubble)}</div>`:''}</div>`;
    },
    // صوتك ← البرنامج ← صوت مزيف
    clone(v){
      const wave = (c, at) => `<div class="wav">${Array.from({length:14},(_,i)=>`<i class="eq" style="animation-delay:${-i*.13-at}s;background:${c}"></i>`).join('')}</div>`;
      const box = (t, body, at, cls='') => `<div class="node pop ${cls}" style="${d(at)}">${body}<b>${t}</b></div>`;
      const arrow = at => `<div class="arrow pop" style="${d(at)}">⬅</div>`;
      return `${box(v.a||'صوتك', wave('#4ade80',0), .1)}${arrow(.5)}${box(v.mid||'برنامج تقليد', '<div class="gear">⚙️</div>', .7)}${arrow(1.1)}${box(v.b||'صوت مزيّف', wave('#ff6b7a',.4), 1.3, 'bad')}`;
    },
    // كلمات ضخمة تقفز واحدة بعد الأخرى
    big(v){
      return `<div class="bigw">${v.icon?`<div class="bigi pop">${v.icon}</div>`:''}${v.lines.map((l,i)=>`<div class="slam" style="${d(.15+i*(v.step||.45))};${v.lines.length>2?'font-size:120px':''};${i===v.lines.length-1?'color:var(--a)':''}">${esc(l)}</div>`).join('')}${v.strike?`<div class="stamp slam" style="${d(1.2)}">${esc(v.strike)}</div>`:''}</div>`;
    },
  };
})();

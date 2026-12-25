// مشاهد القصة: شخصيات مرسومة بملامح تتغير، هاتف يرن، مقلّد الصوت، ونص ضخم متحرك.
(() => {
  const esc = s => String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
  const d = i => `animation-delay:${i}s`;
  const PEOPLE = {
    mom:     {face:'#e9d5ff', body:'#7c3aed', veil:1},
    you:     {face:'#e0f2fe', body:'#0ea5e9', hair:'#0c4a6e'},
    dad:     {face:'#ccfbf1', body:'#0f766e', hair:'#64748b'},
    kid:     {face:'#ffedd5', body:'#f97316', hair:'#9a3412'},
    scammer: {face:'#05070d', body:'#1f2937', hood:'#374151'},
  };
  // بلا ملامح وجه: الشعور يظهر برموز حول الرأس وبالحركة (اهتزاز أو تنفس)
  const FEEL = {calm:'', happy:'✨ ✨', worried:'❗', scared:'‼️ 💧', think:'❓', relieved:'✅', sly:'…', angry:'💢'};
  function person(who, mood, h=540, delay=0){
    const p = PEOPLE[who];
    return `<div class="who pop" style="${d(delay)}">${FEEL[mood]?`<div class="feel">${FEEL[mood]}</div>`:''}<div class="${mood==='scared'?'tremble':'breathe'}"><svg viewBox="0 0 400 470" height="${h}" width="${h*400/470}">
      ${p.veil?`<path d="M200 40 C70 40 62 190 66 280 C70 360 40 390 40 420 L360 420 C360 390 330 360 334 280 C338 190 330 40 200 40Z" fill="${p.body}"/>`:''}
      ${p.hood?`<path d="M200 30 C60 40 55 250 85 360 L315 360 C345 250 340 40 200 30Z" fill="${p.hood}"/>`:''}
      <path d="M50 470 C55 370 120 340 200 340 C280 340 345 370 350 470Z" fill="${p.body}"/>
      <ellipse cx="200" cy="210" rx="${p.veil?92:100}" ry="${p.veil?108:118}" fill="${p.face}"/>
      ${p.hair?`<path d="M98 200 C90 80 170 70 204 84 C290 66 320 130 302 200 C280 140 240 132 200 134 C150 132 118 146 98 200Z" fill="${p.hair}"/>`:''}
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
      return `<div class="scene2">${v.cast?v.cast.map(([w,m],i)=>person(w,m,500,.3+i*.2)).join(''):''}<div class="waves">${PHONE(`<div class="ava">${esc(v.icon||'📱')}</div><b>${esc(v.name)}</b><span>مكالمة واردة…</span><div class="btns"><i class="no">✖</i><i class="yes pulse">✔</i></div>`, true)}<s></s><s style="animation-delay:.5s"></s><s style="animation-delay:1s"></s></div>${v.bubble?`<div class="say pop" style="${d(.9)}">${esc(v.bubble)}</div>`:''}</div>`;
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

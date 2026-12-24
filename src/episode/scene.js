// يبني مشهداً واحداً من وصفه، والحركة حتمية: render(t) تعطي نفس الإطار دائماً.
let typers = [];
const esc = s => String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
const d = i => `style="animation-delay:${i}s"`;
const bars = (w, start) => w.map((x,i)=>`<div class="bar grow" style="width:${x}%;animation-delay:${start+i*.18}s"></div>`).join('');
function typed(text, start=.4){
  const id = 'ty'+typers.length; const dur = Math.min(2.6, text.length*.045);
  typers.push({id, text, start, dur});
  return {html:`<span id="${id}"></span>`, end:start+dur};
}
const win = (title, body) => `<div class="panel win in"><div class="top"><span class="dot"></span><span class="dot"></span><span class="dot"></span><span style="margin-right:20px">${title}</span></div><div class="body">${body}</div></div>`;

const L = {
  cards(v){ // items:[[عنوان, وصف]], cols, on, numbered
    const cols = v.cols || 4;
    return `<div style="display:flex;flex-wrap:wrap;gap:30px;justify-content:center">${v.items.map((it,i)=>
      `<div class="item card pop ${v.on===i?'on':(v.on!=null?'off':'')}" style="width:${Math.floor((1600-30*(cols-1))/cols)}px;animation-delay:${.15+i*(v.step||.18)}s">${v.numbered?`<span class="num" style="margin:0 auto 14px;display:flex">${i+1}</span>`:''}<b>${esc(it[0])}</b>${it[1]?`<span>${esc(it[1])}</span>`:''}</div>`).join('')}</div>`;
  },
  flow(v){ // محطات على خط واحد، lit = رقم المحطة المضاءة (أو -1 للكل)
    return `<div style="position:relative;width:1600px"><div class="grow" style="position:absolute;top:60px;right:80px;left:80px;height:8px;background:#22d3ee66;border-radius:4px"></div><div style="display:flex;justify-content:space-between;position:relative">${v.items.map((it,i)=>{
      const on = v.lit===-1 || (Array.isArray(v.lit)?v.lit.includes(i):v.lit===i);
      return `<div class="item pop" style="width:${Math.min(250,1600/v.items.length-12)}px;text-align:center;animation-delay:${.2+i*.2}s"><div class="num" style="width:128px;height:128px;font-size:56px;${on?'box-shadow:0 0 60px #22d3ee':'background:#1c2948;color:#93a4c3'}">${i+1}</div><div style="font-size:34px;margin-top:24px;line-height:1.5;${on?'font-weight:700':'color:#93a4c3'}">${esc(it)}</div></div>`}).join('')}</div>${v.lock?`<div class="pop" ${d(1.7)}><div class="pill on" style="width:max-content;margin:60px auto 0">${esc(v.lock)}</div></div>`:''}</div>`;
  },
  intro(v){ // بطاقة افتتاح أداة
    return `<div style="text-align:center"><div class="num pop" style="width:220px;height:220px;font-size:120px" >${v.num}</div><div class="in" style="font-size:${v.name.length>12?120:160}px;font-weight:700;direction:ltr;margin-top:20px;animation-delay:.25s">${esc(v.name)}</div><div class="in dim" style="font-size:54px;animation-delay:.6s">${esc(v.role)}</div></div>`;
  },
  chat(v){
    const p = typed(v.prompt);
    let reply = '';
    if(v.reply==='weak') reply = `<div class="reply in" ${d(p.end+.3)}><p class="dim">رد عام بلا تفاصيل</p>${bars([70,55],p.end+.5)}</div>`;
    else if(v.reply==='ask') reply = `<div class="reply in" ${d(p.end+.3)}>${['من سيقرأ الرسالة؟','ما الموعد الجديد المقترح؟','ما سبب التأخير؟'].map((q,i)=>`<p class="in" ${d(p.end+.5+i*.35)}>${i+1}. ${q}</p>`).join('')}</div>`;
    else if(v.reply==='three') reply = `<div style="display:flex;gap:26px">${(v.labels||['رسمية','ودية','مختصرة']).map((q,i)=>`<div class="card pop" style="flex:1;animation-delay:${p.end+.3+i*.3}s"><b class="cyan">${q}</b><div style="margin-top:20px;display:flex;flex-direction:column;gap:16px">${bars([90,75,i==2?30:60],p.end+.6)}</div></div>`).join('')}</div>`;
    else if(v.reply==='points') reply = `<div class="reply in" ${d(p.end+.3)}>${[80,66,74,58,70].map((w,i)=>`<div class="row"><span class="num" style="width:46px;height:46px;font-size:26px">${i+1}</span><div class="bar grow" style="width:${w}%;animation-delay:${p.end+.5+i*.2}s"></div></div>`).join('')}</div>`;
    else reply = `<div class="reply in" ${d(p.end+.3)}>${bars([92,85,64,78],p.end+.5)}</div>`;
    return win(v.app, `<div class="bubble">${p.html}</div>${reply}`);
  },
  compare(v){
    const side=(t,cls,w,i,note)=>`<div class="panel in" style="width:720px;height:520px;animation-delay:${i}s;display:flex;flex-direction:column;gap:30px;justify-content:center"><div class="${cls}" style="font-size:56px;font-weight:700">${t}</div>${bars(w,i+.4)}<div class="dim" style="font-size:36px">${note||''}</div></div>`;
    return side(v.a,'red',v.messy?[100,96,99,97,100,95,98]:[60,45],.1,v.an)+side(v.b,'green',[88,72,80,50],.6,v.bn);
  },
  upload(v){
    return win(v.app, `<div style="border:4px dashed #22d3ee66;border-radius:30px;flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:30px">${v.files.map((f,i)=>`<div class="item pill pop" style="animation-delay:${.4+i*.45}s">📄 ${esc(f)}</div>`).join('')}<div class="dim in" style="font-size:36px;animation-delay:1.8s">${esc(v.note||'')}</div></div>`);
  },
  cite(v){
    return win(v.app, `<div style="display:flex;gap:40px;height:100%"><div class="reply" style="width:48%;align-self:stretch">${[0,1,2].map(i=>`<div class="row"><div class="bar grow" style="width:75%;animation-delay:${.3+i*.2}s"></div><span class="num pop" style="width:56px;height:56px;font-size:30px;animation-delay:${.9+i*.25}s">${i+1}</span></div><div class="bar" style="width:55%"></div>`).join('')}</div><div class="card in" style="flex:1;text-align:right;display:flex;flex-direction:column;gap:22px;justify-content:center;animation-delay:1.4s"><b class="cyan">${esc(v.title||'الموضع في الملف')}</b>${bars([90,80],1.6)}<div class="mark pop" style="font-size:38px;padding:10px;animation-delay:2s">${esc(v.quote||'الفقرة التي استند إليها الجواب')}</div>${bars([85,70],1.7)}</div></div>`);
  },
  folders(v){
    return v.items.map((f,i)=>`<div class="item panel pop" style="width:700px;animation-delay:${.2+i*.5}s"><div class="cyan" style="font-size:56px;font-weight:700;margin-bottom:30px">📁 ${esc(f[0])}</div>${f.slice(1).map((x,j)=>`<div class="pill in" style="margin-bottom:20px;animation-delay:${.6+i*.5+j*.25}s">${esc(x)}</div>`).join('')}</div>`).join('');
  },
  list(v){ // صفوف قائمة/إعدادات، on = المميز
    return `<div class="panel in" style="width:1100px;display:flex;flex-direction:column;gap:22px">${v.title?`<div style="font-size:48px;font-weight:700" class="cyan">${esc(v.title)}</div>`:''}${v.items.map((x,i)=>`<div class="item pill in ${v.on===i?'on':''}" style="animation-delay:${.3+i*.3}s">${esc(x)}</div>`).join('')}</div>`;
  },
  search(v){
    const p = typed(v.query);
    return win(v.app, `<div class="pill" style="font-size:44px">🔎 ${p.html}</div><div class="reply in" style="width:100%;align-self:stretch;animation-delay:${p.end+.2}s">${[90,82,70].map((w,i)=>`<div class="row"><div class="bar grow" style="width:${w}%;animation-delay:${p.end+.4+i*.2}s"></div><span class="num pop" style="width:52px;height:52px;font-size:28px;animation-delay:${p.end+.8+i*.2}s">${i+1}</span></div>`).join('')}<div style="display:flex;gap:20px;margin-top:14px">${[1,2,3].map(i=>`<div class="pill pop" style="font-size:30px;animation-delay:${p.end+1.3+i*.15}s">مصدر ${i}</div>`).join('')}</div></div>`);
  },
  slides(v){ // شرائح عرض، title اختياري
    return win(v.app, `${v.prompt?`<div class="pill">${typed(v.prompt).html}</div>`:''}<div style="display:flex;gap:30px;justify-content:center">${[0,1,2].map(i=>`<div class="pop" style="width:370px;height:280px;border-radius:20px;background:linear-gradient(140deg,#15406b,#18233f);padding:30px;display:flex;flex-direction:column;gap:20px;animation-delay:${(v.prompt?1.8:.4)+i*.35}s"><div class="bar" style="width:70%;height:34px;background:#22d3ee"></div>${bars([95,80,65],(v.prompt?2:.6)+i*.35)}<div style="flex:1;border-radius:14px;background:#ffffff12"></div></div>`).join('')}</div>${v.note?`<div class="pill on pop" style="align-self:center;animation-delay:2.4s">${esc(v.note)}</div>`:''}`);
  },
  rtl(v){
    return ['قبل','بعد'].map((t,i)=>`<div class="panel in" style="width:700px;height:500px;animation-delay:${i*.8}s"><div class="${i?'green':'red'}" style="font-size:50px;font-weight:700;margin-bottom:40px">${t}</div>${['عنوان الشريحة','النقطة الأولى','النقطة الثانية'].map(x=>`<div style="font-size:48px;margin-bottom:30px;text-align:${i?'right':'left'};direction:${i?'rtl':'ltr'}">• ${x}.</div>`).join('')}</div>`).join('');
  },
  canvas(v){ // لوحة تصميم
    const cols=['#e11d48','#0ea5e9','#7c3aed'];
    return win(v.app, `<div style="display:flex;gap:34px;justify-content:center">${[0,1,2].map(i=>`<div class="pop" style="position:relative;width:370px;height:420px;border-radius:24px;background:${v.same?cols[1]:cols[i]};padding:36px;display:flex;flex-direction:column;justify-content:flex-end;gap:20px;animation-delay:${.3+i*.35}s;${v.pick===i?'outline:8px solid #fff':''}"><div style="position:absolute;top:36px;right:36px;width:140px;height:140px;border-radius:50%;background:#ffffff40"></div><div style="font-size:52px;font-weight:700">${esc((v.titles||['عنوانك','عنوانك','عنوانك'])[i])}</div><div class="bar" style="width:70%;background:#ffffff90"></div>${v.paid===i?`<div class="pill pop" style="position:absolute;top:24px;left:24px;background:#facc15;color:#111;font-size:30px;animation-delay:1.6s">👑 مدفوع</div>`:''}</div>`).join('')}</div>${v.note?`<div class="pill on pop" style="align-self:center;animation-delay:1.8s">${esc(v.note)}</div>`:''}`);
  },
  wave(v){
    const n=56;
    return win(v.app, `${v.text?`<div class="pill" style="white-space:normal;text-align:center">${typed(v.text).html}</div>`:''}<div style="display:flex;gap:9px;align-items:center;justify-content:center;height:220px">${Array.from({length:n},(_,i)=>`<div class="pop" style="width:13px;border-radius:8px;background:#22d3ee;height:${30+Math.abs(Math.sin(i*.7)*Math.cos(i*.23))*180}px;animation-delay:${.6+i*.03}s"></div>`).join('')}</div><div style="display:flex;gap:30px;justify-content:center">${(v.chips||[]).map((c,i)=>`<div class="item pill pop ${i===0?'on':''}" style="animation-delay:${1.2+i*.3}s">${esc(c)}</div>`).join('')}</div>`);
  },
  notice(v){
    return `<div class="panel in" style="width:1300px;text-align:center;padding:70px"><div class="pop" style="font-size:150px;animation-delay:.3s">${v.icon}</div><div style="font-size:64px;font-weight:700;margin:20px 0;line-height:1.5">${esc(v.big)}</div><div class="dim" style="font-size:40px;line-height:1.6">${esc(v.sub||'')}</div></div>`;
  },
  question(v){
    return `<div style="text-align:center"><div class="in" style="font-size:96px;font-weight:700;line-height:1.5">${esc(v.q)}</div><div class="pill on pop" style="display:inline-block;margin-top:50px;animation-delay:.8s">${esc(v.sub)} ↓</div></div>`;
  },
  rename(v){
    return `<div style="text-align:center;direction:ltr"><div class="in dim" style="font-size:90px;text-decoration:line-through">${v.from}</div><div class="pop cyan" style="font-size:90px;animation-delay:.6s">↓</div><div class="pop" style="font-size:140px;font-weight:700;animation-delay:1s">${v.to}</div></div>`;
  },
  calendar(v){
    return `<div class="panel in" style="width:700px;text-align:center;padding:0;overflow:hidden"><div style="background:#e11d48;font-size:56px;font-weight:700;padding:24px">غداً</div><div class="pop" style="font-size:240px;font-weight:700;animation-delay:.5s">24</div><div class="dim" style="font-size:44px;padding-bottom:40px">ساعة واحدة… ثم أخرى</div></div><div class="panel in" style="width:700px;animation-delay:.8s"><div style="font-size:54px;font-weight:700;margin-bottom:30px">المطلوب</div><div style="font-size:46px;line-height:1.8">عرض تقديمي عن فكرة مشروع</div></div>`;
  },
  end(v){
    return `<div style="text-align:center"><div class="pill pop" style="display:inline-block;background:#e11d48;border:0;font-size:60px;font-weight:700;padding:28px 80px">اشترك في TECH4U</div><div class="panel in" style="width:900px;margin-top:60px;animation-delay:.6s"><div class="dim" style="font-size:36px">الفيديو القادم</div><div style="font-size:56px;font-weight:700;line-height:1.6">${esc(v.next)}</div></div></div>`;
  },
};

let cam = null;
window.build = s => {
  typers = []; cam = null;
  if(s.overlay){
    document.body.className='';
    document.body.innerHTML = `<div class="brand">TECH4U</div>` + (s.screen?`<div class="lower in" style="animation-delay:.4s"><i></i>${esc(s.screen)}</div>`:'');
  } else {
    const v = s.visual;
    document.body.className='bg';
    document.body.innerHTML = `<div class="brand">TECH4U</div>${s.kind==='REC'?'<div class="tag">رسم توضيحي</div>':''}
      <div class="head in"><i></i><h1>${esc(s.screen)}</h1></div><div class="stage">${L[v.layout](v)}</div>`;
    cam = {el:document.querySelector('.stage'), dur:s.dur};
    document.querySelectorAll('.item').forEach((el,i)=>{ if(s.cues && s.cues[i]!=null) el.style.animationDelay = s.cues[i]+'s'; });
  }
  if(s.wipe) document.body.insertAdjacentHTML('beforeend','<div class="wipe"></div><div class="wipe w2"></div>');
  render(0);
};
window.render = t => {
  // يُخفى شريط الانتقال بعد انتهائه، وإلا أخفى المشهد كله في لقطة المتصفح
  for(const w of document.querySelectorAll('.wipe')) w.style.display = t < .55 ? '' : 'none';
  for(const a of document.getAnimations()){ a.pause(); a.currentTime = t*1000; }
  for(const y of typers){
    const k = Math.max(0, Math.min(1, (t-y.start)/y.dur));
    const el = document.getElementById(y.id); if(el) el.textContent = y.text.slice(0, Math.round(k*y.text.length));
  }
  if(cam){ // كاميرا: تقريب بطيء، وفي المشاهد الطويلة قفزة تقريب في منتصفها حتى لا تثبت الصورة
    const k = Math.min(1, t/cam.dur);
    const q = cam.dur>4 ? Math.max(0, Math.min(1, (t-cam.dur*.55)/.25)) : 0;
    cam.el.style.transform = `scale(${1 + .05*k + .06*(1-(1-q)**3)})`;
  }
};
// متى تنتهي كل الحركات (ثوانٍ)
window.animEnd = () => Math.max(0, ...document.getAnimations().map(a=>a.effect.getComputedTiming().endTime/1000), ...typers.map(y=>y.start+y.dur));

// الصورة المصغرة: رقم كبير + عبارة + أسماء الأدوات
window.thumb = v => {
  typers = [];
  document.body.className = 'bg';
  document.body.innerHTML = `
    <div style="position:absolute;right:90px;top:60px;width:1150px">
      <div style="font-size:250px;font-weight:700;line-height:1.15">${esc(v.line1)}</div>
      <div style="font-size:200px;font-weight:700;line-height:1.3;color:#facc15">${esc(v.line2)}</div>
    </div>
    <div style="position:absolute;left:90px;top:60px;font-size:700px;font-weight:700;line-height:1;color:#22d3ee;text-shadow:0 0 90px #22d3ee88">${esc(v.num)}</div>
    <div style="position:absolute;left:60px;right:60px;bottom:50px;display:flex;flex-wrap:wrap;justify-content:center;gap:16px;direction:ltr">
      ${v.chips.map(c=>`<div class="pill" style="font-size:40px;font-weight:700;padding:14px 26px">${esc(c)}</div>`).join('')}
    </div>`;
};

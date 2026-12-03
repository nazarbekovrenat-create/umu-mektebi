const VocabApp = (() => {
  let categories = [];
  let allWords = [];
  let filtered = [];
  let idx = 0;
  let flipped = false;
  let mode = 'flashcards'; // flashcards | learn | typing | quiz | chase
  let transLang = localStorage.getItem('umu_vocab_tlang') || 'uz'; // uz | qq | ru
  let chunkMode = false;
  let chunkIndex = 0;
  const CHUNK_SIZE = 25;
  let slowSpeech = false;
  let autoVoice = false;
  let voiceAccent = 'en-US';
  let progressMap = {}; // wordId -> 'mastered' | 'missed' | 'learning'
  let streak = 0;
  let bestStreak = Number(localStorage.getItem('umu_best_streak') || 0);
  let gameBest = 0;

  // Quiz & Chase states
  let quizState = { list: [], qIdx: 0, score: 0, answered: false };
  let chaseState = { timer: null, score: 0, lives: 3, current: null, opts: [] };

  function getTranslation(w) {
    if (!w) return '';
    return (w[transLang] && w[transLang].trim()) || w.uz || w.ru || w.qq || '';
  }

  function catLabel(catId) {
    const c = categories.find(x => x.id === catId);
    return c ? tr(c.name, currentLang) : '';
  }

  function speak(text) {
    if (!('speechSynthesis' in window) || !text) return;
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.lang = voiceAccent;
    u.rate = slowSpeech ? 0.72 : 1.0;
    window.speechSynthesis.speak(u);
  }

  async function saveWordStatus(wordId, status) {
    progressMap[wordId] = status;
    localStorage.setItem('umu_guest_progress', JSON.stringify(progressMap));
    updateStatsUI();
    if (window.currentUser) {
      try {
        await api('/progress', { method: 'POST', body: { kind: 'word', ref_id: wordId, status, score: 0 } });
      } catch {}
    }
  }

  async function saveGameBest(sc) {
    if (sc > gameBest) gameBest = sc;
    updateStatsUI();
    if (window.currentUser && sc > 0) {
      try {
        await api('/progress', { method: 'POST', body: { kind: 'game', ref_id: 0, status: 'mastered', score: sc } });
      } catch {}
    }
  }

  function updateStatsUI() {
    const total = allWords.length;
    const mastered = Object.values(progressMap).filter(s => s === 'mastered').length;
    const review = Object.values(progressMap).filter(s => s === 'missed').length;
    const elTotal = document.getElementById('stat-total-words');
    if (elTotal) elTotal.textContent = total > 0 ? `${total}+` : '1300+';
    const box = document.getElementById('vocab-stats-pill');
    if (box) {
      box.innerHTML = `
        <span class="text-emerald-600 font-bold">✓ ${mastered}/${total}</span>
        <span class="text-rose-500 font-bold">↻ ${review}</span>
        <span class="text-orange-500 font-bold">🔥 ${streak} <span class="text-slate-400 font-normal">best ${Math.max(bestStreak, gameBest)}</span></span>
      `;
    }
  }

  function applyFilter(resetIdx = true) {
    const catVal = document.getElementById('vocab-cat-select')?.value || 'all';
    const q = (document.getElementById('vocab-search')?.value || '').trim().toLowerCase();

    let base = allWords.filter(w => {
      if (catVal !== 'all' && String(w.category_id) !== catVal) return false;
      if (!q) return true;
      return (w.en || '').toLowerCase().includes(q)
        || (w.uz || '').toLowerCase().includes(q)
        || (w.qq || '').toLowerCase().includes(q)
        || (w.ru || '').toLowerCase().includes(q);
    });

    const chunkSelect = document.getElementById('vocab-chunk-select');
    if (chunkMode && base.length > CHUNK_SIZE) {
      const totalParts = Math.ceil(base.length / CHUNK_SIZE);
      if (chunkIndex >= totalParts) chunkIndex = 0;
      if (chunkSelect) {
        chunkSelect.classList.remove('hidden');
        chunkSelect.innerHTML = Array.from({ length: totalParts }, (_, i) =>
          `<option value="${i}" ${i === chunkIndex ? 'selected' : ''}>${esc(t('vocab_part'))} ${i + 1} (${i * CHUNK_SIZE + 1}–${Math.min((i + 1) * CHUNK_SIZE, base.length)})</option>`
        ).join('');
      }
      filtered = base.slice(chunkIndex * CHUNK_SIZE, (chunkIndex + 1) * CHUNK_SIZE);
    } else {
      if (chunkSelect) chunkSelect.classList.add('hidden');
      filtered = base;
    }

    if (resetIdx) idx = 0;
    if (idx >= filtered.length) idx = Math.max(0, filtered.length - 1);
    flipped = false;
    renderStage();
  }

  function pickDistractors(targetWord, count = 3) {
    const pool = allWords.filter(w => w.id !== targetWord.id && getTranslation(w));
    const res = [];
    const used = new Set([getTranslation(targetWord).toLowerCase()]);
    while (res.length < count && pool.length > 0) {
      const r = pool.splice(Math.floor(Math.random() * pool.length), 1)[0];
      const trVal = getTranslation(r);
      if (trVal && !used.has(trVal.toLowerCase())) {
        used.add(trVal.toLowerCase());
        res.push(r);
      }
    }
    return res;
  }

  function renderStage() {
    const stage = document.getElementById('vocab-stage');
    if (!stage) return;
    stopChase();

    if (!filtered.length) {
      stage.innerHTML = `<div class="bg-white rounded-3xl border border-orange-100 p-12 text-center text-slate-500">So'z topilmadi. Filtrni o'zgartirib ko'ring.</div>`;
      return;
    }

    const w = filtered[idx];

    if (mode === 'flashcards') {
      const st = progressMap[w.id];
      const badge = st === 'mastered'
        ? `<span class="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-100 text-emerald-700">✓ Yodlangan</span>`
        : st === 'missed'
        ? `<span class="px-2.5 py-0.5 rounded-full text-xs font-bold bg-rose-100 text-rose-700">↻ Takrorlash</span>`
        : '';
      stage.innerHTML = `
        <div class="text-xs font-semibold text-slate-500 mb-2 flex items-center justify-between">
          <span>${idx + 1} / ${filtered.length}</span>
          ${badge}
        </div>
        <div onclick="VocabApp.flip()" class="cursor-pointer select-none bg-white rounded-3xl border-2 ${flipped ? 'border-orange-400 bg-orange-50/40' : 'border-orange-100'} shadow-sm hover:shadow-md transition p-8 md:p-12 min-h-[260px] flex flex-col items-center justify-center text-center">
          <div class="text-xs font-semibold text-slate-400 mb-4">${esc(catLabel(w.category_id))}</div>
          <div class="text-3xl md:text-4xl font-extrabold text-slate-900 tracking-tight mb-3">
            ${flipped ? esc(getTranslation(w)) : esc(w.en)}
          </div>
          ${flipped ? `<div class="text-sm font-semibold text-orange-600 mt-1">${esc(w.en)}</div>` : ''}
          <div class="text-xs text-slate-400 mt-8">${esc(t('vocab_flip_hint'))}</div>
        </div>
        <div class="flex flex-wrap items-center justify-center gap-3 mt-5">
          <button type="button" onclick="VocabApp.prev()" class="px-4 py-2.5 rounded-xl bg-white border border-slate-200 text-sm font-semibold hover:bg-slate-50">${esc(t('vocab_prev'))}</button>
          <button type="button" onclick="VocabApp.rate('missed')" class="px-4 py-2.5 rounded-xl bg-white border-2 border-rose-200 text-rose-600 text-sm font-bold hover:bg-rose-50">${esc(t('vocab_review'))}</button>
          <button type="button" onclick="VocabApp.rate('mastered')" class="px-4 py-2.5 rounded-xl bg-white border-2 border-emerald-200 text-emerald-600 text-sm font-bold hover:bg-emerald-50">${esc(t('vocab_know'))}</button>
          <button type="button" onclick="VocabApp.next()" class="px-4 py-2.5 rounded-xl bg-white border border-slate-200 text-sm font-semibold hover:bg-slate-50">${esc(t('vocab_next'))}</button>
        </div>
      `;
      if (autoVoice && !flipped) speak(w.en);
    }

    else if (mode === 'learn') {
      const choices = [w, ...pickDistractors(w, 3)].sort(() => Math.random() - 0.5);
      stage.innerHTML = `
        <div class="bg-white rounded-3xl border border-orange-100 p-6 md:p-10 shadow-sm">
          <div class="flex justify-between items-center text-xs text-slate-400 mb-4">
            <span>${esc(catLabel(w.category_id))}</span>
            <span>${idx + 1} / ${filtered.length}</span>
          </div>
          <div class="flex items-center justify-center gap-3 mb-8">
            <h3 class="text-2xl md:text-3xl font-extrabold text-slate-900">${esc(w.en)}</h3>
            <button type="button" onclick="VocabApp.speakCurrent()" class="p-2 rounded-xl bg-orange-100 text-orange-600 hover:bg-orange-200" title="Listen">🔊</button>
          </div>
          <div id="learn-opts" class="grid sm:grid-cols-2 gap-3">
            ${choices.map((c, i) => `
              <button type="button" data-cid="${c.id}" onclick="VocabApp.answerLearn(this, ${c.id === w.id})"
                class="text-left p-4 rounded-2xl border-2 border-slate-200 hover:border-orange-400 font-semibold text-slate-800 transition">
                <span class="inline-block w-6 h-6 rounded-lg bg-slate-100 text-xs text-center leading-6 mr-2 font-bold">${i + 1}</span>
                ${esc(getTranslation(c))}
              </button>
            `).join('')}
          </div>
        </div>
      `;
      if (autoVoice) speak(w.en);
    }

    else if (mode === 'typing') {
      stage.innerHTML = `
        <div class="bg-white rounded-3xl border border-orange-100 p-6 md:p-10 shadow-sm max-w-xl mx-auto text-center">
          <div class="text-xs text-slate-400 mb-2">${idx + 1} / ${filtered.length} • ${esc(catLabel(w.category_id))}</div>
          <div class="text-2xl font-extrabold text-slate-900 mb-2">${esc(getTranslation(w))}</div>
          <div class="text-xs text-slate-400 mb-6">Inglizcha so'zni yozing (${w.en.length} ta harf)</div>
          <form onsubmit="VocabApp.checkTyping(event)" class="space-y-3">
            <input id="typing-input" type="text" autocomplete="off" autofocus placeholder="English word..."
              class="w-full px-4 py-3.5 rounded-2xl border-2 border-slate-200 focus:border-orange-500 outline-none text-center text-lg font-bold">
            <div id="typing-feedback" class="text-sm font-bold min-h-[24px]"></div>
            <div class="flex justify-center gap-3">
              <button type="button" onclick="VocabApp.hintTyping()" class="px-4 py-2.5 rounded-xl bg-slate-100 text-slate-700 text-sm font-semibold">Yordam (1-harf)</button>
              <button type="submit" class="px-6 py-2.5 rounded-xl bg-orange-500 text-white text-sm font-bold hover:bg-orange-600">Tekshirish</button>
            </div>
          </form>
        </div>
      `;
      setTimeout(() => document.getElementById('typing-input')?.focus(), 30);
    }

    else if (mode === 'quiz') {
      if (!quizState.list.length) startQuiz();
      const q = quizState.list[quizState.qIdx];
      if (!q) {
        stage.innerHTML = `
          <div class="bg-white rounded-3xl border border-orange-100 p-8 text-center max-w-lg mx-auto">
            <div class="text-4xl mb-3">🏆</div>
            <h3 class="text-2xl font-extrabold text-slate-900 mb-2">Test yakunlandi!</h3>
            <p class="text-slate-600 mb-6">Natija: <span class="font-extrabold text-orange-600">${quizState.score} / ${quizState.list.length}</span></p>
            <button type="button" onclick="VocabApp.restartQuiz()" class="px-6 py-3 rounded-xl bg-orange-500 text-white font-bold">Qayta topshirish</button>
          </div>
        `;
        return;
      }
      stage.innerHTML = `
        <div class="bg-white rounded-3xl border border-orange-100 p-6 md:p-10 shadow-sm max-w-2xl mx-auto">
          <div class="flex justify-between text-xs font-bold text-slate-400 mb-4">
            <span>Savol ${quizState.qIdx + 1} / ${quizState.list.length}</span>
            <span class="text-emerald-600">Ball: ${quizState.score}</span>
          </div>
          <div class="text-2xl font-extrabold text-slate-900 text-center mb-6">${esc(q.word.en)}</div>
          <div class="grid sm:grid-cols-2 gap-3">
            ${q.opts.map(o => `
              <button type="button" onclick="VocabApp.answerQuiz(this, ${o.id === q.word.id})"
                class="p-4 rounded-2xl border-2 border-slate-200 hover:border-orange-400 text-left font-semibold transition">
                ${esc(getTranslation(o))}
              </button>
            `).join('')}
          </div>
        </div>
      `;
    }

    else if (mode === 'chase') {
      startChase(stage);
    }
  }

  function startQuiz() {
    const pool = [...filtered].sort(() => Math.random() - 0.5).slice(0, 10);
    quizState = {
      list: pool.map(word => ({ word, opts: [word, ...pickDistractors(word, 3)].sort(() => Math.random() - 0.5) })),
      qIdx: 0,
      score: 0,
      answered: false,
    };
  }

  function stopChase() {
    if (sc.raf) {
      cancelAnimationFrame(sc.raf);
      sc.raf = 0;
    }
  }

  function ensureChaseStyles() {
    if (document.getElementById('umu-chase-css')) return;
    const st = document.createElement('style');
    st.id = 'umu-chase-css';
    st.textContent = `
      .ch-wrap{max-width:880px;margin:0 auto}
      .ch-meta{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;color:#64748b;font-size:14px;margin:6px 2px 10px}
      .ch-tg{display:flex;gap:6px;flex-wrap:wrap}
      .ch-tg button{background:#fff;border:1px solid #cbd5e1;border-radius:10px;padding:5px 10px;font-size:13px;font-weight:600;cursor:pointer}
      .ch-tg button[aria-pressed="true"]{background:#ffedd5;border-color:#FF7A00;color:#9a3412;font-weight:700}
      .ch-stage{position:relative;border-radius:18px;overflow:hidden;border:1px solid #cbd5e1;background:#120b34}
      #cv{display:block;width:100%;aspect-ratio:16/9}
      @media(max-width:560px){#cv{aspect-ratio:4/3}}
      #hud{position:absolute;left:0;right:0;top:0;display:flex;justify-content:space-between;align-items:flex-start;padding:8px 12px;pointer-events:none;color:#fff;text-shadow:0 1px 3px #000;font-weight:700}
      .hl{font-size:18px;letter-spacing:2px}
      .dng{display:flex;flex-direction:column;align-items:center;gap:2px;width:32%}
      .dng small{font-size:10px;letter-spacing:.12em}
      .dng i{display:block;width:100%;height:8px;background:rgba(255,255,255,.28);border-radius:9px;overflow:hidden}
      .dng b{display:block;height:100%;width:0;border-radius:9px}
      .hr{text-align:right;font-size:15px;line-height:1.3}
      #ov{position:absolute;inset:0;display:none;align-items:center;justify-content:center;pointer-events:none;text-align:center;padding:10px}
      .ovbox{background:rgba(10,10,25,.68);color:#fff;padding:14px 22px;border-radius:16px}
      .ovt{font-size:clamp(26px,7vw,46px);font-weight:900;letter-spacing:.04em}
      .ovbox.bad .ovt{color:#fb7185}
      .ovbox.good .ovt{color:#fde047}
      #chp{margin-top:12px;background:#fff;border:1px solid #e2e8f0;border-radius:20px;padding:20px;text-align:center;box-shadow:0 4px 20px rgba(15,23,42,.04)}
      #chp .ch-tag{font-size:12px;padding:3px 10px;border-radius:99px;background:#ffedd5;color:#9a3412;font-weight:600}
      #chp .ch-lang{font-size:11px;letter-spacing:.1em;color:#ea580c;font-weight:700;margin-top:10px}
      #chp .ch-mean{font-size:clamp(18px,4vw,24px);font-weight:700;color:#1e293b}
      #ch-ans{width:100%;margin-top:14px;padding:12px 16px;font-size:18px;border:2px solid #cbd5e1;border-radius:14px;background:#f8fafc;color:#1e293b}
      #ch-ans:focus{outline:none;border-color:#FF7A00;background:#fff}
      .ch-row{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin-top:14px}
      .ch-btn{background:#fff;border:1px solid #cbd5e1;border-radius:12px;padding:9px 15px;font-weight:700;font-size:14px;cursor:pointer}
      .ch-btn.primary{background:#FF7A00;color:#fff;border-color:#FF7A00;box-shadow:0 4px 12px rgba(255,122,0,.25)}
      .ch-fb{margin-top:12px;padding:12px 14px;border-radius:12px;text-align:left;background:#fdecec;color:#dc2626}
      .ch-diff{font-family:ui-monospace,Consolas,monospace;font-size:18px;margin-top:6px;overflow-x:auto}
      .ch-diff div{white-space:nowrap}
      .ch-diff small{display:inline-block;width:68px;font:12px system-ui;color:#64748b}
      .ch-c.ok{color:#16a34a}
      .ch-c.no{color:#dc2626;text-decoration:underline}
      .ch-c.miss{color:#64748b}
      .ch-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(110px,1fr));gap:8px;margin:12px 0}
      .ch-grid div{background:#fff7ed;border:1px solid #fed7aa;border-radius:12px;padding:10px;font-size:13px;color:#64748b}
      .ch-grid b{display:block;font-size:22px;color:#1e293b}
    `;
    document.head.appendChild(st);
  }

  let AC = null;
  let chSfx = true;
  function ac() {
    if (!AC) {
      const C = window.AudioContext || window.webkitAudioContext;
      if (C) { try { AC = new C(); } catch {} }
    }
    if (AC && AC.state === 'suspended') { try { AC.resume(); } catch {} }
    return AC;
  }
  function tone(f, d, type, vol, when, slideTo) {
    const a = ac(); if (!a) return;
    const t = a.currentTime + (when || 0), o = a.createOscillator(), g = a.createGain();
    o.type = type || 'sine'; o.frequency.setValueAtTime(f, t);
    if (slideTo) o.frequency.exponentialRampToValueAtTime(slideTo, t + d);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(vol || 0.06, t + 0.01);
    g.gain.exponentialRampToValueAtTime(0.0001, t + d);
    o.connect(g); g.connect(a.destination); o.start(t); o.stop(t + d + 0.03);
  }
  function sfx(k) {
    if (!chSfx) return;
    switch (k) {
      case 'ok': tone(660, .09, 'triangle', .08); tone(990, .14, 'triangle', .08, .08); break;
      case 'ok2': tone(520, .1, 'triangle', .06); break;
      case 'coin': tone(1318, .05, 'square', .025); tone(1760, .08, 'square', .025, .05); break;
      case 'bad': tone(240, .28, 'sawtooth', .07, 0, 110); break;
      case 'bad2': tone(180, .12, 'square', .04); break;
      case 'caught': tone(320, .5, 'sawtooth', .08, .05, 60); tone(110, .7, 'square', .05, .15, 40); break;
      case 'win': [523, 659, 784, 1047].forEach((f, i) => tone(f, .18, 'triangle', .08, i * .1)); break;
      case 'start': tone(392, .08, 'triangle', .06); tone(587, .12, 'triangle', .06, .08); break;
    }
  }

  const baseEn = en => String(en || '').replace(/\(.*?\)/g, '').replace(/\s+/g, ' ').trim();
  const normEn = s => baseEn(s).toLowerCase().replace(/[’‘`]/g, "'").replace(/[^a-z0-9'\s]/g, ' ').replace(/\s+/g, ' ').trim();
  function diffHTML(typed, target) {
    const tStr = typed.trim(); let a = '', b = '';
    const sp = c => c === ' ' ? '&nbsp;' : esc(c);
    for (let i = 0; i < Math.max(tStr.length, target.length); i++) {
      const x = tStr[i], y = target[i];
      const ok = x !== undefined && y !== undefined && x.toLowerCase() === y.toLowerCase();
      a += x === undefined ? '<span class="ch-c miss">_</span>' : `<span class="ch-c ${ok ? 'ok' : 'no'}">${sp(x)}</span>`;
      if (y !== undefined) b += ok ? `<span class="ch-c ok">${sp(y)}</span>` : '<span class="ch-c no">•</span>';
    }
    return `<div class="ch-diff"><div><small>You typed</small>${a}</div><div><small>Pattern</small>${b}</div></div>`;
  }

  const GAP = { 3: .85, 2: .55, 1: .3, 0: 0 };
  let chLen = '10';
  const newCh = () => ({ phase: 'setup', queue: [], qi: 0, lives: 3, score: 0, coins: 0, done: 0, first: 0, firstOk: 0, streak: 0, best: 0, missed: [], state: 'ask', diff: '', win: false, overAt: 0 });
  let ch = newCh();
  const sc = {
    t: 0, off: 0, speed: 5, boost: 0, ph: 0, g: .85, gT: .85, lunge: 0, shake: 0, flash: 0, lane: 0, runX: 0, pX: 0, jump: 0, laneT: 0, caught: 0, win: 0, coinCool: 0, coins: [], floats: [], raf: 0, last: 0,
    city: Array.from({ length: 26 }, (_, i) => ({ x: i / 26 + Math.random() * .02, w: .025 + Math.random() * .03, h: .03 + Math.random() * .09 }))
  };

  function rr(c, x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
  function ln_(c, x1, y1, x2, y2, col, w) { c.strokeStyle = col; c.lineWidth = w; c.lineCap = 'round'; c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2, y2); c.stroke(); }
  function dot(c, x, y, r, col) { c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, Math.PI * 2); c.fill(); }

  function drawRunner(c, x, y, s, ph, o) {
    c.save(); c.translate(x, y); c.scale(s, s);
    if (o.tilt) c.rotate(o.tilt);
    const mv = o.still ? 0 : 1, bob = mv ? -Math.abs(Math.sin(ph)) * 3 : 0;
    for (const sd of [-1, 1]) {
      const p = mv * Math.sin(ph + (sd > 0 ? Math.PI : 0)), lift = Math.max(0, p) * 15;
      ln_(c, sd * 7, -44 + bob, sd * 7, -7 - lift, '#334155', 10);
      ln_(c, sd * 7, -6 - lift, sd * 7, -3 - lift, '#f8fafc', 11);
    }
    c.translate(0, bob);
    rr(c, -15, -82, 30, 42, 9); c.fillStyle = '#FF7A00'; c.fill();
    rr(c, -10, -78, 20, 26, 5); c.fillStyle = '#14b8a6'; c.fill();
    for (const sd of [-1, 1]) {
      const w = Math.sin(ph + (sd > 0 ? 0 : Math.PI)) * 9 * mv;
      if (o.up) { const u = Math.sin(ph * .8 + sd) * 3; ln_(c, sd * 16, -76, sd * 23, -102 + u, '#FF7A00', 8); dot(c, sd * 23, -104 + u, 4, '#f1c9a0'); }
      else { ln_(c, sd * 16, -76, sd * 21, -56 + w, '#FF7A00', 8); dot(c, sd * 21, -54 + w, 4, '#f1c9a0'); }
    }
    dot(c, 0, -92, 11, '#f1c9a0');
    c.fillStyle = '#3b2a1a'; c.fillRect(-10, -95, 20, 7);
    c.fillStyle = '#ef4444'; c.beginPath(); c.arc(0, -94, 12, Math.PI, 0); c.closePath(); c.fill();
    c.restore();
  }
  function drawInspector(c, x, y, s, ph) {
    c.save(); c.translate(x, y); c.scale(s, s);
    const bob = -Math.abs(Math.sin(ph)) * 3;
    for (const sd of [-1, 1]) {
      const p = Math.sin(ph + (sd > 0 ? Math.PI : 0)), lift = Math.max(0, p) * 16;
      ln_(c, sd * 8, -46 + bob, sd * 8, -8 - lift, '#111827', 11);
      ln_(c, sd * 8, -7 - lift, sd * 8, -3 - lift, '#000', 12);
    }
    c.translate(0, bob);
    rr(c, -18, -86, 36, 46, 8); c.fillStyle = '#1e40af'; c.fill();
    c.fillStyle = '#facc15'; c.fillRect(-18, -64, 36, 5);
    for (const sd of [-1, 1]) {
      const w = Math.sin(ph * 1.3 + (sd > 0 ? 0 : 1.7)) * 5;
      ln_(c, sd * 19, -80, sd * 25, -104 + w, '#1e40af', 10);
      dot(c, sd * 25, -106 + w, 5.5, '#f1c9a0');
    }
    dot(c, 0, -97, 12, '#e0b48a');
    rr(c, -14, -116, 28, 13, 4); c.fillStyle = '#0f172a'; c.fill();
    c.restore();
  }
  function drawDog(c, x, y, s, ph) {
    c.save(); c.translate(x, y); c.scale(s, s);
    const bob = -Math.abs(Math.sin(ph)) * 5;
    for (const sd of [-1, 1]) {
      const p = Math.sin(ph + (sd > 0 ? Math.PI * .6 : 0)), lift = Math.max(0, p) * 10;
      ln_(c, sd * 7, -14 + bob, sd * 8, -3 - lift, '#92400e', 6);
    }
    c.translate(0, bob);
    c.fillStyle = '#b45309'; c.beginPath(); c.ellipse(0, -22, 16, 11, 0, 0, Math.PI * 2); c.fill();
    dot(c, 0, -36, 9.5, '#b45309');
    c.restore();
  }

  function chDraw(cv) {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const W = cv.clientWidth, H = cv.clientHeight;
    if (!W || !H) return;
    const pw = Math.round(W * dpr), ph = Math.round(H * dpr);
    if (cv.width !== pw || cv.height !== ph) { cv.width = pw; cv.height = ph; }
    const c = cv.getContext('2d');
    c.setTransform(dpr, 0, 0, dpr, 0, 0);
    c.clearRect(0, 0, W, H);
    const hor = H * .3, span = H - hor, cx = W / 2, lw = W * .17, ZF = 26, ZN = .3;
    const pt = (x, h, z) => [cx + x * lw / z, hor + span * (1 - h) / z];
    const poly = (a, f) => { c.beginPath(); a.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); c.closePath(); c.fillStyle = f; c.fill(); };
    const mod = (a, b) => ((a % b) + b) % b;
    c.save();
    if (sc.shake > 0) c.translate((Math.random() - .5) * sc.shake * 14, (Math.random() - .5) * sc.shake * 14);

    const gr = c.createLinearGradient(0, 0, 0, hor);
    gr.addColorStop(0, '#120b34'); gr.addColorStop(.6, '#4b2a7a'); gr.addColorStop(1, '#f08a5d');
    c.fillStyle = gr; c.fillRect(-20, -20, W + 40, hor + 20);
    c.fillStyle = '#1b1240';
    sc.city.forEach(b => c.fillRect(b.x * W, hor - b.h * H, b.w * W, b.h * H + 1));
    c.fillStyle = '#1f2430'; c.fillRect(-20, hor, W + 40, span + 20);
    poly([pt(-2, 0, ZN), pt(-2, 0, ZF), pt(2, 0, ZF), pt(2, 0, ZN)], '#343a48');
    poly([pt(-1.6, 0, ZN), pt(-1.6, 0, ZF), pt(1.6, 0, ZF), pt(1.6, 0, ZN)], '#262b36');
    for (let i = 0; i < 34; i++) {
      const z = ZN + mod(i * .7 - sc.off, 23.8);
      poly([pt(-1.5, 0, z), pt(1.5, 0, z), pt(1.5, 0, z + .2), pt(-1.5, 0, z + .2)], '#6b4f3a');
    }
    for (const l of [-1, 0, 1]) for (const s of [-.28, .28]) {
      const x = l + s;
      poly([pt(x - .03, 0, ZN), pt(x - .03, 0, ZF), pt(x + .03, 0, ZF), pt(x + .03, 0, ZN)], '#b6c2d1');
    }
    const g = Math.max(0, sc.g - sc.lunge * .18);
    const zr = 2 + .5 * g, zp = zr - (zr - 1.1) * g, zd = zp + (zr - zp) * .5;
    const ground = z => hor + span / z, sUnit = z => .62 * span / z / 100;
    const items = [];
    sc.coins.forEach(k => items.push({
      z: k.z, f: () => {
        const p = pt(k.lane, .16, k.z), r = .1 * lw / k.z, w = Math.max(.25, Math.abs(Math.cos(sc.t * 7 + k.z * 3)));
        c.fillStyle = '#fbbf24'; c.beginPath(); c.ellipse(p[0], p[1], r * w, r, 0, 0, Math.PI * 2); c.fill();
      }
    }));
    const still = sc.speed < .4, lost = (ch.phase === 'caught' || (ch.phase === 'over' && !ch.win)), cheer = (ch.phase === 'escaping' || (ch.phase === 'over' && ch.win));
    const rX = cx + sc.runX * lw / zr, rGY = ground(zr), rS = sUnit(zr);
    const jp = Math.sin(Math.PI * sc.jump) * .2 * span / zr;
    items.push({
      z: zr, f: () => {
        drawRunner(c, rX, rGY - jp, rS, sc.ph, { still: still && !cheer, tilt: lost ? Math.min(.4, sc.caught * .5) : 0, up: lost || cheer });
      }
    });
    const dX = cx + ((sc.runX + sc.pX) / 2 + .3 * (1 - g)) * lw / zd, dGY = ground(zd), dS = sUnit(zd);
    items.push({ z: zd - .0001, f: () => drawDog(c, dX, dGY, dS, sc.ph * 1.5 + 1) });
    const iX = cx + (sc.pX - .3 * (1 - g)) * lw / zp, iGY = ground(zp), iS = sUnit(zp) * 1.1;
    items.push({ z: zp - .0002, f: () => drawInspector(c, iX, iGY, iS, sc.ph * 1.05 + .8) });
    items.sort((a, b) => b.z - a.z).forEach(it => it.f());

    sc.floats.forEach(f => {
      c.save(); c.globalAlpha = Math.max(0, Math.min(1, f.life));
      c.font = `800 ${Math.round(Math.max(14, W * .035))}px system-ui,sans-serif`; c.textAlign = 'center';
      const fy = rGY - jp - 112 * rS - f.dy;
      c.fillStyle = f.col; c.fillText(f.t, rX, fy); c.restore();
    });
    c.restore();
    if (sc.flash > 0) { c.fillStyle = `rgba(220,38,38,${Math.min(1, sc.flash) * .38})`; c.fillRect(0, 0, W, H); }
    const d = document.getElementById('dngfill');
    if (d) { const gg = Math.max(0, Math.min(1, sc.g)); d.style.width = ((1 - gg) * 100) + '%'; d.style.background = `hsl(${Math.round(gg * 120)},85%,50%)`; }
  }

  function chNewLane() { const o = [-1, 0, 1].filter(l => l !== sc.lane); sc.lane = o[Math.floor(Math.random() * o.length)]; }
  function chStep(dt) {
    sc.t += dt;
    let tgt = 5;
    if (ch.phase === 'play') tgt = 7 + Math.min(ch.streak, 10) * .45;
    else if (ch.phase === 'caught' || (ch.phase === 'over' && !ch.win)) tgt = 0;
    else if (ch.phase === 'escaping') tgt = 15;
    else if (ch.phase === 'over') tgt = 8;
    sc.boost = Math.max(0, sc.boost - dt * 1.4);
    const want = tgt > 0 ? tgt + sc.boost * 8 : 0;
    sc.speed += (want - sc.speed) * Math.min(1, dt * (want === 0 ? 5 : 3));
    if (want === 0 && sc.speed < .05) sc.speed = 0;
    sc.off += sc.speed * dt;
    if (sc.speed > .2) sc.ph += dt * (5 + sc.speed * 1.1);
    sc.g += (sc.gT - sc.g) * Math.min(1, dt * (sc.gT < sc.g ? 10 : 2.2));
    sc.lunge = Math.max(0, sc.lunge - dt * 2.2);
    sc.shake = Math.max(0, sc.shake - dt * 1.6);
    sc.flash = Math.max(0, sc.flash - dt * 2.6);
    sc.runX += (sc.lane - sc.runX) * Math.min(1, dt * 9);
    sc.pX += (sc.runX - sc.pX) * Math.min(1, dt * 4);
    if (sc.jump > 0) { sc.jump += dt / .6; if (sc.jump >= 1) sc.jump = 0; }
    if (ch.phase === 'setup' || (ch.phase === 'over' && ch.win)) {
      sc.laneT += dt; if (sc.laneT > 2.4) { sc.laneT = 0; chNewLane(); sc.jump = sc.jump || .001; }
    }
    sc.coinCool -= dt;
    const zr = 2 + .5 * Math.max(0, sc.g);
    for (let i = sc.coins.length - 1; i >= 0; i--) {
      const k = sc.coins[i];
      k.z -= sc.speed * dt; k.lane += (sc.runX - k.lane) * Math.min(1, dt * 5);
      if (k.z < zr + .25) { sc.coins.splice(i, 1); if (sc.coinCool <= 0) { sfx('coin'); sc.coinCool = .07; } }
      else if (k.z < .4) sc.coins.splice(i, 1);
    }
    for (let i = sc.floats.length - 1; i >= 0; i--) {
      const f = sc.floats[i]; f.dy += 40 * dt; f.life -= dt * 1.1;
      if (f.life <= 0) sc.floats.splice(i, 1);
    }
    if (ch.phase === 'caught') {
      sc.caught += dt;
      if (sc.caught > 1.6) {
        ch.phase = 'over'; ch.overAt = performance.now();
        saveGameBest(ch.score);
        chRefresh();
      }
    } else if (ch.phase === 'escaping') {
      sc.win += dt;
      if (sc.win > 1.5) {
        ch.phase = 'over'; ch.overAt = performance.now();
        saveGameBest(ch.score);
        chRefresh();
      }
    }
  }
  function chLoop(now) {
    sc.raf = 0;
    const cv = document.getElementById('cv');
    if (mode !== 'chase' || !cv) return;
    const dt = Math.min(.05, (now - (sc.last || now)) / 1000); sc.last = now;
    chStep(dt); chDraw(cv);
    sc.raf = requestAnimationFrame(chLoop);
  }
  function chEnsureLoop() { if (!sc.raf) { sc.last = 0; sc.raf = requestAnimationFrame(chLoop); } }

  function chHud() {
    return `<div class="hl">${'❤️'.repeat(Math.max(0, ch.lives))}${'🖤'.repeat(Math.max(0, 3 - ch.lives))}</div>
      <div class="dng"><small>DANGER</small><i><b id="dngfill"></b></i></div>
      <div class="hr">⭐ ${ch.score}<br>🪙 ${ch.coins}</div>`;
  }
  function chPanel() {
    if (ch.phase === 'setup') {
      const o = (v, tLbl) => `<option value="${v}" ${chLen === v ? 'selected' : ''}>${tLbl}</option>`;
      return `<h2 style="font-size:20px;font-weight:800;margin-bottom:6px">🏃 Chase Mode</h2>
        <p style="color:#475569;font-size:14px;margin-bottom:10px">Type the English word and press Enter. <b>3 mistakes and you're caught!</b></p>
        <label style="font-size:14px;font-weight:600">Words per run <select id="chlen" onchange="VocabApp.chSetLen(this.value)" style="margin-left:8px;padding:6px 10px;border:1px solid #cbd5e1;border-radius:10px">${o('10', '10')}${o('20', '20')}${o('all', 'All (' + filtered.length + ')')}</select></label>
        <div class="ch-row"><button type="button" class="ch-btn primary" onclick="VocabApp.chStartRun()">Start run ↵</button></div>`;
    }
    if (ch.phase === 'over') {
      const acc = ch.first ? Math.round(ch.firstOk / ch.first * 100) : 0;
      return `<h2 style="font-size:22px;font-weight:800">${ch.win ? '🎉 You escaped!' : '🚨 CAUGHT! Game Over'}</h2>
        <div class="ch-grid"><div><b>${ch.score}</b>Score</div><div><b>${ch.coins}</b>Coins</div><div><b>${ch.done}/${ch.queue.length}</b>Survived</div><div><b>${acc}%</b>Accuracy</div></div>
        <div class="ch-row"><button type="button" class="ch-btn primary" onclick="VocabApp.chStartRun()">▶ Play Again ↵</button><button type="button" class="ch-btn" onclick="VocabApp.chMenu()">Menu</button></div>`;
    }
    if (ch.phase === 'escaping') return '<h2 style="font-size:20px;font-weight:800">🎉 Run complete!</h2><p style="color:#475569;margin-top:6px">You escaped the inspector!</p>';
    const total = ch.queue.length, w = ch.queue[Math.min(ch.qi, total - 1)], live = ch.phase === 'play', learn = ch.state === 'learn';
    let fb = '';
    if (ch.phase === 'caught') fb = `<div class="ch-fb">✗ <b>Caught!</b> Correct answer: <b style="font-size:20px">${esc(w.en)}</b>${ch.diff}</div>`;
    else if (learn) fb = `<div class="ch-fb">✗ <b>Mistake!</b> Correct answer: <b style="font-size:20px">${esc(w.en)}</b><br><small>Retype it to keep running ↵</small>${ch.diff}</div>`;
    return `<div style="display:flex;justify-content:space-between;align-items:center;font-size:13px;color:#64748b"><span>Word ${Math.min(ch.qi + 1, total)} / ${total}</span><span class="ch-tag">${esc(catLabel(w.category_id))}</span></div>
      <div class="ch-lang">${esc(transLang.toUpperCase())}</div><div class="ch-mean">${esc(getTranslation(w))}</div>
      ${live ? '<div class="ch-row"><button type="button" class="ch-btn" onclick="VocabApp.speakChase()">🔊 Listen</button></div>' : ''}
      ${live ? `<input id="ch-ans" type="text" autocomplete="off" autocapitalize="off" spellcheck="false" onkeydown="if(event.key==='Enter'){event.preventDefault();VocabApp.chSubmit();}" placeholder="${learn ? 'Retype the correct answer' : 'Type the English word, press Enter'}">` : ''}
      ${fb}
      ${live ? `<div class="ch-row"><button type="button" class="ch-btn primary" onclick="VocabApp.chSubmit()">${learn ? 'Retype ↵' : 'Run! ↵'}</button></div>` : ''}`;
  }
  function chRefresh() {
    const hud = document.getElementById('hud'), ov = document.getElementById('ov'), p = document.getElementById('chp');
    if (!hud || !ov || !p) return;
    hud.innerHTML = chHud();
    let o = '';
    if (ch.phase === 'setup') o = '<div class="ovbox"><div class="ovt">🏃 CHASE MODE</div><div>Don\'t get caught!</div></div>';
    else if (ch.phase === 'over') o = ch.win
      ? `<div class="ovbox good"><div class="ovt">🎉 ESCAPED!</div><div>Score ${ch.score}</div></div>`
      : `<div class="ovbox bad"><div class="ovt">🚨 CAUGHT!</div><div>Game Over · Score ${ch.score}</div></div>`;
    ov.innerHTML = o; ov.style.display = o ? 'flex' : 'none';
    p.innerHTML = chPanel();
    if (mode === 'chase' && ch.phase === 'play') {
      const a = document.getElementById('ch-ans');
      if (a && document.activeElement !== a) a.focus();
    }
  }
  function chAdvance() {
    ch.done++; ch.qi++; ch.state = 'ask'; ch.diff = '';
    if (ch.qi >= ch.queue.length) {
      ch.phase = 'escaping'; sc.win = 0; sc.boost = 1.5; sc.gT = 1; ch.win = true; sfx('win');
    }
    chRefresh();
  }
  function startChase(stage) {
    ensureChaseStyles();
    if (ch.phase === 'play' || ch.phase === 'caught' || ch.phase === 'escaping') {
      ch = newCh();
      sc.gT = .85;
    }
    stage.innerHTML = `
      <div class="ch-wrap">
        <div class="ch-meta">
          <span>🏃 Type the English word before the inspector catches you!</span>
          <span class="ch-tg">
            <button type="button" id="sfxBtn" onclick="VocabApp.chToggleSfx()" aria-pressed="${chSfx}">🔔 SFX</button>
            <button type="button" id="chAutoBtn" onclick="VocabApp.chToggleAuto()" aria-pressed="${autoVoice}">🗣 Auto-speak</button>
          </span>
        </div>
        <div class="ch-stage"><canvas id="cv"></canvas><div id="hud"></div><div id="ov"></div></div>
        <div id="chp"></div>
      </div>`;
    chRefresh();
    chEnsureLoop();
  }

  return {
    async init() {
      try {
        progressMap = JSON.parse(localStorage.getItem('umu_guest_progress') || '{}');
      } catch { progressMap = {}; }

      const sel = document.getElementById('vocab-tlang-select');
      if (sel) sel.value = transLang;

      try {
        const data = await api('/public/vocab');
        categories = data.categories || [];
        allWords = data.words || [];
      } catch {
        categories = [];
        allWords = [];
      }

      if (window.currentUser) {
        await this.syncUserProgress();
      }
      this.renderCategories();
      updateStatsUI();
      applyFilter(true);

      document.addEventListener('keydown', e => {
        if (['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement?.tagName)) return;
        const vocabSec = document.getElementById('sec-vocab');
        if (vocabSec && vocabSec.classList.contains('hidden')) return;
        if (e.code === 'Space' && mode === 'flashcards') { e.preventDefault(); this.flip(); }
        else if (e.code === 'ArrowRight') this.next();
        else if (e.code === 'ArrowLeft') this.prev();
        else if (e.code === 'ArrowUp' && mode === 'flashcards') { e.preventDefault(); this.rate('mastered'); }
        else if (e.code === 'ArrowDown' && mode === 'flashcards') { e.preventDefault(); this.rate('missed'); }
        else if (e.key.toLowerCase() === 'r') this.speakCurrent();
      });
    },

    async syncUserProgress() {
      try {
        const rows = await api('/progress');
        rows.forEach(r => {
          if (r.kind === 'word') progressMap[r.ref_id] = r.status;
          if (r.kind === 'game' && r.score > gameBest) gameBest = r.score;
        });
        updateStatsUI();
      } catch {}
    },

    renderCategories() {
      const sel = document.getElementById('vocab-cat-select');
      if (!sel) return;
      const cur = sel.value || 'all';
      sel.innerHTML = `<option value="all">${esc(t('vocab_all_words'))} (${allWords.length})</option>`
        + categories.map(c => {
          const cnt = allWords.filter(w => w.category_id === c.id).length;
          return `<option value="${c.id}" ${String(c.id) === cur ? 'selected' : ''}>${esc(tr(c.name, currentLang))} (${cnt})</option>`;
        }).join('');
    },

    setMode(m) {
      mode = m;
      if (m === 'quiz') startQuiz();
      document.querySelectorAll('.vmode-btn').forEach(b => {
        const act = b.dataset.mode === m;
        b.className = act
          ? 'vmode-btn px-4 py-2.5 rounded-xl text-sm font-bold bg-orange-500 text-white shadow-sm'
          : 'vmode-btn px-4 py-2.5 rounded-xl text-sm font-semibold bg-white text-slate-700 border border-slate-200 hover:border-orange-300';
      });
      renderStage();
    },

    setTransLang(lang) {
      transLang = lang;
      localStorage.setItem('umu_vocab_tlang', lang);
      renderStage();
    },

    onFilterChange() {
      chunkIndex = 0;
      applyFilter(true);
    },

    onChunkSelect(val) {
      chunkIndex = Number(val) || 0;
      applyFilter(true);
    },

    toggleChunk() {
      chunkMode = !chunkMode;
      chunkIndex = 0;
      const btn = document.getElementById('vocab-chunk-btn');
      if (btn) {
        btn.textContent = `✂️ ${chunkMode ? t('vocab_chunk_on') : t('vocab_chunk_off')}`;
        btn.classList.toggle('border-orange-400', chunkMode);
        btn.classList.toggle('bg-orange-50', chunkMode);
      }
      applyFilter(true);
    },

    shuffle() {
      filtered = [...filtered].sort(() => Math.random() - 0.5);
      idx = 0;
      flipped = false;
      renderStage();
    },

    toggleSlow() {
      slowSpeech = !slowSpeech;
      const btn = document.getElementById('vocab-slow-btn');
      if (btn) btn.classList.toggle('bg-emerald-100', slowSpeech);
    },

    setAccent(val) { voiceAccent = val; },
    setAutoVoice(val) { autoVoice = val === 'auto'; },
    speakCurrent() { if (filtered[idx]) speak(filtered[idx].en); },

    flip() {
      flipped = !flipped;
      renderStage();
    },

    next() {
      if (!filtered.length) return;
      idx = (idx + 1) % filtered.length;
      flipped = false;
      renderStage();
    },

    prev() {
      if (!filtered.length) return;
      idx = (idx - 1 + filtered.length) % filtered.length;
      flipped = false;
      renderStage();
    },

    async rate(status) {
      const w = filtered[idx];
      if (!w) return;
      if (status === 'mastered') {
        streak += 1;
        if (streak > bestStreak) {
          bestStreak = streak;
          localStorage.setItem('umu_best_streak', String(bestStreak));
        }
      } else {
        streak = 0;
      }
      await saveWordStatus(w.id, status);
      this.next();
    },

    async answerLearn(btn, isCorrect) {
      const w = filtered[idx];
      btn.classList.remove('border-slate-200');
      if (isCorrect) {
        btn.classList.add('border-emerald-500', 'bg-emerald-50', 'text-emerald-800');
        streak += 1;
        await saveWordStatus(w.id, 'mastered');
      } else {
        btn.classList.add('border-rose-500', 'bg-rose-50', 'text-rose-800');
        streak = 0;
        await saveWordStatus(w.id, 'missed');
      }
      setTimeout(() => this.next(), 650);
    },

    hintTyping() {
      const w = filtered[idx];
      const inp = document.getElementById('typing-input');
      if (w && inp) {
        inp.value = w.en.slice(0, Math.min(2, w.en.length));
        inp.focus();
      }
    },

    async checkTyping(e) {
      e.preventDefault();
      const w = filtered[idx];
      const inp = document.getElementById('typing-input');
      const fb = document.getElementById('typing-feedback');
      if (!w || !inp || !fb) return;
      const clean = s => s.toLowerCase().replace(/[^a-z0-9]/g, '');
      if (clean(inp.value) === clean(w.en)) {
        fb.className = 'text-sm font-bold text-emerald-600';
        fb.textContent = `✓ To'g'ri! (${w.en})`;
        speak(w.en);
        await saveWordStatus(w.id, 'mastered');
        setTimeout(() => this.next(), 800);
      } else {
        fb.className = 'text-sm font-bold text-rose-600';
        fb.textContent = `✗ To'g'ri javob: ${w.en}`;
        await saveWordStatus(w.id, 'missed');
      }
    },

    answerQuiz(btn, ok) {
      if (quizState.answered) return;
      quizState.answered = true;
      if (ok) {
        quizState.score += 1;
        btn.classList.add('border-emerald-500', 'bg-emerald-50');
      } else {
        btn.classList.add('border-rose-500', 'bg-rose-50');
      }
      setTimeout(() => {
        quizState.qIdx += 1;
        quizState.answered = false;
        renderStage();
      }, 650);
    },

    restartQuiz() {
      startQuiz();
      renderStage();
    },

    chSetLen(val) {
      chLen = val;
    },

    chToggleSfx() {
      chSfx = !chSfx;
      ac();
      const b = document.getElementById('sfxBtn');
      if (b) b.setAttribute('aria-pressed', String(chSfx));
    },

    chToggleAuto() {
      autoVoice = !autoVoice;
      const b = document.getElementById('chAutoBtn');
      if (b) b.setAttribute('aria-pressed', String(autoVoice));
    },

    speakChase() {
      if (ch.phase === 'play' && ch.queue.length) {
        const w = ch.queue[Math.min(ch.qi, ch.queue.length - 1)];
        if (w) speak(w.en);
      }
    },

    chMenu() {
      ch = newCh();
      sc.gT = .85;
      chRefresh();
    },

    chStartRun() {
      ac();
      const pool = [...filtered].sort(() => Math.random() - 0.5);
      const cnt = chLen === 'all' ? pool.length : Math.min(+chLen, pool.length);
      ch = Object.assign(newCh(), { phase: 'play', queue: pool.slice(0, cnt) });
      sc.coins.length = 0; sc.floats.length = 0; sc.caught = 0; sc.win = 0;
      sc.boost = .8; sc.g = Math.max(sc.g, .3); sc.gT = GAP[3];
      sfx('start');
      chRefresh();
    },

    async chSubmit() {
      if (ch.phase !== 'play') return;
      const a = document.getElementById('ch-ans'); if (!a) return;
      const val = a.value; if (!val.trim()) return;
      ac();
      const w = ch.queue[ch.qi];
      if (!w) return;
      const ok = normEn(val) === normEn(w.en);
      if (ch.state === 'ask') {
        ch.first++;
        if (ok) {
          ch.firstOk++; ch.streak++; if (ch.streak > ch.best) ch.best = ch.streak;
          const pts = 10 + Math.min(ch.streak - 1, 10) * 2, gain = 3 + (ch.streak >= 5 ? 2 : 0);
          ch.score += pts; ch.coins += gain;
          streak += 1;
          if (streak > bestStreak) {
            bestStreak = streak;
            localStorage.setItem('umu_best_streak', String(bestStreak));
          }
          saveWordStatus(w.id, 'mastered');
          sfx('ok'); if (autoVoice) speak(w.en);
          sc.boost = 1; sc.gT = Math.min(.97, Math.min(sc.gT + .05, GAP[ch.lives] + .14));
          chNewLane(); sc.jump = .001;
          for (let i = 0; i < gain; i++) sc.coins.push({ lane: sc.lane, z: 7 + i * .55 });
          sc.floats.push({ t: '+' + pts, dy: 0, life: 1, col: '#fde047' });
          chAdvance();
        } else {
          ch.lives = Math.max(0, ch.lives - 1); ch.streak = 0; streak = 0;
          saveWordStatus(w.id, 'missed');
          ch.diff = diffHTML(val, baseEn(w.en)); sc.flash = 1; sc.shake = .5; sc.lunge = 1; sc.boost = 0; sc.gT = GAP[ch.lives];
          sfx('bad'); if (autoVoice) speak(w.en);
          if (ch.lives <= 0) { ch.phase = 'caught'; sc.caught = 0; sc.gT = 0; ch.win = false; sfx('caught'); }
          else ch.state = 'learn';
          chRefresh();
        }
      } else {
        if (ok) { if (autoVoice) speak(w.en); sfx('ok2'); chAdvance(); }
        else { ch.diff = diffHTML(val, baseEn(w.en)); sfx('bad2'); chRefresh(); }
      }
    },

    resetProgress() {
      progressMap = {};
      streak = 0;
      localStorage.removeItem('umu_guest_progress');
      updateStatsUI();
      renderStage();
    },

    refreshTexts() {
      this.renderCategories();
      renderStage();
    }
  };
})();

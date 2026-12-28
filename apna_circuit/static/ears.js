// The page's ears. They notice when someone starts to speak, even while the app is talking, and when they have finished.
// Nothing leaves the page here. Only the last half second is held in memory, until someone speaks.
(root => {
  // One step is 20 milliseconds of sound, given as its loudness from 0 to 1.
  function Judge({ quiet = 70, most = 1000 } = {}) {
    let floor = .004, echo = .004, talked = 0, last = [], on = false, loudSteps = 0, still = 0, steps = 0, over = false, line = 0, first = [], top = 0;
    return {
      get on() { return on; },
      reset() { last = []; on = false; talked = 0; },
      // `talking`: the app's own voice is playing now. Some of it always comes back through the microphone.
      take(level, talking) {
        if (!on) {
          talked = talking ? talked + 1 : 0;
          if (talked === 1) { last = []; echo = Math.max(echo * .7, floor); }
          if (!talking && first && first.push(level) >= 10) { floor = Math.min(.02, Math.max(.003, Math.min(...first))); first = null; }      // how loud this room is when nobody speaks
          line = talking ? Math.max(.015, floor * 2.2, echo * 2) : Math.max(.009, floor * 2.2);
          const learning = talking ? talked <= 20 : !!first, loud = !learning && level > line;
          if (talking) { if (!loud) echo = Math.max(level, echo * .995); }
          else floor = level < floor ? floor * .9 + level * .1 : Math.min(.03, floor * 1.002);
          last.push(loud); if (last.length > 16) last.shift();
          if (last.filter(Boolean).length < (talking ? 12 : 8)) return '';
          on = true; over = talking; loudSteps = last.filter(Boolean).length; still = 0; steps = 0; last = []; top = level; line = Math.max(.009, floor * 2.2);      // the app is quiet from here on
          return 'start';
        }
        steps++; floor = level < floor ? floor * .9 + level * .1 : Math.min(.03, floor * 1.002); line = Math.max(line, floor * 2.2);      // a fan that starts now is not taken for speech for ever
        if (level > Math.max(line * .6, top * .25)) {               // against how loud this person is, so a TV behind them is not them
          top = Math.max(level, top * .998); loudSteps++; still = 0; } else still++;
        const small = loudSteps < (over ? 17 : 10);             // a cough, a chair, or a small "haan" while the app talks
        if (small && still >= 25) { on = false; talked = 0; return 'short'; }
        if (still >= quiet || steps >= most) { on = false; talked = 0; return 'end'; }
        return '';
      },
      get over() { return over; },
    };
  }
  const loudness = x => { let s = 0; for (const v of x) s += v * v; return Math.sqrt(s / (x.length || 1)); };
  // 16,000 samples a second is all that speech needs, and it is quick to send on a phone.
  function wav(pieces, rate) {
    const n = pieces.reduce((a, p) => a + p.length, 0), all = new Float32Array(n), step = rate / 16000, len = Math.floor(n / step), v = new DataView(new ArrayBuffer(44 + len * 2));
    let at = 0; for (const p of pieces) { all.set(p, at); at += p.length; }
    const w = (i, t) => [...t].forEach((c, k) => v.setUint8(i + k, c.charCodeAt(0)));
    w(0, 'RIFF'); v.setUint32(4, 36 + len * 2, true); w(8, 'WAVEfmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true); v.setUint32(24, 16000, true); v.setUint32(28, 32000, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true); w(36, 'data'); v.setUint32(40, len * 2, true);
    for (let i = 0; i < len; i++) { const a = Math.floor(i * step), b = Math.max(a + 1, Math.floor((i + 1) * step)); let s = 0; for (let k = a; k < b; k++) s += all[k]; v.setInt16(44 + i * 2, Math.max(-1, Math.min(1, s / (b - a))) * 32767, true); }
    return new Blob([v], { type: 'audio/wav' });
  }
  const CODE = "registerProcessor('ears',class extends AudioWorkletProcessor{constructor(){super();this.b=new Float32Array(Math.round(sampleRate/50));this.n=0}process(i){const x=i[0][0];if(x)for(const v of x){this.b[this.n++]=v;if(this.n===this.b.length){this.port.postMessage(this.b.slice());this.n=0}}return true}})";
  const ready = new WeakMap();
  // Calls step(sound) for every 20 milliseconds. Returns a way to stop.
  async function follow(ctx, stream, step) {
    if (!ctx.audioWorklet) throw new Error('old browser');
    if (!ready.has(ctx)) { const u = URL.createObjectURL(new Blob([CODE], { type: 'text/javascript' })); ready.set(ctx, ctx.audioWorklet.addModule(u).finally(() => URL.revokeObjectURL(u))); }
    try { await ready.get(ctx); } catch (e) { ready.delete(ctx); throw e; }
    const from = ctx.createMediaStreamSource(stream), node = new AudioWorkletNode(ctx, 'ears', { numberOfOutputs: 1 });
    node.port.onmessage = e => step(e.data); from.connect(node); node.connect(ctx.destination);      // it gives out silence; without this some browsers never run it
    return () => { node.port.onmessage = null; from.disconnect(); node.disconnect(); };
  }
  // Hands-free: start() when they begin, short() if it was nothing, end(sound, over) with everything they have said since the last answer.
  // What they said is kept in pieces until answered() is called, so a sentence with a pause in it can be asked again as one.
  // A piece that was not sent yet is never dropped. One request holds at most 27 seconds, because Saaras hears up to 30.
  const MOST = 1350, size = a => a.reduce((n, p) => n + p.x.length, 0);
  async function open({ ctx, stream, talking, start, short, end, level }) {
    const judge = Judge(), before = [], said = []; let kept = [], over = false;
    const keepIt = () => { if (!kept.length) over = judge.over; kept.push({ x: said.splice(0), sent: false }); };
    const sound = () => { if (size(kept) > MOST) kept = kept.filter(p => !p.sent); const go = []; for (const p of kept) { if (go.length && size(go) + p.x.length > MOST) break; go.push(p); } go.forEach(p => { p.sent = true; }); return wav(go.flatMap(p => p.x), ctx.sampleRate); };
    const give = () => end(sound(), over);
    const stop = await follow(ctx, stream, x => {
      const l = loudness(x); level?.(l);
      const what = judge.take(l, talking());
      if (judge.on || what) { if (what === 'start') said.push(...before.splice(0)); said.push(x); }
      else { before.push(x); if (before.length > 25) before.shift(); }
      if (what === 'start') start();
      if (what === 'short') { said.length = 0; short(); }
      if (what === 'end') { keepIt(); end(null, over); }
    });
    return { get hearing() { return judge.on; }, get due() { return kept.some(p => !p.sent); }, give, sound, answered() { kept = kept.filter(p => !p.sent); },
      rest() { if (judge.on && said.length) keepIt(); }, close() { stop(); stream.getTracks().forEach(t => t.stop()); } };
  }
  // For a recording started with a tap: shows that the microphone hears them, and says when they have gone quiet.
  async function watch({ ctx, stream, level, quiet, after = 2200 }) {
    const judge = Judge({ quiet: after / 20, most: 1e9 }); let spoke = false;
    return follow(ctx, stream, x => { const l = loudness(x); level?.(l); const what = judge.take(l, false); if (what === 'end' && !spoke) { spoke = true; quiet(); } });
  }
  // The same for a page with one button. Gives back a way to stop.
  let own = null;
  function mind(btn, stream, stop, after) {
    let off = null, done = false; const end = () => { done = true; btn.style.removeProperty('--lv'); off?.(); off = null; };
    try { own ??= new (window.AudioContext || window.webkitAudioContext)(); own.resume(); watch({ ctx: own, stream, after, level: l => btn.style.setProperty('--lv', Math.min(1, l * 7).toFixed(2)), quiet: () => { if (!done) stop(); } }).then(x => { if (done) x(); else off = x; }).catch(() => {}); } catch { }
    return end;
  }
  root.Ears = { mind, Judge, wav, open, watch, loudness };
})(typeof window === 'undefined' ? globalThis : window);

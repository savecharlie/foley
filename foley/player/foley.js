// foley.js: play cut sounds in a web game. No dependencies. MIT.
//   const sfx = foley('sfx/', { kick: 3, land: 3, knock: 2, bell: 0 }, ['roll', 'rail']);      // kick: 3 means kick_1.ogg to kick_3.ogg; 0 means bell.ogg
//   addEventListener('pointerdown', sfx.unlock); addEventListener('keydown', sfx.unlock);      // phones play nothing before a touch
//   sfx.play('kick', { vol: 0.8, rate: 1 });      sfx.hum('roll', speed / 16, 0.7 + speed / 28);      // call hum every frame for a loop: loudness, pitch
//   sfx.heard      // { kick: 4, land: 2 }: how often each one was asked for. Check this after a test game: it is how you find the hook you forgot.
function foley(base, takes, loopNames = [], { ext = '.ogg', gain = 1 } = {}) {
  const buf = {}, turn = {}, heard = {}, loops = {}; let ac = null, out = null, held = false;
  const load = (f) => fetch(base + f + ext).then((r) => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); }).then((b) => ac.decodeAudioData(b)).then((b) => (buf[f] = b)).catch((e) => console.warn('foley: no sound ' + f, e));
  function unlock() { if (ac) { if (ac.state === 'suspended' && !held) ac.resume(); return; } const A = window.AudioContext || window.webkitAudioContext; if (!A) return; ac = new A(); out = ac.createDynamicsCompressor(); out.threshold.value = -9; out.ratio.value = 8; const g = ac.createGain(); g.gain.value = gain; g.connect(out); out.connect(ac.destination); out.input = g;
    for (const k in takes) if (!takes[k]) load(k); else for (let i = 1; i <= takes[k]; i++) load(k + '_' + i);
    for (const k of loopNames) load(k).then(() => { if (!buf[k]) return; const n = ac.createBufferSource(), v = ac.createGain(); n.buffer = buf[k]; n.loop = true; v.gain.value = 0; n.connect(v); v.connect(out.input); n.start(); loops[k] = { n, v }; });
    document.addEventListener('visibilitychange', () => { document.hidden ? ac.suspend() : held || ac.resume(); }); }
  function play(k, { vol = 1, rate = 1, vary = 0.04, delay = 0 } = {}) { if (vol < 0.02) return; if (!(k in takes)) { console.warn('foley: unknown sound ' + k); return; } heard[k] = (heard[k] || 0) + 1; if (!ac) return; const f = takes[k] ? k + '_' + (1 + (turn[k] = ((turn[k] ?? -1) + 1) % takes[k])) : k; if (!buf[f]) return; const n = ac.createBufferSource(), v = ac.createGain(); n.buffer = buf[f]; n.playbackRate.value = rate * (1 - vary + Math.random() * vary * 2); v.gain.value = vol; n.connect(v); v.connect(out.input); n.start(ac.currentTime + delay); }
  function hum(k, vol, rate = 1) { const l = loops[k]; if (!l) return; l.v.gain.setTargetAtTime(Math.max(0, Math.min(1, vol)), ac.currentTime, 0.05); l.n.playbackRate.setTargetAtTime(rate, ac.currentTime, 0.08); }
  const mute = (on = !held) => { held = on; if (ac) on ? ac.suspend() : ac.resume(); return held; };
  const ready = (k) => !!(loops[k] || buf[k] || buf[k + '_1']);      // loaded yet? the first tap comes before the files do
  return { unlock, play, hum, mute, heard, ready };
}
if (typeof module !== 'undefined') module.exports = foley;

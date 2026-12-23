// 情绪的声音：每种情绪一段无尽的合成声景，切换时交叉淡入淡出。
// 各段响度校正，让切换时听感一致
const LEVEL = { drop: 3, breath: .85, glass: 1.4, bowl: 2.4, string: .85, reverse: .95, choir: 1.15, piano: 2, fizz: 2.2, drone: .42, rain: 1, clap: 2.2, qin: 2, box: 1.9, rush: .5, fire: 1.5, deep: .9, dawn: .9 };

export function moodSynth(x, out) {
  const dest = x.createDynamicsCompressor(); dest.threshold.value = -14; dest.ratio.value = 5; dest.connect(out);
  const rate = x.sampleRate, nb = x.createBuffer(1, rate * 3, rate), nd = nb.getChannelData(0); for (let i = 0; i < nd.length; i++) nd[i] = Math.random() * 2 - 1;
  const ir = x.createBuffer(2, rate * 3, rate); for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / d.length) ** 3.2; }
  const rv = x.createConvolver(); rv.buffer = ir; const wet = x.createGain(); wet.gain.value = .55; rv.connect(wet).connect(dest);
  let cur = null;
  const R = (a, b) => a + Math.random() * (b - a), pick = a => a[Math.floor(Math.random() * a.length)];
  function group() {
    const g = x.createGain(), nodes = [], timers = new Set(); g.gain.value = 0; g.connect(dest); g.connect(rv); let live = true;
    const lfo = (param, hz, amt) => { const o = x.createOscillator(), a = x.createGain(); o.frequency.value = hz; a.gain.value = amt; o.connect(a).connect(param); o.start(); nodes.push(o); };
    return { g, nodes,
      pad(fs, type, vol, cut, hz = .1) { const lp = x.createBiquadFilter(), v = x.createGain(); lp.type = "lowpass"; lp.frequency.value = cut; v.gain.value = vol; lfo(v.gain, hz, vol * .45); fs.forEach((f, i) => { const o = x.createOscillator(); o.type = type; o.frequency.value = f; o.detune.value = (i % 2 ? 5 : -5); o.connect(lp); o.start(); nodes.push(o); }); lp.connect(v).connect(g); },
      wash(type, f, vol, hz = .1, depth = .5, Q = .6) { const n = x.createBufferSource(), b = x.createBiquadFilter(), v = x.createGain(); n.buffer = nb; n.loop = true; b.type = type; b.frequency.value = f; b.Q.value = Q; v.gain.value = vol; lfo(v.gain, hz, vol * depth); n.connect(b).connect(v).connect(g); n.start(); nodes.push(n); },
      tone(f0, f1, at, dec, vol, type = "sine", when = 0) { const o = x.createOscillator(), v = x.createGain(), t = x.currentTime + when; o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + at + dec); v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(vol, t + at); v.gain.exponentialRampToValueAtTime(.0003, t + at + dec); o.connect(v).connect(g); o.start(t); o.stop(t + at + dec + .05); },
      hiss(type, f, dec, vol, when = 0) { const n = x.createBufferSource(), b = x.createBiquadFilter(), v = x.createGain(), t = x.currentTime + when; n.buffer = nb; b.type = type; b.frequency.value = f; v.gain.setValueAtTime(vol, t); v.gain.exponentialRampToValueAtTime(.0003, t + dec); n.connect(b).connect(v).connect(g); n.start(t, Math.random() * 2); n.stop(t + dec + .05); },
      every(a, b, fn, first = .2) { const go = () => { if (!live) return; fn(); const id = setTimeout(() => { timers.delete(id); go(); }, R(a, b) * 1000); timers.add(id); }; const id = setTimeout(go, first * 1000); timers.add(id); },
      stop() { live = false; timers.forEach(clearTimeout); g.gain.cancelScheduledValues(x.currentTime); g.gain.setTargetAtTime(0, x.currentTime, .5); setTimeout(() => { nodes.forEach(n => { try { n.stop(); } catch {} }); g.disconnect(); }, 2800); } };
  }
  const B = {
    drop: s => { s.wash("lowpass", 260, .05); s.every(1.1, 3.4, () => { const f = R(620, 1150); s.tone(f, f * 1.9, .004, .11, .20); s.tone(f * .5, f * .52, .004, .5, .05); }); },
    breath: s => { s.pad([174.6, 220, 261.6], "sine", .055, 900, .09); s.wash("bandpass", 480, .16, .16, .9, .7); },
    glass: s => { s.pad([523.3, 784, 1046.5], "sine", .022, 4000, .07); s.every(1.6, 4, () => { const f = pick([1046.5, 1174.7, 1568, 1760, 2093]); s.tone(f, f * .999, .006, 2.8, .07); s.tone(f * 2.76, f * 2.75, .004, 1, .018); }); },
    bowl: s => { s.wash("lowpass", 330, .10, .07, .6); s.every(8, 13, () => [[196, .17, 7], [196 * 2.71, .06, 4.5], [196 * 5.15, .022, 2.4]].forEach(([f, v, d]) => s.tone(f, f * .998, .02, d, v)), .6); },
    string: s => { s.pad([73.4, 110, 110.6, 146.8], "sawtooth", .055, 330, .08); s.every(1.02, 1.02, () => { s.tone(62, 40, .008, .20, .34); s.tone(56, 36, .008, .22, .22, "sine", .24); }); },
    reverse: s => { s.pad([220, 277.2, 329.6], "sine", .035, 1200, .06); s.every(1.5, 3, () => { const f = pick([440, 554.4, 659.3, 740, 987.8]); s.tone(f, f * 1.003, 1.3, .09, .10, "triangle"); }); },
    choir: s => { s.pad([146.8, 220, 293.7, 370, 440], "triangle", .035, 1100, .11); s.every(4, 7, () => [1, 2, 2.4, 3, 4.2].forEach((k, i) => s.tone(293.7 * k, 293.7 * k * .999, .005, 4.4 - i * .6, .07 / (i + 1))), .5); },
    piano: s => { s.wash("lowpass", 700, .02); const N = [220, 261.6, 329.6, 392, 440, 523.3]; let k = 2; s.every(.75, 1.9, () => { k = Math.max(0, Math.min(5, k + pick([-2, -1, 1, 2]))); const f = N[k]; s.tone(f, f, .006, 2.1, .13, "triangle"); s.tone(f * 2, f * 2, .004, .9, .025); }); },
    fizz: s => { s.wash("highpass", 6000, .018, .3); s.every(.03, .16, () => s.hiss("bandpass", R(3000, 8500), .025, R(.05, .20))); s.every(1.6, 3.2, () => { const f = R(380, 800); s.tone(f, f * 2.1, .003, .07, .20); }); },
    drone: s => { s.pad([41.2, 55, 61.7, 82.4], "sawtooth", .13, 190, .06); s.wash("lowpass", 420, .30, .10, .8); s.wash("bandpass", 900, .05, .17, .9); },
    rain: s => { s.wash("highpass", 1500, .035, .09, .3); s.wash("lowpass", 500, .05); s.pad([164.8, 246.9, 329.6], "sine", .035, 800, .05); s.every(.05, .32, () => s.hiss("bandpass", R(1800, 5200), .03, R(.03, .12))); },
    qin: s => { s.wash("lowpass", 420, .035, .06); const N = [98, 110, 130.8, 146.8, 164.8, 196, 220]; s.every(1.3, 4.2, () => { const f = pick(N), g = Math.random() < .4 ? 1.122 : 1; s.tone(f * g, f, .004, 3.4, .15, "triangle"); s.tone(f * 2 * g, f * 2, .003, 1.7, .05); s.tone(f * 3.01, f * 3, .002, .5, .025); s.hiss("bandpass", 1800, .02, .06); }); },
    box: s => { s.pad([174.6, 261.6, 349.2], "sine", .022, 1400, .08); const N = [698.5, 784, 880, 1046.5, 1174.7, 1396.9]; s.every(.36, 1.1, () => { const f = pick(N); s.tone(f, f, .002, 1.3, .055); s.tone(f * 4.1, f * 4.1, .001, .18, .012); }); s.every(1.15, 1.15, () => { s.tone(66, 44, .006, .16, .15); s.tone(60, 40, .006, .18, .10, "sine", .27); }); },
    rush: s => { s.pad([55, 82.4, 110], "sawtooth", .14, 420, .9); s.wash("bandpass", 900, .22, .55, .8, .8); s.every(.23, .23, () => s.tone(110, 55, .003, .09, .22, "triangle")); s.every(1.2, 2.6, () => s.hiss("bandpass", R(700, 2600), .55, .30)); },
    fire: s => { s.pad([130.8, 196, 246.9], "sine", .035, 700, .07); s.wash("lowpass", 300, .09, .4, .4); s.every(.05, .5, () => s.hiss("bandpass", R(900, 3600), R(.01, .05), R(.05, .26))); },
    deep: s => { s.pad([55, 82.4, 123.5], "sine", .10, 300, .05); s.wash("lowpass", 240, .20, .06, .7); s.every(4, 8, () => { const f = R(170, 300); s.tone(f, f * R(.6, 1.6), 1.2, 2.2, .07); }, 1); s.every(.7, 2.4, () => { const f = R(300, 700); s.tone(f, f * 1.6, .01, .12, .035); }); },
    dawn: s => { s.pad([146.8, 220, 293.7, 440], "sine", .05, 1600, .055); s.pad([587.3, 880], "sine", .010, 3000, .08); s.wash("lowpass", 600, .03, .07); s.every(2.4, 6, () => { const f = R(2400, 3400); for (let i = 0; i < 3; i++) s.tone(f, f * 1.18, .01, .07, .022, "sine", i * .13); }, 1.5); },
    clap: s => { const N = [392, 440, 523.3, 587.3, 659.3, 784]; let i = 0; const beat = 1 / 1.05 / 2; s.every(beat, beat, () => { const b = i++ % 8; if (b % 2 === 0) s.tone(120, 48, .003, .16, .34); if (b % 4 === 2) { s.hiss("bandpass", 1500, .10, .5); s.hiss("bandpass", 1700, .08, .3, .018); } if (Math.random() < .8) { const f = pick(N); s.tone(f, f, .003, .28, .13); s.tone(f * 4, f * 4, .002, .06, .03); } }); }
  };
  return { set(name) { if (cur?.name === name) return; cur?.s.stop(); cur = null; if (!name || !B[name]) return; const s = group(); B[name](s); s.g.gain.setTargetAtTime(LEVEL[name], x.currentTime, .6); cur = { name, s }; } };
}

// 动效引擎：13 段循环动画。每段是 (g, t) => 画一帧，g 里有画布、尺寸和 R()。
// 用法：const m = createMotion(engine, recipes); m.draw(canvas, "split", 秒数, 宽度, 主体)
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const seg = (t, a, b) => clamp((t - a) / (b - a));
const mix = (a, b, t) => a + (b - a) * t;
const E = { io: u => u * u * (3 - 2 * u), out: u => 1 - (1 - u) ** 3, expo: u => u >= 1 ? 1 : 1 - 2 ** (-9 * u), in2: u => u * u,
  back: u => { const c = 1.9; return u <= 0 ? 0 : u >= 1 ? 1 : 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2; } };
// 关键帧：[[秒, 值], ...]
const kf = (t, ks, ease = E.io) => { if (t <= ks[0][0]) return ks[0][1];
  for (let i = 1; i < ks.length; i++) if (t < ks[i][0]) return mix(ks[i - 1][1], ks[i][1], ease(seg(t, ks[i - 1][0], ks[i][0]))); return ks.at(-1)[1]; };
const hx = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const cmix = (a, b, t) => "#" + hx(a).map((v, i) => Math.round(clamp(mix(v, hx(b)[i], t), 0, 255)).toString(16).padStart(2, "0")).join("");
const rnd = i => { const x = Math.sin(i * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
const SANS = '"Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif', SERIF = '"Noto Serif SC","Songti SC",serif', HAND = '"Long Cang","Kaiti SC",cursive';

export const DUR = { quiet: 10, small: 6.5, hard: 6.5, hand: 8, dusk: 9, split: 8, pour: 9, stretch: 8, chain: 7.5, type: 7.5, pull: 8.5, sweep: 9, sound: 10 };
export const STILL = { quiet: 6, small: 5.8, hard: 5.9, hand: 1.2, dusk: 3, split: .7, pour: 4.6, stretch: 5.2, chain: 2.9, type: .62, pull: 3.2, sweep: 3.1, sound: 4 };

// 声音事件：[秒, 类型]，网页用合成音播放
export const HITS = { small: [[1, "whoosh"], [2.7, "tick"], [3.4, "tick"], [3.95, "tick"], [4.5, "tick"]], hard: [[0, "thump"], [.95, "thump"], [1.75, "thump"], [2.35, "thump"], [2.85, "thump"], [3.3, "thump"], [4.35, "boom"]],
  split: [0, 1, 2, 3, 4, 5, 6, 7].map(i => [i, i % 2 ? "tick" : "thump"]), pour: Array.from({ length: 60 }, (_, i) => [.4 + i * .14 + rnd(i) * .1, "pop"]), stretch: Array.from({ length: 10 }, (_, i) => [.9 + i * .5, i % 2 ? "tick" : "thump"]),
  chain: [...Array.from({ length: 9 }, (_, i) => [1.35 + i * .33, "clack"]), [5, "bell"]], type: [0, .32, .56, .8, 1.7, 1.94, 2.36, 2.6, 3.3, 3.72, 3.98, 4.24, 4.5, 5.12, 5.36, 5.6, 5.84, 6.14].map((v, i) => [v, i % 4 ? "tick" : "thump"]),
  pull: [[1.2, "whoosh"], [2.4, "whoosh"], [3.6, "whoosh"], [4.8, "whoosh"], [6, "whoosh"], [6.5, "bell"]], sweep: [[.2, "hum"], [2.9, "hum"], [5.6, "hum"]] };

export const shade = (hex, t = .35) => cmix(hex, "#3a1020", t);
// 折行：先按标点断句，放不下再均分；纯英文按单词断
export function wrap(s, n) {
  s = String(s).trim(); const len = x => [...x].length; if (len(s) <= n && !s.includes("\n")) return [s];
  if (!/[\u3400-\u9fff]/.test(s)) { const out = [""]; for (const w of s.split(/\s+/)) { if (out.at(-1) && len(out.at(-1)) + len(w) >= n) out.push(w); else out[out.length - 1] = (out.at(-1) + " " + w).trim(); } return out; }
  const even = x => { const c = [...x], k = Math.ceil(c.length / n), m = Math.ceil(c.length / k); return Array.from({ length: k }, (_, i) => c.slice(i * m, (i + 1) * m).join("")).filter(Boolean); };
  const out = []; for (const p of s.split(/(?<=[，。！？；\n])/).map(x => x.trim()).filter(Boolean)) for (const q of even(p)) { if (out.length && len(out.at(-1)) + len(q) <= n) out[out.length - 1] += q; else out.push(q); } return out;
}
const plain = s => [...s.replace(/[\s，。！？、；：,.!?;:“”"']/g, "")];

export function createMotion(eng, recipes) {
  const B = Object.fromEntries(recipes.map(r => [r.id, r])), cache = new Map();
  const glc = eng.canvas;
  const make = (id, knob, color) => ({ knob: { ...B[id].knob, ...knob }, color: { ...B[id].color, ...color } });
  // 单个主体的抠图，带颜色缓存
  function sprite(kind, a, b, px, o = {}) {
    const key = [kind, a, b, px, JSON.stringify(o)].join(); if (cache.has(key)) return cache.get(key);
    const c = document.createElement("canvas"); c.width = c.height = px;
    eng.render(make("small", { size: kind === 1 ? .62 : .8, x: .5, y: .5, az: -38, el: 46, soft: .55, fill: .62, contrast: .1, horizon: .5, grain: 0, ...o.knob }, { a, b, light: "#ffffff", ground: o.ground || "#ffffff" }), kind, px, px, 2, { matte: 1, gloss: o.gloss || 0, turn: o.turn || 0 });
    c.getContext("2d").drawImage(glc, 0, 0); cache.set(key, c); return c;
  }
  // 把抠图画在脚底位置 (x, y)，h 是主体高度
  function put(g, sp, x, y, h, rot = 0, sx = 1, sy = 1) { const s = h / .8, c = g.c; c.save(); c.translate(x, y); c.rotate(rot); c.scale(sx, sy); c.drawImage(sp, -s / 2, -s * .9, s, s); c.restore(); }
  function spin(g, sp, x, y, h, rot) { const s = h / .8, c = g.c; c.save(); c.translate(x, y); c.rotate(rot); c.drawImage(sp, -s / 2, -s / 2, s, s); c.restore(); }
  function word(g, s, x, y, size, o = {}) { const c = g.c; c.save(); c.globalAlpha = o.alpha ?? 1; c.fillStyle = o.color || "#111"; c.textAlign = o.align || "left"; c.textBaseline = "middle";
    c.font = `${o.weight || 900} ${size * g.W}px ${o.font || SANS}`; c.translate(x * g.W, y * g.H); c.rotate(o.rot || 0); c.scale(o.sx || 1, o.sy || 1);
    const L = s.split("\n"), wide = Math.max(...L.map(l => c.measureText(l).width)), fit = Math.min(1, (o.max || .92) * g.W / wide); if (fit < 1) c.scale(fit, fit);
    L.forEach((l, i) => c.fillText(l, 0, (i - (o.mid ? (L.length - 1) / 2 : 0)) * size * g.W * (o.lead || 1.15))); c.restore(); }
  const kind = g => g.kind;
  const me = (g, a, b, px, o) => sprite(g.kind, g.b?.a || a, g.b?.b || b, px, o);
  const NAME = { quiet: [.94, "#2b3230", .034], hand: [.94, "#1c2560", .05], dusk: [.93, "#fff", .06], pour: [.13, "#14213f", .12], stretch: [.13, "#27386f", .1], pull: [.07, "#fff", .07], sweep: [.9, "#eafcff", .085], sound: [.07, "#e2f5bd", .06], split: [.93, "#fff", .07] };
  const shadow = (g, x, y, rx, ry, a) => { const c = g.c; c.fillStyle = `rgba(20,20,40,${a})`; c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, 7); c.fill(); };

  const S = {
    // 空寂：镜头不动，只有光在走
    quiet(g, t) {
      const w = seg(t, 0, 10);
      g.R(make("quiet", { az: kf(t, [[0, -112], [10, -18]], u => u), el: kf(t, [[0, 9], [5, 27], [10, 36]]), size: mix(.15, .12, w), soft: mix(.45, .8, w) },
        { low: cmix("#f3dfc4", "#e9ebe6", E.io(seg(t, 0, 6))), light: cmix("#ffd9a8", "#fff6e6", seg(t, 0, 6)), sky: cmix("#aebcc0", "#c3cdca", seg(t, 0, 6)) }), {});
      word(g, g.b ? wrap(g.b.point, 13).join("\n") : "剩下的，留给你。", .5, .83, .036, { mid: 1, lead: 1.6, font: SERIF, weight: 400, align: "center", color: "#2b3230", alpha: E.io(seg(t, 4.2, 6)) * (1 - seg(t, 9.4, 10)) });
    },
    // 小声：先占满，再猛地缩小
    small(g, t) {
      const u = E.expo(seg(t, 1, 2.1));
      g.R(make("small", { size: mix(1.35, .17, u), x: mix(.5, .7, u), y: mix(.5, .62, u) }), { turn: (1 - u) * .5 - .1 });
      const o = { color: "#111", weight: 700 };
      word(g, g.b ? g.b.name + "。" : "今天没有大新闻。", .08, .74, .064, { max: .84, ...o, alpha: seg(t, 2.7, 2.8) });
      (g.b ? wrap(g.b.point, 15).slice(0, 4) : ["只是这一个，我们多做了三遍。", "第一遍不够好，第二遍也不够。", "第三遍就是你看到的。"]).forEach((l, i) => word(g, l, .08, .805 + i * .042, .031, { ...o, weight: 400, alpha: seg(t, 3.4 + i * .55, 3.6 + i * .55) }));
    },
    // 硬光：局部跳切，最后才给全貌和字
    hard(g, t) {
      const cuts = [[0, 2.6, .2, .3, 70, .3], [.95, 2.2, .75, .75, -75, 1.6], [1.75, 3.4, .5, .15, 55, 2.6], [2.35, 1.9, .3, .85, 80, 3.9], [2.85, 2.9, .85, .4, -60, 5], [3.3, 1.5, .5, .6, 78, .8]];
      if (t < 3.8) { const s = cuts.filter(c => c[0] <= t).at(-1), d = t - s[0];
        g.R(make("hard", { size: s[1] * (1 + d * .06), x: s[2] + d * .03, y: s[3], az: s[4] + d * 14, contrast: .5, grain: .6 }), { turn: s[5] + d * .15 }); }
      else if (t < 4.35) { g.c.fillStyle = "#070707"; g.c.fillRect(0, 0, g.W, g.H); }
      else { g.R(make("hard", { size: .92 + (t - 4.35) * .012, az: 60 + (t - 4.35) * 5 }), {}); const p = 1 + .5 * (1 - E.expo(seg(t, 4.35, 4.7)));
        const w = g.b ? wrap(g.b.name, [...g.b.name].length <= 3 ? 3 : [...g.b.name].length === 4 ? 2 : Math.ceil([...g.b.name].length / 2)).join("\n") : "再来\n一次";
        word(g, w, .06, g.b && !w.includes("\n") ? .84 : .7, .19, { max: .86, color: "#fff", sx: p, sy: p, lead: 1.1 }); }
    },
    // 手痕：每秒只画八张，线会呼吸
    hand(g, t) {
      const f = Math.floor(t * 8) / 8, a = f / 8 * Math.PI * 2;
      g.R(make("hand", { y: .49 + .016 * Math.sin(a * 3), x: .52 + .015 * Math.sin(a) }), { T: f, boil: Math.floor(t * 8) % 5 + 1, tilt: .11 * Math.sin(a * 3 + 1.1) });
      const L = [...(g.b ? ([...g.b.point].length <= 11 ? g.b.point : g.b.name) : "慢慢漂，会到的")], st = Math.min(.112, .9 / L.length);
      L.forEach((ch, i, l) => word(g, ch, .5 + (i - (l.length - 1) / 2) * st, .105 + .007 * Math.sin(a * 3 + i * .8), st * 1.03, { font: HAND, weight: 400, align: "center", color: "#1c2560" }));
    },
    // 实景：一次落日
    dusk(g, t) {
      const n = E.io(seg(t, 1, 8)), m = seg(t, 5, 9);
      g.R(make("dusk", { el: mix(25, 1.5, n), glow: mix(.95, .22, m), fill: mix(.8, .5, n), y: .27 },
        { sky: cmix("#7d9cc4", cmix("#5b5f8f", "#171b3a", m), n), low: cmix("#ffe3b0", cmix("#ff8f52", "#5a3a63", m), n), ground: cmix("#b98a68", cmix("#8a4c3f", "#262440", m), n), light: cmix("#fff0d4", "#ff9f5e", n) }), { T: t });
      word(g, g.b ? wrap(g.b.point, 16).join("\n") : "傍晚六点四十，风停了。", .06, .065, .034, { lead: 1.55, color: "#fff", weight: 500, alpha: seg(t, 1.2, 2.4) });
    },
    // 对切：左右两个世界，同一个动作
    split(g, t) {
      const P = [["hand", "hard", 0], ["small", "dusk", 2], ["hard", "quiet", 1], ["dusk", "hand", 0]], i = Math.min(3, Math.floor(t / 2)), d = t - i * 2, [l, r, k0] = P[i], k = g.b ? kind(g) : k0;
      const hop = Math.abs(Math.sin(d * Math.PI)), geo = { size: k === 1 ? .62 : .66, x: .5, y: .45 + .1 * hop, horizon: .42 }, o = { tilt: .22 * Math.sin(d * Math.PI), turn: d * .9, T: t, boil: Math.floor(t * 8) % 5 + 1 };
      const soft = { quiet: { melt: .2 }, small: { melt: .3 }, hard: { melt: .3, pool: .5 } };
      g.R(make(l, { ...geo, ...soft[l] }, l === "small" ? { ground: "#e9e6dd" } : {}), o, k);
      g.R(make(r, { ...geo, ...soft[r], ...(r === "dusk" ? { az: 158 } : {}) }), o, k, .5);
    },
    // 倾泻：两百多个真的在弹
    pour(g, t) {
      const c = g.c, { W, H } = g, hz = H * .25; let s = c.createLinearGradient(0, 0, 0, hz); s.addColorStop(0, "#8fc4ea"); s.addColorStop(1, "#e6f3f6"); c.fillStyle = s; c.fillRect(0, 0, W, hz + 1);
      s = c.createLinearGradient(0, hz, 0, H); s.addColorStop(0, "#d6d3cb"); s.addColorStop(1, "#f4f1ea"); c.fillStyle = s; c.fillRect(0, hz, W, H - hz);
      const cols = [["#e8413a", "#a81f2c"], ["#ffb81c", "#f07c1a"], ["#2f9e5b", "#14663f"], ["#2a62d8", "#152f8c"], ["#f27fb2", "#cf3d84"], ["#fff3d6", "#f0c98a"], ["#17b3b0", "#0b6b77"], ["#8a4fd0", "#4a2391"]];
      const own = g.b && [[g.b.a, g.b.b], [cmix(g.b.a, "#ffffff", .45), g.b.a], [cmix(g.b.a, "#fff6e0", .82), cmix(g.b.a, "#ffffff", .4)], [cmix(g.b.a, "#101030", .35), cmix(g.b.b, "#101030", .45)]];
      const sp = (own ? [0, 1, 0, 2, 0, 3, 1, 0].map(i => own[i]) : cols).map(([a, b]) => sprite(g.kind, a, b, 200)), L = [];
      for (let i = 0; i < 300; i++) { const T0 = rnd(i) * 7.2 - 2.4, v = 1.25 + rnd(i + 500) * .6, d = t - T0; if (d < 0) continue;
        const z = 7.2 - d * v; if (z < .55) continue; const per = .62 + rnd(i + 900) * .3, u = (d / per) % 1, b = (.55 + rnd(i + 300) * .75) * 4 * u * (1 - u);
        L.push({ z, x: (rnd(i + 100) - .5) * (2.6 + z * .7) + Math.sin(i) * d * .06, b, i, rot: d * (3 + rnd(i + 70) * 4) * (i % 2 ? 1 : -1) }); }
      L.sort((p, q) => q.z - p.z);
      const f = H * .62; for (const p of L) { const x = W / 2 + p.x * f / p.z * .62, y0 = hz + f / p.z * 1.02, h = f * .30 / p.z; shadow(g, x + h * .25, y0, h * .34, h * .09, .22 * (1 - Math.min(.75, p.b * .6))); }
      for (const p of L) { const x = W / 2 + p.x * f / p.z * .62, y0 = hz + f / p.z * 1.02, h = f * .30 / p.z; spin(g, sp[p.i % 8], x, y0 - h * .45 - p.b * f / p.z * .8, h, p.rot); }
    },
    // 伸展：房间跟着节拍一段段长出去
    stretch(g, t) {
      const c = g.c, { W, H } = g, col = ["#f4efe4", "#ff6b4a", "#ffc83d", "#1f8a83", "#f4a7b9", "#27386f", "#ff8f3f", "#8fd0c4", "#d9385f", "#ffe08a"], n = col.length, back = 1 - E.io(seg(t, 6.6, 7.6));
      let z = 1; const zs = [.5]; for (let i = 0; i < n; i++) { const grow = i === 0 ? 1 : E.back(seg(t, .9 + (i - 1) * .5, 1.45 + (i - 1) * .5)) * back; z += (i === 0 ? .55 : .62 + i * .1) * Math.max(0, grow); zs.push(z); }
      const cx = W / 2, cy = H * .47, q = z => [cx - W * .72 / z, cx + W * .72 / z, cy - H * .62 / z, cy + H * .62 / z];
      const quad = (a, f) => { c.fillStyle = f; c.beginPath(); a.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.closePath(); c.fill(); };
      for (let i = 0; i < n; i++) { const [l, r, u, d] = q(zs[i]), [L, R, U, D] = q(zs[i + 1]); if (l === L) continue; const k = col[i];
        quad([[l, u], [r, u], [R, U], [L, U]], cmix(k, "#ffffff", .16)); quad([[l, u], [L, U], [L, D], [l, d]], cmix(k, "#1a1030", .16)); quad([[r, u], [R, U], [R, D], [r, d]], cmix(k, "#1a1030", .04)); quad([[l, d], [r, d], [R, D], [L, D]], cmix(k, "#1a1030", .24)); }
      const [l, r, u, d] = q(zs[n]); let bi = 0; for (let i = 1; i < n; i++) if (zs[i + 1] - zs[i] > .02) bi = i; quad([[l, u], [r, u], [r, d], [l, d]], cmix(col[bi], "#ffffff", .3));
      const beat = ((t - .9) / .5) % 1, on = t > .9 && t < 5.9, hop = on ? Math.sin(Math.PI * clamp(beat)) : 0, zp = 1.42, fy = q(zp)[3], h = H * .3, sq = on ? 1 - .16 * Math.exp(-beat * 9) : 1;
      shadow(g, cx, fy, h * (.36 - .1 * hop), h * .06, .35); put(g, me(g, "#ffd23f", "#f0762b", 420), cx, fy - hop * h * .34, h, on ? .12 * Math.sin((t - .9) * Math.PI / .5) : 0, 2 - sq, sq);
    },
    // 连锁：一个推一个，最后才亮
    chain(g, t) {
      const c = g.c, { W, H } = g, lit = E.out(seg(t, 5.0, 5.35)), n = 9, fy = H * .74; const X = [], hh = []; let x = .62;
      for (let i = 0; i < n; i++) { hh.push(.2 + i * .034); X.push(x); x += .155 + i * .025; }
      const hit = 1.35, step = .33, front = t < hit ? mix(.1, .62, seg(t, 0, hit)) : kf(t, X.map((v, i) => [hit + i * step, v]).concat([[hit + n * step + .3, x + .06]]), u => u), cam = Math.max(0, front - .42);
      c.fillStyle = cmix("#aeb4bb", "#ffd02e", lit); c.fillRect(0, 0, W, H); c.fillStyle = cmix("#8d949d", "#f5b400", lit); c.fillRect(0, fy, W, H - fy);
      if (lit > 0) { const bx = (x + .1 - cam) * W; c.save(); c.translate(bx, fy - W * .1); c.fillStyle = "rgba(255,255,255,.32)"; for (let i = 0; i < 12; i++) { c.rotate(Math.PI / 6); c.beginPath(); c.moveTo(0, 0); c.lineTo(W * 2, -W * .16 * lit); c.lineTo(W * 2, W * .16 * lit); c.fill(); } c.restore(); }
      const cs = ["#2f6fdd", "#e8413a", "#17a08c", "#f27fb2", "#7a4fd0"], at = v => (v - cam) * W;
      const lx = at(x + .1); c.fillStyle = "#23262b"; c.fillRect(lx - W * .09, fy - W * .035, W * .18, W * .035); c.fillStyle = cmix("#7c2a2a", "#ff3b30", lit); c.beginPath(); c.ellipse(lx, fy - W * .035, W * .062, W * mix(.05, .022, lit), 0, Math.PI, 0); c.fill();
      for (let i = n - 1; i >= 0; i--) { const h = hh[i] * W, f = seg(t, hit + i * step, hit + (i + 1.55) * step), a = E.in2(f) * (i === n - 1 ? 1.3 : 1.02), px = at(X[i]); if (px < -W * .6 || px > W * 1.3) continue;
        shadow(g, px + h * (.1 + .4 * Math.sin(a)), fy + 2, h * (.24 + .3 * Math.sin(a)), h * .035, .25);
        c.save(); c.translate(px + h * .28, fy); c.rotate(a); c.translate(-h * .28, 0); put(g, sprite(2, cs[i % 5], cmix(cs[i % 5], "#101020", .35), 320), 0, 0, h); c.restore(); }
      const rx = mix(-.2, .62 - .115, E.io(seg(t, 0, hit)) * .3 + seg(t, 0, hit) * .7), r = .075 * W; shadow(g, at(rx), fy + 2, r, r * .16, .28); spin(g, me(g, "#ffd23f", "#f0762b", 320), at(rx), fy - r * 1.02, r * 2.5, (rx + .2) * W / r * 1.337);
      if (g.b) { const u = E.back(seg(t, 5.25, 5.7)), h = W * .42; if (u > 0) { shadow(g, W * .82, fy + 2, h * .32 * u, h * .05, .28); put(g, me(g, "", "", 420), W * .82, fy, h * u); } }
      if (t > 5.45) { const p = 1 + .35 * (1 - E.expo(seg(t, 5.45, 5.75))); word(g, g.b ? g.b.name : "亮了。", .5, .26, .2, { max: .86, align: "center", color: "#1b1500", sx: p, sy: p }); }
    },
    // 快闪：一个词一个词打在拍子上
    type(g, t) {
      const c = g.c, { W, H } = g, a = "#f2ede2", k = "#141414", r = "#e4322b";
      const L = [[.32, "看", 1.05, 0], [.24, "这", .5, 1], [.24, "只", .5, 2], [.9, "*近", 0, 3], [.24, "很", .4, 1], [.42, "近", 1.5, 0], [.24, "再", .4, 2], [.7, "*远", 0, 4], [.42, "远", .1, 5], [.26, "转", .8, 6], [.26, "转", .8, 7], [.26, "转", .8, 8], [.62, "停", .9, 0], [.24, "不", .5, 1], [.24, "说", .5, 2], [.24, "废", .5, 1], [.3, "话", .5, 2], [1.35, "一只梨", .3, 0]];
      if (g.b) { const ch = plain(g.b.point).slice(0, 16), k1 = Math.ceil(ch.length / 3), k2 = Math.ceil(ch.length * 2 / 3), d0 = clamp(3.7 / ch.length, .2, .36), one = (c, i) => [d0, c, i % 5 === 0 ? .85 : .5, i % 5 === 0 ? 0 : i % 2 ? 1 : 2];
        L.length = 0; L.push(...ch.slice(0, k1).map(one), [.8, "*近", 0, 3], ...ch.slice(k1, k2).map((c, i) => one(c, i + k1)), [.7, "*远", 0, 4], ...ch.slice(k2).map((c, i) => one(c, i + k2)), [9, g.b.name, .3, 0]); }
      let i = 0, s = 0; while (i < L.length - 1 && t >= s + L[i][0]) s += L[i++][0]; const d = t - s, [, w0, z, m] = L[i], mid2 = g.b ? L.findIndex(x => x[1] === "*近") < i && i < L.findIndex(x => x[1] === "*远") : i >= 8 && i < 13, bg = mid2 ? r : a, fg = mid2 ? a : k; c.fillStyle = bg; c.fillRect(0, 0, W, H);
      const w = i === L.length - 1 && !g.b ? ["一只梨", "一杯茶", "一瓶香"][g.kind] : w0;
      if (w0[0] === "*") { const big = m === 3; g.R(make("small", { size: big ? 3 + d * .5 : .08, x: big ? .35 : .5, y: big ? .3 : .5, horizon: .9 }, { sky: a, low: a, ground: a }), { turn: d * .6 }); return; }
      const p = 1 + .16 * Math.exp(-d * 16), o = { align: "center", color: fg, sx: p, sy: p };
      if (m === 1) word(g, w, .3, .32, z, o); else if (m === 2) word(g, w, .68, .68, z, o); else if (m >= 6) word(g, w, .5, .5, z, { ...o, rot: (m - 6) * Math.PI / 2 + E.out(seg(d, 0, .2)) * Math.PI / 2 });
      else if (i === L.length - 1) { word(g, w, .5, .24, z * .8, { ...o, max: .86 }); put(g, me(g, "#d3bd3a", "#b3702d", 520), W / 2, H * .86, H * .44); } else word(g, w, .5, .51, z, o);
    },
    // 后退：取景框总差一点
    pull(g, t) {
      const st = [[0, 2.9], [1.2, 2.15], [2.4, 1.6], [3.6, 1.2], [4.8, .86], [6, .5]]; let i = 0; while (i < 5 && t >= st[i + 1][0]) i++;
      const d = t - st[i][0], prev = i ? st[i - 1][1] : st[0][1], sz = mix(prev, st[i][1], E.back(seg(d, 0, .42))), ok = i === 5 && d > .45, shake = Math.exp(-d * 7) * (i ? .006 : 0);
      g.R(make("dusk", { size: sz, x: .5, y: .47 + shake * Math.sin(d * 60), horizon: .3, az: -48, el: 34, soft: .25, fill: .5, contrast: .12, melt: 0, glow: 0, land: 0, grain: .08 }, { sky: "#1f49b8", low: "#79a9ee", ground: "#e8dcc6", a: "#e0c63c", b: "#d0602b", light: "#fff4e0" }), { turn: .3 });
      const c = g.c, { W, H } = g, m = W * .09, y0 = H * .13, y1 = H * .81, l = W * .1; c.strokeStyle = ok ? "#ffe04a" : "#fff"; c.lineWidth = W * .009; c.beginPath();
      [[m, y0, 1, 1], [W - m, y0, -1, 1], [m, y1, 1, -1], [W - m, y1, -1, -1]].forEach(([x, y, a, b]) => { c.moveTo(x + a * l, y); c.lineTo(x, y); c.lineTo(x, y + b * l); }); c.stroke();
      word(g, ok ? "拍全了。" : ["拍不全。", "退一步。", "还是不全。", "再退。", "就差一点。", "再退。"][i], .5, .895, .062, { align: "center", color: "#14213f", alpha: ok ? 1 : seg(d, .3, .36) });
    },
    // 扫光：先藏起来，让光去描轮廓
    sweep(g, t) {
      const up = E.io(seg(t, 5.6, 7)), dn = 1 - seg(t, 8.5, 9), az = kf(t, [[0, -178], [2.6, -96], [2.9, 178], [5.4, 92], [7, 52], [9, 40]]);
      g.R(make("hard", { size: .7, x: .5, y: .47, horizon: .5, az, el: kf(t, [[0, 14], [2.8, 38], [5.4, 26], [7, 40]]), soft: .16, fill: mix(.015, .34, up), contrast: .12, pool: mix(.95, .62, up), melt: 1, sat: 1, grain: .1 },
        { sky: cmix("#0d1417", "#5e7f86", up), low: cmix("#0d1417", "#6f9096", up), ground: cmix("#0a1012", "#3b565c", up), a: "#0f8f86", b: "#0a4f66", light: "#eafcff" }), { gloss: 1, turn: -.5 + t * .1 });
      if (dn < 1) { g.c.fillStyle = `rgba(6,9,10,${1 - dn})`; g.c.fillRect(0, 0, g.W, g.H); }
    },
    // 声纹：声音有多大，波纹就有多高
    sound(g, t) {
      const c = g.c, { W, H } = g, cx = W / 2, cy = H * .47, N = 17, col = i => cmix(cmix("#0d3a2c", "#2f8f5b", i / N), "#d8f0a0", Math.max(0, i / N - .55) * 1.6); c.fillStyle = "#07251d"; c.fillRect(0, 0, W, H);
      const lev = g.level || (a => .34 + .3 * Math.sin(t * Math.PI * .8 + a) ** 2 * (.5 + .5 * Math.sin(t * Math.PI * .4)) + .25 * Math.exp(-30 * ((t % 2.5) - .4) ** 2));
      for (let i = 0; i < N; i++) { const u = i / N, R = W * mix(.86, .25, u ** .8), amp = W * .15 * (1 - u * .6); c.fillStyle = col(i); c.beginPath();
        for (let k = 0; k <= 180; k++) { const a = k / 180 * Math.PI * 2, e = lev(u * 3 + .5), w = Math.sin(a * 9 + i * .55 + t * Math.PI * .4) * .5 + Math.sin(a * 23 - i * .9 - t * Math.PI * .8) * .3 + Math.sin(a * 47 + i * 2.1 + t * Math.PI * 1.2) * .2;
          const r = R + amp * e * w * (1 + .8 * Math.sin(a * 2 + i * .2)), x = cx + Math.cos(a) * r, y = cy + Math.sin(a) * r * 1.12; k ? c.lineTo(x, y) : c.moveTo(x, y); } c.closePath(); c.fill(); c.strokeStyle = cmix(col(i), "#f3ffd0", .45); c.lineWidth = W * .0035; c.stroke(); }
      c.save(); c.beginPath(); c.ellipse(cx, cy, W * .215, W * .24, 0, 0, 7); c.clip(); const s = c.createLinearGradient(0, cy - W * .24, 0, cy + W * .24); s.addColorStop(0, "#6db9e8"); s.addColorStop(1, "#e9f7ee"); c.fillStyle = s; c.fillRect(0, 0, W, H); c.restore();
      put(g, me(g, "#e2cf45", "#c76a2c", 420), cx + W * .004, cy + W * .19 - lev(1) * W * .02, W * .33, .04 * Math.sin(t * Math.PI * .8));
      word(g, g.b ? wrap(g.b.point, 16).join("\n") : "把耳朵凑近一点", .5, .93, .042, { mid: 1, lead: 1.4, align: "center", color: "#d8f0a0", weight: 500 });
    }
  };
  return {
    // half=.5 时只画右半边，用于对切
    draw(cv, id, t, w, kind = 0, opt = {}) {
      const W = w, H = Math.round(w * 1.25); if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
      const c = cv.getContext("2d"), q = opt.quality || 1, aa = opt.aa || 1;
      const g = { c, W, H, kind, level: opt.level, b: opt.brand, R(rec, o = {}, k = kind, half = 0) { const rw = Math.round(W * q), rh = Math.round(H * q); eng.render(g.b ? { ...rec, color: { ...rec.color, a: g.b.a, b: g.b.b } } : rec, k, rw, rh, aa, o);
        c.drawImage(glc, rw * half, 0, rw * (1 - half), rh, W * half, 0, W * (1 - half), H); } };
      c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; S[id](g, t);
      if (g.b && NAME[id]) { const [y, col, sz] = NAME[id], al = seg(t, DUR[id] - 1.9, DUR[id] - 1.4) * (id === "quiet" ? 1 - seg(t, 9.4, 10) : 1);
        if (id === "split" && al > 0) { c.globalAlpha = al; c.fillStyle = "#141414"; c.fillRect(0, H * .875, W, H * .125); c.globalAlpha = 1; }
        if (al > 0 && !(id === "hand" && [...g.b.point].length > 11)) word(g, g.b.name, .5, y, sz, { align: "center", color: col, alpha: al, max: .84 }); }
    }
  };
}

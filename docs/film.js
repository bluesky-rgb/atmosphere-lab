// 情绪短片：三种情绪接成一支 15 秒的片子，配字、放产品、收尾。
export const SEG = 5, CROSS = 1.4, LEN = SEG * 3;
export const RATIOS = { "9:16": 16 / 9, "4:5": 5 / 4, "1:1": 1, "16:9": 9 / 16 };
const FONT = { serif: '"Noto Serif SC","Songti SC",serif', sans: '"Noto Sans SC","PingFang SC",sans-serif', hand: '"Long Cang","Kaiti SC",cursive' };
const cl = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), ss = u => u * u * (3 - 2 * u), sg = (t, a, b) => ss(cl((t - a) / (b - a)));

export const segAt = t => Math.min(2, Math.floor(t / SEG));

function lines(s, n) { const out = []; for (const part of String(s).trim().split(/\n/)) { let l = ""; for (const ch of part) { l += ch; if ([...l].length >= n && !/[A-Za-z0-9]/.test(ch) || (/[，。！？；]/.test(ch) && [...l].length >= n * .5)) { out.push(l); l = ""; } } if (l) out.push(l); } return out.slice(0, 4); }

// 文字背后垫一层很柔的明暗，保证任何画面上都读得清
function veil(c, x, y, rx, ry, light, a) { const g = c.createRadialGradient(0, 0, 0, 0, 0, 1), k = light ? "0,0,0" : "255,255,255"; g.addColorStop(0, `rgba(${k},${a})`); g.addColorStop(.55, `rgba(${k},${a * .55})`); g.addColorStop(1, `rgba(${k},0)`); c.save(); c.translate(x, y); c.scale(rx, ry); c.fillStyle = g; c.fillRect(-1, -1, 2, 2); c.restore(); }

// spec: {steps:[情绪id×3], lines:[三句], name, img(可空)}；by: 情绪表
export function drawFilm(cv, MO, by, spec, t, W, ratio, o = {}) {
  const H = Math.round(W * ratio / 2) * 2, i = segAt(t), lt = t - i * SEG, T = 20 + t, base = { warm: o.warm || 0, deep: o.deep ?? .5, quality: o.quality || 1 };
  MO.draw(cv, spec.steps[i], T, W, H, base);
  const mixU = i < 2 ? sg(lt, SEG - CROSS, SEG) : 0; if (mixU > 0) MO.draw(cv, spec.steps[i + 1], T, W, H, { ...base, alpha: mixU });
  const c = cv.getContext("2d"), S = Math.min(W, H * .8);
  for (let k = 0; k < 2; k++) { // 前两段：一句话
    const a = sg(t, k * SEG + (k ? .5 : .7), k * SEG + (k ? 1.3 : 1.6)) * (1 - sg(t, (k + 1) * SEG - CROSS * .75, (k + 1) * SEG + .1)); if (a <= 0 || !spec.lines[k]) continue;
    const m = by[spec.steps[k]].type, L = lines(spec.lines[k], W > H ? 16 : 9), z = S * (m.font === "hand" ? .098 : m.font === "sans" ? .076 : .070), y = H * (m.y ?? .5), lh = z * 1.5; write(c, L, W / 2, y, z, lh, m, a, t - k * SEG); }
  if (i === 2 || mixU > .3) { // 第三段：产品、名字、最后一句
    const u = t - 2 * SEG, m = by[spec.steps[2]].type, light = m.light, a = sg(u, .5, 1.5), n = sg(u, 1.3, 2.1), e = sg(u, 2, 2.8), wide = W > H, img = spec.img;
    let cx = W / 2, ny = H * cl(m.y ?? .47, .17, .74);
    if (img && a > 0) { const bw = wide ? W * .34 : W * .62, bh = wide ? H * .66 : H * .44, k = Math.min(bw / img.width, bh / img.height) * (1.05 - .05 * sg(u, .5, 4.5)), w = img.width * k, h = img.height * k, px = wide ? W * .32 : W / 2, base2 = wide ? H * .82 : H * .62, lift = (1 - a) * H * .02;
      veil(c, px, base2 - h * .5, bw * .95, bh * .85, false, (light ? .13 : .38) * a); c.save(); c.globalAlpha = a; c.save(); c.translate(px, base2 - 1); c.scale(w * .52, h * .035 + 2); const g = c.createRadialGradient(0, 0, 0, 0, 0, 1); g.addColorStop(0, "rgba(10,8,20,.55)"); g.addColorStop(.6, "rgba(10,8,20,.22)"); g.addColorStop(1, "rgba(10,8,20,0)"); c.fillStyle = g; c.beginPath(); c.arc(0, 0, 1, 0, 7); c.fill(); c.restore(); c.drawImage(img, px - w / 2, base2 - h - lift, w, h); c.restore();
      if (wide) { cx = W * .70; ny = H * .46; } else ny = H * .745; }
    const len = Math.max(2, [...spec.name].length), nz = Math.min(S * (img ? .115 : .19), (wide && img ? W * .46 : W * .86) / (/^[\x00-\x7f]*$/.test(spec.name) ? len * .58 : len)); const L = lines(spec.lines[2] || "", wide && !img ? 18 : 13);
    if (n > 0) write(c, [spec.name], cx, ny, nz, nz, { ...m, font: m.font === "hand" ? "hand" : "sans", weight: 900 }, n, u, true); if (e > 0 && L.length) write(c, L, cx, ny + nz * .72 + S * .06, S * .056, S * .084, { ...m, font: "sans", weight: 500 }, e, u, true, true); }
}
function write(c, L, x, y, z, lh, m, a, t, still, top) { const light = m.light, w = Math.max(...L.map(l => [...l].reduce((p, q) => p + (q.charCodeAt(0) < 256 ? .58 : 1), 0))) * z; if (m.plate); else if (!top || L.length > 1) veil(c, x, y + (top ? lh * (L.length - 1) / 2 : 0), w * .62 + z, lh * L.length * .75 + z * .7, light, .50 * a); else veil(c, x, y, w * .62 + z, z * 1.5, light, .40 * a);
  if (m.plate) { const rw = w * .56 + z * .55, rh = lh * L.length * .5 + z * (still && !top ? .32 : .42), yy = y + (top ? lh * (L.length - 1) / 2 : 0); c.save(); c.globalAlpha = a; c.translate(x, yy); c.rotate(top ? .012 : -.018); c.shadowColor = "rgba(20,10,30,.35)"; c.shadowBlur = z * .18; c.shadowOffsetY = z * .08; c.shadowOffsetX = z * .05; c.fillStyle = m.plate; c.beginPath(); c.moveTo(-rw, -rh * .96); c.lineTo(rw * .99, -rh); c.lineTo(rw, rh * .97); c.lineTo(-rw * .985, rh); c.closePath(); c.fill(); c.restore(); }
  c.save(); c.fillStyle = m.color; c.textAlign = "center"; c.textBaseline = "middle"; c.font = `${m.weight || (m.font === "sans" ? 700 : 400)} ${z}px ${FONT[m.font]}`; const mx = c.canvas.width * .9; const s = Math.min(1, mx / Math.max(...L.map(l => c.measureText(l).width)));
  L.forEach((l, i) => { const yy = y + (i - (top ? 0 : (L.length - 1) / 2)) * lh * s; if (still) { c.globalAlpha = a; c.font = c.font.replace(/[\d.]+px/, z * s + "px"); c.fillText(l, x, yy); return; }
    c.font = c.font.replace(/[\d.]+px/, z * s + "px"); const ch = [...l], ws = ch.map(q => c.measureText(q).width + z * s * .06), tot = ws.reduce((p, q) => p + q, 0); let cx = x - tot / 2; ch.forEach((q, j) => { const d = cl((t - .7 - (i * 5 + j) * .055) / .5); c.globalAlpha = a * ss(d); c.fillText(q, cx + ws[j] / 2, yy + (1 - ss(d)) * z * .18); cx += ws[j]; }); });
  c.restore(); }

// 产品照片：缩到合适尺寸，去掉纯色背景。全部在本机完成，不上传。
export async function loadProduct(file, cut = true) {
  const url = URL.createObjectURL(file), im = new Image(); im.src = url; await im.decode(); const k = Math.min(1, 1000 / Math.max(im.naturalWidth, im.naturalHeight)), w = Math.round(im.naturalWidth * k), h = Math.round(im.naturalHeight * k), c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d", { willReadFrequently: true }); g.drawImage(im, 0, 0, w, h); URL.revokeObjectURL(url);
  const D = g.getImageData(0, 0, w, h), d = D.data; const px = (x, y) => { const i = (y * w + x) * 4; return [d[i], d[i + 1], d[i + 2], d[i + 3]]; };
  const cs = [px(1, 1), px(w - 2, 1), px(1, h - 2), px(w - 2, h - 2)], alpha = cs.some(q => q[3] < 250); let removed = alpha;
  if (cut && !alpha) { const avg = [0, 1, 2].map(j => cs.reduce((p, q) => p + q[j], 0) / 4), flat = cs.every(q => Math.hypot(q[0] - avg[0], q[1] - avg[1], q[2] - avg[2]) < 26);
    if (flat) { const M = new Uint8Array(w * h), st = [], near = (i, tol) => { const j = i * 4; return Math.hypot(d[j] - avg[0], d[j + 1] - avg[1], d[j + 2] - avg[2]) < tol; }; const push = i => { if (!M[i] && near(i, 20)) { M[i] = 1; st.push(i); } }; for (let x = 0; x < w; x++) { push(x); push((h - 1) * w + x); } for (let y = 0; y < h; y++) { push(y * w); push(y * w + w - 1); }
      while (st.length) { const i = st.pop(), x = i % w; if (x) push(i - 1); if (x < w - 1) push(i + 1); if (i >= w) push(i - w); if (i < w * (h - 1)) push(i + w); }
      for (let i = 0; i < w * h; i++) { if (M[i]) { d[i * 4 + 3] = 0; continue; } const x = i % w; let n = 0; if (x && M[i - 1]) n++; if (x < w - 1 && M[i + 1]) n++; if (i >= w && M[i - w]) n++; if (i < w * (h - 1) && M[i + w]) n++; if (n) d[i * 4 + 3] = n > 1 ? 110 : 185; } g.putImageData(D, 0, 0); removed = true; } }
  if (removed) { const E = g.getImageData(0, 0, w, h).data; let a = w, b = h, e = 0, f = 0; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (E[(y * w + x) * 4 + 3] > 20) { if (x < a) a = x; if (x > e) e = x; if (y < b) b = y; if (y > f) f = y; } if (e > a && f > b) { const o = document.createElement("canvas"); o.width = e - a + 1; o.height = f - b + 1; o.getContext("2d").drawImage(c, -a, -b); return { img: o, removed }; } }
  return { img: c, removed };
}

export function videoType() { return ["video/mp4;codecs=avc1.640028,mp4a.40.2", "video/mp4;codecs=avc1.42E01E,mp4a.40.2", "video/mp4", "video/webm;codecs=vp9,opus", "video/webm;codecs=vp8,opus", "video/webm"].find(t => window.MediaRecorder?.isTypeSupported?.(t)); }

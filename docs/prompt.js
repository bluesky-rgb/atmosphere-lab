// 把旋钮翻译成人话：单个旋钮的说法 say()，以及整段生成提示词 toPrompt()。
const pick = (v, steps) => steps.find(([max]) => v <= max)[1];
const pct = v => Math.round(v * 100) + "%";

export const LABEL = { size:"主体大小", x:"左右位置", y:"上下位置", horizon:"地平线", melt:"天地相融", az:"光的方向", el:"光的高度",
  soft:"光的软硬", fill:"暗部亮度", contrast:"反差", pool:"四周压暗", glow:"太阳光晕", land:"远山", sat:"色彩", grain:"颗粒", ink:"手绘感" };
export const RANGE = { size:[.06,1.3], x:[0,1], y:[.1,.9], horizon:[.1,.95], az:[-180,180], el:[4,85] };
export const GROUPS = { "构图":["size","x","y","horizon","melt"], "光线":["az","el","soft","fill","contrast"], "质感":["sat","grain","ink","glow","land","pool"] };

const dir = a => { const s = a < 0 ? "左" : "右", b = Math.abs(a);
  return pick(b, [[20,"正面光"],[60,s+"前侧光"],[110,s+"侧光"],[155,s+"后侧逆光"],[180,"逆光"]]); };

export function say(k, v) {
  switch (k) {
    case "size": return v > .88 ? "大到出画" : "占画面高 " + pct(v);
    case "x": return pick(v, [[.4,"偏左"],[.6,"居中"],[1,"偏右"]]);
    case "y": return pick(v, [[.38,"偏下"],[.58,"居中"],[1,"偏上"]]);
    case "horizon": return pick(v, [[.35,"低"],[.6,"中"],[1,"高"]]);
    case "az": return dir(v);
    case "el": return pick(v, [[20,"贴近地面"],[45,"斜照"],[70,"偏高"],[90,"顶光"]]);
    case "soft": return pick(v, [[.2,"硬"],[.5,"中"],[.8,"软"],[1,"很软"]]);
    case "ink": return v < .05 ? "写实" : pct(v);
    default: return v < .02 ? "无" : pct(v);
  }
}

export function toPrompt(r, subject) {
  const k = r.knob, c = r.color, out = [];
  out.push(`竖版 4:5 画面，主体是一只${subject}。整体氛围：${r.feel}。`);
  out.push(`构图：主体${k.size > .88 ? "放大到被画框切掉一部分" : `高度约占画面 ${pct(k.size)}`}，位置${say("y", k.y)}、${say("x", k.x)}，` +
    (k.size < .25 ? "其余全部留空，不放任何道具" : "不放多余道具") + "；" +
    (k.melt > .6 ? "看不出地面和背景的分界。" : `地平线在画面 ${pct(k.horizon)} 高度处，清晰可见。`));
  out.push(`光线：${dir(k.az)}，${say("el", k.el)}，${k.soft < .2 ? "光质很硬，阴影边缘锐利" : k.soft < .5 ? "阴影边缘略微虚化" : "光质柔和，阴影边缘缓慢散开"}；` +
    `${k.fill < .2 ? "暗部几乎全黑" : k.fill < .5 ? "暗部保留少量细节" : "暗部通透"}，${k.contrast < .2 ? "低反差" : k.contrast < .5 ? "中等反差" : "高反差"}` +
    `${k.glow > .3 ? "，太阳入画并带光晕" : ""}${k.pool > .3 ? "，四周压暗，只有主体身后有一块亮区" : ""}。`);
  if (k.sat < .05) out.push("色彩：纯黑白。");
  else out.push(`色彩：天空或背景 ${c.sky} 过渡到 ${c.low}，地面 ${c.ground}，主体 ${c.a} 与 ${c.b}；${k.sat < .8 ? "整体低饱和" : "颜色干净"}。`);
  if (k.ink > .4) out.push(`画法：手绘版画质感，${c.ink} 单色线稿加平涂色块，用排线表现明暗，线条有轻微抖动，色块与线稿故意错开一点，地面画成水波。`);
  else out.push(`质感：写实摄影${k.grain > .35 ? "，明显胶片颗粒" : k.grain > .08 ? "，极轻微颗粒" : ""}${k.land > .3 ? "，远处有层层变淡的山影" : ""}。`);
  out.push("不要出现：任何品牌标志、水印、多余文字。" + (r.type.title ? `给标题“${r.type.title.replace(/\n/g, "")}”留出干净的位置，文字后期再加。` : ""));
  return out.join("\n");
}

// 视频提示词：由案例里的 look 和 beats 拼成
export function toVideoPrompt(c, subject, dur) {
  const b = c.beats.map(([t, s], i) => `${t}–${c.beats[i + 1]?.[0] ?? dur} 秒：${s}。`);
  return [`竖版 4:5 视频，${dur} 秒，主体是一只${subject}。`, `手法：${c.look}。`, "时间轴：", ...b, `要点：${c.take}`, `避免：${c.avoid}`, "不要出现任何品牌标志、水印、可辨认的真人。文字后期再加。"].join("\n");
}

// 匹配：按卖点类型和情绪给手法打分，返回三条不同角度的方向
export function match(fit, cases, need, mood) {
  const rows = cases.map(c => { const r = fit.rules[c.id], n = r.needs[need] || [0, ""]; return { c, score: n[0] * 2 + (r.moods[mood] || 0), why: n[1], need: n[0] }; }).filter(x => x.need > 0).sort((a, b) => b.score - a.score || b.need - a.need);
  const out = [], seen = new Set(); for (const x of rows) if (!seen.has(x.c.angle) && out.length < 3) { out.push(x); seen.add(x.c.angle); }
  for (const x of rows) if (out.length < 3 && !out.includes(x)) out.push(x); return out;
}

// 一条方向的完整方案：给团队看，也能直接交给视频模型
export function toPlan(p, x, dur, needName, moodName, base) {
  const c = x.c, b = c.beats.map(([t, s], i) => `${t}–${c.beats[i + 1]?.[0] ?? dur} 秒：${s}`);
  return [`产品：${p.name}`, `只说一件事：${p.point}`, `卖点类型：${needName}；情绪：${moodName}`, "", `手法：${c.name}（参考 ${c.brand}《${c.work}》的手法，不参考画面）`, `为什么是它：${x.why}`, "", `画面：竖版 4:5，${dur} 秒，${c.look}，主体换成${p.name}，主色 ${p.a}`, "分镜：", ...b, `片尾：出现产品名“${p.name}”`, "", ...(base ? [`情绪底色：${base.name}（${base.sense}）`, ...Object.entries(base.formula).map(([k, v]) => `- ${k}：${v}`), ""] : []), `做的时候守住：${c.take}`, `避开：${c.avoid}`, "不要出现其他品牌的标志、水印、可辨认的真人。"].join("\n");
}

// 情绪提示词：一种情绪的完整配方
export function toMoodPrompt(m) {
  return [`情绪：${m.name}。看的人应该感到：${m.sense}。`, "", ...Object.entries(m.formula).map(([k, v]) => `${k}：${v}。`), "", `艺术参照：${m.art}。取它的方法，不临摹具体作品。`, `避免：${m.over}`, "画面里不要出现品牌标志、水印和文字。"].join("\n");
}

// 情绪弧线：三种情绪接成一支片子
export function toArcPrompt(a, by) {
  return [`品类：${a.cat}`, `情绪弧线：${a.steps.map(i => by[i].name).join(" → ")}`, `为什么这样走：${a.why}`, "", ...a.steps.flatMap((id, i) => [`第 ${i + 1} 段，${by[id].name}：${by[id].sense}`, `  ${Object.entries(by[id].formula).map(([k, v]) => k + "，" + v).join("；")}`]), "", "段与段之间慢慢化开，不要硬切；声音先变，画面后变。"].join("\n");
}

// 短片方案：可以直接交给剪辑或视频模型
export function toFilmPlan(f, by, ratio, seg = 5) {
  const n = ["开头", "转折", "收尾"];
  return [`情绪短片，${seg * 3} 秒，${ratio}，产品：${f.name}`, `情绪走向：${f.steps.map(i => by[i].name).join(" → ")}`, "", ...f.steps.flatMap((id, i) => [`${i * seg}–${(i + 1) * seg} 秒，${n[i]}，${by[id].name}`, `  感觉：${by[id].sense}`, `  文字：${f.lines[i] || "无"}${i === 2 ? `，配产品名“${f.name}”` : ""}`, ...Object.entries(by[id].formula).map(([k, v]) => `  ${k}：${v}`), `  艺术参照：${by[id].art}`, `  避免：${by[id].over}`, ""]), "段与段之间用 1.4 秒慢慢化开，声音比画面早半秒变。产品只在最后一段出现。"].join("\n");
}

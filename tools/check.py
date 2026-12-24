"""检查案例和配方：字段齐全、旋钮不越界、案例指向的配方存在。"""
import json, pathlib, re, sys
D = pathlib.Path(__file__).resolve().parent.parent / "docs" / "data"
R, C = (json.loads((D / f).read_text("utf-8")) for f in ("recipes.json", "cases.json"))
LIM = dict(size=(.06, 1.3), x=(0, 1), y=(.1, .9), horizon=(.1, .95), az=(-180, 180), el=(4, 85))
KNOBS = "size x y horizon az el soft fill contrast melt pool glow land sat grain ink".split()
bad = []
for r in R:
    for k in KNOBS:
        lo, hi = LIM.get(k, (0, 1)); v = r["knob"].get(k)
        if v is None or not lo <= v <= hi: bad.append(f"配方 {r['id']}: {k}={v}，应在 {lo} 到 {hi}")
    MO = (D.parent / "motion.js").read_text("utf-8"); dur = dict(re.findall(r"(\w+): ([\d.]+)", re.search(r"DUR = \{(.*?)\}", MO)[1]))
for c in C:
    if c["id"] not in dur: bad.append(f"案例 {c['id']}: motion.js 里没有同名动画"); continue
    ts = [b[0] for b in c["beats"]]
    if ts != sorted(ts) or ts[0] != 0 or ts[-1] >= float(dur[c["id"]]): bad.append(f"案例 {c['id']}: 时间轴顺序或长度不对")
bad += [f"配方 {r['id']}: 颜色 {k}={v} 格式不对" for k, v in r["color"].items() if not re.fullmatch(r"#[0-9a-fA-F]{6}", v)]
ids = {r["id"] for r in R}; cids = {c["id"] for c in C}
for c in C:
    if c.get("recipe") and c["recipe"] not in ids: bad.append(f"案例 {c['id']}: 找不到配方 {c['recipe']}")
    if not c["facts"] or any(not f["s"].startswith("https://") for f in c["facts"]): bad.append(f"案例 {c['id']}: 有事实缺来源")
    bad += [f"案例 {c['id']}: 缺 {k}" for k in ("name", "angle", "look", "headline", "read", "take", "avoid", "film") if not c.get(k)]
bad += [f"配方 {r['id']}: 来源案例 {r['from']} 不存在" for r in R if r["from"] not in cids]
F = json.loads((D / "fit.json").read_text("utf-8")); N = {n["id"] for n in F["needs"]}; M = {m["id"] for m in F["moods"]}
if set(F["rules"]) != cids: bad.append(f"匹配规则和案例对不上: {set(F['rules']) ^ cids}")
for i, r in F["rules"].items():
    if set(r["needs"]) - N or set(r["moods"]) - M: bad.append(f"匹配规则 {i}: 有不认识的卖点或情绪")
bad += [f"卖点 {n}: 可选手法不足三种" for n in N if sum(n in r["needs"] for r in F["rules"].values()) < 3]
Q = json.loads((D / "ideas.json").read_text("utf-8")); IJ = (D.parent / "idea.js").read_text("utf-8")
for v in Q["ideas"]:
    bad += [f"创意 {v['p']}: 缺 {k}" for k in "ptswxarclmk" if not v.get(k)]
    if v["m"] not in Q["moods"]: bad.append(f"创意 {v['p']}: 没有这种情绪 {v['m']}")
    if v["k"] == "img" and not (D.parent / v["img"]).exists(): bad.append(f"创意 {v['p']}: 图不在")
    if v["k"] != "img" and f"\n  {v['k']}: c =>" not in IJ: bad.append(f"创意 {v['p']}: 没有这种草图 {v['k']}")
X = json.loads((D / "moods.json").read_text("utf-8")); mid = {m["id"] for m in X["moods"]}; SH = (D.parent / "mood.js").read_text("utf-8"); SY = (D.parent / "synth.js").read_text("utf-8")
for m in X["moods"]:
    if not re.search(rf"^{m['id']}: ", SH, re.M): bad.append(f"情绪 {m['id']}: mood.js 里没有画面")
    if not re.search(rf"^    {m['sound']}: s =>", SY, re.M): bad.append(f"情绪 {m['id']}: synth.js 里没有声音 {m['sound']}")
    if list(m["formula"]) != ["光", "色", "质", "动", "构图", "声"]: bad.append(f"情绪 {m['id']}: 配方不完整")
    if any(not f["s"].startswith("https://") for c in m["cases"] for f in c["facts"]) or not m["cases"]: bad.append(f"情绪 {m['id']}: 案例缺来源")
bad += [f"弧线 {a['cat']}: 需要三种情绪和三句话" for a in X["arcs"] if len(a["steps"]) != 3 or len(a["lines"]) != 3 or not a["name"]]
bad += [f"情绪 {m['id']}: 缺文字样式" for m in X["moods"] if m.get("type", {}).get("font") not in ("serif", "sans", "hand")]
bad += [f"弧线 {a['cat']}: 有不存在的情绪" for a in X["arcs"] if set(a["steps"]) - mid]
A = json.loads((D / "ads.json").read_text("utf-8")); MC = {m["id"]: m["cases"] for m in X["moods"]}; used = set()
for a in A:
    k, _, i = a.get("ref", "").partition(":"); used.add(a.get("ref"))
    if a["mood"] not in mid: bad.append(f"广告 {a['id']}: 情绪不存在")
    if k == "craft": ok = i in cids
    elif k: ok = k in MC and int(i) < len(MC[k])
    else: ok = bool(a.get("item", {}).get("facts"))
    if not ok: bad.append(f"广告 {a['id']}: 找不到案例 {a.get('ref')}"); continue
    if k != "craft" and not (a.get("why") and a.get("take")): bad.append(f"广告 {a['id']}: 缺判读")
    v = a.get("video")
    if v and (v["p"] not in ("vimeo", "youtube", "bili") or not v["by"]): bad.append(f"广告 {a['id']}: 视频要写平台和上传者")
    if a.get("shots") and (not v or any(v["sec"] and t >= v["sec"] for t, _ in a["shots"])): bad.append(f"广告 {a['id']}: 时间点超出片长")
bad += [f"案例 {r} 没有进广告库" for r in {f"craft:{c}" for c in cids} | {f"{m}:{i}" for m, cs in MC.items() for i in range(len(cs))} if r not in used]
CP = json.loads((D / "compare.json").read_text("utf-8")); aid = {a["id"] for a in A}
bad += [f"对比 {g['id']}: 没有广告 {x['ad']}" for g in CP for x in g["rows"] if x["ad"] not in aid]
for g in CP:
    if dm := g.get("demo"):
        bad += [f"示范 {dm['name']}: 找不到 {dm[k]}" for k in ("file", "poster") if not (D.parent / dm[k]).exists()]
        bad += [f"示范 {dm['name']}: {t} 秒或参考 {x} 不对" for t, _, x in dm["cuts"] if t >= dm["sec"] or (x and x not in aid)]
if len(aid) != len(A): bad.append("广告编号有重复")
IH = (D.parent / "index.html").read_text("utf-8"); vs = set(re.findall(r"\?v=(\w+)", IH))
import hashlib
want = hashlib.sha256(b"".join(re.sub(rb"\?v=\w+", b"", f.read_bytes()) for f in sorted([*D.parent.glob("*.js"), *D.glob("*.json")]))).hexdigest()[:8]
if vs != {want}: bad.append("指纹过期，先运行 python3 tools/stamp.py")
print("\n".join(bad) or f"通过：{len(A)} 支广告，{len(CP)} 组对比，{len(C)} 个手法，{len(R)} 套配方，{len(X['moods'])} 种情绪，{len(X['arcs'])} 条弧线"); sys.exit(bool(bad))

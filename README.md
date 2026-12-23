# 氛围实验室

拆解品牌广告，把"为什么好看、为什么记得住"写成可以播放、可以调、可以交给 AI 执行的手法。

目前有 13 个案例，覆盖构图、光线、质感、色彩、空间、剪辑、叙事、文字、声音九个角度。每种手法都用同一只梨重新做成循环动画，不使用任何品牌素材。

## 库里有什么

| 位置 | 内容 |
|---|---|
| `docs/data/cases.json` | 案例：事实（带来源）、判读、可以拿走的做法、容易学歪的地方、时间轴 |
| `docs/data/recipes.json` | 五套静态氛围配方：16 个旋钮、配色、文字排版 |
| `docs/data/fit.json` | 匹配规则：哪类卖点、哪种情绪适合哪种手法，以及理由（第一版判断，未经投放验证） |
| `docs/motion.js` | 13 段动画和声音事件，名字和案例的 `id` 一一对应 |
| `docs/engine.js` | 渲染引擎：把配方实时画成画面（WebGL2） |
| `docs/prompt.js` | 把配方写成图像提示词，把案例写成视频提示词；按卖点匹配手法并写成完整方案 |
| `docs/index.html` | 播放、调试、展示的网页 |
| `method/拆解模板.md` | 新增案例时照着填 |
| `.claude/skills/atmosphere/SKILL.md` | 让 Claude 直接使用这个库的说明 |
| `tools/check.py` | 检查数据、来源、时间轴和动画是否对得上 |

## 本地打开

```
python3 -m http.server -d docs 8000
```

然后访问 http://localhost:8000

## 部署到 GitHub Pages

仓库 Settings → Pages → Source 选 Deploy from a branch，分支选 `main`，目录选 `/docs`，保存。之后每次推送都会自动更新。

## 两条规矩

1. 事实和判读分开写。事实必须有来源链接，判读是我们的看法。
2. 学手法，不搬画面。不收录品牌的影像、标志、音乐和文案。

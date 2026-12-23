# 氛围实验室

拆解品牌广告，把"为什么有这种气质"写成可以调、可以复用、可以交给 AI 执行的配方。

网页在 `docs/`，纯静态，没有构建步骤。

## 库里有什么

| 位置 | 内容 |
|---|---|
| `docs/data/cases.json` | 案例：事实（每条带来源）、判读、可迁移的做法、容易学歪的地方 |
| `docs/data/recipes.json` | 氛围配方：16 个旋钮、配色、文字排版 |
| `docs/engine.js` | 渲染引擎：把配方实时画成画面（WebGL2） |
| `docs/prompt.js` | 翻译器：把配方写成图像生成提示词 |
| `docs/index.html` | 展示和调试用的网页 |
| `method/拆解模板.md` | 新增案例时照着填 |
| `.claude/skills/atmosphere/SKILL.md` | 让 Claude 直接使用这个库的说明 |
| `tools/check.py` | 检查数据是否完整、数值是否越界 |

## 本地打开

```
python3 -m http.server -d docs 8000
```

然后访问 http://localhost:8000

## 部署到 GitHub Pages

仓库 Settings → Pages → Source 选 Deploy from a branch，分支选 `main`，目录选 `/docs`，保存。

## 两条规矩

1. 事实和判读分开写。事实必须有来源链接，判读是我们的看法。
2. 学规律，不搬画面。不收录品牌的广告原图、标志和文案。

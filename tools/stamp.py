"""给网页里引用的脚本和数据打上内容指纹，避免浏览器拿旧缓存配新页面。改完 docs 后、提交前运行。"""
import hashlib, pathlib, re
D = pathlib.Path(__file__).resolve().parent.parent / "docs"
files = sorted([*D.glob("*.js"), *D.glob("data/*.json")])
v = hashlib.sha256(b"".join(re.sub(rb"\?v=\w+", b"", f.read_bytes()) for f in files)).hexdigest()[:8]
for f in [D / "index.html", *D.glob("*.js")]:
    s = f.read_text("utf-8")
    n = re.sub(r'(from "\./\w+\.js)(?:\?v=\w+)?(")', lambda m: f"{m[1]}?v={v}{m[2]}", s)
    n = re.sub(r"(\.json)\?v=\w+", lambda m: f"{m[1]}?v={v}", n)
    if n != s: f.write_text(n, "utf-8")
print("指纹", v)

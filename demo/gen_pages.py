import json, os, html, subprocess

ROOT = os.path.expanduser("~/workspace/kiroween-trend-radar")
OUT = os.path.join(ROOT, "demo")

CSS = """
body{background:#0e1621;color:#e8eef4;font-family:'Segoe UI','Noto Sans CJK SC',sans-serif;margin:0;padding:32px 48px;}
h1{font-size:22px;color:#f5a623;margin:0 0 6px;}
.sub{color:#8a97a5;font-size:14px;margin-bottom:20px;}
.msg{background:#182533;border-radius:12px;padding:22px 26px;max-width:1180px;line-height:1.65;font-size:16.5px;}
.msg b{color:#fff;}
.item{margin:12px 0;}
.heat{color:#f5a623;font-weight:700;}
.src{color:#7ee2a8;}
a{color:#5aa9e6;text-decoration:none;word-break:break-all;font-size:13.5px;}
pre{background:#111a26;border:1px solid #22344a;border-radius:10px;padding:18px 22px;font-size:14.5px;line-height:1.6;overflow:hidden;white-space:pre-wrap;}
.cols{display:flex;gap:24px;align-items:flex-start;}
.col{flex:1;min-width:0;}
"""

data = json.load(open(os.path.join(ROOT, "web", "data.json")))
clusters = data.get("clusters") or []
stats = data.get("stats", {})
total = stats.get("clusters") or len(clusters)
cross = stats.get("cross_source_clusters")
gen_label = data.get("generated_at_label", "")

items_html = []
for i, c in enumerate(clusters[:8], 1):
    title = html.escape(str(c.get("title", "")))
    heat = c.get("heat", "")
    srcs = "、".join(html.escape(str(s)) for s in (c.get("sources") or []))
    summ = html.escape(str(c.get("summary", "")))[:120]
    first_url = ""
    if c.get("items"):
        first_url = c["items"][0].get("url", "")
    url = html.escape(str(first_url))
    items_html.append(
        '<div class="item">%d. <span class="heat">[heat %s]</span> <b>%s</b><br>'
        '<span class="src">%d sources: %s</span><br>%s<br><a>%s</a></div>'
        % (i, heat, title, len(c.get("sources") or []), srcs, summ, url))

tg = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>%s</style></head><body>
<h1>Telegram 每日推送（真实送达）</h1>
<div class="sub">机器人 JohnSimthMuse10bot → 私聊 · 与录制当天同一条推送（数据源与看板相同）</div>
<div class="msg"><b>全球热点雷达 · 每日摘要</b><br>
数据更新：%s | 共 %s 个热点簇，其中 %s 个跨源传播
%s
<div style="color:#8a97a5;font-size:13.5px;margin-top:14px;">热度为多源覆盖+时效的综合指数，非平台播放量；财经热度不等于投资建议。</div>
</div></body></html>""" % (CSS, html.escape(str(gen_label)), total, cross, "".join(items_html))
open(os.path.join(OUT, "tg_view.html"), "w").write(tg)

tree = subprocess.run(
    ["find", ".", "-type", "f", "-not", "-path", "./.git/*", "-not", "-path", "./.venv/*",
     "-not", "-path", "*/__pycache__/*", "-not", "-name", "*.db", "-not", "-path", "./demo/*"],
    cwd=ROOT, capture_output=True, text=True).stdout.strip()
readme = open(os.path.join(ROOT, "README.md")).read()
readme_head = "\n".join(readme.splitlines()[:46])
repo = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>%s</style></head><body>
<h1>仓库结构 · kiroween-trend-radar</h1>
<div class="sub">规格驱动：.kiro/ 里是需求、设计与任务清单；src/ 是纯标准库 Python 实现</div>
<div class="cols"><div class="col"><pre>%s</pre></div>
<div class="col"><pre>%s</pre></div></div>
</body></html>""" % (CSS, html.escape(tree), html.escape(readme_head))
open(os.path.join(OUT, "repo_view.html"), "w").write(repo)
print("pages written", total, cross)

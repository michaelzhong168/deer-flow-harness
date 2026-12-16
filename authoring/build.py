from pathlib import Path
import re, html, os
os.chdir(Path(__file__).resolve().parent)
repo='https://github.com/michaelzhong168/deer-flow-harness'
base='https://github.com/bytedance/deer-flow'
e=html.escape
def fmt(s):return re.sub(r'`([^`]+)`',r'<code>\1</code>',e(s))
def icon(name):
 d={'sun':'M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0','moon':'M20.8 14A9 9 0 0 1 10 3.2 9 9 0 1 0 20.8 14Z','search':'M17 10.5a6.5 6.5 0 1 1-13 0 6.5 6.5 0 1 1 13 0ZM15.5 15.5l5 5','go':'M4 12h16m-6-6 6 6-6 6','up':'M6 18 18 6M6 6h12v12','book':'M3 4h5q4 0 4 3 0-3 4-3h5v15h-5q-4 0-4 2-1-2-4-2H3ZM12 7v13','code':'m7 7-5 5 5 5m10-10 5 5-5 5M14 4l-4 16','back':'M20 12H4m6 6-6-6 6-6','x':'M5 5l14 14M5 19 19 5','menu':'M3 5h18M3 12h18M3 19h18','check':'M4 12l5 5L20 6'}
 if name=='git':return '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" stroke="none" d="M12 1.5a10.6 10.6 0 0 0-3.35 20.66c.54.1.73-.22.73-.51v-1.98c-2.98.65-3.6-1.27-3.6-1.27-.49-1.24-1.2-1.57-1.2-1.57-.96-.66.08-.65.08-.65 1.06.08 1.62 1.1 1.62 1.1.95 1.63 2.48 1.16 3.09.89.1-.69.37-1.16.68-1.43-2.38-.27-4.87-1.19-4.87-5.28 0-1.17.41-2.12 1.1-2.87-.11-.27-.48-1.36.1-2.84 0 0 .89-.29 2.92 1.09a10.1 10.1 0 0 1 5.35 0c2.04-1.38 2.93-1.09 2.93-1.09.58 1.48.21 2.57.1 2.84.68.75 1.09 1.7 1.09 2.87 0 4.1-2.5 5-4.88 5.27.38.34.73 1 .73 2v2.92c0 .29.19.62.74.51A10.6 10.6 0 0 0 12 1.5Z"/></svg>'
 return f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{d[name]}"/></svg>'
def head(title,desc,n=0):
 share='article' if n else 'website'
 return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}"><meta property="og:type" content="{share}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:site_name" content="DeerFlow 实战 · AI 自媒体内容工作室"><link rel="icon" href="../mark.svg"><link rel="stylesheet" href="../style.css"><link rel="stylesheet" href="learn.css"><link rel="stylesheet" href="../tracks.css"><script>try{{document.documentElement.dataset.theme=localStorage.dfTheme||'light'}}catch{{}}</script><script src="track.js" defer></script></head>
<body data-chapter="{n}"><header><div class="container bar"><a aria-label="工作室首页" class="brand" href="index.html"><img src="../mark.svg" width="32" height="36" alt="">DeerFlow</a><span class="barline"></span><a class="series" href="index.html">AI 自媒体内容工作室</a><nav><a class="learn-link" href="index.html#catalog">课程目录</a><a class="learn-link" href="index.html#sample">样稿预览</a><button id="search">{icon('search')}<span>搜索章节</span><kbd>/</kbd></button><button id="theme" aria-label="切换明暗主题">{icon('moon')}{icon('sun')}</button><a class="git" aria-label="本站 GitHub 仓库" href="{repo}" target="_blank" rel="noopener">{icon('git')}<span>GitHub</span></a></nav></div><div id="progress"></div></header>'''

from tracks import generate
generate(icon, head, fmt, base, repo)
Path('../index.html').write_text('''<!doctype html><html lang="zh-CN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>DeerFlow 实战 · AI 自媒体内容工作室</title>
<link rel="canonical" href="https://michaelzhong168.github.io/deer-flow-harness/learn/">
<meta http-equiv="refresh" content="0;url=learn/index.html">
<script>location.replace('learn/'+(location.protocol==='file:'?'index.html':'')+location.search+location.hash)</script>
</head><body><a href="learn/index.html">进入 DeerFlow 实战 · AI 自媒体内容工作室</a></body></html>''')

from pathlib import Path
import re,html,textwrap,json
import os
os.chdir(Path(__file__).resolve().parent)
out=Path('..')
srcdir=Path(os.environ['DEERFLOW_SRC']) if os.environ.get('DEERFLOW_SRC') else None
cache=Path('excerpts.json')
excerpts=json.loads(cache.read_text()) if cache.exists() else {}
sha=Path('sha').read_text().strip()
repo='https://github.com/michaelzhong168/deer-flow-harness'
base='https://github.com/bytedance/deer-flow'
prefix='backend/packages/harness/deerflow/'
paths=dict(F='frontend/src/core/threads/hooks.ts',R='backend/app/gateway/routers/thread_runs.py',G='backend/app/gateway/services.py',YF='backend/app/gateway/routers/artifacts.py',Q='docs/guide/sandbox.md',D='skills/public/data-analysis/SKILL.md')
for k,f in dict(W='runtime/runs/worker',A='agents/lead_agent/agent',U='runtime/runs/schemas',T='tools/builtins/task_tool',I='tools/builtins/present_file_tool',P='subagents/context_snapshot',E='subagents/executor',K='subagents/capacity',V='subagents/acceptance_checks',X='agents/thread_state',J='sandbox/middleware',Z='sandbox/tools',O='sandbox/file_operation_lock').items(): paths[k]=prefix+f+'.py'
for k,f in dict(S='skill_activation',Y='dynamic_context',M='memory',B='context_budget',C='clarification',H='thread_data',L='subagent_limit').items():paths[k]=prefix+'agents/middlewares/'+f+'_middleware.py'
e=html.escape
def fmt(s):return re.sub(r'`([^`]+)`',r'<code>\1</code>',e(s))
def icon(name):
 d={'sun':'M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0','moon':'M20.8 14A9 9 0 0 1 10 3.2 9 9 0 1 0 20.8 14Z','search':'M17 10.5a6.5 6.5 0 1 1-13 0 6.5 6.5 0 1 1 13 0ZM15.5 15.5l5 5','go':'M4 12h16m-6-6 6 6-6 6','up':'M6 18 18 6M6 6h12v12','book':'M3 4h5q4 0 4 3 0-3 4-3h5v15h-5q-4 0-4 2-1-2-4-2H3ZM12 7v13','code':'m7 7-5 5 5 5m10-10 5 5-5 5M14 4l-4 16','back':'M20 12H4m6 6-6-6 6-6','x':'M5 5l14 14M5 19 19 5','menu':'M3 5h18M3 12h18M3 19h18','check':'M4 12l5 5L20 6'}
 if name=='git':return '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" stroke="none" d="M12 1.5a10.6 10.6 0 0 0-3.35 20.66c.54.1.73-.22.73-.51v-1.98c-2.98.65-3.6-1.27-3.6-1.27-.49-1.24-1.2-1.57-1.2-1.57-.96-.66.08-.65.08-.65 1.06.08 1.62 1.1 1.62 1.1.95 1.63 2.48 1.16 3.09.89.1-.69.37-1.16.68-1.43-2.38-.27-4.87-1.19-4.87-5.28 0-1.17.41-2.12 1.1-2.87-.11-.27-.48-1.36.1-2.84 0 0 .89-.29 2.92 1.09a10.1 10.1 0 0 1 5.35 0c2.04-1.38 2.93-1.09 2.93-1.09.58 1.48.21 2.57.1 2.84.68.75 1.09 1.7 1.09 2.87 0 4.1-2.5 5-4.88 5.27.38.34.73 1 .73 2v2.92c0 .29.19.62.74.51A10.6 10.6 0 0 0 12 1.5Z"/></svg>'
 return f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{d[name]}"/></svg>'
raw=Path('book.txt').read_text().split('@')[1:]
ch=[]
group=['主循环','多 Agent 协作','沙箱与交付']
topics=['Agent-Loop','Subagent','Agent Sandbox']
routes=['一条提示词如何触发模型和工具调用，最终把结果送回前端？','主 Agent 如何分派任务、隔离上下文、控制并发并验收结果？','Agent 写出的文件保存在哪里，用户又如何拿到它？']
short=[]
for i,v in enumerate(raw,1):
 lines=v.strip().splitlines()
 slug,title,desc,*steps,label=lines[0].split('|')
 assert len(steps)==3
 short.append(label)
 ch.append(dict(no=f'{i:02}',url=f'{i:02}-{slug}.html',title=title,desc=desc,steps=steps,lines=lines[1:],g=0 if i<=8 else 1 if i<=13 else 2))
def head(title,desc,n=0):
 share='article' if n else 'website'
 return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}"><meta property="og:type" content="{share}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:site_name" content="DeerFlow 源码精读"><link rel="icon" href="mark.svg"><link rel="stylesheet" href="style.css"><script>try{{document.documentElement.dataset.theme=localStorage.dfTheme||'light'}}catch{{}}</script><script src="read.js" defer></script></head>
<body data-chapter="{n}"><header><div class="container bar"><a class="brand" href="index.html"><img src="mark.svg" width="32" height="36" alt="">源码手记</a><span class="barline"></span><a class="series" href="index.html">DeerFlow</a><nav><a class="learn-link" href="build/index.html">手写框架</a><a class="learn-link" href="learn/index.html">应用实战</a><button id="search">{icon('search')}<span>搜索章节</span><kbd>/</kbd></button><button id="theme" aria-label="切换明暗主题">{icon('moon')}{icon('sun')}</button><a class="git" aria-label="本站 GitHub 仓库" href="{repo}" target="_blank" rel="noopener">{icon('git')}<span>GitHub</span></a></nav></div><div id="progress"></div></header>'''
def foot():
 return f'''<footer class="container"><span>DeerFlow 源码精读 · 非官方学习笔记 · 订单数据为示例</span><span><a href="{base}/tree/{sha}">源码 {sha[:7]}</a>　<a href="DEERFLOW-LICENSE.txt">MIT 许可</a>　<a href="https://namiai.tech/deepseek-harness/">参考系列 · DeepSeek Harness（DSH）↗</a></span></footer>
<dialog aria-label="搜索章节"><div class="query">{icon('search')}<input id="q" type="search" aria-label="关键词" placeholder="搜索标题、函数或关键词…" autocomplete="off"><button id="close" aria-label="关闭">{icon('x')}</button></div><div id="hits"></div></dialog></body></html>'''
def listing():
 r=''
 for a in ch:
  k=a['g']
  if a['no'] in ('01','09','14'):
   r+=f'<div class="part" data-g="{k}"><h3>{topics[k]} <span>· {group[k]}</span></h3><p>{routes[k]}</p></div>'
  r+=f'''<a class="row" data-g="{a['g']}" href="{a['url']}"><span class="num">{a['no']}</span><div><h4>{e(a['title'])}</h4><p>{e(a['desc'])}</p></div>{icon('go')}</a>'''
 return r
intro='沿着一条提示词读源码。先看 Agent 主循环，再拆解多 Agent 协作、沙箱隔离与文件交付。'
a=head('DeerFlow 源码精读 · 源码手记',intro)+f'''
<main class="container"><section class="hero"><div class="copy">
<a class="over" href="{base}/tree/{sha}" target="_blank" rel="noopener"><i></i> BYTEDANCE / DEER-FLOW {icon('up')}</a>
<h1><em>DeerFlow</em> 源码精读</h1>
<p>{intro}</p><div class="actions"><a class="primary" id="start" href="{ch[0]['url']}"><span>开始阅读</span>{icon('go')}</a><a class="secondary" href="#catalog">{icon('book')} 全部章节</a></div></div>
<div class="illustration">{Path('stack.svg').read_text()}</div></section>
<section id="catalog"><div class="tabs"><h2>章节目录<sup>15</sup></h2><div class="filters"><button data-g="all" aria-pressed="true">全部</button>'''+''.join(f'<button data-g="{k}" aria-pressed="false">{g}</button>' for k,g in enumerate(group))+f'''</div></div><div class="rows">{listing()}</div></section></main>'''+foot()
(out/'index.html').write_text(a)
def ref(s,block):
 key,label=s.split('|')
 k,r=key.split(':')
 l,h=map(int,r.split('-'))
 name=paths[k]
 source=srcdir/name if srcdir else None
 if source is not None:
  src=source.read_text().splitlines()
  assert 0<l<=h<=len(src),(key,len(src))
  if block:excerpts[key]=src[l-1:h]
 url=f'{base}/blob/{sha}/{name}#L{l}-L{h}'
 file=e(Path(name).name)
 link=f'<a class="ref" href="{url}" target="_blank" rel="noopener">{icon("code")}<span>{label}</span><small>{file} · L{r}</small>{icon("up")}</a>'
 if not block:return link
 lines=textwrap.dedent('\n'.join(excerpts[key])).splitlines()
 return '<figure>'+link+'<pre tabindex="0"><code>'+''.join(f'<span><b>{num}</b>{e(line)}</span>' for num,line in enumerate(lines,l))+'</code></pre></figure>'
def side(i):
 s='<a class="contents" href="index.html#catalog">'+icon('back')+' 章节目录</a>'
 for k,g in enumerate(group):
  s+=f'<h4>{g}</h4>'
  for j,c in enumerate(ch):
   if k==c['g']:
    active='aria-current="page"' if j==i else ''
    s+=f'<a {active} title="{e(c["title"])}" href="{c["url"]}"><small>{c["no"]}</small>{short[j]}</a>'
 return s

def calc():
 return '<section class="calc"><b>委派额度计算器</b>'+''.join(f'<label>{t}<input type="range" value="{v}" min="{m}" max="{mx}"><output>{v}</output></label>' for t,v,m,mx in [('本次提议',4,1,10),('有效并发',3,1,10),('运行总额',6,1,12),('已用次数',5,0,6)])+'<div aria-live="polite" id="result"></div></section>'
for i,c in enumerate(ch):
 page_title=c['title']+('' if 'DeerFlow' in c['title'] else ' | DeerFlow 源码精读')
 s=head(page_title,c['desc'],i+1)+f'''<main class="container reader"><aside>{side(i)}</aside><article><div class="crumb"><a href="index.html#catalog">DeerFlow 源码精读</a>　/　{topics[c["g"]]}　/　{c["no"]}</div><h1>{e(c['title'])}</h1><p class="lead">{fmt(c["lines"][0])}</p><div class="steps">'''+icon('go').join(f'<span>{a}</span>' for a in c['steps'])+'</div>'
 tbl=False
 for line in c['lines'][1:]:
  if not line:continue
  k,t=line[0],line[1:]
  if k!='=' and tbl:s+='</tbody></table>';tbl=False
  if k=='#':s+=f'<h2>{fmt(t)}</h2>'
  elif k in '>!':s+=ref(t,k=='!')
  elif k=='%':s+=calc()
  elif k=='=':
   if not tbl:s+='<table><tbody>'
   el='td' if tbl else 'th'
   s+='<tr>'+''.join(f'<{el}>{fmt(x)}</{el}>' for x in t.split('|'))+'</tr>'
   tbl=True
  elif k=='?':
   q,ans=t.split('|')
   s+=f'<details><summary><small>读完想一想</small>{fmt(q)}</summary><p>{fmt(ans)}</p></details>'
  else:s+=f'<p>{fmt(line)}</p>'
 s+='<div class="pager">'
 if i:s+=f'<a href="{ch[i-1]["url"]}">{icon("back")} {short[i-1]}</a>'
 else:s+='<a href="index.html">目录</a>'
 s+=f'<a href="{ch[i+1]["url"] if i<14 else "index.html#catalog"}">{short[i+1] if i<14 else "回到目录"} {icon("go")}</a></div></article></main>'+foot()
 (out/c['url']).write_text(s)
index=[dict(no=c['no'],url=c['url'],title=c['title'],desc=c['desc'],words=topics[c['g']]+' '+group[c['g']]+' '+short[i]+' '+' '.join(c['lines'])) for i,c in enumerate(ch)]
(out/'read.js').write_text('const book='+json.dumps(index,ensure_ascii=False)+';\n'+Path('app.js').read_text())
(out/'README.md').write_text(f'''# DeerFlow · 框架开发与 AI 自媒体内容工作室

[源码精读](https://michaelzhong168.github.io/deer-flow-harness/) · [从零手写 Mini DeerFlow](https://michaelzhong168.github.io/deer-flow-harness/build/) · [AI 自媒体内容工作室](https://michaelzhong168.github.io/deer-flow-harness/learn/)

同一选题，两套实现。用 [Python 标准库实现自己的 Agent 框架](build/mini-deerflow/)，或用 [官方 DeerFlow v2.2.0 完成双人分稿、检查点取证和人工归档](learn/studio/)。两套都提供离线脚本模式和可选模型连接，不对外发布。

## 源码精读

[DeerFlow 源码快照]({base}/tree/{sha})

{intro}

案例中的订单和执行情境用于讲解代码分支，数据为示例。本站是独立编写的非官方笔记。系列的编排参考了 [DeepSeek Harness 设计与实现](https://namiai.tech/deepseek-harness/)。DeerFlow 源码摘录保留[上游 MIT 许可](DEERFLOW-LICENSE.txt)。

直接打开 index.html 即可离线阅读。站内搜索在浏览器本地执行，阅读位置和主题保存在本地。GitHub Pages 使用 main 分支根目录。

'''+''.join((f'\n## {topics[a["g"]]} · {group[a["g"]]}\n\n' if a['no'] in ('01','09','14') else '')+f'- [{a["no"]} {a["title"]}]({a["url"]})\n  {a["desc"]}\n' for a in ch))
(out/'.nojekyll').touch()

cache.write_text(json.dumps(excerpts,indent=2,ensure_ascii=False)+'\n')
with (out/'README.md').open('a') as readme:
 readme.write('''
## 从 0 到 1 开发教程

编辑 `authoring/handbook.txt` 或 `authoring/studio.txt`，在仓库根目录运行 `python3 authoring/build.py`。原有练习保留在 learn/basics.html。

## 维护文章

在 `authoring/book.txt` 编辑正文，运行 `python3 authoring/build.py` 重新生成 HTML 和站内搜索。样式在根目录的 `style.css`。脚本使用 Python 3.10+ 标准库，现有摘录可离线构建。

每章以 `@` 开始，依次填写网址短名、标题、导读、三个步骤及侧栏短标题，字段用竖线分隔。小标题用 `#`，源码跳转用 `>`，行内源码块用 `!`，表格行用 `=`，自测用 `?`。如需增加新摘录，设置环境变量 `DEERFLOW_SRC` 指向与 `authoring/sha` 对应的 DeerFlow 源码绝对路径，文件缩写见构建脚本的 paths 映射。
''')

from course import build_course
build_course(icon, head, fmt, base, repo)

from tracks import generate
generate(icon, head, fmt, base, repo)

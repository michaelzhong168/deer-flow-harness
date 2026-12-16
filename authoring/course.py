"""Generate the hands-on track and package only the source files of the lab."""
from pathlib import Path
from html import escape
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import re
import json

dest = Path('../learn')
lab = dest/'refund-lab'
files = ['.gitignore','README.md','api.py','app.py','inspect_lab.py','metrics.py',
         'orders.csv','refund_tool.py','rehearsal.py','lab.yaml','live.example.yaml',
         'test_lab.py','skills/public/refund-report/SKILL.md']


def code(label, value):
    return (f'<figure><figcaption><span>{escape(label)}</span><div><button class="fold">换行</button><button class="grab">复制</button></div></figcaption>'
            f'<pre tabindex="0"><code>{escape(value.rstrip())}</code></pre></figure>')


def article(lines, fmt, lab=lab, files=files):
    s = ''
    table = False
    for line in lines:
        k,body=line[0],line[1:]
        if k!='=' and table:
            s+='</tbody></table>'
            table=False
        if k=='#':
            s+=f'<h2>{fmt(body)}</h2>'
        elif k=='~':
            path,_,rng=body.partition(':')
            assert path in files
            excerpt=(lab/path).read_text()
            if rng:
                start,end=rng.split('-')
                excerpt='\n'.join(excerpt.splitlines()[int(start)-1:int(end) if end else None])
            s+=code(path+(' · '+rng if rng else ''),excerpt)
        elif k=='>':
            s+=code('终端',body.replace('|','\n'))
        elif k=='!':
            s+=f'<div class="verify"><b>验收标准</b>{fmt(body)}</div>'
        elif k=='=':
            cell='td' if table else 'th'
            if not table:s+='<table><tbody>'
            table=True
            s+='<tr>'+''.join(f'<{cell}>{fmt(x)}</{cell}>' for x in body.split('|'))+'</tr>'
        elif k=='?':
            q,a=body.split('|')
            s+=f'<details><summary><small>排查与思考</small>{fmt(q)}</summary><p>{fmt(a)}</p></details>'
        elif k=='+':
            url,title=body.split('|')
            s+=f'<a class="ref" href="{url}">{title} ↗</a>'
        else:
            s+=f'<p>{fmt(line)}</p>'
    return s


def build_course(icon, head, fmt, base, repo):
    with ZipFile(dest/'refund-lab.zip','w') as z:
        for f in files:
            z.writestr(ZipInfo('refund-lab/'+f,(2026,12,16,0,0,0)),(lab/f).read_bytes(),compress_type=ZIP_DEFLATED)
    entries=re.split('^@',Path('lessons.txt').read_text(),flags=re.M)[1:]
    lessons=[]
    for i,raw in enumerate(entries,1):
        first,*lines=raw.strip().splitlines()
        slug,short,title,desc,tag,path=first.split('|')
        lessons.append(dict(no=f'{i:02}',url=f'{i:02}-{slug}.html',title=title,desc=desc,
                            short=short,tag=tag,path=path,lines=lines,g=(i-1)//3))
    assert len(lessons)==9
    release=base+'/releases/tag/v2.2.0'
    def header(title,desc,n):
        h=head(title,desc,n).replace('href="mark.svg"','href="../mark.svg"')
        h=h.replace('href="style.css"','href="../style.css"><link rel="stylesheet" href="learn.css"')
        h=h.replace('src="read.js"','src="learn.js"').replace('src="mark.svg"','src="../mark.svg"')
        h=h.replace('href="learn/index.html">应用实战','href="index.html">应用实战').replace('href="build/index.html"', 'href="../build/index.html"')
        return h.replace('class="series" href="index.html">DeerFlow','class="series" href="basics.html">入门练习')
    foot=f'''<footer class="container"><a href="../index.html">← DeerFlow 源码精读</a><span><a href="{release}">DeerFlow v2.2.0 ↗</a>　<a href="{repo}/tree/main/learn/refund-lab">实验项目 ↗</a></span></footer>
<dialog aria-label="搜索课程"><div class="query">{icon('search')}<input id="q" type="search" aria-label="关键词" placeholder="搜索章节、命令或代码…" autocomplete="off"><button id="close" aria-label="关闭">{icon('x')}</button></div><div id="hits"></div></dialog></body></html>'''
    desc='用 Python 开发一个退款报告 Agent。从读取 CSV 到自定义工具、编写 Skill，再把结果做成 HTTP 接口。'
    download='<a class="download" href="refund-lab.zip" download>下载实验包 ↓</a>'
    parts=['环境与工具','Agent 主循环','接口与测试']
    def row(c):
        return f'''<a class="row" data-g="{c['g']}" href="{c['url']}"><span class="num">{c['no']}</span><div><h4>{c['title']}</h4><p>{c['desc']}</p></div>{icon('go')}</a>'''
    s=header('归档 · DeerFlow API 入门练习',desc,0)+f'''
<main class="container"><section class="hero"><div class="copy"><a class="over" href="{release}"><i></i> DEERFLOW v2.2.0　/　PYTHON 3.12 {icon('up')}</a>
<h1><em>DeerFlow</em> 入门练习</h1>
<p>{desc}</p><div class="actions"><a class="primary" id="start" href="{lessons[0]['url']}"><span>开始实战</span>{icon('go')}</a>{download}</div>
<div class="hint">核心练习使用本地脚本模型，无需 API Key。</div></div>
<section class="demo" aria-label="订单统计交互示例">
<div class="demo-top"><b>退款报告</b><small>示例数据 · 共 <span id="total">9</span> 笔</small></div>
<div class="demo-body" aria-live="polite"><div class="ring"><strong>28.57%</strong><small>退款率</small></div>
<div class="bars"><div>已支付 <b id="paid">7</b> 笔</div><div>其中退款 <b id="refunded">2</b> 笔</div><div>未支付 <b id="unpaid">2</b> 笔</div></div></div>
<div class="seg" aria-label="选择渠道"><button aria-pressed="true" data-scope="all">全渠道</button><button aria-pressed="false" data-scope="web">线上</button><button aria-pressed="false" data-scope="store">门店</button></div>
</section></section>
<section id="catalog"><div class="tabs"><h2>实战课程<sup>9</sup></h2><div class="filters"><button data-g="all" aria-pressed="true">全部</button>'''+''.join(f'<button data-g="{k}" aria-pressed="false">{g}</button>' for k,g in enumerate(parts))+'''</div></div>'''+''.join(row(c) for c in lessons)+'</section></main>'+foot
    (dest/'basics.html').write_text(s)
    idx=[]
    for i,c in enumerate(lessons):
        menu=f'<a href="basics.html#catalog">{icon("back")} 实战课程</a>'
        for j,a in enumerate(lessons):
            if j%3==0:menu+=f'<h4>{parts[j//3]}</h4>'
            active='aria-current="page"' if i==j else ''
            menu+=f'<a {active} href="{a["url"]}"><small>{a["no"]}</small>{a["short"]}</a>'
        prev,nxt=lessons[i-1],lessons[(i+1)%9]
        s=header(c['title']+' | DeerFlow 入门练习',c['desc'],i+1)+f'''<main class="container reader"><aside>{menu}</aside><article>
<div class="crumb"><a href="basics.html">入门练习</a>　/　{c['no']}　/　{c['tag']}</div>
<h1>{c['title']}</h1><p class="lead">{fmt(c['lines'][0])}</p>
<div class="resources">{download}<a href="{repo}/tree/main/learn/refund-lab">查看代码 ↗</a>{'<a href="01-setup.html">环境准备</a>' if i else ''}</div>'''
        body=article(c['lines'][1:],fmt)
        ref=base+'/blob/v2.2.0/'+c['path']
        if i==1:ref=repo+'/blob/main/learn/refund-lab/metrics.py'
        s+=body+f'''<a class="ref" href="{ref}">{icon('code')} {'查看统计函数' if i==1 else '对照上游源码'} · {('metrics.py' if i==1 else Path(c['path']).name)} {icon('up')}</a>
<div class="pager"><a href="{prev['url'] if i else 'basics.html'}">{icon('back')} {prev['short'] if i else '课程首页'}</a>
<a href="{nxt['url'] if i<8 else 'basics.html'}">{nxt['short'] if i<8 else '返回课程'} {icon('go')}</a></div></article></main>'''+foot
        (dest/c['url']).write_text(s)
        idx.append(dict(no=c['no'],url=c['url'],title=c['title'],desc=c['desc'],words=c['short']+' '+re.sub('<[^>]+>',' ',body)))
    js=Path('app.js').read_text().split("if($('.calc'))")[0].replace('dfLast','labLast')
    (dest/'learn.js').write_text('const book='+json.dumps(idx,ensure_ascii=False)+';\n'+js+Path('course.js').read_text())

from pathlib import Path
from html import escape as e
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import re,json
from course import article


def generate(icon,head,fmt,base,repo):
    samples=Path('samples.json').read_text()
    for mini in [True,False]:
        folder='build' if mini else 'learn'
        pkg='mini-deerflow' if mini else 'studio'
        label='手写 Mini DeerFlow' if mini else 'AI 自媒体内容工作室'
        target=Path('..')/folder
        lab=target/pkg
        files='.gitignore brief.json launch.json desk.py review.py test_desk.py studio.py README.md'.split()
        files+=('protocol.py registry.py loop.py demo.py journal.py team.py provider.py SKILL.md test_runtime.py' if mini else 'studio.yaml live.example.yaml scripted.py test_studio.py skills/public/editorial/SKILL.md').split()
        with ZipFile(target/(pkg+'.zip'),'w') as z:
            for f in files:
                z.writestr(ZipInfo(pkg+'/'+f,(2026,12,16,0,0,0)),(lab/f).read_bytes(),compress_type=ZIP_DEFLATED)
        raw=Path('handbook.txt' if mini else 'studio.txt').read_text()
        items=[]
        for i,block in enumerate(re.split('^@',raw,flags=re.M)[1:],1):
            first,*lines=block.strip().splitlines()
            slug,short,title,desc,tag,path=first.split('|')
            url=f'{i:02}-{slug}.html'
            items.append(dict(no=f'{i:02}',short=short,title=title,desc=desc,tag=tag,path=path,lines=lines,url=url,g=(0 if i<=3 else 1 if i<=6 else 2)))
        groups=['运行内核','状态与协作','实战交付'] if mini else ['素材与技能','多 Agent 协作','审稿与评测']
        def header(title,desc,n):
            h=head(title,desc,n).replace('href="mark.svg"','href="../mark.svg"').replace('src="mark.svg"','src="../mark.svg"')
            h=h.replace('href="style.css"','href="../style.css"><link rel="stylesheet" href="../learn/learn.css"><link rel="stylesheet" href="../tracks.css"')
            h=h.replace('src="read.js"','src="track.js"').replace('href="build/index.html"','href="../build/index.html"').replace('href="learn/index.html"','href="../learn/index.html"')
            h=h.replace('class="brand" href="index.html"', 'class="brand" aria-label="返回源码精读" href="../index.html"')
            h=h.replace('class="series" href="index.html">DeerFlow','class="series" href="index.html">'+('Mini DeerFlow' if mini else 'DeerFlow Studio'))
            h=h.replace('href="../'+folder+'/index.html">'+('手写框架' if mini else '应用实战'),'href="../index.html">源码精读')
            return h.replace('<body data-chapter','<body class="'+folder+'" data-chapter')
        foot=f'''<footer class="container"><a href="../index.html">源码精读</a><a href="../build/index.html">手写框架</a><a href="../learn/index.html">自媒体工作室</a><a href="https://github.com/bytedance/deer-flow">DeerFlow 官方仓库 ↗</a></footer>
<dialog aria-label="搜索课程"><div class="query">{icon('search')}<input id="q" type="search" aria-label="关键词" placeholder="搜索课程、函数或命令…" autocomplete="off"><button id="close" aria-label="关闭">{icon('x')}</button></div><div id="hits"></div></dialog></body></html>'''
        desc=('从空目录实现 Agent-Loop、工具调度、SQLite 检查点和并行子 Agent，再用自己的框架搭建自媒体工作室。' if mini else '一份选题，两位子 Agent。用 DeerFlow 完成图文撰稿、口播分镜、来源校验和人工审稿。')
        download=f'<a class="download" href="{pkg}.zip" download>下载项目 ↓</a>'
        route='PYTHON 3.12　/　仅用标准库' if mini else 'DEERFLOW v2.2.0　/　应用开发'
        logo='<em>Mini DeerFlow</em>' if mini else '<em>AI</em> 自媒体内容工作室'
        demo='''<div class="engine"><div class="cap">AGENT-LOOP <span>● STEP <b id="step">01</b> / 04</span></div>
        <div class="graph"><span>主编</span><i>→</i><span>作者 + 导演</span><i>→</i><span>核稿</span></div>
        <div class="caption" id="caption">主编调用 dispatch，提交两份工作。</div>
        <button id="next">下一步 →</button></div>''' if mini else '''<a href="#sample" class="poster"><span>FIELD NOTES　/　试刊 01</span>
        <strong>一本旧书的<br>下一站<span>。</span></strong><small>样稿预览　↓</small></a>'''
        s=header(label+' · DeerFlow 开发教程',desc,0)+f'''<main class="container"><section class="hero"><div class="copy">
        <div class="over"><i></i>{route}</div><h1>{logo}</h1><p>{desc}</p>
        <div class="actions"><a class="primary" id="start" href="{items[0]['url']}"><span>开始学习</span>{icon('go')}</a>{download}<a href="#sample">看样稿 ↓</a></div><div class="hint">默认脚本演练 · 可选真实模型 · 仅在本地交稿</div></div>{demo}</section>
        <section id="catalog"><div class="tabs"><h2>{'从 0 到 1 手写框架' if mini else '工作室实战'}<sup>{len(items)}</sup></h2><div class="filters"><button data-g="all" aria-pressed="true">全部</button>'''
        s+=''.join(f'<button data-g="{k}" aria-pressed="false">{g}</button>' for k,g in enumerate(groups))+'</div></div>'
        for c in items:
            s+=f'''<a href="{c['url']}" class="row" data-g="{c['g']}"><span class="num">{c['no']}</span><div><h4>{e(c['title'])}</h4><p>{e(c['desc'])}</p></div>{icon('go')}</a>'''
        s+='''</section><section id="sample"><div class="tabs"><h2>编辑台 · 样稿预览</h2><select aria-label="选择选题" id="choose"><option>社区换书会</option><option>产品试用</option></select></div>
        <div class="seg" aria-label="稿件类型"><button>公众号</button><button>短帖</button><button>分镜</button><button>来源</button></div>
        <div class="sheet" aria-live="polite"><h3 id="headline"></h3><div id="text"></div></div><p class="hint">展示随包虚构简报的脚本运行样稿。网页切换不会请求模型或发布内容。</p></section></main>'''+foot
        (target/'index.html').write_text(s)
        index=[]
        for i,c in enumerate(items):
            menu='<a href="index.html#catalog">'+icon("back")+' 课程目录</a>'
            for j,x in enumerate(items):
                if j in (0,3,6):menu+=f'<h4>{groups[x["g"]]}</h4>'
                active='aria-current="page"' if i==j else ''
                menu+=f'<a {active} href="{x["url"]}"><small>{x["no"]}</small>{x["short"]}</a>'
            body=article(c['lines'][1:],fmt,lab,files)
            s=header(c['title']+' | '+label,c['desc'],i+1)+f'''<main class="container reader"><aside>{menu}</aside><article>
            <div class="crumb"><a href="index.html">{label}</a>　/　{c['no']}　/　{c['tag']}</div>
            <h1>{e(c['title'])}</h1><p class="lead">{fmt(c['lines'][0])}</p>
            <div class="resources">{download}<a href="{repo}/tree/main/{folder}/{pkg}">项目源码 ↗</a><a href="index.html#sample">样稿预览</a></div>'''+body
            link=(base+'/blob/v2.2.0/' if c['path'].startswith('backend/') else f'{repo}/blob/main/{folder}/{pkg}/')+c['path']
            s+=f'''<a class="ref" href="{link}">{icon('code')} 对照源码 · {Path(c['path']).name} ↗</a>
            <div class="pager"><a href="{items[i-1]['url'] if i else 'index.html'}">{icon('back')} {items[i-1]['short'] if i else '课程首页'}</a>'''
            if i+1<len(items):s+=f'''<a href="{items[i+1]['url']}">{items[i+1]['short']} {icon('go')}</a>'''
            else:s+=f'''<a href="{'../learn/index.html' if mini else '../build/index.html'}">{'官方框架实战' if mini else '手写框架'} {icon('go')}</a>'''
            (target/c['url']).write_text(s+'</div></article></main>'+foot)
            index.append(dict(no=c['no'],title=c['title'],desc=c['desc'],url=c['url'],words=c['short']+' '+re.sub('<[^>]+>',' ',body)))
        js=Path('app.js').read_text().split("if($('.calc'))")[0].replace('dfLast',folder+'Last')
        controls=Path('course.js').read_text()
        controls=controls[:controls.index("all('.seg button')")]+controls[controls.index("all('.fold')"):]
        (target/'track.js').write_text('const book='+json.dumps(index,ensure_ascii=False)+';\nconst samples='+samples+';\n'+js+controls+Path('track.js').read_text())

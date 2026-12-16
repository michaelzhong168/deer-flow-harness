from pathlib import Path
from html import escape as e
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import re,json
from course import article


def generate(icon,head,fmt,base,repo):
    samples=Path('samples.json').read_text()
    folder='learn'
    pkg='studio'
    label='AI 自媒体内容工作室'
    target=Path('..')/folder
    lab=target/pkg
    files='.gitignore brief.json launch.json desk.py review.py test_desk.py studio.py README.md'.split()
    files+='studio.yaml live.example.yaml scripted.py test_studio.py skills/public/editorial/SKILL.md'.split()
    with ZipFile(target/(pkg+'.zip'),'w') as z:
        for f in files:
            z.writestr(ZipInfo(pkg+'/'+f,(2026,12,16,0,0,0)),(lab/f).read_bytes(),compress_type=ZIP_DEFLATED)
    raw=Path('studio.txt').read_text()
    items=[]
    for i,block in enumerate(re.split('^@',raw,flags=re.M)[1:],1):
        first,*lines=block.strip().splitlines()
        slug,short,title,desc,tag,path=first.split('|')
        url=f'{i:02}-{slug}.html'
        items.append(dict(no=f'{i:02}',short=short,title=title,desc=desc,tag=tag,path=path,lines=lines,url=url,g=(0 if i<=3 else 1 if i<=6 else 2)))
    groups=['素材与技能','多 Agent 协作','审稿与评测']
    header=head
    foot=f'''<footer class="container"><a href="index.html#catalog">课程目录</a><a href="index.html#sample">样稿预览</a><a href="studio.zip" download>下载项目 ↓</a><a href="https://github.com/bytedance/deer-flow">DeerFlow 官方仓库 ↗</a></footer>
<dialog aria-label="搜索课程"><div class="query">{icon('search')}<input id="q" type="search" aria-label="关键词" placeholder="搜索课程、函数或命令…" autocomplete="off"><button id="close" aria-label="关闭">{icon('x')}</button></div><div id="hits"></div></dialog></body></html>'''
    desc='一份选题，两位子 Agent。用 DeerFlow 完成图文撰稿、口播分镜、来源校验和人工审稿。'
    download=f'<a class="download" href="{pkg}.zip" download>下载项目 ↓</a>'
    route='DEERFLOW v2.2.0　/　应用开发'
    logo='<em>AI</em> 自媒体内容工作室'
    demo='''<a href="#sample" class="poster"><span>FIELD NOTES　/　试刊 01</span>
    <strong>一本旧书的<br>下一站<span>。</span></strong><small>样稿预览　↓</small></a>'''
    s=header('DeerFlow 实战 · '+label,desc,0)+f'''<main class="container"><section class="hero"><div class="copy">
    <div class="over"><i></i>{route}</div><h1>{logo}</h1><p>{desc}</p>
    <div class="actions"><a class="primary" id="start" href="{items[0]['url']}"><span>开始学习</span>{icon('go')}</a>{download}<a href="#sample">看样稿 ↓</a></div><div class="hint">默认脚本演练 · 可选真实模型 · 仅在本地交稿</div></div>{demo}</section>
    <section id="catalog"><div class="tabs"><h2>工作室实战<sup>{len(items)}</sup></h2><div class="filters"><button data-g="all" aria-pressed="true">全部</button>'''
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
        else:s+='<a href="index.html#sample">查看样稿 '+icon('go')+'</a>'
        (target/c['url']).write_text(s+'</div></article></main>'+foot)
        index.append(dict(no=c['no'],title=c['title'],desc=c['desc'],url=c['url'],words=c['short']+' '+re.sub('<[^>]+>',' ',body)))
    js=Path('app.js').read_text().replace('dfLast',folder+'Last')
    controls=Path('course.js').read_text()
    (target/'track.js').write_text('const book='+json.dumps(index,ensure_ascii=False)+';\nconst samples='+samples+';\n'+js+controls+Path('track.js').read_text())

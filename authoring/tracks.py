from pathlib import Path
from html import escape as e
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import re,json
from course import article


def generate(icon,head,fmt,repo):
    samples=Path('samples.json').read_text()
    folder='learn'
    pkg='studio'
    label='AI 自媒体内容工作室'
    target=Path('..')/folder
    lab=target/pkg
    files='.gitignore brief.json launch.json newsroom.json research.py covers.py delivery.py desk.py review.py test_desk.py studio.py README.md'.split()
    files+='agents.py workflow.py requirements.txt test_studio.py'.split()
    with ZipFile(target/(pkg+'.zip'),'w') as z:
        for f in files:
            z.writestr(ZipInfo(pkg+'/'+f,(2026,12,16,0,0,0)),(lab/f).read_bytes(),compress_type=ZIP_DEFLATED)
    raw=Path('studio.txt').read_text()
    items=[]
    for i,block in enumerate(re.split('^@',raw,flags=re.M)[1:],1):
        first,*lines=block.strip().splitlines()
        slug,short,title,desc,tag,path=first.split('|')
        url=f'{i:02}-{slug}.html'
        items.append(dict(no=f'{i:02}',short=short,title=title,desc=desc,tag=tag,path=path,lines=lines,url=url,g=(0 if i<=4 else 1 if i<=8 else 2)))
    groups=['调研与编排','内容制作','审核与交付']
    header=head
    foot=f'''<footer class="container"><a href="index.html#catalog">课程目录</a><a href="index.html#sample">交付预览</a><a href="studio.zip" download>下载项目 ↓</a><a href="https://github.com/bytedance/deer-flow">架构参考 · DeerFlow ↗</a></footer>
<dialog aria-label="搜索课程"><div class="query">{icon('search')}<input id="q" type="search" aria-label="关键词" placeholder="搜索课程、函数或命令…" autocomplete="off"><button id="close" aria-label="关闭">{icon('x')}</button></div><div id="hits"></div></dialog></body></html>'''
    desc='参考 DeerFlow 的任务分工，动手搭建七个 Agent。从一句选题需求出发，完成热点调研、文章写作、短视频分镜、封面设计和四个平台的发布素材。'
    download=f'<a class="download" href="{pkg}.zip" download>下载项目 ↓</a>'
    route='基于 LangGraph 与 LangChain 开发'
    logo='<em>AI</em> 自媒体内容工作室'
    demo='''<a href="#sample" class="poster artcard"><img src="examples/news-wide.png" alt="试刊封面 · AI 写完了，谁来按发布键？"><small>查看本期完整交付物　↓</small></a>'''
    s=header(route+' '+label,desc,0)+f'''<main class="container"><section class="hero"><div class="copy">
    <h3 class="over"><i></i>{route}</h3><h1>{logo}</h1><p>{desc}</p>
    <div class="actions"><a class="primary" id="start" href="{items[0]['url']}"><span>开始学习</span>{icon('go')}</a>{download}<a href="#sample">看交付物 ↓</a></div><div class="hint">Python 3.12 · 可离线演练 · 人工确认后归档</div></div>{demo}</section>
    <section id="catalog"><div class="tabs"><h2>工作室实战<sup>{len(items)}</sup></h2><div class="filters"><button data-g="all" aria-pressed="true">全部</button>'''
    s+=''.join(f'<button data-g="{k}" aria-pressed="false">{g}</button>' for k,g in enumerate(groups))+'</div></div>'
    for c in items:
        s+=f'''<a href="{c['url']}" class="row" data-g="{c['g']}"><span class="num">{c['no']}</span><div><h4>{e(c['title'])}</h4><p>{e(c['desc'])}</p></div>{icon('go')}</a>'''
    s+='''</section><section id="sample"><div class="tabs"><h2>编辑台 · 交付预览</h2><select aria-label="选择选题" id="choose"><option>AI 编辑部</option><option>产品试用</option><option>社区换书会</option></select></div>
    <div class="seg" aria-label="交付物类型"><button>调研</button><button>策划</button><button>文章</button><button>分镜</button><button>字幕</button><button>封面</button><button>发布</button><button>审稿</button></div>
    <div class="sheet"><div class="sample-head"><h3 id="headline"></h3><select aria-label="选择平台" id="platform" hidden><option value="wechat">公众号</option><option value="xiaohongshu">小红书</option><option value="douyin">抖音</option><option value="bilibili">B 站</option></select></div><div id="text" aria-live="polite"></div><div id="covers" hidden></div></div>
    <div class="sample-actions"><a class="download" id="bundle" href="examples/news.zip" download>下载本期完整样稿 ↓</a><a href="studio.zip" download>下载 Python 项目 ↓</a></div><p class="hint">三个案例均为虚构。页面展示本地演练结果，联网检索和模型调用在下载的项目中运行。</p></section></main>'''+foot
    (target/'index.html').write_text(s)
    index=[]
    for i,c in enumerate(items):
        menu='<a href="index.html#catalog">'+icon("back")+' 课程目录</a>'
        for j,x in enumerate(items):
            if j in (0,4,8):menu+=f'<h4>{groups[x["g"]]}</h4>'
            active='aria-current="page"' if i==j else ''
            menu+=f'<a {active} href="{x["url"]}"><small>{x["no"]}</small>{x["short"]}</a>'
        body=article(c['lines'][1:],fmt,lab,files)
        s=header(c['title']+' | '+label,c['desc'],i+1)+f'''<main class="container reader"><aside>{menu}</aside><article>
        <div class="crumb"><a href="index.html">{label}</a>　/　{c['no']}　/　{c['tag']}</div>
        <h1>{e(c['title'])}</h1><p class="lead">{fmt(c['lines'][0])}</p>
        <div class="resources">{download}<a href="{repo}/tree/main/{folder}/{pkg}">项目源码 ↗</a><a href="index.html#sample">交付预览</a></div>'''+body
        link=f'{repo}/blob/main/{folder}/{pkg}/'+c['path']
        s+=f'''<a class="ref" href="{link}">{icon('code')} 对照源码 · {Path(c['path']).name} ↗</a>
        <div class="pager"><a href="{items[i-1]['url'] if i else 'index.html'}">{icon('back')} {items[i-1]['short'] if i else '课程首页'}</a>'''
        if i+1<len(items):s+=f'''<a href="{items[i+1]['url']}">{items[i+1]['short']} {icon('go')}</a>'''
        else:s+='<a href="index.html#sample">查看样稿 '+icon('go')+'</a>'
        (target/c['url']).write_text(s+'</div></article></main>'+foot)
        index.append(dict(no=c['no'],title=c['title'],desc=c['desc'],url=c['url'],words=c['short']+' '+re.sub('<[^>]+>',' ',body)))
    js=Path('app.js').read_text().replace('dfLast','studioSevenLast')
    controls=Path('course.js').read_text()
    (target/'track.js').write_text('const book='+json.dumps(index,ensure_ascii=False)+';\nconst samples='+samples+';\n'+js+controls+Path('track.js').read_text())

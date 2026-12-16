from html import escape


def code(label, value):
    return (f'<figure><figcaption><span>{escape(label)}</span><div><button class="fold">换行</button><button class="grab">复制</button></div></figcaption>'
            f'<pre tabindex="0"><code>{escape(value.rstrip())}</code></pre></figure>')


def article(lines, fmt, lab, files):
    s = ''
    table = False
    for line in lines:
        k,body=line[0],line[1:]
        if k!='=' and table:
            s+='</tbody></table>'
            table=False
        if k=='#':
            s+=f'<h2>{fmt(body)}</h2>'
        elif line=='%join':
            s+='''<section class="lab" aria-label="并行汇合演示"><b>模拟交稿 · 点击三个角色，试试不同顺序</b>
            <div class="branches"><button data-role="writer">图文作者交稿</button><button data-role="video">导演交稿</button><button data-role="designer">设计师交稿</button></div>
            <output aria-live="polite"></output><button class="reset">重试另一种顺序</button></section>'''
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

"""生成三张中文封面。默认绘制纸张与节点，也可显式开启外部生成式配图。"""
import base64
import os
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

SIZES = {"wide": (1600, 900), "note": (1080, 1440), "story": (1080, 1920)}
PALETTES = {"pine": ("#103f35", "#b5e2a0", "#ff8451"),
            "ink": ("#192c56", "#93ceff", "#ffc241"),
            "clay": ("#6d2d29", "#f4a782", "#eddf99")}
PAPER = "#fff6d9"


def font_path():
    for file in (os.getenv("STUDIO_FONT"), "/System/Library/Fonts/Hiragino Sans GB.ttc",
                 "C:/Windows/Fonts/msyh.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
                 "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"):
        if file and Path(file).is_file():
            return file
    raise ValueError("请设置 STUDIO_FONT 指向中文字体 .ttc 或 .ttf")


def generate_art(prompt):
    from openai import OpenAI
    client = OpenAI(api_key=os.environ["STUDIO_IMAGE_KEY"], base_url=os.environ["STUDIO_IMAGE_URL"],
                    timeout=180, max_retries=0)
    result = client.images.generate(model=os.environ["STUDIO_IMAGE_MODEL"],
                                    prompt=prompt + "。方形构图，原创静物插画，不含人物、文字或商标。",
                                    size="1024x1024", n=1)
    if not result.data[0].b64_json:
        raise ValueError("图像服务须返回 b64_json")
    data = base64.b64decode(result.data[0].b64_json, validate=True)
    with Image.open(BytesIO(data)) as im:
        if im.width * im.height > 16_000_000:
            raise ValueError("底图尺寸过大")
        return im.convert("RGB")


def illustration(draw, x, y, s, bg, accent, warm):
    def box(a, b, c, d):
        return (x+a*s, y+b*s, x+c*s, y+d*s)
    draw.ellipse(box(.03, .01, .96, .94), fill=accent)
    for i in range(5, -1, -1):
        offset = i * .033
        draw.rounded_rectangle(box(.12+offset,.19+offset,.76+offset,.77+offset),
                               int(s*.035), fill=PAPER if not i else warm if i%2 else accent,
                               outline=bg, width=int(s*.009))
    for k in range(3):
        draw.rectangle(box(.19,.28+k*.044,.46-k*.04,.297+k*.044), fill=bg)
    for a,b in [(.25,.64),(.46,.48),(.63,.59),(.86,.22)]:
        if a != .25:
            draw.line((u,v,x+a*s,y+b*s), fill=bg, width=int(.018*s))
        u,v=x+a*s,y+b*s
        draw.ellipse(box(a-.04,b-.04,a+.04,b+.04), fill=warm, outline=bg, width=int(.009*s))


def cover(title, design, size, art=None):
    w,h = size
    bg,accent,warm = PALETTES[design["palette"]]
    im = Image.new("RGB", size, bg)
    d = ImageDraw.Draw(im)
    wide = w > h
    unit = min(w,h)
    margin = int(unit*.077)
    path = font_path()
    def font(n):
        return ImageFont.truetype(path, n)
    def label(x,y,t,n,color):
        d.text((x,y), t, fill=color, font=font(n), anchor="lt")
    label(margin,margin, "FIELD NOTES   /   编辑手记", int(unit*.034), accent)
    d.line((margin,h-margin*2,w-margin,h-margin*2), fill=accent,width=2)
    label(margin,h-int(margin*1.55),"AI STUDIO     +     内容观察",int(unit*.028),PAPER)
    s = int(unit*.76 if wide else min(.76*w,.43*h))
    x = w-margin-s if wide else (w-s)//2
    y = (h-s)//2 if wide else h-2*margin-s-int(unit*.035)
    if art is None:
        illustration(d,x,y,s,bg,accent,warm)
    else:
        im.paste(ImageOps.fit(art,(s,s)),(x,y))
    width = (x if wide else w)-2*margin
    top, bottom = margin*2, h-2*margin if wide else y-margin//2
    for n in range(int(unit*.145), 15, -2):
        f = font(n)
        lines = [""]
        for char in title:
            if f.getlength(lines[-1]+char)>width:
                lines.append("")
            lines[-1] += char
        if "，" in title:
            first, rest = title.split("，", 1)
            if rest and max(f.getlength(first+"，"), f.getlength(rest)) <= width:
                lines = [first+"，",rest]
        if len(lines)>1 and len(lines[-1]) < 3 and n > 32:
            continue
        if len(lines)*n*1.19 <= bottom-top and all(t[0] not in "？！，。、" for t in lines):
            break
    start = top + (bottom-top-len(lines)*n*1.19)/2
    for i,t in enumerate(lines):
        d.text((margin,start+i*n*1.19), t, font=f, anchor="lt", stroke_width=max(1,n//45),
               fill=PAPER if i==0 else accent)
    buf=BytesIO()
    im.save(buf, format="PNG")
    return buf.getvalue()

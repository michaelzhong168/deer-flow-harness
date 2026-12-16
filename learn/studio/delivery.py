"""交付包里的内容都来自已校验的同一份稿件。"""
import json
import re
from covers import cover, SIZES

PLATFORMS = {"wechat": ("公众号", "wide"), "xiaohongshu": ("小红书", "note"),
             "douyin": ("抖音", "story"), "bilibili": ("B站", "wide")}


def clock(sec):
    return f"{sec//3600:02}:{sec//60%60:02}:{sec%60:02}"


def script(shots):
    elapsed, blocks, subtitles = 0, [], []
    for i, s in enumerate(shots, 1):
        start = elapsed
        elapsed += s["seconds"]
        voice = re.sub(r" \[[AB]\]", "", s["voice"])
        blocks.append(f'## {clock(start)} – {clock(elapsed)} · {s["camera"]}\n\n'
                      f'画面　{s["visual"]}\n\n口播　{s["voice"]}')
        parts = [voice[k:k+16] for k in range(0,len(voice),16)]
        def mark(n):
            ms = round(1000*(start+s["seconds"]*n/len(parts)))
            return f"{clock(ms//1000)},{ms%1000:03}"
        for n,text in enumerate(parts):
            subtitles.append(f"{len(subtitles)+1}\n{mark(n)} --> {mark(n+1)}\n{text}")
    return "\n\n".join(blocks), "\n\n".join(subtitles)+"\n", elapsed


def export(report, plan, draft, review, art=None):
    b = report["brief"]
    title = draft["title"]
    refs = f'\n\n[A] {b["source_a"]}\n\n[B] {b["source_b"]}\n'
    md, srt, duration = script(draft["shots"])
    files = {}
    for name, data in (("research", report), ("plan", plan), ("draft", draft),
                       ("review", review), ("input", b)):
        files[name+".json"] = json.dumps(data,ensure_ascii=False,indent=2)
    files["article.md"] = "# "+title+"\n\n"+draft["article"]+refs
    files["post.md"] = draft["post"]+refs
    files["script.md"] = f"# {title} · 预估 {duration} 秒\n\n"+md+refs
    files["subtitles.srt"] = srt
    files["voice.txt"] = "\n".join(re.sub(r" \[[AB]\]", "", s["voice"]) for s in draft["shots"])
    rows = [f"# 调研记录 · {report['query']}", b["label"], report["analysis"]["reason"],
            report["analysis"]["question"], *report["warnings"]]
    for r in report["candidates"]:
        rows.append(f'## {r["title"]}\n\n{r["source"]} · {r["score"] if r["score"] is not None else "指定选题"}')
        if "url" in r:
            rows.append(f'{r["date"]} · {r["url"]}\n\n积分 {r["points"]} · 评论 {r["comments"]} '+r.get("thread",""))
        if "checked" in r:
            rows.append(r["checked"])
    files["research.md"] = "\n\n".join(rows)+refs
    files["review.md"] = "# 交付前复核\n\n"+review["finding"]+"\n\n"+review["advice"]+refs
    files["cover-prompt.txt"] = draft["design"]["prompt"]
    for name, size in SIZES.items():
        files[f"covers/{name}.png"] = cover(title, draft["design"], size, art)
    for key, (name, fmt) in PLATFORMS.items():
        c = draft["channels"][key]
        body = draft["article"] if key == "wechat" else c["copy"]
        if key == "wechat":
            body = c["copy"]+"\n\n"+body
        files[f"publish/{key}.md"] = (f'# {title}\n\n备选标题　{c["headline"]}\n\n{name} · 封面 covers/{fmt}.png\n\n'
            f'摘要　{c["summary"]}\n\n{body}\n\n'+" ".join(c["tags"])+refs)
    files["README.txt"] = (b["label"]+"\n先看 research.md 与 review.md，核查事实、授权与标题。"
        "\n每个平台的文案与配图索引在 publish/。字幕按时长估算，录完口播后重新对轴。"
        "\n只有带 REVIEW.txt 的归档包记录了编辑确认。未自动发布。")
    return {name: data if isinstance(data,bytes) else data.encode() for name,data in files.items()}

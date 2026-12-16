"""工作室的业务层，输入均为编辑审核过的结构化素材。"""
import json
import re
from html import escape
from pathlib import Path


def load_brief(path="brief.json"):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    evidence(data)
    return data


def evidence(b):
    keys = ("topic", "audience", "scene", "angle", "cta", "note",
            "source_a", "source_b", "label")
    if not isinstance(b, dict):
        raise ValueError("简报必须是 JSON 对象")
    if "claim" not in b:
        keys += ("item", "unit", "destination")
    if any(not isinstance(b.get(k), str) or not b[k].strip() for k in keys):
        raise ValueError("缺少必填素材字段")
    if "claim" in b:
        if not isinstance(b["claim"], str) or not b["claim"].strip():
            raise ValueError("缺少可核对的主张")
        return {"A": b["claim"], "B": b["note"]}
    n, m = b.get("arrived"), b.get("taken")
    if type(n) is not int or type(m) is not int or not 0 <= m <= n:
        raise ValueError("清点表数量不成立")
    return {
        "A": f"{b['item']}共收到 {n} {b['unit']}，带走 {m} {b['unit']}，"
             f"剩下 {n-m} {b['unit']}转入{b['destination']}。",
        "B": b["note"],
    }


def compose(b, role):
    """无密钥基线，采用模板，每个角色只负责一份结构化稿件。"""
    facts = evidence(b)
    a, note = facts["A"], facts["B"]
    tag = b.get("tag", "现场笔记")
    if role == "writer":
        return {
            "title": b["topic"],
            "article": (f"{b['scene']} [B]\n\n{note} [B]\n\n"
                        f"{b['angle']}\n\n{a} [A]\n\n{b['cta']}"),
            "post": f"{b['angle']}\n\n{note} [B]\n\n{a} [A]\n\n{b['cta']}\n#{tag}",
        }
    if role == "director":
        return {"shots": [
            {"visual": "特写 · 现场细节", "voice": b["scene"] + " [B]"},
            {"visual": "俯拍 · 数据来源", "voice": a + " [A]"},
            {"visual": "近景 · 现场反馈", "voice": note + " [B]"},
        ]}
    raise ValueError("未知角色")


def audit(b, draft):
    facts = evidence(b)
    if not isinstance(draft, dict) or set(draft) != {"title", "article", "post", "shots"}:
        raise ValueError("稿件字段不匹配")
    def text(value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("稿件有空字段")
        return value
    title = text(draft["title"])
    if len(title) > 28 or "\n" in title:
        raise ValueError("标题须为单行且不超过 28 个字符")
    shots = draft["shots"]
    if not isinstance(shots, list) or len(shots) != 3:
        raise ValueError("需要三个镜头")
    if any(not isinstance(s, dict) or set(s) != {"visual", "voice"} for s in shots):
        raise ValueError("每个镜头都需要画面和口播")
    voice = "\n".join(text(s["voice"]) for s in shots)
    visuals = "\n".join(text(s["visual"]) for s in shots)
    for section in (text(draft["article"]), text(draft["post"]), voice):
        for key, fact in facts.items():
            if f"{fact} [{key}]" not in section:
                raise ValueError(f"原句缺失或来源错误 [{key}]")
    allowed = set(re.findall(r"\d+", " ".join(facts.values()) + b["scene"]))
    for part in (title, draft["article"], draft["post"], voice, visuals):
        if set(re.findall(r"\d+", part)) - allowed:
            raise ValueError("发现素材以外的数字")
        if set(re.findall(r"\[([^\]]+)\]", part)) - {"A", "B"}:
            raise ValueError("未知来源编号")


def render(b, d):
    audit(b, d)
    refs = f"\n\n[A] {b['source_a']}  ·  [B] {b['source_b']}\n"
    head = f"# {d['title']}\n\n> {b['label']} · 待编辑复核\n\n"
    script = "\n\n".join(
        f"## {i*15}–{i*15+15} 秒 · {s['visual']}\n\n{s['voice']}"
        for i, s in enumerate(d["shots"]))
    cover = (f'<!doctype html><html lang="zh-CN"><meta charset="utf-8">'
             '<meta name="viewport" content="width=device-width,initial-scale=1">'
             '<title>封面排版预览</title><style>body{margin:0;background:#e8dec3;'
             'color:#22261c;font:4vw Georgia;padding:8vw}h1{font-size:12vw;'
             'line-height:1.15;letter-spacing:-.05em;margin:13vw 0}'
             'b{color:#a83616}footer{border-top:2px solid;padding-top:3vw}</style>'
             f'<b>FIELD NOTES　/　城市观察</b><h1>{escape(d["title"])}</h1>'
             f'<footer>{escape(b["label"])} · 待审</footer></html>')
    return {"article.md": head + d["article"] + refs,
            "post.md": head + d["post"] + refs,
            "script.md": head + script + refs, "cover.html": cover}

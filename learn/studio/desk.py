"""工作室的业务层，输入均为编辑审核过的结构化素材。"""
import json
import re
import math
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


def plan(b):
    return {"audience": b["audience"], "hook": b["angle"],
            "outline": ["先看现场", "原始记录能证明什么", "换个角度读这份记录", "动手核对"],
            "boundary": "区分材料里的事实、作者的推断和需要读者亲自验证的部分。"}


def writing(b, p):
    a, note = evidence(b).values()
    if b.get("tag") == "AI Agent" and "虚构" in b["label"]:
        context = ("标题里的一个量词很容易被忽略。它可能在编辑台上只占一格，"
                   "到了读者眼里却改变了整篇报道的意思。想象你拿到一张借阅表，"
                   "表里每一行对应一本书。同一个人可以占好几行。把行数直接写成读者数，"
                   "计算器算得再准也救不了这条标题。")
        limit = ("这里记下的是改过标题的稿件数。有的改动可能仅仅是调整语气。"
                 "要判断模型的事实错误率，还得逐条标注改动原因，区分错引、歧义和表达偏好。"
                 "如果跳过这一步，连评估模型的那份报告也可能写错。")
        action = ("我的做法是把预览留在确认按钮之前。原始记录放在左边，"
                  "标题和口播放在右边。先圈出所有表示数量的词，再沿着来源标记回查。"
                  "标题改完，重新打开封面和短帖。只要还有一个地方沿用旧标题，"
                  "这一轮就不能交付。")
    elif "公开标题" in b["label"]:
        context = ("热度能帮我们分配阅读时间。它也容易让一个响亮的标题抢走所有注意力。"
                   "把标题里的动作、对象和范围拆开，检查哪些是作者陈述，哪些有记录可查。")
        limit = ("两条线索可能来自同一条消息，也可能谈的是不同场景。"
                 "目前只拿到了标题和检索元数据，不能据此推断独立验证、因果关系或实际效果。")
        action = ("先沿来源链接找到最初发布者，再找可复查的文档和相反案例。"
                  "把适用条件写在结论前面。如果原始材料不足，就把结论保留为一个问题。")
    elif "claim" in b:
        context = "把任务清单和观察笔记摆在一起。前者能回答有没有完成，后者才可能告诉我们操作时遇到了什么。"
        limit = "完成任务不等于认可产品。没有完成的人也不一定遇到了同一个问题。只看清单，很容易替没说话的人下结论。"
        action = "下一轮试用，可以让参与者回放自己的操作，指出最犹豫的地方。先记录动作，再询问理由，别急着把功能名写进问题。"
    else:
        context = "一本书离开桌子之后，清点表能告诉我们它去了哪里，却不会告诉我们它为什么被人选中。翻到扉页，也许还能遇见前一位读者。"
        limit = "表里数的是书。有人可能带走好几本，也有人只是停下来看了看。若要统计参与人数，还得另找签到记录。"
        action = "下次换书时，可以先看看书架上的去向标记。也给想继续读这本书的人留一点线索，写下你上次翻到哪一页，又为什么停在那里。"
    source = "A" if "公开标题" in b["label"] else "B"
    sections = [b["scene"] + f" [{source}]\n\n" + p["hook"] + "\n\n" + context,
                a + " [A]\n\n" + limit, note + " [B]\n\n" + action, b["cta"]]
    return {"title": b["topic"], "article": "\n\n".join(
        f"## {h}\n\n{v}" for h, v in zip(p["outline"], sections, strict=True)),
        "post": f'{p["hook"]}\n\n{a} [A]\n\n{note} [B]\n\n{b["cta"]}'}


def shots(b, p):
    a, note = evidence(b).values()
    lines = [
        ("近景推入", "先亮出选题，停在问号上", p["hook"]),
        ("中景横移", "展示工作台与记录，隐藏个人信息", b["scene"] + (" [A]" if "公开标题" in b["label"] else " [B]")),
        ("俯拍定格", "放大材料 A，逐行标出关键词", a + " [A]"),
        ("特写切换", "翻到材料 B，给原句留出阅读时间", note + " [B]"),
        ("左右分屏", "左侧保留原话，右侧列出待核对的问题", "先看原文说了什么，再想想，我们有没有替它多说了一句？"),
        ("镜头拉远", "收在提问卡，给观众留出思考时间", b["cta"])]
    return [{"camera": c, "visual": v, "voice": line, "seconds": max(6, math.ceil(len(line)/4))}
            for c, v, line in lines]


def channels(b, title, post):
    tag = "#" + b.get("tag", "现场笔记").replace(" ", "")
    return {
        "wechat": {"headline": "从一份原始记录说起", "summary": b["angle"], "copy": "从这份记录开始，看看哪些结论可以写进标题。", "tags": [tag, "#深度阅读"]},
        "xiaohongshu": {"headline": "先收藏这份核查笔记", "summary": "读完再存下这份核对笔记", "copy": post, "tags": [tag, "#实用笔记"]},
        "douyin": {"headline": "这个细节你注意到了吗？", "summary": "把关键证据摆到镜头前", "copy": b["angle"] + "\n" + b["cta"], "tags": [tag, "#视频观察"]},
        "bilibili": {"headline": "逐镜拆解背后的证据", "summary": "从素材到结论的完整拆解", "copy": "本期从「" + b.get("tag", "现场笔记") + "」说起。\n" + b["scene"] + "\n" + b["cta"], "tags": [tag, "#知识分享"]}}


def check_text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("存在空白文本")
    return value


def validate(b, d):
    if not isinstance(d, dict) or set(d) != {"title", "article", "post", "shots", "design", "channels"}:
        raise ValueError("交稿字段不完整")
    if len(check_text(d["title"])) > 28 or "\n" in d["title"]:
        raise ValueError("标题限单行 28 字")
    if not isinstance(d["shots"], list) or len(d["shots"]) != 6:
        raise ValueError("需要六个镜头")
    texts = [d["title"], check_text(d["article"]), check_text(d["post"])]
    for s in d["shots"]:
        if set(s) != {"camera", "visual", "voice", "seconds"} or type(s["seconds"]) is not int or not 2 <= s["seconds"] <= 90:
            raise ValueError("检查镜头字段与时长")
        texts.extend(check_text(s[k]) for k in ("camera", "visual", "voice"))
    if set(d["channels"]) != {"wechat","xiaohongshu","douyin","bilibili"}:
        raise ValueError("平台清单不全")
    for c in d["channels"].values():
        if set(c) != {"headline", "summary", "copy", "tags"} or not isinstance(c["tags"], list) or not c["tags"]:
            raise ValueError("缺少发布素材")
        texts.extend(check_text(x) for x in [c["headline"], c["summary"], c["copy"], *c["tags"]])
    if set(d["design"]) != {"palette", "prompt"} or d["design"]["palette"] not in ("pine", "ink", "clay"):
        raise ValueError("未知封面配色")
    check_text(d["design"]["prompt"])
    facts = evidence(b)
    for part in (d["article"], d["post"], "\n".join(s["voice"] for s in d["shots"])):
        for key, fact in facts.items():
            if fact + f" [{key}]" not in part:
                raise ValueError(f"缺少原句或错引 [{key}]")
    allowed = set(re.findall(r"\d+", " ".join([*facts.values(), b["scene"], b["topic"], b.get("tag","")])))
    for t in texts:
        if set(re.findall(r"\d+", t)) - allowed:
            raise ValueError("发现素材以外的数字")
        if set(re.findall(r"\[([^\]]+)\]", t)) - {"A", "B"} - set(re.findall(r"\[([^\]]+)\]", " ".join(facts.values()))):
            raise ValueError("未知来源编号")

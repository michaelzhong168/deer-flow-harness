"""公开信号、可回放选题池、时间窗与可解释排序。"""
import calendar
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import feedparser
import requests
from desk import evidence, load_brief

HERE = Path(__file__).parent
FEEDS = ("https://techcrunch.com/category/artificial-intelligence/feed/",
         "https://openai.com/news/rss.xml", "https://huggingface.co/blog/feed.xml")
DEFAULT = "调研最近一周 AI Agent 领域的热点，选择最值得传播的选题，制作一套自媒体发布素材。"


def parse(request, keyword=None, days=None):
    match = re.search(r"(\d+)\s*天", request)
    span = days if days is not None else (int(match[1]) if match else 1 if "今天" in request else 7)
    words = re.findall(r"[a-zA-Z][a-zA-Z0-9.+-]*", request)
    query = keyword or " ".join(words) or ("AI Agent" if "智能体" in request else
        re.split(r"领域|的热点|[，。]", re.sub(r"调研|最近|一周|过去|\d+天|今天", "", request))[0].strip())
    if not query or not 1 <= span <= 30:
        raise ValueError("请用 --keyword 指定关键词，--days 限 1 到 30 天")
    return query, span


def canonical(url):
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ValueError("缺少有效的公开来源链接")
    query = "&".join(x for x in parts.query.split("&") if not x.startswith("utm_"))
    return urlunsplit((parts.scheme, parts.netloc.lower(), parts.path.rstrip("/"), query, ""))


def fetch(url, **params):
    with requests.get(url, params=params, timeout=(5, 12), stream=True,
                      headers={"User-Agent": "EditorialStudio/1.0"}) as r:
        r.raise_for_status()
        buf = bytearray()
        for chunk in r.iter_content(65536):
            buf.extend(chunk)
            if len(buf) > 6_000_000:
                raise ValueError("源文件过大")
        return bytes(buf)


def collect(query, since):
    rows, problems = [], []
    try:
        raw = fetch("https://hn.algolia.com/api/v1/search", query=query, tags="story",
                    numericFilters=f"created_at_i>{since}", hitsPerPage=60)
        for h in json.loads(raw)["hits"]:
            thread = "https://news.ycombinator.com/item?id=" + h["objectID"]
            rows.append(dict(title=h["title"], url=h.get("url") or thread, thread=thread,
                             time=h["created_at_i"], points=h.get("points") or 0,
                             comments=h.get("num_comments") or 0, source="HN"))
    except (requests.RequestException, ValueError, KeyError, TypeError) as e:
        problems.append("HN / " + str(e)[:160])
    for url in FEEDS:
        try:
            feed = feedparser.parse(fetch(url))
            if not feed.entries:
                raise ValueError("未读到条目")
            for entry in feed.entries:
                date = entry.get("published_parsed") or entry.get("updated_parsed")
                if date and entry.get("link") and entry.get("title"):
                    rows.append(dict(title=entry.title, url=entry.link, time=calendar.timegm(date),
                                     points=0, comments=0, source="RSS"))
        except (requests.RequestException, ValueError, TypeError) as e:
            problems.append(url + " / " + str(e)[:120])
    return rows, problems


def rank(rows, query, now, days):
    pool = {}
    terms = set(query.lower().split())
    for r in rows:
        age = (now - r["time"]) / 86400
        if not 0 <= age <= days or not r["title"]:
            continue
        try:
            url = canonical(r["url"])
        except ValueError:
            continue
        title = " ".join(r["title"].split())[:180]
        hits = sum(bool(re.search(r"(?<![a-z0-9])"+re.escape(t)+r"s?(?![a-z0-9])",title.lower()))
                   if t.isascii() else t in title for t in terms)
        if not hits or ("ai" in terms and len(terms) > 1 and not any(t in title.lower() for t in terms - {"ai"})):
            continue
        fit = 45 * hits / len(terms)
        fresh = 25 * (1 - age / days)
        buzz = min(30, 5 * math.log1p(r["points"] + 2 * r["comments"]))
        item = dict(r, title=title, url=url, score=round(fit + fresh + buzz, 2),
                    parts=[round(x, 2) for x in (fit, fresh, buzz)],
                    date=datetime.fromtimestamp(r["time"], timezone.utc).isoformat())
        if url not in pool or pool[url]["score"] < item["score"]:
            pool[url] = item
    return sorted(pool.values(), key=lambda r: (-r["score"], r["url"]))[:12]


def online_brief(rows, query):
    a, b = rows[:2]
    def headline(r):
        return f'{urlsplit(r["url"]).hostname} 的线索标题为《{r["title"]}》。'
    signal = (f"检索时，首条讨论显示 {a['points']} 积分和 {a['comments']} 条评论。"
              if a["source"]=="HN" else "首条线索来自订阅源，未采集互动量。")
    return dict(topic=query[:12] + "，热议等于实测吗？", tag=query[:18],
                label="公开标题观察 · 待全文核实", audience="希望判断技术进展的读者",
                scene=signal,
                angle="哪一条值得打开原文，哪一句还需要独立验证？",
                claim=headline(a), note=headline(b), source_a=a["url"], source_b=b["url"],
                cta="打开原文核对发布时间、适用范围和实验条件，再决定是否引用。")


def research_data(request, mode="demo", keyword=None, days=None, path=None):
    query, span = parse(request, "指定简报" if path else keyword, days)
    now = int(datetime.now(timezone.utc).timestamp())
    if mode == "online":
        raw, problems = collect(query, now - span * 86400)
        rows = rank(raw, query, now, span)
        if len(rows) < 2:
            raise ValueError("窗口内不足两条不同链接。请换词或扩大时间窗。" + " ".join(problems))
        crosscheck(rows[:2], problems)
        brief = online_brief(rows, query)
    else:
        problems = []
        files = [path] if path else [HERE / f for f in ("newsroom.json", "brief.json", "launch.json")]
        briefs = [load_brief(f) for f in files]
        if path:
            query = briefs[0]["topic"]
        if not path:
            names = ["AI Agent 人工审稿", "社区换书", "剪辑工具试用"]
            options = [i for i, n in enumerate(names) if any(t.lower() in n.lower() for t in query.split())]
            if not options:
                raise ValueError("离线样本不含该题材。请使用 --online 或 --brief。")
            brief = briefs[options[0]]
        else:
            brief = briefs[0]
        rows = [dict(title=brief["topic"], source=brief["source_a"], score=None)]
        if not path and brief == briefs[0]:
            # 演练使用相对时间与虚构互动量，绝不作为真实热榜。
            fake = [dict(title="AI Agent " + t, url=f"https://demo.invalid/{i}", time=now-i*86400,
                         points=p, comments=c, source="模拟")
                    for i, (t, p, c) in enumerate([("人工审稿", 80, 24), ("资料检索", 55, 9), ("工具调用", 20, 6)])]
            rows = rank(fake, query, now, span)
            if not rows:
                raise ValueError("未匹配离线选题，请换词或使用 --online")
    return dict(request=request, mode=mode, query=query, days=span, captured=now,
                candidates=rows, warnings=problems, brief=brief, facts=evidence(brief))


def crosscheck(rows, problems):
    """复查讨论条目指向，不向候选 URL 自动发请求。"""
    for r in rows:
        r["checked"] = "仅订阅源元数据，需人工核读原文"
        if r["source"] != "HN":
            continue
        item = r["thread"].split("=")[-1]
        if not item.isdecimal():
            raise ValueError("无效讨论 ID")
        try:
            record = json.loads(fetch(f"https://hacker-news.firebaseio.com/v0/item/{item}.json"))
        except (requests.RequestException, ValueError):
            r["checked"] = "讨论接口不可用，需人工核对"
            problems.append(r["checked"]+" "+r["thread"])
            continue
        if not record or record.get("deleted") or record.get("dead"):
            raise ValueError("候选讨论已经失效，需重新选题")
        if canonical(record.get("url") or r["thread"]) != r["url"]:
            raise ValueError("讨论与索引指向不同的原文，请核对来源")
        r["checked"] = "索引与讨论原文链接一致，内容仍需核读"

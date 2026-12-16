"""七个角色，三路并行创作，审稿后才允许归档。"""
from pathlib import Path
from typing import TypedDict
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt
from agents import assign
from desk import channels, plan, shots, validate, writing
from research import research_data
from covers import generate_art
from delivery import export
from review import approve, save


class StudioState(TypedDict, total=False):
    job: dict
    live: bool
    art: bool
    root: str
    report: dict
    plan: dict
    writing: dict
    direction: dict
    design: dict
    draft: dict
    review: dict
    version: int
    folder: str
    fingerprint: str
    code: str
    decision: dict
    archive: str


def research(state):
    report = research_data(**state["job"])
    top = report["candidates"][0]
    reason = ("编辑指定选题" if top["score"] is None else
              f'首选《{top["title"]}》，相关度、时效、讨论分分别为 {top["parts"]}。')
    report["analysis"] = assign("research", report, {"reason": reason,
        "question": "两条记录是否独立？哪条结论还缺少原始材料？"}, state["live"])
    return {"report": report, "version": 1}


def planner(state):
    r = state["report"]
    return {"plan": assign("planner", r, plan(r["brief"]), state["live"])}


def context(state):
    r = state["report"]
    return {"brief": r["brief"], "facts": r["facts"], "plan": state["plan"],
            "request":r["request"], "analysis":r["analysis"], "sources":r["candidates"][:2]}


def writer(state):
    c = context(state)
    return {"writing": assign("writer", c, writing(c["brief"], c["plan"]), state["live"])}


def video(state):
    c = context(state)
    return {"direction": assign("video", c, {"shots":shots(c["brief"],c["plan"])}, state["live"])}


def designer(state):
    c = context(state)
    palette = {"产品观察":"ink", "社区换书":"clay"}.get(c["brief"].get("tag"), "pine")
    example = {"palette": palette, "prompt": "复古印刷风静物，纸张与编辑铅笔，墨绿和橙色，主题为"+c["brief"]["topic"]}
    return {"design": assign("designer", c, example, state["live"])}


def publisher(state):
    c = context(state)
    d = state["writing"] | state["direction"] | {"design": state["design"]}
    copy = channels(c["brief"], d["title"], d["post"])
    d["channels"] = assign("publisher", c | {"draft":d}, copy, state["live"])
    return {"draft": d}


def reviewer(state):
    c = context(state)
    draft = state["draft"]
    validate(c["brief"], draft)
    example = {"finding":"字段、来源标记和新增数字检查通过。仍需核实主语与单位。",
               "advice":"对照 A、B 阅读所有文案，核实因果关系、授权和封面文字，再试读口播。"}
    return {"review": assign("reviewer", c | {"draft": draft}, example, state["live"])}


def preview(state):
    folder = Path(state["root"]) / f'v{state["version"]}'
    art = generate_art(state["draft"]["design"]["prompt"]) if state["art"] else None
    files = export(state["report"], state["plan"], state["draft"], state["review"], art)
    fingerprint = save(folder, files)
    return {"folder": str(folder), "fingerprint":fingerprint, "code": fingerprint[:16]}


def editorial(state):
    decision = interrupt({"folder": state["folder"], "code": state["code"]})
    return {"decision": decision}


def revise(state):
    return {"draft": state["decision"]["draft"], "version": state["version"] + 1}


def archive(state):
    path = approve(state["folder"], state["fingerprint"], state["decision"]["code"])
    return {"archive": str(path)}


def build(saver):
    graph = StateGraph(StudioState)
    for node in (research, planner, writer, video, designer, publisher, reviewer,
                 preview, editorial, revise, archive):
        graph.add_node(node)
    graph.add_edge(START, "research")
    graph.add_edge("research", "planner")
    branches = ["writer", "video", "designer"]
    for branch in branches:
        graph.add_edge("planner", branch)
    graph.add_edge(branches, "publisher")
    graph.add_edge("publisher", "reviewer")
    graph.add_edge("reviewer", "preview")
    graph.add_edge("preview", "editorial")
    graph.add_conditional_edges("editorial", lambda s: s["decision"]["action"],
                                {"revise": "revise", "approve": "archive"})
    graph.add_edge("revise", "reviewer")
    graph.add_edge("archive", END)
    return graph.compile(checkpointer=saver)

"""外层图负责流程，内层 Agent 负责各自的创作。"""
from pathlib import Path
from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from agents import assign
from desk import audit, evidence
from review import approve, inspect, save


class StudioState(TypedDict, total=False):
    brief: dict
    live: bool
    root: str
    writing: dict
    direction: dict
    draft: dict
    version: int
    folder: str
    code: str
    decision: dict
    archive: str


def prepare(state):
    evidence(state["brief"])
    return {"version": 1}


def writer(state):
    return {"writing": assign(state["brief"], "writer", state["live"])}


def director(state):
    return {"direction": assign(state["brief"], "director", state["live"])}


def combine(state):
    draft = state["writing"] | state["direction"]
    audit(state["brief"], draft)
    return {"draft": draft}


def preview(state):
    folder = Path(state["root"]) / f'v{state["version"]}'
    save(folder, state["brief"], state["draft"])
    code, _ = inspect(folder)
    return {"folder": str(folder), "code": code}


def editorial(state):
    decision = interrupt({"folder": state["folder"], "code": state["code"]})
    return {"decision": decision}


def revise(state):
    draft = state["decision"]["draft"]
    audit(state["brief"], draft)
    return {"draft": draft, "version": state["version"] + 1}


def archive(state):
    code = state["decision"]["code"]
    if code != state["code"]:
        raise ValueError("批准的版本与检查点不一致")
    return {"archive": str(approve(state["folder"], code))}


def build(saver):
    graph = StateGraph(StudioState)
    for node in (prepare, writer, director, combine, preview, editorial, revise, archive):
        graph.add_node(node)
    graph.add_edge(START, "prepare")
    graph.add_edge("prepare", "writer")
    graph.add_edge("prepare", "director")
    graph.add_edge(["writer", "director"], "combine")
    graph.add_edge("combine", "preview")
    graph.add_edge("preview", "editorial")
    graph.add_conditional_edges("editorial", lambda s: s["decision"]["action"],
                                {"revise": "revise", "approve": "archive"})
    graph.add_edge("revise", "preview")
    graph.add_edge("archive", END)
    return graph.compile(checkpointer=saver)

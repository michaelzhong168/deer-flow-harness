"""本地编辑台。每次命令都重新连接同一个 SQLite 检查点库。"""
import argparse
import json
import re
from pathlib import Path
from uuid import uuid4

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command

from desk import validate
from research import DEFAULT
from review import inspect
from workflow import build


def resume(state, args):
    if state.next != ("editorial",) or not state.interrupts:
        raise ValueError("当前任务没有正在等待的审稿请求")
    values = state.values
    inspect(values["folder"], values["fingerprint"])
    code = values["fingerprint"][:16]
    if code != values["code"]:
        raise ValueError("原稿已改变，需恢复原稿")
    if args.action == "approve":
        if args.code != code:
            raise ValueError("版本确认码有误，仍在等待审稿")
        decision = {"action": "approve", "code": code}
    else:
        draft = json.loads(args.file.read_bytes())
        validate(values["report"]["brief"], draft)
        if draft == values["draft"]:
            raise ValueError("没有改动，请编辑副本后再提交")
        decision = {"action": "revise", "draft": draft}
    return Command(resume=decision)


def run(graph, args):
    new = args.action == "start"
    tid = uuid4().hex if new else args.thread
    if not re.fullmatch("[0-9a-f]{32}", tid):
        raise ValueError("请提供完整的任务 ID")
    config = {"configurable": {"thread_id": tid}}
    print("任务 ID", tid)
    if new:
        path = args.brief
        if args.request.endswith(".json") and not path and not args.online:
            path = args.request
        mode = "online" if args.online else "brief" if path else "demo"
        job = dict(request=("使用指定简报" if path and args.request in (DEFAULT,path) else args.request), mode=mode, keyword=args.keyword, days=args.days, path=path)
        request = {"job": job, "live": args.live, "art":args.art, "root": f"runs/{tid}"}
        print("来源", mode, "文本模型", args.live, "生成式配图", args.art)
    else:
        state = graph.get_state(config)
        if not state.values:
            raise ValueError("任务不存在，请检查 ID 与当前目录")
        request = None if args.action == "status" else resume(state, args)

    if request is not None:
        for update in graph.stream(request, config, stream_mode="updates"):
            for node in update:
                if node != "__interrupt__":
                    print("完成", node)
    state = graph.get_state(config)
    if state.interrupts:
        folder = state.values["folder"]
        print("请核对 research.md、review.md、covers/ 和 publish/")
        print("待审", folder, "确认码", state.values["code"])
        print(f"复制 {folder}/draft.json 为 edited.json，修改副本后运行")
        if state.values["live"] or state.values["art"]:
            print("注意：退修会再次调用已开启的审稿模型或配图服务，可能计费。")
        print(f"python studio.py revise {tid} edited.json")
        print("核对全部稿件及原始来源后，若同意归档，运行")
        print(f'python studio.py approve {tid} {state.values["code"]}')
    elif state.values.get("archive"):
        print("已归档，未发布", state.values["archive"])
    else:
        print("未完成，下一步", state.next)
    return state


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action", required=True)
    start = sub.add_parser("start")
    start.add_argument("request", nargs="?", default=DEFAULT)
    mode = start.add_mutually_exclusive_group()
    mode.add_argument("--online", action="store_true")
    mode.add_argument("--brief")
    start.add_argument("--keyword")
    start.add_argument("--days", type=int)
    start.add_argument("--art", action="store_true")
    start.add_argument("--live", action="store_true")
    for action in ("status", "revise", "approve"):
        cmd = sub.add_parser(action)
        cmd.add_argument("thread")
        if action == "revise":
            cmd.add_argument("file", type=Path)
        if action == "approve":
            cmd.add_argument("code")
    args = p.parse_args()
    Path("runs").mkdir(exist_ok=True)
    with SqliteSaver.from_conn_string("runs/studio.sqlite") as saver:
        run(build(saver), args)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, TypeError) as exc:
        raise SystemExit(f"操作失败，请检查输入或配置。{exc}") from exc

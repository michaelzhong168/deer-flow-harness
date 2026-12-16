"""业务只在这里装配，loop、registry、journal、team 不依赖自媒体。"""
import argparse
import asyncio
import hashlib
import json
import os
from pathlib import Path
from uuid import uuid4
from desk import load_brief, evidence, compose, audit
from journal import Journal
from loop import run
from provider import remote
from registry import Registry
from review import save
from team import delegate


def read_skill(text):
    parts = {}
    for block in text.strip().removeprefix("# ").split("\n# "):
        name, body = block.split("\n", 1)
        if name in parts or not body.strip():
            raise ValueError("角色重复或指令为空")
        parts[name] = body.strip()
    if set(parts) != {"editor", "writer", "director"}:
        raise ValueError("技能缺少必要角色")
    return parts


async def local(state):
    role, history = state["role"], state["history"]
    if role == "editor":
        steps = ["dispatch", "check"]
        if len(history) == 2:
            return '{"final":{"ready":true}}'
        name = steps[len(history)]
    elif history:
        draft = compose(history[-1]["result"], role)
        return json.dumps({"final": draft}, ensure_ascii=False)
    else:
        name = "read_brief"
    return json.dumps({"tool": name, "args": {}})


async def produce(path, run_id, live=False, pause=False):
    if len(run_id) != 32 or any(c not in "0123456789abcdef" for c in run_id):
        raise ValueError("运行 ID 不合法")
    root = Path("runs") / run_id
    if root.is_symlink() or (root / "draft").exists():
        raise ValueError("请选择新的工作目录，已完成的稿件不会被覆盖")
    brief = load_brief(path)
    skill = Path("SKILL.md").read_text(encoding="utf-8")
    goals = read_skill(skill)
    mode = [live, os.getenv("STUDIO_MODEL") if live else "template"]
    token = hashlib.sha256(json.dumps([brief, skill, mode], sort_keys=True).encode()).hexdigest()
    journal = Journal(root, token)
    model = remote if live else local
    merged = {}
    approved = False

    async def read_brief():
        return brief | {"facts": evidence(brief)}

    def child_tools(role):
        tools = Registry()
        tools.add("read_brief", "无参数，读取本次简报和 facts", read_brief)
        return tools

    def validate(role, piece):
        required = {"writer": {"article", "title", "post"}, "director": {"shots"}}
        if set(piece) != required[role]:
            raise ValueError("分稿字段不符")
        other = "director" if role == "writer" else "writer"
        audit(brief, piece | compose(brief, other))

    async def dispatch():
        parts = await delegate({k: goals[k] for k in ("writer", "director")},
                               model, child_tools, journal, validate)
        merged.update(parts["writer"] | parts["director"])
        if pause:
            raise RuntimeError("教学暂停：两个分稿已保存")
        return {"submitted": sorted(parts)}

    async def check():
        nonlocal approved
        if not merged:
            raise ValueError("请先 dispatch")
        audit(brief, merged)
        approved = True
        return {"passed": True}

    tools = Registry()
    tools.add("dispatch", "无参数，并行分派两份工作", dispatch)
    tools.add("check", "无参数，核对来源和字段", check)
    final = await run(model, "editor", goals["editor"], tools, journal.emit, timeout=120)
    if not approved or final.get("ready") is not True:
        raise ValueError("缺少验收记录")
    save(root / "draft", brief, merged)
    journal.emit("editor", "review_pending", {})
    return root / "draft"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", nargs="?", default="brief.json")
    parser.add_argument("--resume")
    parser.add_argument("--pause", action="store_true")
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    key = args.resume or uuid4().hex
    print("运行 ID", key)
    try:
        print("待审目录", asyncio.run(produce(args.file, key, args.live, args.pause)))
    except RuntimeError as err:
        if not args.pause or not str(err).startswith("教学暂停"):
            raise
        print(err, "。恢复时带上 --resume", key)

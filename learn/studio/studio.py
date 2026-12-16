import os
import json
import argparse
import tempfile
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parent
os.environ["DEER_FLOW_HOME"] = str(ROOT / ".state")
os.environ["DEER_FLOW_PROJECT_ROOT"] = str(ROOT)
os.environ["DEER_FLOW_CONFIG_PATH"] = str(ROOT / "studio.yaml")
from deerflow.client import DeerFlowClient
from langgraph.checkpoint.memory import InMemorySaver
from desk import load_brief, evidence
from review import save
from scripted import SRC, OUT


def run(path="brief.json", live=False):
    brief = load_brief(path)
    if live and not all(os.getenv(k) for k in ("LAB_BASE_URL", "LAB_MODEL", "LAB_API_KEY")):
        raise ValueError("缺少模型连接参数")
    config = ROOT / ("live.yaml" if live else "studio.yaml")
    os.environ["DEER_FLOW_CONFIG_PATH"] = str(config)
    bot = DeerFlowClient(config_path=str(config), checkpointer=InMemorySaver(),
                         subagent_enabled=True, available_skills={"editorial"},
                         thinking_enabled=False)
    thread = uuid4().hex
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / "brief.json"
        source.write_text(json.dumps(brief | {"facts": evidence(brief)}, ensure_ascii=False))
        upload = bot.upload_files(thread, [source])
        if not upload["success"] or upload["files"][0]["virtual_path"] != SRC:
            raise RuntimeError("简报上传失败或路径不匹配")
    prompt = f"/editorial 根据 {SRC} 分别委派图文作者和分镜导演。按技能约定合并并展示 {OUT}"
    done = False
    results, artifacts, trace = {}, set(), []
    for event in bot.stream(prompt, thread_id=thread, recursion_limit=100):
        msg = event.data
        if event.type == "end":
            done = True
        if event.type == "values":
            artifacts.update(msg.get("artifacts") or [])
        if event.type != "messages-tuple":
            continue
        for c in msg.get("tool_calls", []):
            print("CALL", c["name"], c["id"])
            trace.append([c["name"], c["id"]])
        if msg.get("type") == "tool":
            print("RESULT", msg.get("name"), str(msg["content"])[:95])
            if msg.get("name") == "task":
                results[msg["tool_call_id"]] = msg["content"]
    tasks = {cid for name, cid in trace if name == "task"}
    if len(tasks) != 2 or tasks != results.keys() or not done or OUT not in artifacts:
        raise RuntimeError(f"委派或展示不完整：{len(tasks)} 次委派，产物 {artifacts}")
    checkpoint = bot.get_thread(thread)["checkpoints"][-1]
    messages = checkpoint["values"]["messages"]
    receipts = [m["additional_kwargs"] for m in messages if m.get("name") == "task"]
    checks = []
    for r in receipts:
        verdict = r.get("subagent_acceptance_verdict", {})
        tools = [t["tool_name"] for t in r.get("subagent_tool_receipts", [])
                 if t["status"] == "success"]
        if r.get("subagent_status") != "completed" or not verdict.get("all_hold"):
            raise ValueError(f"分稿未通过验收 {verdict}")
        if not {"read_file", "write_file"} <= set(tools):
            raise ValueError("缺少子任务读写回执")
        checks.extend(x["criterion"] for x in verdict["leaves"])
    if set(checks) != {"file:writer.json json-valid", "file:director.json json-valid"}:
        raise ValueError(f"验收范围错误 {checks}")
    if not any((m.get("additional_kwargs", {}).get("skill_usage") or {}).get("name") == "editorial"
               for m in messages):
        raise RuntimeError("缺少 editorial 技能激活记录")
    print("CHECK", checks)
    raw, _ = bot.get_artifact(thread, OUT)
    folder = ROOT / "runs" / thread
    save(folder, brief, json.loads(raw))
    (folder / "trace.json").write_text(json.dumps(dict(calls=trace, checks=checks), indent=2))
    if not live:
        answer = bot.chat("回看交付，上一轮展示了什么？", thread_id=thread)
        if "draft.json" not in answer:
            raise RuntimeError("第二轮没有读到第一轮的展示记录")
        print(answer)
    print("待审目录", folder)
    return folder


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("file", nargs="?", default="brief.json")
    p.add_argument("--live", action="store_true")
    args = p.parse_args()
    run(args.file, args.live)

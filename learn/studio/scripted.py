"""回归测试用的决策替身。实际的 task、文件读写和检查点均由 DeerFlow 执行。"""
import json
from uuid import uuid4
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, ToolMessage, HumanMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from desk import compose

SRC = "/mnt/user-data/uploads/brief.json"
WORK = "/mnt/user-data/workspace/"
OUT = "/mnt/user-data/outputs/draft.json"


def call(name, **args):
    return dict(name=name, args=args, id="c" + uuid4().hex)


def decide(messages):
    user = str(next(m.content for m in reversed(messages) if isinstance(m, HumanMessage)))
    results = [m for m in messages if isinstance(m, ToolMessage)]
    reads = [m.content for m in results if m.name == "read_file"]
    if "回看交付" in user:
        return "上一轮已展示 draft.json" if any(m.name == "present_files" for m in results) else "没有交付记录"
    if not reads:
        return [call("read_file", path=SRC)]
    brief = json.loads(reads[0])
    role = next((r for r in ("writer", "director") if "ROLE=" + r in user), None)
    if role:
        if any(m.name == "write_file" for m in results):
            return "分稿已写入 " + WORK + role + ".json"
        part = compose(brief, role)
        return [call("write_file", path=WORK + role + ".json",
                     content=json.dumps(part, ensure_ascii=False))]
    jobs = [m for m in results if m.name == "task"]
    if not jobs:
        return [call("task", subagent_type="general-purpose", context_mode="isolated",
                     description="制作分稿 " + r,
                     prompt=f"ROLE={r} 读取 {SRC}，写入 {WORK}{r}.json",
                     acceptance_criteria=[f"file:{r}.json json-valid"])
                for r in ("writer", "director")]
    if len(jobs) != 2:
        raise RuntimeError("有子任务未返回")
    if len(reads) < 3:
        return [call("read_file", path=WORK + r + ".json") for r in ("writer", "director")]
    if not any(m.name == "write_file" for m in results):
        merged = json.loads(reads[1]) | json.loads(reads[2])
        return [call("write_file", path=OUT, content=json.dumps(merged, ensure_ascii=False))]
    if not any(m.name == "present_files" for m in results):
        return [call("present_files", filepaths=[OUT])]
    return "分稿已汇总，等待人工审阅。"


class NewsroomModel(BaseChatModel):
    model: str = "local-script"

    @property
    def _llm_type(self):
        return "studio-script"

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        value = decide(messages)
        msg = AIMessage(content=value) if isinstance(value, str) else AIMessage(content="", tool_calls=value)
        return ChatResult(generations=[ChatGeneration(message=msg)])

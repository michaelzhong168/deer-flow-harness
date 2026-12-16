"""模型只能请求一次工具调用，或者交出最终结果。"""
import json
from dataclasses import dataclass


@dataclass(frozen=True)
class Action:
    tool: str
    args: dict


def parse(raw):
    item = json.loads(raw)
    if not isinstance(item, dict):
        raise ValueError("决策必须是对象")
    if set(item) == {"final"} and isinstance(item["final"], dict):
        return Action("", item["final"])
    if (set(item) == {"tool", "args"} and isinstance(item["args"], dict)
            and isinstance(item["tool"], str) and item["tool"].strip()):
        return Action(item["tool"], item["args"])
    raise ValueError("只允许 {tool,args} 或 {final:对象}")

import asyncio
import json
from loop import run
from registry import Registry


async def count(text):
    if not isinstance(text, str):
        raise ValueError("需要文本")
    return len(text)


async def model(state):
    if not state["history"]:
        return json.dumps({"tool": "count", "args": {"text": state["goal"]}})
    return json.dumps({"final": {"length": state["history"][-1]["result"]}})


if __name__ == "__main__":
    tools = Registry()
    tools.add("count", "计算 text 的字符数", count)
    print(asyncio.run(run(model, "editor", "一本旧书的下一站", tools, print)))

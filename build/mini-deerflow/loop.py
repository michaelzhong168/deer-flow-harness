import asyncio
import json
from protocol import parse


async def run(model, role, goal, tools, emit, limit=5, timeout=40):
    history = []
    emit(role, "start", {"goal": goal})
    try:
        for step in range(1, limit + 1):
            request = dict(role=role, goal=goal, tools=tools.catalog(),
                           history=history, remaining=limit-step+1)
            try:
                raw = await asyncio.wait_for(model(request), timeout)
                action = parse(raw)
                if not action.tool:
                    emit(role, "final", {"step": step})
                    return action.args
                call = f"{role}-{step}"
                emit(role, "call", {"id": call, "tool": action.tool})
                result = await tools.invoke(action, timeout)
                entry = dict(id=call, tool=action.tool, result=result)
                emit(role, "result", {"id": call})
            except ValueError as exc:
                entry = {"error": str(exc)[:200]}
                emit(role, "retry", entry)
            history.append(entry)
        raise RuntimeError("达到步数上限")
    except (Exception, asyncio.CancelledError) as exc:
        emit(role, "stop", {"reason": type(exc).__name__})
        raise

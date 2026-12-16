import asyncio
from loop import run


async def delegate(roles, model, build_tools, journal, validate,
                   concurrency=2, deadline=110):
    if len(roles) > 4 or not 1 <= concurrency <= 4:
        raise ValueError("任务数量或并发值越界")
    slots = asyncio.Semaphore(concurrency)

    async def worker(role, goal):
        cached = journal.load(role)
        if cached is not None:
            validate(role, cached)
            journal.emit(role, "resume", {})
            return cached
        async with slots:
            result = await run(model, role, goal, build_tools(role), journal.emit)
            validate(role, result)
            journal.save(role, result)
            return result

    async with asyncio.timeout(deadline):
        async with asyncio.TaskGroup() as group:
            jobs = {r: group.create_task(worker(r, goal))
                    for r, goal in roles.items()}
    return {r: task.result() for r, task in jobs.items()}

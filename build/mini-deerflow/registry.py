"""把模型能看到的工具描述和真正可执行的函数分开。"""
import asyncio
import inspect


class Registry:
    def __init__(self):
        self.entries = {}

    def add(self, name, help_text, function):
        if name in self.entries:
            raise ValueError("重名工具")
        if not inspect.iscoroutinefunction(function):
            raise TypeError("工具必须是 async 函数")
        self.entries[name] = (help_text, function)

    def catalog(self):
        return {name: pair[0] for name, pair in self.entries.items()}

    async def invoke(self, action, timeout):
        if action.tool not in self.entries:
            raise ValueError("工具未授权")
        fn = self.entries[action.tool][1]
        try:
            inspect.signature(fn).bind(**action.args)
        except TypeError as exc:
            raise ValueError("工具参数不匹配") from exc
        async with asyncio.timeout(timeout):
            return await fn(**action.args)

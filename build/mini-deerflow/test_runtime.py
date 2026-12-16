import asyncio
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from contextlib import chdir
from protocol import parse
from registry import Registry
from loop import run
from journal import Journal
from team import delegate
from studio import produce
from provider import complete


class Runtime(unittest.IsolatedAsyncioTestCase):
    def test_protocol(self):
        self.assertEqual(parse('{"final":{"ok":true}}').args, {"ok": True})
        for bad in ('[]', '{}', '{"tool":"a","args":{},"final":{}}'):
            with self.assertRaises(ValueError):
                parse(bad)

    async def test_deny(self):
        calls = []
        async def model(state):
            calls.append(state)
            return '{"tool":"unknown","args":{}}'
        with self.assertRaisesRegex(RuntimeError, "上限"):
            await run(model, "x", "goal", Registry(), lambda *a: None, limit=2)
        self.assertEqual(len(calls), 2)

    async def test_timeout(self):
        async def sleep():
            await asyncio.sleep(2)
        t = Registry()
        t.add("sleep", "test", sleep)
        with self.assertRaises(TimeoutError):
            await t.invoke(parse('{"tool":"sleep","args":{}}'), .01)

    async def test_concurrency(self):
        active = peak = 0
        async def model(req):
            nonlocal active, peak
            active += 1
            peak = max(active, peak)
            await asyncio.sleep(.02)
            active -= 1
            return '{"final":{}}'
        with tempfile.TemporaryDirectory() as path:
            await delegate({"a":"x","b":"y","c":"z"}, model,
                           lambda _: Registry(), Journal(path, "t"), lambda *x: None)
        self.assertEqual(peak, 2)

    async def test_restart(self):
        key = "1" * 32
        with tempfile.TemporaryDirectory() as path:
            with chdir(path):
                source = Path(__file__).resolve().parent
                Path("SKILL.md").write_bytes((source/"SKILL.md").read_bytes())
                with self.assertRaisesRegex(RuntimeError, "教学暂停"):
                    await produce(source/"brief.json", key, pause=True)
                with self.assertRaisesRegex(ValueError, "已变化"):
                    await produce(source/"launch.json", key)
                result = await produce(source/"brief.json", key)
                self.assertIn("25 本", (result/"article.md").read_text(encoding="utf-8"))
                with self.assertRaises(ValueError):
                    await produce(source/"brief.json", key)

    def test_adapter(self):
        from io import BytesIO
        fake = {"choices":[{"message":{"content":'{"final":{"ok":true}}'}}]}
        env = dict(STUDIO_BASE="https://example.invalid/v1",STUDIO_KEY="fake",STUDIO_MODEL="test")
        with patch.dict(os.environ, env), patch("provider.urlopen", return_value=BytesIO(json.dumps(fake).encode())):
            self.assertTrue(parse(complete({})).args["ok"])

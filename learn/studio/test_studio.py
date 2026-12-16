import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from unittest.mock import patch

from langchain_core.messages import AIMessage
from langgraph.checkpoint.sqlite import SqliteSaver

from agents import assign
from desk import compose, load_brief
from workflow import build


class StudioTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.brief = load_brief()

    def cli(self, *args, fails=False):
        result = subprocess.run([sys.executable, str(Path("studio.py").resolve()), *args],
                                cwd=self.root, capture_output=True, text=True, timeout=45)
        self.assertEqual(result.returncode != 0, fails, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def start(self, name="brief.json"):
        output = self.cli("start", str(Path(name).resolve()))
        tid = output.split("任务 ID ")[1].split()[0]
        code = output.split("确认码 ")[1].split()[0]
        return tid, code, self.root / "runs" / tid / "v1"

    def test_role_contract(self):
        for role in ("writer", "director"):
            self.assertEqual(assign(self.brief, role), compose(self.brief, role))

    def test_no_receipt(self):
        with patch("agents.create_agent") as factory:
            factory.return_value.invoke.return_value = {"messages": [AIMessage(content="{}")]}
            with self.assertRaisesRegex(ValueError, "读取一次简报"):
                assign(self.brief, "writer")

    def test_join(self):
        with SqliteSaver.from_conn_string(":memory:") as saver:
            graph = build(saver)
            config = {"configurable": {"thread_id": "join"}}
            data = {"brief": self.brief, "live": False, "root": str(self.root)}
            events = list(graph.stream(data, config, stream_mode="updates"))
            nodes = [key for event in events for key in event]
            self.assertCountEqual(nodes[1:3], ["writer", "director"])
            self.assertEqual(nodes[3:], ["combine", "preview", "__interrupt__"])
            history = list(graph.get_state_history(config))
            self.assertTrue(any(set(s.next) == {"writer", "director"} for s in history))
            self.assertTrue(history[0].interrupts)
            self.assertFalse(list(self.root.rglob("*.zip")))

    def test_revise_and_resume(self):
        tid, code, folder = self.start()
        self.assertIn(code, self.cli("status", tid))
        edit = self.root / "edited.json"
        draft = json.loads((folder / "draft.json").read_bytes())
        edit.write_text(json.dumps(draft | {"shots": []}))
        self.assertIn("三个镜头", self.cli("revise", tid, str(edit), fails=True))
        title = "书桌搬走后，旧书去了哪里？"
        edit.write_text(json.dumps(draft | {"title": title}))
        output = self.cli("revise", tid, str(edit))
        self.assertNotIn("完成 writer", output)
        new = output.split("确认码 ")[1].split()[0]
        self.assertNotEqual(code, new)
        self.assertIn("确认码有误", self.cli("approve", tid, code, fails=True))
        self.assertIn(new, self.cli("status", tid))
        self.assertIn("已归档", self.cli("approve", tid, new))
        self.cli("approve", tid, new, fails=True)
        self.assertFalse(list(folder.glob("*.zip")))
        with ZipFile(folder.parent / "v2" / f"reviewed-{new}.zip") as archive:
            self.assertIn(title, archive.read("article.md").decode())
            self.assertIn("REVIEW.txt", archive.namelist())

    def test_tamper(self):
        tid, code, folder = self.start("launch.json")
        self.assertIn("24 位", (folder / "post.md").read_text())
        (folder / "article.md").write_text("改过的稿件")
        self.cli("approve", tid, code, fails=True)
        self.assertFalse(list(folder.glob("*.zip")))

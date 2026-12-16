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
from PIL import Image
from covers import SIZES, generate_art
from research import DEFAULT
from io import BytesIO
import base64
from desk import load_brief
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
        self.assertEqual(assign("planner", self.brief, {"hook":"a"}), {"hook":"a"})

    def test_no_receipt(self):
        with patch("agents.create_agent") as factory:
            factory.return_value.invoke.return_value = {"messages": [AIMessage(content="{}")]}
            with self.assertRaisesRegex(ValueError, "工具回执"):
                assign("writer",self.brief,{})

    def test_join(self):
        with SqliteSaver.from_conn_string(":memory:") as saver:
            graph = build(saver)
            config = {"configurable": {"thread_id": "join"}}
            data = {"job":{"request":DEFAULT}, "art":False, "live": False, "root": str(self.root)}
            events = list(graph.stream(data, config, stream_mode="updates"))
            nodes = [key for event in events for key in event]
            self.assertCountEqual(nodes[2:5], ["writer", "video", "designer"])
            self.assertEqual(nodes[5:], ["publisher", "reviewer", "preview", "__interrupt__"])
            history = list(graph.get_state_history(config))
            self.assertTrue(any(set(s.next) == {"writer", "video", "designer"} for s in history))
            self.assertTrue(history[0].interrupts)
            self.assertFalse(list(self.root.rglob("*.zip")))
            folder = self.root/"v1"
            for key,size in SIZES.items():
                with Image.open(folder/"covers"/(key+".png")) as img:
                    self.assertEqual(img.size,size)
            self.assertEqual(len(list((folder/"publish").glob("*.md"))),4)
            self.assertTrue((folder/"subtitles.srt").is_file())

    def test_revise_and_resume(self):
        tid, code, folder = self.start()
        self.assertIn(code, self.cli("status", tid))
        edit = self.root / "edited.json"
        draft = json.loads((folder / "draft.json").read_bytes())
        edit.write_text(json.dumps(draft | {"shots": []}))
        self.assertIn("六个镜头", self.cli("revise", tid, str(edit), fails=True))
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

    def test_image_adapter(self):
        buf=BytesIO()
        Image.new("RGB",(32,32),"red").save(buf,format="PNG")
        with patch.dict("os.environ",STUDIO_IMAGE_URL="https://example.invalid",
                        STUDIO_IMAGE_MODEL="fixture",STUDIO_IMAGE_KEY="fixture"), patch("openai.OpenAI") as mock:
            result=mock.return_value.images.generate.return_value
            result.data[0].b64_json=base64.b64encode(buf.getvalue()).decode()
            self.assertEqual(generate_art("纸张").size,(32,32))

    def test_manifest(self):
        tid,code,folder = self.start()
        (folder/"manifest.json").write_text("{}")
        self.assertIn("清单", self.cli("approve",tid,code,fails=True))

    def test_cover_change(self):
        tid,code,folder = self.start()
        (folder/"covers/note.png").write_bytes(b"oops")
        self.assertIn("原件",self.cli("approve",tid,code,fails=True))

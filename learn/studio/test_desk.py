import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from desk import audit, compose, evidence, load_brief, render
from review import save, approve, inspect


class Checks(unittest.TestCase):
    def setUp(self):
        self.brief = load_brief()
        self.d = compose(self.brief, "writer") | compose(self.brief, "director")

    def test_math(self):
        self.assertIn("25 本", evidence(self.brief)["A"])

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            evidence(self.brief | {"taken": 1000})

    def test_claim(self):
        with self.assertRaises(ValueError):
            audit(self.brief, self.d | {"article": self.d["article"] + "共999人"})

    def test_reference(self):
        with self.assertRaises(ValueError):
            audit(self.brief, self.d | {"post": self.d["post"].replace("[A]", "[B]")})

    def test_shots(self):
        with self.assertRaises(ValueError):
            audit(self.brief, self.d | {"shots": self.d["shots"][:2]})

    def test_html(self):
        html = render(self.brief, self.d | {"title": "<b>笔记</b>"})["cover.html"]
        self.assertIn("&lt;b&gt;", html)

    def test_review(self):
        with tempfile.TemporaryDirectory() as root:
            dest = Path(root)/"draft"
            save(dest, self.brief, self.d)
            code, files = inspect(dest)
            self.assertEqual(len(files), 6)
            with self.assertRaises(ValueError):
                approve(dest, "wrong")
            with ZipFile(approve(dest, code)) as z:
                self.assertIn("script.md", z.namelist())
            with self.assertRaises(FileExistsError):
                approve(dest, code)
            (dest/"article.md").write_text("已被修改", encoding="utf-8")
            with self.assertRaises(ValueError):
                approve(dest, code)

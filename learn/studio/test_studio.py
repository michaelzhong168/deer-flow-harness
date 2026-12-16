import json
import unittest
from studio import run
from review import inspect


class Integration(unittest.TestCase):
    def test_two_topics(self):
        for name in ("brief", "launch"):
            with self.subTest(name=name):
                dest = run(name+".json")
                _, files = inspect(dest)
                trace = json.loads((dest/"trace.json").read_bytes())
                self.assertEqual(len(trace["checks"]), 2)
                names = [line[0] for line in trace["calls"]]
                self.assertEqual(names.count("task"), 2)
                self.assertIn("present_files", names)
                self.assertIn("article.md", files)

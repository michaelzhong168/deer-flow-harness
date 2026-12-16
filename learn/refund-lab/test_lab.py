import tempfile
import unittest
from pathlib import Path
from metrics import calculate


class Stats(unittest.TestCase):
    def sample(self, body):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.csv"
            path.write_text("order_id,channel,status\n" + body, encoding="utf-8")
            return calculate(path)

    def test_total(self):
        self.assertEqual(calculate(), dict(channel="all", paid=7, refunded=2, rate="28.57%"))

    def test_web(self):
        self.assertEqual(calculate(channel="web")["rate"], "33.33%")

    def test_store(self):
        self.assertEqual(calculate(channel="store")["rate"], "25.00%")

    def test_empty_denominator(self):
        self.assertIsNone(self.sample("01,web,unpaid\n")["rate"])

    def test_no_refunds(self):
        self.assertEqual(self.sample("01,web,paid\n")["rate"], "0.00%")

    def test_duplicate(self):
        with self.assertRaisesRegex(ValueError, "重复"):
            self.sample("01,web,paid\n01,store,refunded\n")

    def test_bad_status(self):
        with self.assertRaisesRegex(ValueError, "无效"):
            self.sample("01,web,lost\n")


class Integration(unittest.TestCase):
    def test_tool(self):
        import json
        from refund_tool import refund_stats
        self.assertEqual(json.loads(refund_stats.invoke({"channel": "web"})),
                         calculate(channel="web"))

    def test_agent(self):
        from app import client, query, markdown
        bot = client()
        for channel in ("web", "store", "all"):
            with self.subTest(channel=channel):
                data = query(bot, channel)
                self.assertIn(calculate(channel=channel)["rate"], markdown(data))

    def test_http(self):
        from fastapi.testclient import TestClient
        from api import api
        with TestClient(api) as http:
            self.assertEqual(http.get("/refunds?channel=web").json(), calculate(channel="web"))
            self.assertEqual(http.get("/refunds?channel=bad").status_code, 422)


if __name__ == "__main__":
    unittest.main()

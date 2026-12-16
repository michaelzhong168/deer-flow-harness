import unittest
from unittest.mock import patch
from desk import channels, evidence, load_brief, plan, shots, validate, writing
from delivery import script
from research import parse, rank, research_data, DEFAULT


class Checks(unittest.TestCase):
    def setUp(self):
        b = self.b = load_brief()
        p = plan(b)
        d = writing(b,p)
        self.d = d | {"shots": shots(b,p), "design": {"palette":"pine","prompt":"纸张"},
                      "channels":channels(b,d["title"],d["post"])}

    def test_math(self):
        self.assertIn("25 本", evidence(self.b)["A"])
        validate(self.b,self.d)

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            evidence(self.b | {"taken": 1000})

    def test_claim(self):
        with self.assertRaises(ValueError):
            validate(self.b, self.d | {"article": self.d["article"]+"共999人"})

    def test_reference(self):
        with self.assertRaises(ValueError):
            validate(self.b, self.d | {"post": self.d["post"].replace("[A]", "[B]")})

    def test_shots(self):
        with self.assertRaises(ValueError):
            validate(self.b, self.d | {"shots": self.d["shots"][:2]})

    def test_platform(self):
        self.d["channels"]["wechat"]["summary"] = "添加了 999 人"
        with self.assertRaises(ValueError):
            validate(self.b,self.d)

    def test_time(self):
        clips = self.d["shots"]
        md,srt,seconds = script(clips)
        self.assertEqual(seconds, sum(x["seconds"] for x in clips))
        self.assertNotIn("[A]",srt)
        self.assertIn("[A]",md)
        self.assertTrue(srt.startswith("1\n00:00:00,000 --> "))
        times = [x.split(" --> ") for x in srt.splitlines() if " --> " in x]
        self.assertTrue(all(a[1] == b[0] for a,b in zip(times,times[1:])))

    def test_request(self):
        self.assertEqual(parse(DEFAULT),("AI Agent",7))
        self.assertEqual(parse("调研最近3天机器人领域的热点"),("机器人",3))

    def test_rank(self):
        r = dict(title="AI agents",url="https://example.org",points=2,comments=1,time=900000)
        rows = [r, r | {"url":"https://example.org/?utm_source=x","points":99},
                r | {"url":"https://other.example","time":1},
                r | {"url":"https://later.example","time":999999},
                r | {"url":"https://example.net","title":"mail manager"}]
        got = rank(rows,"AI Agent",900010,7)
        self.assertEqual([x["points"] for x in got],[99])

    @patch("research.collect",return_value=([],["故障"]))
    def test_no_fallback(self, _):
        with self.assertRaisesRegex(ValueError,"不足两条"):
            research_data(DEFAULT,"online")

    @patch("research.fetch",return_value=b'{"url":"https://other.example/x"}')
    def test_source_mismatch(self, _):
        from research import crosscheck
        rows=[dict(source="HN",thread="https://news.ycombinator.com/item?id=4",
                   url="https://example.org/x")]
        with self.assertRaisesRegex(ValueError,"不同的原文"):
            crosscheck(rows,[])

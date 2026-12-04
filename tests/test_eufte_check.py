import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "skill", "eufte-coach", "scripts")
sys.path.insert(0, SCRIPTS)
import eufte_check as ec  # noqa: E402

D = os.path.join(HERE, "data")
read = lambda n: open(os.path.join(D, n), encoding="utf-8").read()
SRC, TASK, GOOD, WEAK, FR = (read(n) for n in ("source.txt", "task.txt", "good.txt", "weak.txt", "fr.txt"))


class Checks(unittest.TestCase):
    def setUp(self):
        self.good = ec.analyse(GOOD, SRC, TASK)
        self.weak = ec.analyse(WEAK, SRC, TASK)

    def test_language(self):
        self.assertEqual(ec.guess_lang(GOOD), "en")
        self.assertEqual(ec.guess_lang(FR), "fr")

    def test_good_essay_is_clean(self):
        g = self.good
        self.assertGreaterEqual(g["paragraphs"], 4)
        self.assertLess(g["avg_sentence_words"], 22)
        self.assertEqual(g["filler"], {})
        self.assertLess(g["copied_share"], 0.15)
        self.assertEqual(g["figures_not_in_source"], [])
        self.assertIn("director", g["audience_named_in_essay"])
        self.assertEqual(g["flags"], [])

    def test_weak_essay_flags(self):
        w = self.weak
        joined = " | ".join(w["flags"])
        self.assertIn("filler", joined)
        self.assertIn("copied verbatim", joined)
        self.assertIn("over 35 words", joined)
        self.assertIn("500", " ".join(w["figures_not_in_source"]))
        self.assertIn("director", " ".join(w["flags"]))
        self.assertGreater(w["copied_share"], 0.3)

    def test_headers_not_counted_as_paragraphs(self):
        self.assertEqual(self.good["headings_or_header_lines"], 1)

    def test_french(self):
        r = ec.analyse(FR, SRC, None)
        self.assertEqual(r["language"], "fr")
        self.assertIn("premièrement", r["connectors"])
        self.assertIn("cependant", r["connectors"])

    def test_copied_spans(self):
        spans = ec.copied_spans("we know that " + SRC.split(".")[1], SRC)
        self.assertEqual(len(spans), 1)

    def test_cli(self):
        out = subprocess.run([sys.executable, os.path.join(SCRIPTS, "eufte_check.py"), os.path.join(D, "weak.txt"),
                              "--source", os.path.join(D, "source.txt"), "--assignment", os.path.join(D, "task.txt")],
                             capture_output=True, text=True, check=True).stdout
        self.assertIn("Flags:", out)
        self.assertIn("Copied verbatim", out)


if __name__ == "__main__":
    unittest.main()

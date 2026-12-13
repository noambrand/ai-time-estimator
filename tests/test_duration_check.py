# test_duration_check.py - the Stop hook that sends back a reply stating a duration with nothing to back it,
# and hands Claude the real times from the transcript.
from __future__ import annotations

import contextlib
import io
import json
import time
import unittest
from unittest import mock

from fixtures import IsolatedTest, Transcript
import duration_check


def run_hook(hook: dict) -> dict | None:
    out = io.StringIO()
    with mock.patch("sys.stdin", io.StringIO(json.dumps(hook))), contextlib.redirect_stdout(out):
        duration_check.main()
    return json.loads(out.getvalue()) if out.getvalue().strip() else None


class Phrases(unittest.TestCase):
    def test_impressions_are_caught(self):
        for reply in ("Worse than what I told you an hour ago.",
                      "Most of my turns in the last two hours were review work.",
                      "I just worked for hours on this.",
                      "That session will be alive for days.",
                      "The five experiments took one to three days each.",
                      "The rest will take about 2-3 days.",
                      "It took roughly 40 minutes.",
                      "That's a few hours of work.",
                      "סיימתי לפני שעה.",
                      "זה ייקח בערך שעתיים.",
                      "בשעתיים האחרונות עבדתי על הבדיקות.",
                      "העבודה תיקח כשבוע."):
            with self.subTest(reply=reply):
                self.assertTrue(duration_check.unbacked(reply), reply)

    def test_figures_with_a_basis_pass(self):
        for reply in ("It took 52 minutes (09:50 to 10:42).",
                      "About 12 min (done about 01:40), likely 8-20 min (01:36-01:48), counted from 01:28.",
                      "The run took 3 days, from 2026-11-10 to 2026-11-13.",
                      "Estimate E20261213-012233-abc: about 20 minutes.",
                      "It will take a few hours; there is no measured basis for that figure.",
                      "זה ייקח בערך שעתיים, אין בסיס מדוד."):
            with self.subTest(reply=reply):
                self.assertEqual(duration_check.unbacked(reply), [], reply)

    def test_plain_facts_and_quotes_pass(self):
        for reply in ("Transcripts are kept 30 days by default.",
                      "A 10-minute job fits before a meeting.",
                      "Pushed the README to main.",
                      'The issue says "hours claimed for minutes".',
                      "Run `sleep 2 hours` to wait.",
                      "```\ntook 3 hours\n```",
                      "> you said it took two hours",
                      "כיום הכלי מודד את הזמן."):
            with self.subTest(reply=reply):
                self.assertEqual(duration_check.unbacked(reply), [], reply)

    def test_basis_counts_only_in_its_own_paragraph(self):
        reply = "Pushed at 10:42.\n\nThe whole thing took about two hours."
        self.assertEqual(duration_check.unbacked(reply), ["took about two hours"])


class Hook(IsolatedTest):
    def session(self, base: float):
        tr = Transcript(base)
        tr.human("first request", typed=True)
        tr.turn({"type": "text", "text": "done"}, dur=60)
        tr.human("second request", gap=600, typed=True)
        bash = tr.tool("Bash", command="python run.py")
        tr.turn(bash, dur=30)
        tr.result(bash, gap=90)
        tr.turn({"type": "text", "text": "It took about two hours."}, dur=20)
        return tr.write(self.projects / "demo" / "s1.jsonl")

    def test_blocks_with_the_real_times(self):
        base = time.time() - 900
        path = self.session(base)
        res = run_hook({"transcript_path": str(path), "last_assistant_message": "It took about two hours."})
        self.assertEqual(res["decision"], "block")
        self.assertIn('"took about two hours"', res["reason"])
        self.assertIn("4 min ago", res["reason"])
        self.assertIn("Now: ", res["reason"])
        self.assertIn(f"sent at {time.strftime('%H:%M', time.localtime(base + 660))}", res["reason"])
        self.assertIn("The request before it", res["reason"])
        self.assertIn(f"This session started at {time.strftime('%H:%M', time.localtime(base))}", res["reason"])
        self.assertIn("time-estimator", res["reason"])

    def test_reads_the_reply_from_the_transcript(self):
        path = self.session(time.time() - 900)
        res = run_hook({"transcript_path": str(path)})
        self.assertEqual(res["decision"], "block")

    def test_never_blocks_twice(self):
        path = self.session(time.time() - 900)
        self.assertIsNone(run_hook({"transcript_path": str(path), "stop_hook_active": True}))

    def test_switched_off(self):
        path = self.session(time.time() - 900)
        (self.data / duration_check.OFF_FILE).write_text("", encoding="utf-8")
        self.assertIsNone(run_hook({"transcript_path": str(path)}))
        (self.data / duration_check.OFF_FILE).unlink()
        with mock.patch.dict("os.environ", {duration_check.OFF_ENV: "off"}):
            self.assertIsNone(run_hook({"transcript_path": str(path)}))

    def test_clean_reply_and_bad_input_pass(self):
        self.assertIsNone(run_hook({"last_assistant_message": "Pushed the fix to main."}))
        self.assertIsNone(run_hook({"transcript_path": str(self.tmp / "missing.jsonl")}))
        with mock.patch("sys.stdin", io.StringIO("not json")):
            duration_check.main()  # no exception

    def test_missing_transcript_still_blocks_without_times(self):
        res = run_hook({"last_assistant_message": "That took hours.", "transcript_path": ""})
        self.assertEqual(res["decision"], "block")
        self.assertNotIn("Now: ", res["reason"])
        self.assertIn("no measured basis", res["reason"])


if __name__ == "__main__":
    unittest.main()

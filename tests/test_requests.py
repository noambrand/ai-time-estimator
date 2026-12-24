# [UPDATED v1.0] test_requests.py - typed lines that ask for no job (/compact, /model, `!` commands, the
# interruption marker) neither start nor end one, and still end a wait for the user.
from __future__ import annotations

import time
import unittest

from fixtures import IsolatedTest, Transcript
import cc_log
import compare

COMPACT = "<command-name>/compact</command-name>\n<command-message>compact</command-message>\n<command-args></command-args>"


class AsksForWork(unittest.TestCase):
    def test_control_lines_ask_for_nothing(self):
        for text in (COMPACT, "<command-name>/model</command-name>", "<bash-input>ls</bash-input>",
                     "[Request interrupted by user for tool use]", "[Request interrupted by user]"):
            self.assertFalse(cc_log.asks_for_work(text), text)

    def test_requests_and_working_slash_commands_do(self):
        for text in ("fix the login page", "run /compact on the notes file", "<command-name>/init</command-name>",
                     "<command-message>chapter</command-message>\n<command-name>/chapter</command-name>",
                     "<command-name>/windsor-ai:pacing</command-name>"):
            self.assertTrue(cc_log.asks_for_work(text), text)


class Boundaries(IsolatedTest):
    def setUp(self) -> None:
        super().setUp()
        self.base = time.time() - 7200
        tr = Transcript(self.base)
        tr.human("build the report", typed=True)
        self.step(tr)                                   # 30 s of work
        tr.human(COMPACT, gap=600, typed=True)          # the user was away for 10 minutes, then compacted
        self.step(tr)                                   # the same job goes on: 30 s more
        tr.human("now the other page", gap=100, typed=True)
        self.step(tr)
        self.events = cc_log.load_streams(tr.write(self.projects / "C--Work-demo" / "s.jsonl"))["main"]["events"]

    @staticmethod
    def step(tr: Transcript) -> None:
        read = tr.tool("Read", file_path="a.py")
        tr.turn(read, dur=28)
        tr.result(read, gap=2)

    def test_a_job_goes_on_after_compact(self):
        reqs = compare.requests(self.events)
        self.assertEqual([r["text"] for r in reqs], ["build the report", "now the other page"])
        act = compare.measure(self.events, [], reqs[0]["start"], reqs[0]["until"])
        self.assertEqual(act["counts"]["reads"], 2)
        self.assertAlmostEqual(act["active_min"] * 60, 60, delta=1)     # the 10 minutes away are not work
        self.assertAlmostEqual(act["human_min"] * 60, 600, delta=1)

    def test_the_scored_window_ends_at_the_next_job(self):
        start = compare.requests(self.events)[0]["start"]
        self.assertAlmostEqual(compare.task_end(self.events, start), compare.requests(self.events)[1]["start"], places=1)


if __name__ == "__main__":
    unittest.main()

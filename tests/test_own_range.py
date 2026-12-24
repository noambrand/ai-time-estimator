# [UPDATED v1.0] test_own_range.py - Claude's own range as the estimate: corrected only from own-range results,
# with the counts kept as the cross-check; plus the two lookups that must not read more than they need.
from __future__ import annotations

import contextlib
import io
import json
import random
import time
import unittest
from unittest import mock

from fixtures import IsolatedTest, Transcript
import backtest
import cc_log
import compare
import estimate


def scored(actual: float, p50: float, method: str | None = None, **more) -> dict:
    r = {"active_min": actual, "p10": p50 / 2, "p50": p50, "p90": p50 * 2}
    return {**r, **({"method": method} if method else {}), **more}


class OwnRange(IsolatedTest):
    def run_main(self, own=None, commands=None, runs=None) -> tuple[str, dict]:
        counts = {"task": "t", "worker_model": "test", "commands": commands or [{"cmd": "python run.py"}],
                  "scenarios": [{"reads": 2, "edits": 1, "runs": runs or {"python run.py": 1}}]}   # 1.4 min
        if own is not None:
            counts["own_range"] = own
        self.write_rates()
        out = io.StringIO()
        with mock.patch("sys.argv", ["estimate.py", "-"]), mock.patch("sys.stdin", io.StringIO(json.dumps(counts))), \
                contextlib.redirect_stdout(out):
            estimate.main()
        return out.getvalue(), json.loads((self.data / "estimates.jsonl").read_text(encoding="utf-8").splitlines()[-1])

    def write_actuals(self, *rows: dict) -> None:
        (self.data / "actuals.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")

    def test_own_range_is_the_estimate_and_the_counts_are_the_cross_check(self):
        printed, record = self.run_main({"low": 4, "likely": 9, "high": 25})
        self.assertEqual((record["p10"], record["p50"], record["p90"], record["method"]), (4, 9, 25, "own_range"))
        self.assertAlmostEqual(record["counts_p50"], 1.4)
        self.assertIn("P10 4.0 min | P50 9.0 min | P90 25.0 min", printed)
        self.assertIn("Cross-check from the counts: P10 1.4 | P50 1.4 | P90 1.4 min", printed)

    def test_without_own_range_the_counts_are_the_estimate(self):
        printed, record = self.run_main()
        self.assertEqual((record["p50"], record["method"]), (1.4, "counts"))
        self.assertNotIn("Cross-check", printed)

    def test_each_method_is_corrected_from_its_own_results_only(self):
        # own ranges 0.5-1-2 with a real time of 8: half of the way (in ratios) is x4 for the low end, x2 for the high
        self.write_actuals(*[scored(3.0, 1.0)] * 12, *[scored(8.0, 1.0, "own_range")] * 12)
        printed, own = self.run_main({"low": 4, "likely": 9, "high": 25})
        self.assertEqual((own["correction"]["low"], own["correction"]["high"]), (4.0, 2.0))
        self.assertEqual((own["p10"], own["p50"], own["p90"], own["raw_p90"]), (9.0, 9.0, 50.0, 25.0))  # low stops at likely
        self.assertIn("low end x4.00, high end x2.00", printed)
        self.assertIn("Own range: P10 4.0 | P50 9.0 | P90 25.0 min", printed)
        self.assertIn("Track record: 0 of 12", printed)
        self.assertEqual(self.run_main()[1]["correction"]["shift"], 3.0)

    def test_old_results_do_not_correct_a_first_own_range(self):
        self.write_actuals(*[scored(3.0, 1.0)] * 12)
        printed, record = self.run_main({"low": 4, "likely": 9, "high": 25})
        self.assertIsNone(record["correction"])
        self.assertIn("Track record: no scored estimates yet.", printed)

    def test_a_known_wait_is_a_floor_for_the_own_range(self):
        wait = [{"cmd": "sleep 600", "fixed_seconds": 600}]
        _, record = self.run_main({"low": 4, "likely": 9, "high": 25}, wait, {"sleep 600": 1})
        self.assertEqual((record["p10"], record["p50"], record["p90"]), (10, 10, 25))

    def test_the_ends_move_apart_when_results_scatter(self):
        self.write_actuals(*[scored(0.125, 1.0, "own_range")] * 6, *[scored(8.0, 1.0, "own_range")] * 6)
        _, record = self.run_main({"low": 4, "likely": 9, "high": 25})
        self.assertEqual((record["correction"]["low"], record["correction"]["high"]), (0.5, 2.0))
        self.assertEqual((record["p10"], record["p50"], record["p90"]), (2.0, 9.0, 50.0))

    def test_the_correction_never_goes_below_a_known_wait(self):
        self.write_actuals(*[scored(0.125, 1.0, "own_range")] * 12)
        _, record = self.run_main({"low": 12, "likely": 15, "high": 25}, [{"cmd": "sleep 600", "fixed_seconds": 600}],
                                  {"sleep 600": 1})
        self.assertEqual((record["p10"], record["p50"], record["p90"]), (10.0, 15.0, 15.0))

    def test_a_wrong_own_range_stops_the_run(self):
        for bad in ({"low": 5, "likely": 4, "high": 9}, {"low": 0, "likely": 4, "high": 9}, {"likely": 4}, "4-9",
                    {"low": 1, "likely": 2, "high": "many"}):
            with self.subTest(bad), self.assertRaises(SystemExit):
                self.run_main(bad)
        self.assertFalse((self.data / "estimates.jsonl").exists())

    def test_the_score_keeps_the_method_and_the_report_compares_both(self):
        base = time.time() - 3600
        est = {"id": "E20260101-000000-abc", "ts": base, "project": "c:/work/demo", "task": "t", "median_turns": 1,
               "p10": 0.5, "p50": 1.0, "p90": 2.0, "counts": {"scenarios": [{"reads": 1}]}, "method": "own_range",
               "counts_p50": 9.0}
        tr = Transcript(base + 1)
        read = tr.tool("Read", file_path="a.py")
        tr.turn(read, dur=60)
        tr.result(read, gap=1)
        session = tr.write(self.projects / "C--Work-demo" / "s.jsonl")
        with contextlib.redirect_stdout(io.StringIO()):
            row = compare.score_and_log(est, session, True, float("inf"))
        self.assertEqual((row["method"], row["counts_p50"]), ("own_range", 9.0))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            compare.report()
        self.assertIn("Own range (before correction) closer than the counts in 1/1", out.getvalue())


class Lookups(IsolatedTest):
    def test_history_of_one_project_does_not_read_other_projects(self):
        for folder, cwd in (("C--Work-demo", r"C:\Work\demo"), ("D--other", r"D:\other")):
            tr = Transcript(time.time() - 3600, cwd=cwd)
            tr.human("do it", typed=True)
            tr.turn(dur=30)
            tr.write(self.projects / folder / "s.jsonl")
        with mock.patch.object(cc_log, "load_streams", wraps=cc_log.load_streams) as load:
            found = list(backtest.past_requests(0, project="c:/work/demo"))
        self.assertEqual((len(found), load.call_count), (1, 1))

    def test_turn_times_come_from_the_nearest_measured_context_size(self):
        n = estimate.MIN_BUCKET_SAMPLES
        sample, _ = estimate.turn_sampler({"turn_seconds_by_ctx": {"0": [1.0] * n, "50000": [5.0] * n}}, 25000)
        rng = random.Random(1)
        self.assertEqual([sample(rng, c) for c in (0, 10_000, 60_000, 400_000, 10_000)], [1.0, 1.0, 5.0, 5.0, 1.0])


if __name__ == "__main__":
    unittest.main()

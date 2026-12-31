"""Watchdog state transitions and bounded child lifetime."""
import json
from pathlib import Path
import sys
import unittest

from watchdog import Progress, watch


class Watchdog(unittest.TestCase):
    def setUp(self):
        self.state = Progress()
        for line in (b"progress 0 1", b"progress 1 1"):
            self.state.record(line, .1)

    def verdict(self, code=None):
        return self.state.outcome(4, code, 2, 5, 10)

    def test_cycle_requires_both_wait_edges(self):
        self.state.record(b"wait 1 0", .2)
        self.state.record(b"wait 0 1", .3)
        self.assertEqual(self.verdict(), "circular_wait")

    def test_one_way_wait(self):
        self.state.record(b"wait 0 1", .2)
        self.assertEqual(self.verdict(), "suspected_deadlock")

    def test_resume_clears_evidence(self):
        self.state.record(b"wait 0 1", .2)
        self.state.record(b"resume 0", .5)
        self.assertEqual(self.verdict(), "no_progress")

    def test_fresh_activity_keeps_running(self):
        self.state.record(b"progress 0 2", 3)
        self.assertIsNone(self.verdict())

    def test_worker_deadline_with_active_peer(self):
        self.state.record(b"progress 0 2", 3)
        self.assertEqual(self.state.outcome(4, None, 2, 2, 10), "worker_deadline")

    def test_process_deadline_without_cycle(self):
        self.assertEqual(self.state.outcome(6, None, 7, 8, 6), "process_timeout")

    def test_worker_failure_is_explicit(self):
        self.state.record(b"fail 0", 1)
        self.assertEqual(self.verdict(0), "worker_failure")

    def test_failure_while_waiting_clears_edge(self):
        self.state.record(b"wait 0 1", .2)
        self.assertEqual(self.state.waiting, {0: 1})
        self.state.record(b"fail 0", .3)
        self.assertEqual(self.state.waiting, {})
        self.assertEqual(self.verdict(), "worker_failure")
        for raw in (b"progress 0 2", b"wait 0 1", b"resume 0", b"done 0", b"fail 0"):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                self.state.record(raw, .4)

    def test_clean_exit_requires_two_completions(self):
        self.assertEqual(self.verdict(0), "incomplete")
        self.state.record(b"done 1", 1)
        self.state.record(b"done 0", 1)
        self.assertEqual(self.verdict(0), "pass")
        self.assertEqual(self.verdict(3), "driver_failure")

    def test_invalid_events(self):
        for raw in (b"private", b"progress 0 1", b"wait 1 1", b"wait 0 3", b"resume 0",
                    b"fail 1 1", b"done 2", b"progress 1"):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                self.state.record(raw, 1)

    def test_exit_after_hang_is_unobserved(self):
        result = watch([sys.executable, "-c", "import time;time.sleep(15)"], 4, 5, .15)
        self.assertIsNone(result["exit_code"])
        self.assertEqual(result["status"], "process_timeout")

    def test_protocol_roundtrip(self):
        cmd = "print('progress 1 1\\nprogress 0 2\\ndone 1\\ndone 0')"
        result = watch([sys.executable, "-c", cmd], 10, 10, 10)
        self.assertEqual(result["counts"], [2, 1])
        self.assertEqual(result["status"], "pass")
        self.assertNotIn(Path(sys.executable).name, json.dumps(result))

    def test_windows_event_boundaries(self):
        data = b"progress 0 1\r\nprogress 1 1\r\ndone 0\r\ndone 1\r\n"
        cmd = f"import sys; sys.stdout.buffer.write({data!r})"
        result = watch([sys.executable, "-c", cmd], 10, 10, 10)
        self.assertEqual(result["status"], "pass")

    def test_closed_worker_cannot_progress(self):
        self.state.record(b"done 1", 1)
        with self.assertRaises(ValueError):
            self.state.record(b"progress 1 2", 1.1)

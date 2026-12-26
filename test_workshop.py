import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

from process_lab import NOTES, Snapshot, compare, scenarios
from workshop import cases, review


class Workshop(unittest.TestCase):
    def test_reasoning(self):
        answers = "match difference time scope source pid+time".split()
        result = review(answers, "tr")
        self.assertEqual(result["score"], 6)
        self.assertEqual(result["total"], 6)
        self.assertEqual(
            [expected for _, _, expected in cases()],
            [["match"], ["difference"], ["time"], ["scope"], ["source"], ["time", "pid"]],
        )
        answers[-1] = "time+difference"
        case = review(answers, "en")["cases"][-1]
        self.assertEqual(case["missed"], ["pid"])
        self.assertEqual(case["extra"], ["difference"])

    def test_invalid(self):
        base = "match difference time scope source pid+time".split()
        for choices in (
            [],
            base[:-1],
            base + ["match"],
            ["other"] * 6,
            [""] + base[1:],
            ["   "] + base[1:],
            ["+"] + base[1:],
            ["match+"] + base[1:],
            ["+match"] + base[1:],
            ["match+bogus"] + base[1:],
            [123] + base[1:],
        ):
            with self.subTest(choices=choices):
                with self.assertRaises(ValueError):
                    review(choices, "tr")
        with self.assertRaisesRegex(ValueError, "Unsupported language"):
            review(base, "xx")

    def test_case_normalization_padding_and_deduplication(self):
        answers = ["MaTcH", "difference", "time", "scope", "source", " PID + Time + pid "]
        result = review(answers, "en")
        self.assertEqual(result["score"], 6)
        self.assertEqual(set(NOTES["tr"].keys()), set(NOTES["en"].keys()))

    def test_pid_reuse_scope_boundary(self):
        baseline = Snapshot("10:00:00", "host", "A", frozenset({(1842, "09:42:17")}))
        same_scope = Snapshot("10:00:03", "host", "B", frozenset({(1842, "10:00:02")}))
        diff_scope = Snapshot("10:00:03", "container", "B", frozenset({(1842, "10:00:02")}))
        with patch("workshop.scenarios", return_value=[baseline, same_scope, diff_scope]):
            entries = list(cases())
        self.assertIn("pid", entries[1][2])
        self.assertNotIn("pid", entries[2][2])

    def test_compare_symmetry_and_same_source(self):
        base = Snapshot("10:00:00", "host", "A", scenarios()[0].processes)
        for sample in scenarios():
            with self.subTest(sample=sample):
                l1, r1, reasons1 = compare(base, sample)
                l2, r2, reasons2 = compare(sample, base)
                self.assertEqual(l1, r2)
                self.assertEqual(r1, l2)
                self.assertEqual(reasons1, reasons2)
        left = Snapshot("10:00:00", "host", "A", frozenset({(1, "09:00:00")}))
        right = Snapshot("10:00:00", "host", "A", frozenset({(1, "09:01:00")}))
        self.assertEqual(compare(left, right)[2], ["source"])

    def test_cli_behaviors(self):
        process_script = str(Path(__file__).with_name("process_lab.py"))
        workshop_script = str(Path(__file__).with_name("workshop.py"))

        for lang in ("tr", "en"):
            proc = subprocess.run(
                [sys.executable, process_script, "--lang", lang, "--case", "6"],
                capture_output=True, text=True, check=True,
            )
            self.assertIn(NOTES[lang]["pid"], proc.stdout)

        ok = subprocess.run(
            [sys.executable, workshop_script, "--lang", "en",
             "--answers", "match", "difference", "time", "scope", "source", "pid+time"],
            capture_output=True, text=True, check=True,
        )
        self.assertEqual(json.loads(ok.stdout)["score"], 6)

        bad = subprocess.run(
            [sys.executable, workshop_script, "--answers", "match"],
            capture_output=True, text=True,
        )
        self.assertNotEqual(bad.returncode, 0)
        self.assertTrue(bad.stderr.strip())

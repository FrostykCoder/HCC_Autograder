"""Fast checks of grading semantics and fixed test data; no Docker needed."""
from collections import Counter, deque
import csv
import math
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from grade import PROBLEMS, encode_input, load_cases, matches, source_file, write_csv


class CheckerTests(unittest.TestCase):
    def test_anagrams_order_and_multiplicity(self):
        expected = [["ab", "ab", "ba"], ["x"]]
        self.assertTrue(matches(PROBLEMS[0], [["x"], ["ba", "ab", "ab"]], expected))
        for bad in ([["ab", "ba"], ["x"]], [["ab", "ab", "ba", "x"]],
                    [["ab"], ["ab", "ba"], ["x"]], [[], *expected], None, ["ab"]):
            self.assertFalse(matches(PROBLEMS[0], bad, expected))

    def test_numeric_results(self):
        self.assertTrue(matches(PROBLEMS[1], -3, -3))
        self.assertFalse(matches(PROBLEMS[1], True, 1))
        self.assertFalse(matches(PROBLEMS[1], 3.0, 3))
        self.assertTrue(matches(PROBLEMS[2], 2, 2.0))
        for bad in (float("nan"), float("inf"), True, "2", 2.01):
            self.assertFalse(matches(PROBLEMS[2], bad, 2.0))

    def test_input_encoding(self):
        self.assertEqual(encode_input(PROBLEMS[0], ["", "a", ""]), "3\n\na\n\n")
        self.assertEqual(encode_input(PROBLEMS[1], [1, None, 2]), "3\n1 null 2\n")
        self.assertEqual(encode_input(PROBLEMS[2], [[], [1]]), "0 1\n1\n")

    def test_sources_and_csv(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "python").mkdir()
            source = root / "python" / "solution.py"
            source.write_text("def groupAnagrams(x): return []")
            self.assertEqual(source_file(root, "python"), source)
            self.assertEqual(source_file(root / "python", "python"), source)
            summary = dict(problem=PROBLEMS[0], language="python", passed=0, total=20,
                           status="compile_error", phase="compile", results=[])
            output = root / "results.csv"
            write_csv(output, summary, "P01")
            write_csv(output, summary, "P02")
            with output.open() as file:
                rows = list(csv.DictReader(file))
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["compile_error"], "20")

    def test_fixed_cases_and_independent_oracles(self):
        for problem in PROBLEMS:
            cases = load_cases(problem)
            self.assertEqual(len(cases), 20)
            self.assertEqual(len({c["id"] for c in cases}), 20)
            for case in cases:
                data, expected = case["input"], case["expected"]
                if problem == PROBLEMS[0]:
                    self.assertTrue(1 <= len(data) <= 10000)
                    self.assertTrue(all(len(w) <= 100 and all("a" <= c <= "z" for c in w)
                                        for w in data))
                    actual_words = Counter(word for group in expected for word in group)
                    self.assertEqual(actual_words, Counter(data))
                    keys = []
                    for group in expected:
                        signatures = {tuple(sorted(Counter(word).items())) for word in group}
                        self.assertEqual(len(signatures), 1)
                        keys.extend(signatures)
                    self.assertEqual(len(keys), len(set(keys)))
                elif problem == PROBLEMS[2]:
                    a, b = data
                    self.assertTrue(len(a) <= 1000 and len(b) <= 1000 and a + b)
                    self.assertEqual(a, sorted(a))
                    self.assertEqual(b, sorted(b))
                    self.assertTrue(all(-1000000 <= x <= 1000000 for x in a + b))
                    merged = sorted(a + b)
                    n = len(merged)
                    median = (merged[(n - 1) // 2] + merged[n // 2]) / 2
                    self.assertEqual(median, expected)
                else:
                    vals = [v for v in data if v is not None]
                    self.assertTrue(1 <= len(vals) <= 30000)
                    self.assertTrue(all(-1000 <= v <= 1000 for v in vals))
                    if len(vals) <= 30:
                        self.assertEqual(self.brute_tree(data), expected)
                    elif case["id"] == "deep-positive":
                        self.assertEqual(expected, 30000000)
                    elif case["id"] == "deep-negative":
                        self.assertEqual(expected, -1000)
                    elif case["id"] == "balanced-large":
                        self.assertEqual(expected, 19)

    @staticmethod
    def brute_tree(data):
        # Enumerate every simple path, independent of the grading references.
        values, edges, queue = [data[0]], [[]], deque([0])
        pos = 1
        while queue and pos < len(data):
            parent = queue.popleft()
            for _ in range(2):
                if pos >= len(data):
                    break
                val = data[pos]
                pos += 1
                if val is not None:
                    child = len(values)
                    values.append(val)
                    edges.append([parent])
                    edges[parent].append(child)
                    queue.append(child)
        best = -math.inf
        for start in range(len(values)):
            stack = [(start, -1, 0)]
            while stack:
                node, parent, total = stack.pop()
                total += values[node]
                best = max(best, total)
                stack.extend((child, node, total) for child in edges[node] if child != parent)
        return best


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Researcher-only CLI. Uses the standard library and Docker."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import uuid

ROOT = Path(__file__).resolve().parent
PROBLEMS = ("group-anagrams", "binary-tree-maximum-path-sum", "median-of-two-sorted-arrays")
SOURCES = {"python": "solution.py", "java": "Solution.java", "cpp": "solution.cpp"}
IMAGE = "hcc-autograder:1"
MAX_SOURCE_BYTES = 1024 * 1024


class GraderError(Exception):
    """An infrastructure/configuration failure, not a student's wrong answer."""


def load_cases(problem):
    return json.loads((ROOT / "cases" / (problem + ".json")).read_text(encoding="utf-8"))


def encode_input(problem, value):
    if problem == "group-anagrams":
        return str(len(value)) + "\n" + "\n".join(value) + "\n"
    if problem == "binary-tree-maximum-path-sum":
        return str(len(value)) + "\n" + " ".join(
            "null" if v is None else str(v) for v in value
        ) + "\n"
    a, b = value
    return f"{len(a)} {len(b)}\n" + " ".join(map(str, a + b)) + "\n"


def matches(problem, actual, expected):
    if problem == "group-anagrams":
        if not isinstance(actual, list) or any(
            not isinstance(group, list) or not group or
            any(not isinstance(word, str) for word in group)
            for group in actual
        ):
            return False
        # A multiset of sorted groups retains duplicate words and duplicate groups.
        normalize = lambda groups: Counter(tuple(sorted(group)) for group in groups)
        return normalize(actual) == normalize(expected)
    if problem == "binary-tree-maximum-path-sum":
        return type(actual) is int and actual == expected
    return (type(actual) in (int, float) and math.isfinite(actual)
            and math.isclose(actual, expected, rel_tol=0, abs_tol=1e-9))


def source_file(submission, language):
    path = Path(submission).expanduser().absolute()
    if path.is_dir():
        nested = path / language / SOURCES[language]
        path = nested if nested.is_file() else path / SOURCES[language]
    if path.is_symlink() or not path.is_file():
        raise GraderError(f"Expected a regular {SOURCES[language]} file in {submission}")
    if path.stat().st_size > MAX_SOURCE_BYTES:
        raise GraderError("Solution file exceeds the 1 MiB source limit.")
    return path


def image_id(image):
    try:
        proc = subprocess.run(["docker", "image", "inspect", "--format", "{{.Id}}", image],
                              capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise GraderError(f"Cannot contact Docker: {exc}") from exc
    if proc.returncode:
        raise GraderError("Docker is unavailable or the grader image is missing. "
                          "Run: docker build -t hcc-autograder:1 .\n" + proc.stderr.strip())
    return proc.stdout.strip()


def container_call(work, image, phase, language, problem, payload="", timeout=5):
    name = "hcc-grade-" + uuid.uuid4().hex
    mode = "" if phase == "compile" else ",readonly"
    command = [
        "docker", "run", "-i", "--name", name, "--rm", "--init", "--network", "none",
        "--read-only", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
        "--memory", "1g", "--memory-swap", "1g", "--cpus", "1",
        "--pids-limit", "128", "--ulimit", "nofile=256:256",
        "--tmpfs", "/tmp:rw,nosuid,nodev,size=128m",
        "--mount", f"type=bind,source={work},target=/work{mode}",
        image, phase, language, problem, "--timeout", str(timeout),
    ]
    try:
        proc = subprocess.run(command, input=payload, capture_output=True,
                              text=True, encoding="utf-8", errors="replace",
                              timeout=timeout + 20)
        if proc.returncode == 137:
            return {"status": "resource_limit", "diagnostic": "Container was killed.",
                    "seconds": 0}
        if proc.returncode:
            raise GraderError(f"Docker runner failed (exit {proc.returncode}): "
                              + proc.stderr[:4000])
        try:
            result = json.loads(proc.stdout)
        except (ValueError, RecursionError) as exc:
            raise GraderError("Docker returned an invalid grader response: "
                              + proc.stdout[:4000] + proc.stderr[:4000]) from exc
        if not isinstance(result, dict) or result.get("status") not in {
            "ok", "compile_error", "runtime_error", "timeout", "resource_limit",
            "output_limit", "invalid_output",
        }:
            raise GraderError("Docker returned an unknown grader response.")
        return result
    except subprocess.TimeoutExpired as exc:
        # The in-container supervisor handles student timeouts. A Docker-level
        # timeout indicates an unavailable/stalled runner, not a wrong solution.
        raise GraderError("Docker did not finish within the runner deadline.") from exc
    except OSError as exc:
        raise GraderError(f"Cannot run Docker: {exc}") from exc
    finally:
        try:
            subprocess.run(["docker", "rm", "-f", name], capture_output=True, timeout=10)
        except (OSError, subprocess.TimeoutExpired):
            pass


def grade(problem, language, submission, cases=None, image=IMAGE, timeout=5):
    source = source_file(submission, language)
    contents = source.read_bytes()
    cases = load_cases(problem) if cases is None else cases
    if not cases:
        raise GraderError("No test cases were loaded.")
    digest = image_id(image)
    summary = {
        "problem": problem, "language": language,
        "source_sha256": hashlib.sha256(contents).hexdigest(),
        "suite_sha256": hashlib.sha256(
            json.dumps(cases, sort_keys=True).encode("utf-8")).hexdigest(),
        "image_id": digest, "total": len(cases), "passed": 0, "results": [],
    }
    with tempfile.TemporaryDirectory(prefix="hcc-grading-") as temp:
        work = Path(temp)
        # The container's unprivileged user must be able to create compile outputs.
        work.chmod(0o777)
        staged = work / SOURCES[language]
        staged.write_bytes(contents)
        staged.chmod(0o644)
        compiled = container_call(work, digest, "compile", language, problem, timeout=30)
        if compiled["status"] != "ok":
            summary.update(status=compiled["status"], phase="compile",
                           diagnostic=compiled.get("diagnostic", ""))
            return summary
        for case in cases:
            response = container_call(work, digest, "run", language, problem,
                                      encode_input(problem, case["input"]), timeout)
            status = response["status"]
            if status == "ok":
                try:
                    correct = matches(problem, response.get("answer"), case["expected"])
                except (ValueError, TypeError, OverflowError):
                    correct = False
                status = "passed" if correct else "wrong_answer"
            if status == "passed":
                summary["passed"] += 1
            summary["results"].append({
                "case": case["id"], "status": status,
                "seconds": response.get("seconds", 0),
                "diagnostic": response.get("diagnostic", ""),
            })
    summary["status"] = "passed" if summary["passed"] == summary["total"] else "failed"
    summary["phase"] = "run"
    return summary


def write_csv(path, summary, participant):
    columns = ["timestamp_utc", "participant", "problem", "language", "passed", "total",
               "status", "phase", "source_sha256", "suite_sha256", "image_id",
               "wrong_answer", "compile_error", "runtime_error", "timeout",
               "resource_limit", "output_limit", "invalid_output"]
    counts = Counter(item["status"] for item in summary["results"])
    if summary["phase"] == "compile":
        counts[summary["status"]] = summary["total"]
    row = {key: summary.get(key, counts.get(key, 0)) for key in columns}
    row.update(timestamp_utc=datetime.now(timezone.utc).isoformat(), participant=participant)
    # Avoid spreadsheet formula interpretation of manually supplied participant IDs.
    if participant.startswith(("=", "+", "-", "@")):
        row["participant"] = "'" + participant
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    exists = path.exists() and path.stat().st_size > 0
    with path.open("a", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=columns)
        if not exists:
            writer.writeheader()
        writer.writerow(row)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--problem", choices=PROBLEMS, required=True)
    parser.add_argument("--language", choices=SOURCES, required=True)
    parser.add_argument("--submission", required=True)
    parser.add_argument("--participant", default="unspecified", help="Pseudonymous ID")
    parser.add_argument("--csv", type=Path, default=ROOT / "results" / "results.csv")
    parser.add_argument("--image", default=IMAGE)
    parser.add_argument("--timeout", type=float, default=5, help="Seconds per case (default: 5)")
    args = parser.parse_args()
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("--timeout must be a positive finite number")
    try:
        summary = grade(args.problem, args.language, args.submission,
                        image=args.image, timeout=args.timeout)
        write_csv(args.csv, summary, args.participant)
    except (GraderError, OSError, ValueError) as exc:
        print(f"GRADER ERROR: {exc}\nNo valid score was recorded.", file=sys.stderr)
        return 2
    print(f"{summary['problem']} / {summary['language']}: "
          f"{summary['passed']}/{summary['total']} passed ({summary['status']})")
    if summary["phase"] == "compile":
        print("Compilation/check failed: " + summary.get("diagnostic", "")[:1000])
    else:
        for result in summary["results"]:
            if result["status"] != "passed":
                print(f"  {result['case']}: {result['status']}")
                if result["diagnostic"]:
                    # repr avoids rendering terminal escape sequences from student code.
                    print("    " + repr(result["diagnostic"][:500]))
    print(f"CSV: {args.csv}")
    return 0 if summary["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())

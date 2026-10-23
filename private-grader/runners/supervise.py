"""Runs inside Docker. No expected answers or hidden suite are in the image."""
import argparse
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import tempfile
import time

MAX_BYTES = 4 * 1024 * 1024
PROBLEMS = {
    "group-anagrams": 1,
    "binary-tree-maximum-path-sum": 2,
    "median-of-two-sorted-arrays": 3,
}


def limits():
    resource.setrlimit(resource.RLIMIT_FSIZE, (MAX_BYTES, MAX_BYTES))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    # Accommodate recursive Java/C++ solutions on the stated tree domain.
    resource.setrlimit(resource.RLIMIT_STACK, (64 * 1024 * 1024, 64 * 1024 * 1024))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["compile", "run"])
    parser.add_argument("language", choices=["python", "java", "cpp"])
    parser.add_argument("problem", choices=PROBLEMS)
    parser.add_argument("--timeout", type=float, required=True)
    args = parser.parse_args()
    if args.phase == "compile":
        commands = {
            "python": ["python3", "-c", "import ast; ast.parse(open('/work/solution.py').read())"],
            "java": ["javac", "-J-Xmx256m", "-d", "/work", "/work/Solution.java",
                     "/opt/grader/Main.java", "/opt/grader/TreeNode.java"],
            "cpp": ["g++", "-std=c++20", "-O2", "-I/work", "-I/opt/grader",
                    f"-DPROBLEM={PROBLEMS[args.problem]}", "/opt/grader/main.cpp",
                    "-o", "/work/program"],
        }
    else:
        commands = {
            "python": ["python3", "/opt/grader/python_runner.py", args.problem],
            "java": ["java", "-Xmx256m", "-Xss32m", "-XX:ActiveProcessorCount=1",
                     "-cp", "/work", "Main", args.problem],
            "cpp": ["/work/program"],
        }

    with tempfile.TemporaryDirectory(prefix="case-") as temp:
        result_file = Path(temp) / "result.json"
        log_file = Path(temp) / "output.log"
        env = dict(os.environ, RESULT_PATH=str(result_file))
        started = time.monotonic()
        with log_file.open("wb") as log:
            proc = subprocess.Popen(commands[args.language], stdin=subprocess.PIPE,
                                    stdout=log, stderr=log, env=env, cwd="/work",
                                    preexec_fn=limits, start_new_session=True)
            import sys
            input_bytes = sys.stdin.buffer.read()
            status = "ok"
            try:
                proc.communicate(input_bytes, timeout=args.timeout)
            except subprocess.TimeoutExpired:
                status = "timeout"
            finally:
                # Also terminate descendants left behind after a normal parent exit.
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                proc.wait()
        elapsed = round(time.monotonic() - started, 6)
        if status == "ok" and proc.returncode != 0:
            if proc.returncode == -signal.SIGXFSZ or log_file.stat().st_size >= MAX_BYTES:
                status = "output_limit"
            elif proc.returncode == -signal.SIGKILL:
                status = "resource_limit"
            else:
                status = "compile_error" if args.phase == "compile" else "runtime_error"
        result = {"status": status, "seconds": elapsed,
                  "diagnostic": log_file.read_bytes()[:4000].decode("utf-8", errors="replace")}
        if status == "ok" and args.phase == "run":
            try:
                if result_file.stat().st_size > MAX_BYTES:
                    result["status"] = "output_limit"
                else:
                    result["answer"] = json.loads(result_file.read_text(encoding="utf-8"))
            except (OSError, ValueError, RecursionError) as exc:
                result["status"] = "invalid_output"
                result["diagnostic"] += "\nNo valid returned answer: " + str(exc)
        print(json.dumps(result, allow_nan=True))


if __name__ == "__main__":
    main()

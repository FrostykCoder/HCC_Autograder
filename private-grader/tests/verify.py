"""Docker integration verification. Researcher-only; may take a few minutes."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from grade import PROBLEMS, SOURCES, grade, load_cases

HERE = Path(__file__).resolve().parent


def verify_correct(problem, language):
    result = grade(problem, language, HERE / "solutions" / problem / language)
    if result["passed"] != 20:
        raise AssertionError(result)
    return f"PASS {problem} / {language}: 20/20"


def verify_snippet(language, code, expected, timeout=5):
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / SOURCES[language]
        path.write_text(code, encoding="utf-8")
        result = grade(PROBLEMS[0], language, path, cases=load_cases(PROBLEMS[0])[:1],
                       timeout=timeout)
    status = result["status"] if result["phase"] == "compile" else result["results"][0]["status"]
    if status != expected:
        raise AssertionError((language, expected, result))
    print(f"PASS {language}: {expected}", flush=True)


def main():
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = [pool.submit(verify_correct, problem, language)
                   for problem in PROBLEMS for language in SOURCES]
        for future in as_completed(futures):
            print(future.result(), flush=True)

    wrappers = {
        "python": ("def groupAnagrams(strs):\n", "    return []\n", "    while True: pass\n"),
        "java": ("import java.util.*;\npublic class Solution {\n"
                 "public List<List<String>> groupAnagrams(String[] strs) {",
                 "return new ArrayList<>();", "while (true) {}"),
        "cpp": ("#include <string>\n#include <vector>\n"
                "std::vector<std::vector<std::string>> groupAnagrams(std::vector<std::string>& strs) {",
                "return {};", "while (true) {}"),
    }
    for language, (prefix, wrong, loop) in wrappers.items():
        suffix = "" if language == "python" else "}" * (2 if language == "java" else 1)
        verify_snippet(language, prefix + wrong + suffix, "wrong_answer")
        verify_snippet(language, prefix + loop + suffix, "timeout", timeout=1)
        verify_snippet(language, "this is not valid source code !!!", "compile_error")

    verify_snippet("python", "def groupAnagrams(strs):\n    raise RuntimeError('test')\n",
                   "runtime_error")
    verify_snippet("python", "def groupAnagrams(strs):\n    return None\n", "wrong_answer")
    verify_snippet("python", "def groupAnagrams(strs):\n    import os\n    os._exit(0)\n",
                   "invalid_output")
    verify_snippet("python", "def groupAnagrams(strs):\n    print('debug output')\n    return [strs]\n",
                   "passed")
    verify_snippet("python", "def groupAnagrams(strs):\n    while True: print('x' * 10000)\n",
                   "output_limit")
    verify_snippet("python", "def groupAnagrams(strs):\n"
                   "    from pathlib import Path\n"
                   "    assert not Path('/opt/grader/cases').exists()\n"
                   "    assert sorted(p.name for p in Path('/work').iterdir()) == ['solution.py']\n"
                   "    try:\n"
                   "        Path('/work/changed').write_text('no')\n"
                   "    except OSError:\n"
                   "        return [strs]\n"
                   "    raise AssertionError('Submission mount was writable')\n", "passed")
    print("All nine solution combinations and failure-handling checks passed.", flush=True)


if __name__ == "__main__":
    main()

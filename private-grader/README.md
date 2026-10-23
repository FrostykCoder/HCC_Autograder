# Private autograder — researchers only

Do not copy this folder into a participant repository. Hidden cases, expected answers, and verification solutions belong only on your grading computer.

## Setup once

Use a Linux terminal, or Ubuntu in WSL2 on Windows. Install/start Docker and have Python 3.12+ on the grading host. With Docker Desktop, enable its Ubuntu WSL integration.

From this directory:

```bash
cd /home/frosty/HCCAutograder/private-grader
docker build -t hcc-autograder:1 .
```

The first build downloads Python 3.12, JDK 17, and a C++20 compiler. No Python packages are needed. Students do not need Docker. Build once before the study and reuse that image; its ID is recorded with every score.

## Grade a submission

Download the student's final repository commit or collect their solution file, then run:

```bash
python3 grade.py \
  --problem group-anagrams \
  --language python \
  --submission /path/to/downloaded/problem-folder \
  --participant P01
```

Problem names: `group-anagrams`, `binary-tree-maximum-path-sum`, or `median-of-two-sorted-arrays`. Languages: `python`, `java`, or `cpp`.

`--submission` accepts the whole problem folder, its language subfolder, or the solution file. Only `solution.py`, `Solution.java`, or `solution.cpp` is read. Student tests, build scripts, custom TreeNode files, and other files are ignored; helper functions must be in the solution file. The grader supplies the original TreeNode definition.

Example output:

```text
group-anagrams / python: 20/20 passed (passed)
CSV: .../private-grader/results/results.csv
```

The score is appended to `results/results.csv`. Set `--csv /path/to/results.csv` to choose a different file. Use pseudonymous participant IDs and run grading commands sequentially when writing to the same CSV. Each row includes source/suite hashes, image ID, failure counts, and timestamp. Retain the original submission and final commit ID with your study records.

Exit codes: **0** = all passed, **1** = a valid non-passing result, **2** = grader/setup failure (no valid score recorded).

## What is graded

There are 20 fixed cases per problem, including duplicates/empty strings, all-negative and 30,000-node trees, empty median inputs, and original maximum input sizes. All inputs obey the stated constraints.

- Anagrams: ignore group/member order; preserve duplicates and do not split or combine groups incorrectly.
- Tree path sum: exact integer answer.
- Median: finite numeric answer within absolute error `1e-9`. Review logarithmic complexity separately if needed.

Students return values rather than print answers. Debug prints are tolerated but bounded. Compile errors, runtime errors, invalid output, timeouts, and resource/output limits are reported. A compilation failure receives 0/20; cases execute independently otherwise.

Default limits: 30 seconds to compile; 5 seconds per case, including language startup; 1 CPU; 1 GiB memory; 128 processes; 128 MiB temporary storage; 4 MiB per output/artifact file. Java uses a 256 MiB heap and 32 MiB stack; C++ has a 64 MiB stack. Python retains its normal recursion limit: students must handle deep trees themselves. `--timeout` changes the case deadline; use the same settings for all participants.

## Isolation and privacy

Compilation and each case run in separate, unprivileged, network-disabled containers. Runtime submission files are read-only. The image contains adapters, not hidden cases or answers. Only the current case input enters a container; comparisons happen on the host. The Docker socket, credentials, and private grader folder are never mounted.

Use a dedicated grading environment without unrelated sensitive data. This is a classroom grader, not a hardened public submission service. It assumes a trusted local Docker installation and researcher-controlled image. Infrastructure failures are reported separately from student failures.

## Verify before class

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 tests/verify.py
```

The first command checks comparison rules, case validity, independent expected-answer checks, and CSV output without Docker. The second grades correct solutions for all nine combinations, then tests wrong answers, infinite loops, compile/runtime failures, debug printing, output limits, and file separation. It may take a few minutes and does not write participant scores.

Starter files intentionally contain unfinished functions. Verification solutions are under `tests/solutions/` and must remain private.

## Add another problem later

Add a participant folder, a private JSON case file, and a function call in each language adapter. Register its name in `grade.py` and `runners/supervise.py`, then rebuild and verify the image. No plugin framework or service is required.

Freeze the cases and image for a study session. If either changes, regrade comparable submissions. Share summary scores afterward; keep hidden inputs, diagnostics, and answers private.

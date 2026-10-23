# Group Anagrams

Implement `groupAnagrams(strs)`. Return groups of strings that contain exactly the same letters with the same counts. Every input occurrence must appear in exactly one output group, including duplicates. The order of the groups and the strings within them does not matter.

For example, `["arc", "car", "bee"]` can produce `[["arc", "car"], ["bee"]]`.

Constraints:
- Between 1 and 10,000 strings.
- Each string has between 0 and 100 lowercase English letters.
- Empty strings are valid.

## Get started

Choose **one** language and implement the unfinished function:

| Language | File | Requirements |
| --- | --- | --- |
| Python | `python/solution.py` | Python 3.12+ |
| Java | `java/Solution.java` | JDK 17+ |
| C++ | `cpp/solution.cpp` | A compiler supporting C++20 |

Keep the function name, parameters, return type, and Java class name unchanged. You may add imports and helper functions in the same solution file. Use only the standard library. Return the answer from the function; you do not need to parse input, print the result, or add an entry point.

Open this folder in any editor and use whichever AI tool is permitted for your study session. There is no required IDE, extension, Docker installation, or package installation.

## Optional: write your own tests

No tests are supplied. You may create your own test file in your chosen language's directory.

- **Python:** create `my_test.py`, import `groupAnagrams` from `solution`, and run `python3 my_test.py`.
- **Java:** create `MyTest.java` with a `main` method, call `new Solution().groupAnagrams(...)`, then run `javac *.java` followed by `java MyTest`.
- **C++:** create `my_test.cpp` with a `main` function and `#include "solution.cpp"`, then run `g++ -std=c++20 my_test.cpp -o my_test` followed by `./my_test` (or `my_test.exe` on Windows). Compile the test file only; it already includes the solution.

The `...` above stands for arguments you supply. Your own test files are not part of grading.

## Submit

Save your implementation in the original solution file and follow your researcher's hand-in instructions. If using GitHub, commit your final code before the session ends. The private grader calls your function directly and ignores your test files.

Based on [Group Anagrams on LeetCode](https://leetcode.com/problems/group-anagrams/description/). This README defines the local task and submission interface.

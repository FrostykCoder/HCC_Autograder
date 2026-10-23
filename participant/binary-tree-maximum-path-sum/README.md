# Binary Tree Maximum Path Sum

Implement `maxPathSum(root)`. Return the largest sum of node values along any non-empty path in the tree.

A path follows edges between adjacent nodes without visiting a node twice. It can begin and end anywhere; it does not have to include the root. A single node is also a path.

For a root with value `4`, a left child `-2`, and a right child `6`, the answer is `10`: take the path from the root to the right child.

Constraints:
- Between 1 and 30,000 nodes.
- Node values are integers between -1,000 and 1,000.
- The root is never null.
- Trees may be highly unbalanced. Your solution must handle deep trees.

A supplied `TreeNode` has `val`, `left`, and `right` fields. Missing children are `None` (Python), `null` (Java), or `nullptr` (C++). The grader creates the tree for you. Do not change the supplied node definition.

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

- **Python:** create `my_test.py`, import `maxPathSum` from `solution`, and run `python3 my_test.py`.
- **Java:** create `MyTest.java` with a `main` method, call `new Solution().maxPathSum(...)`, then run `javac *.java` followed by `java MyTest`.
- **C++:** create `my_test.cpp` with a `main` function and `#include "solution.cpp"`, then run `g++ -std=c++20 my_test.cpp -o my_test` followed by `./my_test` (or `my_test.exe` on Windows). Compile the test file only; it already includes the solution.

The `...` above stands for arguments you supply. Your own test files are not part of grading.

## Submit

Save your implementation in the original solution file and follow your researcher's hand-in instructions. If using GitHub, commit your final code before the session ends. The private grader calls your function directly and ignores your test files.

Based on [Binary Tree Maximum Path Sum on LeetCode](https://leetcode.com/problems/binary-tree-maximum-path-sum/description/). This README defines the local task and submission interface.

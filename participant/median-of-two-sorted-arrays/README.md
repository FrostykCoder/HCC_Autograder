# Median of Two Sorted Arrays

Implement `findMedianSortedArrays(nums1, nums2)`. Both arrays are already sorted in nondecreasing order. Return the median of the values from both arrays together.

For an odd total number of values, the median is the middle value. For an even total, it is the average of the two middle values.

For example, `nums1 = [0, 4]` and `nums2 = [2, 8]` give a median of `3.0`.

Constraints:
- Each array has between 0 and 1,000 elements.
- Together they have between 1 and 2,000 elements.
- Values are integers between -1,000,000 and 1,000,000.
- Either array may be empty, but they cannot both be empty.

Aim for `O(log(m + n))` time, where `m` and `n` are the array lengths. Automated grading reports correctness; algorithmic complexity is assessed separately.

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

- **Python:** create `my_test.py`, import `findMedianSortedArrays` from `solution`, and run `python3 my_test.py`.
- **Java:** create `MyTest.java` with a `main` method, call `new Solution().findMedianSortedArrays(...)`, then run `javac *.java` followed by `java MyTest`.
- **C++:** create `my_test.cpp` with a `main` function and `#include "solution.cpp"`, then run `g++ -std=c++20 my_test.cpp -o my_test` followed by `./my_test` (or `my_test.exe` on Windows). Compile the test file only; it already includes the solution.

The `...` above stands for arguments you supply. Your own test files are not part of grading.

## Submit

Save your implementation in the original solution file and follow your researcher's hand-in instructions. If using GitHub, commit your final code before the session ends. The private grader calls your function directly and ignores your test files.

Based on [Median of Two Sorted Arrays on LeetCode](https://leetcode.com/problems/median-of-two-sorted-arrays/description/). This README defines the local task and submission interface.

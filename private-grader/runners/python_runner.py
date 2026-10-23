"""Private adapter: the student only implements a function."""
import json
import os
import sys
from collections import deque

from tree_node import TreeNode


def main():
    problem = sys.argv[1]
    result_path = os.environ["RESULT_PATH"]
    data = sys.stdin.read().splitlines()
    if problem == "group-anagrams":
        count = int(data[0])
        args = [data[1:count + 1]]
        name = "groupAnagrams"
    elif problem == "binary-tree-maximum-path-sum":
        tokens = data[1].split()
        root = TreeNode(int(tokens[0]))
        queue = deque([root])
        pos = 1
        while queue and pos < len(tokens):
            parent = queue.popleft()
            for field in ("left", "right"):
                if pos >= len(tokens):
                    break
                token = tokens[pos]
                pos += 1
                if token != "null":
                    node = TreeNode(int(token))
                    setattr(parent, field, node)
                    queue.append(node)
        args = [root]
        name = "maxPathSum"
    else:
        tokens = list(map(int, " ".join(data).split()))
        n, m = tokens[:2]
        args = [tokens[2:2 + n], tokens[2 + n:2 + n + m]]
        name = "findMedianSortedArrays"

    import solution
    answer = getattr(solution, name)(*args)
    with open(result_path, "w", encoding="utf-8") as result:
        json.dump(answer, result, allow_nan=False)


if __name__ == "__main__":
    main()

from tree_node import TreeNode


def maxPathSum(root):
    stack = [(root, False)]
    gains = {}
    best = float("-inf")
    while stack:
        node, visited = stack.pop()
        if not visited:
            stack.append((node, True))
            if node.right:
                stack.append((node.right, False))
            if node.left:
                stack.append((node.left, False))
        else:
            left = max(0, gains.get(node.left, 0))
            right = max(0, gains.get(node.right, 0))
            best = max(best, node.val + left + right)
            gains[node] = node.val + max(left, right)
    return best

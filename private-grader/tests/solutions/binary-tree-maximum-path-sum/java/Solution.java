import java.util.*;

public class Solution {
    public int maxPathSum(TreeNode root) {
        List<TreeNode> nodes = new ArrayList<>();
        nodes.add(root);
        for (int i = 0; i < nodes.size(); i++) {
            TreeNode node = nodes.get(i);
            if (node.left != null) nodes.add(node.left);
            if (node.right != null) nodes.add(node.right);
        }
        Map<TreeNode, Integer> gains = new IdentityHashMap<>();
        int best = Integer.MIN_VALUE;
        for (int i = nodes.size() - 1; i >= 0; i--) {
            TreeNode node = nodes.get(i);
            int l = Math.max(0, gains.getOrDefault(node.left, 0));
            int r = Math.max(0, gains.getOrDefault(node.right, 0));
            best = Math.max(best, node.val + l + r);
            gains.put(node, node.val + Math.max(l, r));
        }
        return best;
    }
}

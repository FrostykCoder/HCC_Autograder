#include <algorithm>
#include <climits>
#include <unordered_map>
#include <vector>
#include "tree_node.h"

int maxPathSum(TreeNode* root) {
    std::vector<TreeNode*> nodes{root};
    for (std::size_t i = 0; i < nodes.size(); ++i) {
        if (nodes[i]->left) nodes.push_back(nodes[i]->left);
        if (nodes[i]->right) nodes.push_back(nodes[i]->right);
    }
    std::unordered_map<TreeNode*, int> gain;
    int best = INT_MIN;
    for (auto it = nodes.rbegin(); it != nodes.rend(); ++it) {
        auto node = *it;
        int l = std::max(0, gain[node->left]);
        int r = std::max(0, gain[node->right]);
        best = std::max(best, node->val + l + r);
        gain[node] = node->val + std::max(l, r);
    }
    return best;
}

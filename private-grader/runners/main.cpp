#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <queue>
#include <string>
#include <vector>
#include "tree_node.h"
#include "solution.cpp"

int main() {
    const std::string result_path = std::getenv("RESULT_PATH");
#if PROBLEM == 1
    int n;
    std::cin >> n;
    std::cin.ignore();
    std::vector<std::string> words(n);
    for (auto& word : words) std::getline(std::cin, word);
    auto answer = groupAnagrams(words);
    std::ofstream out(result_path);
    out << '[';
    for (std::size_t i = 0; i < answer.size(); ++i) {
        if (i) out << ',';
        out << '[';
        for (std::size_t j = 0; j < answer[i].size(); ++j) {
            if (j) out << ',';
            out << std::quoted(answer[i][j]);
        }
        out << ']';
    }
    out << ']';
#elif PROBLEM == 2
    int n;
    std::cin >> n;
    std::vector<std::string> values(n);
    for (auto& value : values) std::cin >> value;
    auto root = new TreeNode(std::stoi(values[0]));
    std::queue<TreeNode*> queue;
    queue.push(root);
    int pos = 1;
    while (!queue.empty() && pos < n) {
        auto parent = queue.front();
        queue.pop();
        if (values[pos] != "null") {
            parent->left = new TreeNode(std::stoi(values[pos]));
            queue.push(parent->left);
        }
        ++pos;
        if (pos < n) {
            if (values[pos] != "null") {
                parent->right = new TreeNode(std::stoi(values[pos]));
                queue.push(parent->right);
            }
            ++pos;
        }
    }
    auto answer = maxPathSum(root);
    std::ofstream(result_path) << answer;
#else
    int n, m;
    std::cin >> n >> m;
    std::vector<int> a(n), b(m);
    for (auto& value : a) std::cin >> value;
    for (auto& value : b) std::cin >> value;
    auto answer = findMedianSortedArrays(a, b);
    std::ofstream(result_path) << std::setprecision(17) << answer;
#endif
}

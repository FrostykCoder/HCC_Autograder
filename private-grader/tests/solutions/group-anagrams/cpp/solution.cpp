#include <algorithm>
#include <map>
#include <string>
#include <vector>

std::vector<std::vector<std::string>> groupAnagrams(std::vector<std::string>& strs) {
    std::map<std::string, std::vector<std::string>> groups;
    for (const auto& word : strs) {
        auto key = word;
        std::sort(key.begin(), key.end());
        groups[key].push_back(word);
    }
    std::vector<std::vector<std::string>> result;
    for (auto& entry : groups) result.push_back(entry.second);
    return result;
}

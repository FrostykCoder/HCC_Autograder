from collections import defaultdict


def groupAnagrams(strs):
    groups = defaultdict(list)
    for word in strs:
        groups["".join(sorted(word))].append(word)
    return list(reversed(list(groups.values())))

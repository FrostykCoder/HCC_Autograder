#include <algorithm>
#include <climits>
#include <stdexcept>
#include <vector>

double findMedianSortedArrays(std::vector<int>& a, std::vector<int>& b) {
    if (a.size() > b.size()) return findMedianSortedArrays(b, a);
    int m = a.size(), n = b.size(), lo = 0, hi = m;
    while (lo <= hi) {
        int i = (lo + hi) / 2, j = (m + n + 1) / 2 - i;
        int al = i == 0 ? INT_MIN : a[i - 1];
        int ar = i == m ? INT_MAX : a[i];
        int bl = j == 0 ? INT_MIN : b[j - 1];
        int br = j == n ? INT_MAX : b[j];
        if (al <= br && bl <= ar) {
            if ((m + n) % 2) return std::max(al, bl);
            return (static_cast<double>(std::max(al, bl)) + std::min(ar, br)) / 2;
        }
        if (al > br) hi = i - 1;
        else lo = i + 1;
    }
    throw std::invalid_argument("Invalid arrays");
}

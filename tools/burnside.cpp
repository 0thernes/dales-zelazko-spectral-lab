// Count fixed colorings of the actual site-permutation group by Burnside's lemma.
// No group order or cycle distribution is supplied to the search.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <vector>

using Permutation = std::vector<int>;

std::map<int, std::int64_t> cycle_histogram(int width) {
    const int length = 4 * width - 1;
    Permutation identity(length);
    std::iota(identity.begin(), identity.end(), 0);
    std::vector<Permutation> generators;
    for (int start = 0; start <= 2 * width - 1; ++start) {
        if (start == width - 1 || start == width) continue;
        auto swap = identity;
        for (int j = 0; j < width; ++j) {
            std::swap(swap[start + j], swap[start + width + j]);
        }
        generators.push_back(swap);
    }
    std::set<Permutation> seen{identity};
    std::vector<Permutation> pending{identity};
    std::map<int, std::int64_t> counts;
    while (!pending.empty()) {
        auto current = pending.back();
        pending.pop_back();
        std::vector<bool> visited(length);
        int cycles = 0;
        for (int i = 0; i < length; ++i) {
            if (visited[i]) continue;
            ++cycles;
            for (int j = i; !visited[j]; j = current[j]) visited[j] = true;
        }
        ++counts[cycles];
        for (const auto& generator : generators) {
            Permutation next(length);
            for (int i = 0; i < length; ++i) next[i] = current[generator[i]];
            if (seen.insert(next).second) pending.push_back(next);
        }
    }
    return counts;
}

int main() {
    // Bounds keep every sum within int64; no unbounded user input.
    for (int width : {3, 4}) {
        const auto counts = cycle_histogram(width);
        for (int alphabet = 2; alphabet <= 8; ++alphabet) {
            std::int64_t fixed = 0, group = 0;
            for (const auto& [cycles, count] : counts) {
                std::int64_t colorings = 1;
                for (int i = 0; i < cycles; ++i) colorings *= alphabet;
                fixed += count * colorings;
                group += count;
            }
            if (fixed % group != 0) return 1;
            std::cout << width << ' ' << alphabet << ' ' << group << ' ' << fixed / group << '\n';
        }
    }
}

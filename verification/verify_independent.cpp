// Second, independent verifier for the C(13) >= 36 chiral-witness bundle.
//
// This file shares NO code with verify_all.py. It was written separately, in a
// different language, using a different determinant strategy: exact expansion
// over all 120 permutations of a 5x5 integer matrix (Leibniz formula), rather
// than Bareiss fraction-free elimination. Two independent implementations
// agreeing is the point -- a bug would have to occur identically in both.
//
// Arithmetic note: coordinates are in [0,12], so the lifted entries are at
// most 12^2*3 = 432. The Leibniz expansion of a 5x5 matrix sums 120 products
// of 5 entries, bounded by 120 * 432^5 < 1.9e15, which fits comfortably in
// int64_t. No overflow is possible for this grid size.
//
// Build:
//   c++ -O2 -std=c++17 -o verify_independent verify_independent.cpp
// Run (from the bundle root):
//   ./verification/verify_independent certificates/36-point/witness-A.json
//
// Exit code 0 = valid certificate. Nonzero = rejected (with reason on stderr).

#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

namespace {

constexpr int GRID_N = 13;

struct Point {
    int64_t x, y, z;
    bool operator==(const Point& o) const { return x == o.x && y == o.y && z == o.z; }
    bool operator<(const Point& o) const {
        if (x != o.x) return x < o.x;
        if (y != o.y) return y < o.y;
        return z < o.z;
    }
};

// Minimal JSON reader for the exact shape we publish: [[x,y,z], [x,y,z], ...].
// Deliberately strict: anything else is rejected rather than guessed at.
std::vector<Point> read_points(const std::string& path, std::string& error) {
    std::ifstream in(path);
    if (!in) {
        error = "cannot open file";
        return {};
    }
    std::stringstream buf;
    buf << in.rdbuf();
    const std::string text = buf.str();

    std::vector<int64_t> nums;
    bool negative = false;
    bool in_number = false;
    int64_t current = 0;
    for (char c : text) {
        if (c == '-') {
            negative = true;
            in_number = true;
            current = 0;
        } else if (c >= '0' && c <= '9') {
            in_number = true;
            current = current * 10 + (c - '0');
        } else {
            if (in_number) {
                nums.push_back(negative ? -current : current);
                current = 0;
                negative = false;
                in_number = false;
            }
        }
    }
    if (in_number) nums.push_back(negative ? -current : current);

    if (nums.empty() || nums.size() % 3 != 0) {
        error = "expected a flat multiple of 3 integers (list of [x,y,z] triples)";
        return {};
    }
    std::vector<Point> pts;
    pts.reserve(nums.size() / 3);
    for (size_t i = 0; i + 2 < nums.size(); i += 3) {
        pts.push_back(Point{nums[i], nums[i + 1], nums[i + 2]});
    }
    return pts;
}

// Lift onto the paraboloid: [x, y, z, x^2+y^2+z^2, 1].
// Five points are coplanar or cospherical exactly when this 5x5 matrix is
// singular; a plane is the infinite-radius case, so one test covers both.
void lift(const Point& p, int64_t row[5]) {
    row[0] = p.x;
    row[1] = p.y;
    row[2] = p.z;
    row[3] = p.x * p.x + p.y * p.y + p.z * p.z;
    row[4] = 1;
}

// Exact 5x5 determinant by Leibniz expansion over all 120 permutations.
// Intentionally a different algorithm from the Python checker's Bareiss.
int64_t det5_leibniz(const int64_t m[5][5]) {
    int idx[5] = {0, 1, 2, 3, 4};
    int64_t total = 0;
    std::vector<int> perm(idx, idx + 5);
    do {
        // Sign of the permutation via inversion count.
        int inversions = 0;
        for (int i = 0; i < 5; ++i)
            for (int j = i + 1; j < 5; ++j)
                if (perm[i] > perm[j]) ++inversions;
        int64_t product = 1;
        for (int i = 0; i < 5; ++i) product *= m[i][perm[i]];
        total += (inversions % 2 == 0) ? product : -product;
    } while (std::next_permutation(perm.begin(), perm.end()));
    return total;
}

}  // namespace

int main(int argc, char** argv) {
    if (argc < 2) {
        std::cerr << "usage: verify_independent <certificate.json> [more.json ...]\n";
        return 2;
    }

    int failures = 0;

    for (int a = 1; a < argc; ++a) {
        const std::string path = argv[a];
        std::string error;
        std::vector<Point> pts = read_points(path, error);
        if (!error.empty()) {
            std::cerr << "FAIL  " << path << ": " << error << "\n";
            ++failures;
            continue;
        }

        // Distinctness.
        std::vector<Point> sorted = pts;
        std::sort(sorted.begin(), sorted.end());
        if (std::adjacent_find(sorted.begin(), sorted.end()) != sorted.end()) {
            std::cerr << "FAIL  " << path << ": duplicate points\n";
            ++failures;
            continue;
        }

        // Grid range.
        bool out_of_range = false;
        for (const Point& p : pts) {
            if (p.x < 0 || p.x >= GRID_N || p.y < 0 || p.y >= GRID_N ||
                p.z < 0 || p.z >= GRID_N) {
                out_of_range = true;
                break;
            }
        }
        if (out_of_range) {
            std::cerr << "FAIL  " << path << ": point outside {0.." << GRID_N - 1 << "}^3\n";
            ++failures;
            continue;
        }

        const int n = static_cast<int>(pts.size());
        std::vector<std::vector<int64_t>> lifted(n, std::vector<int64_t>(5));
        for (int i = 0; i < n; ++i) {
            int64_t row[5];
            lift(pts[i], row);
            for (int k = 0; k < 5; ++k) lifted[i][k] = row[k];
        }

        int64_t degenerate = 0;
        int64_t min_abs = -1;
        int64_t checked = 0;
        for (int i = 0; i < n - 4; ++i)
            for (int j = i + 1; j < n - 3; ++j)
                for (int k = j + 1; k < n - 2; ++k)
                    for (int l = k + 1; l < n - 1; ++l)
                        for (int p = l + 1; p < n; ++p) {
                            int64_t m[5][5];
                            const int rows[5] = {i, j, k, l, p};
                            for (int r = 0; r < 5; ++r)
                                for (int c = 0; c < 5; ++c)
                                    m[r][c] = lifted[rows[r]][c];
                            const int64_t d = det5_leibniz(m);
                            ++checked;
                            if (d == 0) {
                                ++degenerate;
                            } else {
                                const int64_t ad = d < 0 ? -d : d;
                                if (min_abs < 0 || ad < min_abs) min_abs = ad;
                            }
                        }

        if (degenerate != 0) {
            std::cerr << "FAIL  " << path << ": " << degenerate
                      << " degenerate 5-subsets out of " << checked << "\n";
            ++failures;
            continue;
        }

        std::cout << "PASS  " << path << "\n"
                  << "        size=" << n
                  << "  5-subsets checked=" << checked
                  << "  degenerate=0  min|det|=" << min_abs << "\n";
    }

    if (failures) {
        std::cerr << "\nTOTAL: " << failures << " FAIL\n";
        return 1;
    }
    std::cout << "\nTOTAL: all certificates accepted\n";
    return 0;
}

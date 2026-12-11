#include "common.h"

#include <iostream>
#include <vector>
#include <string>
#include <algorithm>
#include <chrono>
#include <iomanip>

using namespace std;

// Jarvis March: tim tung dinh ke tiep cua bao loi.
vector<Point> jarvisMarch(const vector<Point>& points) {
    if (points.empty()) {
        return {};
    }

    const Point start = *min_element(points.begin(), points.end(), lexBefore);
    Point current = start;
    vector<Point> hull;

    do {
        hull.push_back(current);
        Point next = current;

        for (const Point& candidate : points) {
            const long long turn = cross(current, next, candidate);

            // Canh current -> next giu cac diem ben trai.
            // Neu thang hang, giu diem xa current hon.
            if (turn < 0 || (turn == 0 &&
                distanceSquared(current, candidate) > distanceSquared(current, next))) {
                next = candidate;
            }
        }

        current = next;
    } while (!samePoint(current, start));

    return hull;
}

int main(int argc, char* argv[]) {
    const string algorithm = argc > 1 ? argv[1] : "graham";
    if (argc > 3 || (algorithm != "graham" && algorithm != "jarvis"
        && algorithm != "brute_force" && algorithm != "quickhull")) {
        cerr << "Usage: convex-hull [graham|jarvis|brute_force|quickhull] [input-file|-]\n";
        return 2;
    }

    const string inputPath = argc > 2 ? argv[2] : "input.txt";
    vector<Point> points;

    // 4. Dau '-' doc tu stdin, dung khi Flask gui tap diem sang C++.
    bool success = inputPath == "-"
        ? readPoints(cin, points)
        : readPoints(inputPath, points);

    // 5. Kiem tra doc file thanh cong hay khong.
    if (!success) {
        cout << "ERROR\n";
        return 1;
    }

    // 6. Ghi nhan thoi diem bat dau.
    auto start = chrono::steady_clock::now();

    // 7. Goi thuat toan da chon.
    vector<Point> hull;
    if (algorithm == "graham") {
        hull = grahamScan(points);
    } else if (algorithm == "jarvis") {
        hull = jarvisMarch(points);
    } else if (algorithm == "brute_force") {
        hull = bruteForce(points);
    } else {
        hull = quickHull(points);
    }

    // 8. Ghi nhan thoi diem ket thuc.
    auto finish = chrono::steady_clock::now();

    // 9. Tinh khoang thoi gian theo milliseconds.
    chrono::duration<double, milli> elapsed =
        finish - start;

    double timeMs = elapsed.count();

    // 10. Xuat POINTS, HULL va TIME_MS.
    cout << "POINTS " << points.size() << '\n';
    cout << "HULL " << hull.size() << '\n';
    cout << fixed << setprecision(6);
    cout << "TIME_MS " << timeMs << '\n';
    // 11. Xuat toa do cac dinh.
    for (const Point& P : hull) {
        cout << P.x << " " << P.y << '\n';
    }

    return 0;
}
#include "common.h"

#include <chrono>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

using namespace std;

int main(int argc, char* argv[]) {
    const string algorithm = argc > 1 ? argv[1] : "graham";
    using Algorithm = vector<Point> (*)(vector<Point>, VisualData*, long long*);
    Algorithm runAlgorithm = nullptr;
    if (algorithm == "graham") {
        runAlgorithm = grahamScan;
    } else if (algorithm == "jarvis") {
        runAlgorithm = jarvisMarch;
    } else if (algorithm == "brute_force") {
        runAlgorithm = bruteForce;
    } else if (algorithm == "quickhull") {
        runAlgorithm = quickHull;
    }

    bool showOverlay = false;
    bool countOps = false;
    bool invalidOption = false;
    for (int i = 3; i < argc; ++i) {
        const string flag = argv[i];
        if (flag == "--overlay" && !showOverlay) {
            showOverlay = true;
        } else if (flag == "--ops" && !countOps) {
            countOps = true;
        } else {
            invalidOption = true;
            break;
        }
    }
    if (runAlgorithm == nullptr || invalidOption) {
        cerr << "Usage: convex-hull [graham|jarvis|brute_force|quickhull]"
             << " [input-file|-] [--overlay] [--ops]\n";
        return 2;
    }

    const string inputPath = argc > 2 ? argv[2] : "input.txt";
    vector<Point> points;
    const bool success = inputPath == "-"
        ? readPoints(cin, points)
        : readPoints(inputPath, points);
    if (!success) {
        cout << "ERROR\n";
        return 1;
    }

    const auto start = chrono::steady_clock::now();
    const vector<Point> hull = runAlgorithm(points, nullptr, nullptr);
    const auto finish = chrono::steady_clock::now();
    const chrono::duration<double, milli> elapsed = finish - start;

    VisualData visual;
    long long opsCount = 0;
    if (showOverlay) {
        runAlgorithm(points, &visual, nullptr);
    }
    if (countOps) {
        runAlgorithm(points, nullptr, &opsCount);
    }

    cout << "POINTS " << points.size() << '\n';
    cout << "HULL " << hull.size() << '\n';
    cout << fixed << setprecision(6);
    cout << "TIME_MS " << elapsed.count() << '\n';
    if (countOps) {
        cout << "OPS " << opsCount << '\n';
    }
    for (const Point& point : hull) {
        cout << point.x << ' ' << point.y << '\n';
    }

    if (showOverlay) {
        cout << "HIGHLIGHTS " << visual.highlightedPoints.size() << '\n';
        for (const Point& point : visual.highlightedPoints) {
            cout << point.x << ' ' << point.y << '\n';
        }
        cout << "GUIDES " << visual.guideLines.size() << '\n';
        for (const Segment& line : visual.guideLines) {
            cout << line.A.x << ' ' << line.A.y << ' '
                 << line.B.x << ' ' << line.B.y << '\n';
        }
    }

    return 0;
}
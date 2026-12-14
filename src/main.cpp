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
    bool opsOnly = false;
    bool invalidOption = false;
    for (int i = 3; i < argc; ++i) {
        const string flag = argv[i];
        if (flag == "--overlay" && !showOverlay) {
            showOverlay = true;
        } else if (flag == "--ops" && !countOps) {
            countOps = true;
        } else if (flag == "--ops-only" && !opsOnly) {
            opsOnly = true;
        } else {
            invalidOption = true;
            break;
        }
    }
    if (runAlgorithm == nullptr || invalidOption || (opsOnly && (showOverlay || countOps))) {
        cerr << "Usage: convex-hull [graham|jarvis|brute_force|quickhull]"
             << " [input-file|-] [[--overlay] [--ops] | --ops-only]\n";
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

    long long opsCount = 0;
    double timeMs = 0.0;
    const vector<Point> hull = [&] {
        if (opsOnly) {
            return runAlgorithm(points, nullptr, &opsCount);
        }
        const auto start = chrono::steady_clock::now();
        vector<Point> timedHull = runAlgorithm(points, nullptr, nullptr);
        const auto finish = chrono::steady_clock::now();
        const chrono::duration<double, milli> elapsed = finish - start;
        timeMs = elapsed.count();
        return timedHull;
    }();

    VisualData visual;
    if (showOverlay) {
        runAlgorithm(points, &visual, nullptr);
    }
    if (countOps) {
        runAlgorithm(points, nullptr, &opsCount);
    }

    cout << "POINTS " << points.size() << '\n';
    cout << "HULL " << hull.size() << '\n';
    if (!opsOnly) {
        cout << fixed << setprecision(6) << "TIME_MS " << timeMs << '\n';
    }
    if (countOps || opsOnly) {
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
#include "common.h"

#include <algorithm>
#include <cstddef>
#include <utility>

using namespace std;

static void quickHullRec(const Point& P, const Point& Q, const vector<Point>& subset, vector<Point>& hull) {
    if (subset.empty()) {
        return;
    }

    size_t farIdx = 0;
    long long maxArea = -cross(P, Q, subset[0]);
    for (size_t i = 1; i < subset.size(); i++) {
        long long area = -cross(P, Q, subset[i]);
        if (area > maxArea) {
            maxArea = area;
            farIdx = i;
        }
    }

    Point C = subset[farIdx];
    vector<Point> rightPC;
    vector<Point> rightCQ;

    for (size_t i = 0; i < subset.size(); i++) {
        if (i == farIdx) continue;
        if (cross(P, C, subset[i]) < 0) {
            rightPC.push_back(subset[i]);
        } else if (cross(C, Q, subset[i]) < 0) {
            rightCQ.push_back(subset[i]);
        }
    }

    quickHullRec(P, C, rightPC, hull);
    hull.push_back(C);
    quickHullRec(C, Q, rightCQ, hull);
}

vector<Point> quickHull(vector<Point> points) {
    if (points.empty()) {
        return {};
    }

    sort(points.begin(), points.end(), lexBefore);
    auto newEnd = unique(points.begin(), points.end(), samePoint);
    points.erase(newEnd, points.end());
    size_t n = points.size();

    if (n <= 2) {
        if (n == 2 && (points[1].y < points[0].y ||
            (points[1].y == points[0].y && points[1].x < points[0].x))) {
            swap(points[0], points[1]);
        }
        return points;
    }

    Point A = points[0];
    Point B = points[n - 1];

    vector<Point> rightAB;
    vector<Point> leftAB;

    for (size_t i = 1; i < n - 1; i++) {
        long long c = cross(A, B, points[i]);
        if (c < 0) {
            rightAB.push_back(points[i]);
        } else if (c > 0) {
            leftAB.push_back(points[i]);
        }
    }

    vector<Point> rawHull;
    rawHull.push_back(A);
    quickHullRec(A, B, rightAB, rawHull);
    rawHull.push_back(B);
    quickHullRec(B, A, leftAB, rawHull);

    // Loai bo diem thang hang nam giua canh (neu co) de khop chuan voi Graham va Jarvis.
    vector<Point> hull;
    size_t m = rawHull.size();
    if (m <= 2) {
        hull = rawHull;
    } else {
        for (size_t i = 0; i < m; i++) {
            const Point& prev = rawHull[(i + m - 1) % m];
            const Point& curr = rawHull[i];
            const Point& next = rawHull[(i + 1) % m];
            if (cross(prev, curr, next) != 0) {
                hull.push_back(curr);
            }
        }
    }

    if (hull.size() > 1) {
        size_t pivotIndex = 0;
        for (size_t i = 1; i < hull.size(); i++) {
            if (hull[i].y < hull[pivotIndex].y ||
                (hull[i].y == hull[pivotIndex].y && hull[i].x < hull[pivotIndex].x)) {
                pivotIndex = i;
            }
        }
        rotate(hull.begin(), hull.begin() + pivotIndex, hull.end());
    }

    return hull;
}
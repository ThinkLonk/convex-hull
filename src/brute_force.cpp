#include "common.h"

#include <algorithm>
#include <cstddef>
#include <utility>

using namespace std;

static bool bruteAngleBefore(const Point& pivot, const Point& A, const Point& B) {
    long long c = cross(pivot, A, B);
    if (c != 0) {
        return c > 0;
    }
    return distanceSquared(pivot, A) < distanceSquared(pivot, B);
}

vector<Point> bruteForce(vector<Point> points) {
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

    vector<bool> inHull(n, false);

    for (size_t i = 0; i < n; i++) {
        for (size_t j = i + 1; j < n; j++) {
            bool hasPos = false;
            bool hasNeg = false;
            bool validEdge = true;

            for (size_t k = 0; k < n; k++) {
                if (k == i || k == j) continue;
                long long c = cross(points[i], points[j], points[k]);

                if (c > 0) {
                    hasPos = true;
                } else if (c < 0) {
                    hasNeg = true;
                } else {
                    long long dot = (points[k].x - points[i].x) * (points[j].x - points[i].x)
                                  + (points[k].y - points[i].y) * (points[j].y - points[i].y);
                    if (dot < 0 || distanceSquared(points[i], points[k]) > distanceSquared(points[i], points[j])) {
                        validEdge = false;
                        break;
                    }
                }

                if (hasPos && hasNeg) {
                    validEdge = false;
                    break;
                }
            }

            if (validEdge) {
                inHull[i] = true;
                inHull[j] = true;
            }
        }
    }

    vector<Point> hull;
    for (size_t i = 0; i < n; i++) {
        if (inHull[i]) {
            hull.push_back(points[i]);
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
        swap(hull[0], hull[pivotIndex]);
        Point pivot = hull[0];

        sort(hull.begin() + 1, hull.end(), [pivot](const Point& A, const Point& B) {
            return bruteAngleBefore(pivot, A, B);
        });
    }

    return hull;
}
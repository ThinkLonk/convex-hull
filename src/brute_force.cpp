#include "common.h"

#include <algorithm>
#include <cstddef>
#include <tuple>
#include <utility>

using namespace std;

static bool bruteAngleBefore(const Point& pivot, const Point& A, const Point& B) {
    long long c = cross(pivot, A, B);
    if (c != 0) {
        return c > 0;
    }
    return distanceSquared(pivot, A) < distanceSquared(pivot, B);
}

vector<Point> bruteForce(vector<Point> points, VisualData* visual, long long* ops) {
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

    constexpr size_t guideLimit = 8;
    vector<tuple<long long, Point, Point>> invalidEdges;
    if (visual != nullptr) {
        invalidEdges.reserve(guideLimit);
    }


    for (size_t i = 0; i < n; i++) {
        for (size_t j = i + 1; j < n; j++) {
            bool hasPos = false;
            bool hasNeg = false;
            bool validEdge = true;

            for (size_t k = 0; k < n; k++) {
                if (k == i || k == j) continue;
                if (ops != nullptr) ++(*ops);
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
            } else if (visual != nullptr) {
                const long long length = distanceSquared(points[i], points[j]);
                if (invalidEdges.size() < guideLimit) {
                    invalidEdges.emplace_back(length, points[i], points[j]);
                } else {
                    auto shortest = min_element(invalidEdges.begin(), invalidEdges.end(),
                        [](const auto& a, const auto& b) { return get<0>(a) < get<0>(b); });
                    if (length > get<0>(*shortest)) {
                        *shortest = make_tuple(length, points[i], points[j]);
                    }
                }

            }
        }
    }

    if (visual != nullptr && !invalidEdges.empty()) {
        sort(invalidEdges.begin(), invalidEdges.end(), [](const auto& a, const auto& b) {
            return get<0>(a) > get<0>(b);
        });
        size_t limit = min<size_t>(8, invalidEdges.size());
        for (size_t idx = 0; idx < limit; idx++) {
            visual->guideLines.push_back({get<1>(invalidEdges[idx]), get<2>(invalidEdges[idx])});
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
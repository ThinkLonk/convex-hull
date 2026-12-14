#include "common.h"
#include <algorithm>

using namespace std;

static Point findNextPoint(const vector<Point>& points, const Point& current, VisualData* visual, long long* ops){

    Point next = current;

    for (const Point& candidate : points) {

        // Ghi nhan toi da 8 tia khac nhau.
        if (visual != nullptr &&
            visual->guideLines.size() < 8 &&
            !samePoint(current, candidate)) {

            bool exists = any_of(
                visual->guideLines.begin(),
                visual->guideLines.end(),
                [&](const Segment& line) {

                    return samePoint(line.A, current)
                        && samePoint(line.B, candidate);
                }
            );

            if (!exists) {
                visual->guideLines.push_back({
                    current,
                    candidate
                });
            }
        }

        // Dem phep toan theo quy uoc project.
        if (ops != nullptr) {
            ++(*ops);
        }

        // Tinh Cross Product.
        long long turn = cross(
            current,
            next,
            candidate
        );

        // Cap nhat ung vien.
        if (turn < 0 ||
            (turn == 0 &&
             distanceSquared(current, candidate) >
             distanceSquared(current, next))) {

            next = candidate;
        }
    }

    return next;
}

vector<Point> jarvisMarch(
    vector<Point> points,
    VisualData* visual,
    long long* ops
) {

    // Kiem tra tap diem rong.
    if (points.empty()) {
        return {};
    }

    // Tim diem bat dau.
    const Point start = *min_element(
        points.begin(),
        points.end(),
        lexBefore
    );

    // Danh dau diem bat dau.
    if (visual != nullptr) {
        visual->highlightedPoints.push_back(start);
    }

    Point current = start;
    vector<Point> hull;

    // Di quanh bao loi.
    do {

        hull.push_back(current);

        // Minh hoa luot quet tu dinh thu hai.
        bool showCandidates =
            visual != nullptr && hull.size() == 2;

        if (showCandidates) {
            visual->highlightedPoints.push_back(current);
        }

        // Tim dinh tiep theo.
        Point next = findNextPoint(points, current, showCandidates ? visual : nullptr, ops);

        // Cap nhat dinh hien tai.
        current = next;

    } while (!samePoint(current, start));

    return hull;
}
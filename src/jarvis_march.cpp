// Jarvis March: tim tung dinh ke tiep cua bao loi.
#include "common.h"

#include <algorithm>
#include <cstddef>
#include <utility>

using namespace std;

vector<Point> jarvisMarch(vector<Point> points, VisualData* visual, long long* ops) { //Gia thuận THÊM long long* ops
    if (points.empty()) {
        return {};
    }
    //Neu bat minh hoa, gan diem dau tien 
    const Point start = *min_element(points.begin(), points.end(), lexBefore);
    if (visual != nullptr) {
        visual->highlightedPoints.push_back(start);
    }

    Point current = start;
    vector<Point> hull;

    do {
        hull.push_back(current);
        //chi xu li khi co tu 3 dinh tro len
        const bool showCandidates = visual != nullptr && hull.size() == 2;
        if (showCandidates) {
            //xu li them dinh vao danh sach diem 
            visual->highlightedPoints.push_back(current);
        }

        Point next = current;

        for (const Point& candidate : points) {
            //ghi nhan lai toi da 8 tia
            if (showCandidates && visual->guideLines.size() < 8
                && !samePoint(current, candidate)) {
                visual->guideLines.push_back({current, candidate});
            }

            if (ops != nullptr) ++(*ops); // Gia thuận THÊM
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
#include "common.h"

#include <algorithm>
#include <cstddef>
#include <utility>

using namespace std;

bool angleBefore(const Point& P,
    const Point& A,
    const Point& B) {
    long long c = cross(P, A, B);

    if (c != 0) {
        return c > 0;
    }

    return distanceSquared(P, A) < distanceSquared(P, B);
}

// 3. Su dung lai ham grahamScan()
vector<Point> grahamScan(vector<Point> points, VisualData* visual, long long* ops) {

    // 1. Kiem tra tap diem rong.
    if (points.empty()) {
        return {};
    }

    // 2. Sap xep tu dien.

    /* sort(points.begin(), points.end(), lexBefore); */ //Gia thuận SỬA thành hàm sort ngay bên dưới
    
    sort(points.begin(), points.end(), [ops](const Point& A, const Point& B) {
        if (ops != nullptr) ++(*ops);
        return lexBefore(A, B);
    });

    // 3. Loai diem trung.
    auto newEnd = unique(points.begin(), points.end(), samePoint);
    points.erase(newEnd, points.end());
    size_t n = points.size();

    // 4. Tim pivot.
    size_t pivotIndex = 0;
    for (size_t i = 1; i < n; i++) {
        if (ops != nullptr) ++(*ops); //Gia thuận THÊM
        if (points[i].y < points[pivotIndex].y || (points[i].y == points[pivotIndex].y && points[i].x < points[pivotIndex].x))
            pivotIndex = i;
    }
    // 5. Dua pivot ve dau vector.
    swap(points[0], points[pivotIndex]);
    Point pivot = points[0];
    // 6. Sap xep theo goc cuc.
    sort(points.begin() + 1, points.end(), [pivot, ops](const Point& A, const Point& B) { //Gia thuận THÊM ,ops trong [pivot, ops]
        if (ops != nullptr) ++(*ops); //Gia thuận THÊM
        return angleBefore(pivot, A, B);
    });

    if (visual != nullptr) {
        visual->highlightedPoints.push_back(pivot);
        const size_t rayCount = min<size_t>(8, n - 1);
        for (size_t i = 0; i < rayCount; ++i) {
            // Chon cac chi so trai deu, ke ca dau va cuoi day goc cuc.
            const size_t index = rayCount == 1 ? 1 : 1 + i * (n - 2) / (rayCount - 1);
            visual->guideLines.push_back({pivot, points[index]});
        }
    }

    vector<Point> hull;

    // 7. Duyet toan bo diem.
    for (const Point& P : points) {
        while (hull.size() >= 2) {
            Point A = hull[hull.size() - 2];
            Point B = hull.back();
            if (ops != nullptr) ++(*ops); //Gia thuận THÊM

            if (cross(A, B, P) <= 0) {
                hull.pop_back();
            }
            else
                break;
        }
        hull.push_back(P);
    }

    return hull;
}
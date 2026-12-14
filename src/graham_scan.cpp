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

// 3. Su dung lai ham grahamScan() - Bai 7.1.
vector<Point> grahamScan(vector<Point> points, long long* ops) { //Gia thuận THÊM long long* ops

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
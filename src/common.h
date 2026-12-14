#pragma once

#include <fstream>
#include <string>
#include <utility>
#include <vector>

struct Point {
    long long x, y;
};

// 1. Su dung lai ham readPoints() - Bai 7.3.1.
inline bool readPoints(std::istream& fin, std::vector<Point>& points) {
    int n;
    if (!(fin >> n) || n < 0 || n > 1000000) { //Nâng giới hạn học điểm từ 100.000 lên 1.000.000 (Gia Thuận THÊM)
        return false;
    }

    std::vector<Point> temp;
    temp.reserve(n);

    for (int i = 0; i < n; i++) {
        Point P;
        if (!(fin >> P.x >> P.y)) {
            return false;
        }

        if (P.x < -1000000000LL ||
            P.x >  1000000000LL ||
            P.y < -1000000000LL ||
            P.y >  1000000000LL) {
            return false;
        }
        temp.push_back(P);
    }
    fin >> std::ws;

    if (fin.bad() || !fin.eof()) {
        return false;
    }

    points = std::move(temp);

    return true;
}

inline bool readPoints(const std::string& fileName, std::vector<Point>& points) {
    std::ifstream fin(fileName);
    return fin && readPoints(fin, points);
}

// 2. Su dung lai cac ham hinh hoc - Bai 7.1.
inline long long cross(const Point& A,
    const Point& B,
    const Point& C) {
    long long abx = 1LL * B.x - A.x;
    long long aby = 1LL * B.y - A.y;

    long long acx = 1LL * C.x - A.x;
    long long acy = 1LL * C.y - A.y;

    return abx * acy - aby * acx;
}

inline long long distanceSquared(const Point& P,
    const Point& A) {
    long long dx = 1LL * A.x - P.x;
    long long dy = 1LL * A.y - P.y;

    return dy * dy + dx * dx;
}

inline bool lexBefore(const Point& A,
    const Point& B) {
    if (A.x != B.x) {
        return A.x < B.x;
    }
    return A.y < B.y;
}

inline bool samePoint(const Point& A,
    const Point& B) {
    return A.x == B.x && A.y == B.y;
}


// Luu mot doan thang gom 2 dau mut A va B dung de ve tia AB
struct Segment {
    Point A;
    Point B;
};
struct VisualData {
    std::vector<Point> highlightedPoints; // Cac diem dac biet
    std::vector<Segment> guideLines; // Cac doan minh hoa cua thuat toan
};

std::vector<Point> grahamScan(
    std::vector<Point> points,
    VisualData* visual,
    long long* ops
);

inline std::vector<Point> grahamScan(std::vector<Point> points, long long* ops = nullptr) {
    return grahamScan(std::move(points), nullptr, ops);
}

std::vector<Point> jarvisMarch(
    std::vector<Point> points,
    VisualData* visual = nullptr,
    long long* ops = nullptr //Gia Thuận THÊM
);


std::vector<Point> bruteForce(
    std::vector<Point> points,
    VisualData* visual = nullptr,
    long long* ops = nullptr //Gia Thuận THÊM
);
std::vector<Point> quickHull(
    std::vector<Point> points,
    VisualData* visual = nullptr,
    long long* ops = nullptr //Gia Thuận THÊM
);
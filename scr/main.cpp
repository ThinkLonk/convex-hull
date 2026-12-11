#include <iostream>
#include <vector>
#include <string>
#include <fstream>
#include <algorithm>
#include <chrono>
#include <iomanip>
#include <utility>

using namespace std;

struct Point {
    long long x, y;
};

// 1. Su dung lai ham readPoints() - Bai 7.3.1.
bool readPoints(const string& fileName, vector <Point>& points) {
    ifstream fin(fileName);
    
    if (!fin) {
        return false;
    }

    int n;
    if (!(fin >> n) || n < 0 || n > 100000) {
        return false;
    }
    
    vector <Point> temp;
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
    fin >> ws;

    if (fin.bad() || !fin.eof()) {
        return false;
    }
        
    points = std::move(temp);

    return true;
}


// 2. Su dung lai cac ham hinh hoc - Bai 7.1.
long long cross(const Point& A,
    const Point& B,
    const Point& C) {
    // TODO: Su dung lai ham cross().
    long long abx = 1LL * B.x - A.x;
    long long aby = 1LL * B.y - A.y;

    long long acx = 1LL * C.x - A.x;
    long long acy = 1LL * C.y - A.y;

    return abx * acy - aby * acx;
}

long long distanceSquared(const Point& P,
    const Point& A) {
    // TODO: Su dung lai ham khoang cach.
    long long dx = 1LL * A.x - P.x;
    long long dy = 1LL * A.y - P.y;

    return dy * dy + dx * dx;
}

bool lexBefore(const Point& A,
    const Point& B) {
    // TODO: Sap xep tu dien.
    if (A.x != B.x) {
        return A.x < B.x;
    }
    return A.y < B.y;
}

bool samePoint(const Point& A,
    const Point& B) {
    // TODO: Kiem tra diem trung.
    return A.x == B.x && A.y == B.y;
}

bool angleBefore(const Point& P,
    const Point& A,
    const Point& B) {
    // TODO: So sanh goc cuc.
    long long c = cross(P, A, B);

    if (c != 0) {
        return c > 0;
    }

    return distanceSquared(P, A) < distanceSquared(P, B);
}


// 3. Su dung lai ham grahamScan() - Bai 7.1.
vector<Point> grahamScan(vector<Point> points) {

    // 1. Kiem tra tap diem rong.
    if (points.empty()) {
        return {};
    }

    // 2. Sap xep tu dien.
    sort(points.begin(), points.end(), lexBefore);

    // 3. Loai diem trung.
    auto newEnd = unique(points.begin(), points.end(), samePoint);
    points.erase(newEnd, points.end());
    int n = points.size();

    // 4. Tim pivot.
    int pivotIndex = 0;
    for (int i = 1; i < n; i++) {
        if (points[i].y < points[pivotIndex].y || (points[i].y == points[pivotIndex].y && points[i].x < points[pivotIndex].x))
            pivotIndex = i;
    }
    // 5. Dua pivot ve dau vector.
    swap(points[0], points[pivotIndex]);
    Point pivot = points[0];
    // 6. Sap xep theo goc cuc.
    sort(points.begin() + 1, points.end(), [pivot](const Point& A, const Point& B) {
        return angleBefore(pivot, A, B);
        });
    vector<Point> hull;

    // 7. Duyet toan bo diem.
    for (const Point& P : points) {
        while (hull.size() >= 2) {
            Point A = hull[hull.size() - 2];
            Point B = hull.back();

            if (cross(P, A, B) <= 0) {
                hull.pop_back();
            }
            else
                break;
        }
        hull.push_back(P);
    }

    return hull;
}

int main() {
    vector<Point> points;

    // 4. Doc file input.txt.
    bool success = readPoints("input.txt", points);

    // 5. Kiem tra doc file thanh cong hay khong.

    if (!success) {
        cout << "ERROR\n";
        return 1;
    }

    // 6. Ghi nhan thoi diem bat dau.
    auto start = chrono::steady_clock::now();

    // 7. Goi ham grahamScan().
    vector<Point> hull = grahamScan(points);

    // 8. Ghi nhan thoi diem ket thuc.
    auto finish = chrono::steady_clock::now();

    // 9. Tinh khoang thoi gian theo milliseconds.
    chrono::duration<double, milli> elapsed =
        finish - start;

    double timeMs = elapsed.count();

    // 10. Xuat POINTS, HULL va TIME_MS.
    cout << "POINTS " << points.size() << '\n';
    cout << "HULL " << hull.size() << '\n';
    cout << fixed << setprecision(6);
    cout << "TIME_MS " << timeMs << '\n';
    // 11. Xuat toa do cac dinh.
    for (const Point& P : hull) {
        cout << P.x << " " << P.y << '\n';
    }

    return 0;
}

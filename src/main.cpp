#include "common.h"

#include <iostream>
#include <vector>
#include <string>
#include <algorithm>
#include <chrono>
#include <iomanip>

using namespace std;

int main(int argc, char* argv[]) {
    const string algorithm = argc > 1 ? argv[1] : "graham";
    const string flag = argc == 4 ? argv[3] : ""; // Gia thuận THÊM 
    const bool showOverlay = flag == "--overlay"; // Gia thuận THÊM
    const bool countOps = flag == "--ops"; // Gia thuận THÊM 
    /* const bool showOverlay = argc == 4 && string(argv[3]) == "--overlay"; */ // Gia thuận XÓA

    if (argc > 4 || (argc == 4 && !showOverlay && !countOps) 
        || (showOverlay && algorithm == "graham")
        || (algorithm != "graham" && algorithm != "jarvis"
            && algorithm != "brute_force" && algorithm != "quickhull")) {
        cerr << "Usage: convex-hull [graham|jarvis|brute_force|quickhull]"
             << " [input-file|-] [--overlay]\n";
        return 2;
    }

    const string inputPath = argc > 2 ? argv[2] : "input.txt";
    vector<Point> points;

    // 4. Dau '-' doc tu stdin, dung khi Flask gui tap diem sang C++.
    bool success = inputPath == "-"
        ? readPoints(cin, points)
        : readPoints(inputPath, points);

    // 5. Kiem tra doc file thanh cong hay khong.
    if (!success) {
        cout << "ERROR\n";
        return 1;
    }
    // Tao bien chua du lieu minh hoa
    VisualData visual;
    long long opsCount = 0; //Gia thuận THÊM
    long long* opsPtr = countOps ? &opsCount : nullptr; //Gia thuận THÊM

    // 6. Ghi nhan thoi diem bat dau.
    auto start = chrono::steady_clock::now();

    // 7. Goi thuat toan da chon.
    vector<Point> hull;
    if (algorithm == "graham") {
        hull = grahamScan(points, opsPtr); //Gia thuận THÊM opsPtr
    } else if (algorithm == "jarvis") {
        // Neu showOverlay = true thi truyen dia chi &visual de Jarvis ghi du lieu
        // nguoc lai truyen nullptr de chay toc do toi da.
        hull = jarvisMarch(points, showOverlay ? &visual : nullptr, opsPtr); //Gia thuận THÊM opsPtr
    } else if (algorithm == "brute_force") {
        hull = bruteForce(points, showOverlay ? &visual : nullptr, opsPtr); //Gia thuận THÊM opsPtr
    } else {
        hull = quickHull(points, showOverlay ? &visual : nullptr, opsPtr); //Gia thuận THÊM opsPtr
    }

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
    if (countOps) { //Gia thuận THÊM 
        cout << "OPS " << opsCount << '\n'; 
    } 
    // 11. Xuat toa do cac dinh.
    for (const Point& P : hull) {
        cout << P.x << " " << P.y << '\n';
    }

    if (showOverlay) {
        cout << "HIGHLIGHTS " << visual.highlightedPoints.size() << '\n';
        for (const Point& point : visual.highlightedPoints) {
            cout << point.x << " " << point.y << '\n';
        }

        cout << "GUIDES " << visual.guideLines.size() << '\n';
        for (const Segment& line : visual.guideLines) {
            cout << line.A.x << " " << line.A.y << " "
                 << line.B.x << " " << line.B.y << '\n';
        }
    }

    return 0;
}
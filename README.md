# convex-hull

Chương trình tìm và trực quan hóa bao lồi (Convex Hull) của tập điểm 2D bằng C++17 kết hợp giao diện web Flask.

## Cấu trúc dự án

```text
convex-hull/
├── src/
│   ├── common.h          # Cấu trúc Point, đọc/kiểm tra dữ liệu và các hàm hình học dùng chung
│   ├── graham_scan.cpp   # Cài đặt thuật toán Graham Scan
│   └── main.cpp          # Cài đặt Jarvis March, giao diện dòng lệnh (CLI) và đo thời gian chạy
├── gui/
│   ├── app.py            # Backend Flask nhận dữ liệu và gọi chương trình C++
│   └── templates/
│       └── index.html    # Giao diện web nhập tọa độ và vẽ biểu đồ bao lồi
└── input.txt             # Dữ liệu mẫu mặc định

```

## Hướng dẫn cài đặt và chạy demo

Mở terminal **UCRT64** tại thư mục `convex-hull` và chạy lần lượt các lệnh sau:

```bash
# 1. Tạo thư mục build và biên dịch mã nguồn C++
mkdir -p build
g++ -std=c++17 -O2 src/main.cpp src/graham_scan.cpp -o build/convex-hull.exe
g++ -std=c++17 -O2 src/main.cpp src/graham_scan.cpp src/jarvis_march.cpp src/brute_force.cpp src/quick_hull.cpp -o build/convex-hull.exe
# 2. Tạo môi trường ảo Python và cài đặt Flask
python -m venv build/.venv
./build/.venv/Scripts/python.exe -m pip install Flask

# 3. Khởi chạy giao diện web demo
./build/.venv/Scripts/python.exe -B gui/app.py

```

Mở trình duyệt tại địa chỉ: `[http://127.0.0.1:5000/](http://127.0.0.1:5000/)`

```

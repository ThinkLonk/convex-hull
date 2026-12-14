# Convex Hull

Chương trình C++17 tìm bao lồi bằng Graham Scan, Jarvis March, Brute Force và QuickHull. Demo Flask hiển thị tập điểm, bao lồi và phần minh họa của thuật toán.

## Cấu trúc thư mục

```text
src/                    # CLI, kiểu dữ liệu dùng chung và bốn thuật toán C++
gui/app.py              # Backend Flask
gui/static/             # JavaScript vẽ Canvas và CSS
gui/templates/          # Giao diện nhập điểm, nạp TXT và hiển thị kết quả
scripts/generate_tests.py
scripts/verify_correctness.py
scripts/run_benchmarks.py
scripts/plot_charts.py
tests/known_cases/      # Các cặp .txt/.ans do script sinh
tests/benchmark-v2/     # Các bộ điểm thí nghiệm A và B do script sinh
results/                # CSV thô, bảng tổng hợp và đồ thị
input.txt               # Dữ liệu mẫu cho CLI và web
```

## Build C++17

Chạy tại thư mục gốc của repository. Trên Linux dùng `g++`.

```bash
mkdir -p build
g++ -std=c++17 -O2 -Wall -Wextra -Wpedantic src/main.cpp src/graham_scan.cpp src/jarvis_march.cpp src/brute_force.cpp src/quick_hull.cpp -o build/convex-hull
```

Trên Windows, mở **Developer PowerShell for Visual Studio**.

```powershell
New-Item -ItemType Directory -Force build | Out-Null
cl /nologo /W4 /O2 /std:c++17 /EHsc /utf-8 /Fo:build\ /Fe:build\convex-hull.exe src\main.cpp src\graham_scan.cpp src\jarvis_march.cpp src\brute_force.cpp src\quick_hull.cpp
```

Nếu dùng `g++` trong terminal MSYS2 UCRT64, đặt tên đầu ra là `build/convex-hull.exe`.

## Dữ liệu đầu vào và CLI

Dòng đầu ghi số điểm `n`, từ 0 đến 1.000.000. Tiếp theo là `n` dòng, mỗi dòng có hai số nguyên `x y` trong đoạn [−10⁹, 10⁹]. Dùng tệp TXT hoặc `-` để đọc từ stdin.

```text
5
0 0
2 0
2 2
0 2
1 1
```

Ví dụ trên Linux. Trên Windows dùng tên executable `build/convex-hull.exe`.

```bash
./build/convex-hull graham input.txt
./build/convex-hull jarvis input.txt --overlay
./build/convex-hull quickhull input.txt --ops
./build/convex-hull brute_force input.txt --ops-only
```

CLI in `POINTS`, `HULL`, các số đo theo cờ đã chọn, rồi tọa độ theo thứ tự gốc của thuật toán. `--overlay` thêm `HIGHLIGHTS` và `GUIDES`. Có thể dùng chung `--ops` và `--overlay`. `--ops-only` chạy một lượt đếm và chỉ in `POINTS`, `HULL`, `OPS` cùng tọa độ, nên dùng riêng.

`TIME_MS` dùng `steady_clock` quanh một lời gọi thuật toán với `visual = nullptr` và `ops = nullptr`. Khoảng đo bao gồm bản sao đầu vào theo chữ ký truyền `vector` bằng giá trị. Đọc/ghi dữ liệu, thu Visual và lượt đếm OPS nằm ngoài timer. Trong `--ops`, CLI giữ cả lượt thời gian và lượt OPS để tương thích với người dùng hiện tại.

## Demo Flask và kiểm thử

Các script dùng Python 3.10 trở lên. Để chạy demo, cài Flask trong môi trường Python đang dùng rồi khởi động server.

```bash
python -m pip install Flask
python gui/app.py
```

Mở [demo Flask](http://127.0.0.1:5000/). Có thể dán tập điểm hoặc chọn **Nạp TXT**, rồi bấm **Tính bao lồi**. Giới hạn web là 5.000 điểm. Flask lấy Visual trong lần tính để checkbox có thể vẽ lại ngay trên Canvas. Ngưỡng 10 giây của Flask áp dụng cho toàn bộ tiến trình C++.

```bash
python scripts/generate_tests.py --experiment A --preview
python scripts/verify_correctness.py --seed 20261214 --random-cases 200
```

Verifier dùng Andrew monotone chain cho các ca có đáp án, ca suy biến và ca ngẫu nhiên. Chu trình có thể bắt đầu ở bất kỳ đỉnh nào hoặc đảo chiều.

## Thiết kế benchmark

| Thí nghiệm | Kích thước `n` | Mục đích |
| --- | --- | --- |
| A | 20, 50, 100, 200, 350, 500, 750, 1.000 | So sánh trực tiếp bốn thuật toán bằng thời gian thuần. |
| B | 100, 500, 1.000, 5.000, 10.000, 50.000, 100.000, 1.000.000 | Theo dõi khả năng mở rộng. |

Mỗi mức có 5 mẫu độc lập cho mỗi phân bố `square`, `disk`, `circle`. Trong mỗi thí nghiệm, bốn thuật toán đọc cùng một tệp cho cùng tổ hợp phân bố, kích thước và lần đo. Thí nghiệm A và B dùng các seed riêng. Seed là 8 byte đầu của SHA-256 từ `20261212:experiment:distribution:n:run`, đọc theo thứ tự byte lớn. Runner ghi SHA-256 của tệp đầu vào vào `dataset_id`. Để tái lập dữ liệu giữa các máy, ghi lại phiên bản Python và đối chiếu `dataset_id`, đặc biệt với tọa độ lượng giác được làm tròn. Số cực trị `h` được xác định trên tập điểm nguyên thực tế.

### Chạy thử và vẽ đồ thị

`--preview` sinh hoặc đo hai kích thước đầu và hai mẫu mỗi mức. Dùng tên CSV và thư mục đồ thị mới cho từng đợt.

```bash
python scripts/generate_tests.py --experiment A --preview
python scripts/run_benchmarks.py --experiment A --preview --out results/preview-a/raw.csv
python -m pip install matplotlib
python scripts/plot_charts.py --csv results/preview-a/raw.csv --out-dir results/preview-a/plots
```

Sau khi kiểm tra preview, bỏ `--preview` ở lệnh sinh và đo để chạy đủ thí nghiệm A. Với B, thử trước bằng `--experiment B --preview`. Bản đầy đủ B dùng nhiều thời gian và dung lượng; nhóm chốt cấu hình trước khi sinh và chạy. `--exe` chỉ định đường dẫn executable riêng. `--data-dir` thay thư mục benchmark, dùng cùng giá trị ở lệnh sinh và đo. Tệp đầu vào đã có được giữ lại và script kết quả dùng đường dẫn mới để bảo toàn CSV và PNG cũ.

### Trạng thái và cách tổng hợp

Runner gọi hai tiến trình cho mỗi mẫu. Lượt thời gian chạy CLI thường, lượt đếm chạy `--ops-only`. Mỗi lượt mặc định có 15 giây wall time riêng, chỉnh bằng `--time-timeout` và `--ops-timeout`. Runner kiểm tra tiêu đề, định dạng tọa độ, tập đỉnh và chu trình bằng oracle sau mỗi tiến trình. Oracle chạy một lần mỗi tệp, bên ngoài số đo. Mỗi mẫu có hai trạng thái riêng.

| Trạng thái | Ý nghĩa |
| --- | --- |
| `OK` | Đầu ra hợp lệ và trường đo tương ứng có giá trị. |
| `TIMEOUT` | Tiến trình tương ứng vượt giới hạn. Ô số đo để trống. |
| `SKIPPED` | `n` vượt ngưỡng Brute Force, mặc định 5.000, chỉnh bằng `--brute-max-n`. Ô số đo để trống. |
| `ERROR` | Lỗi dữ liệu, subprocess hoặc đầu ra. Ô số đo để trống và script trả mã thoát `1` nếu có dòng lỗi. |

Một lượt `TIMEOUT` vẫn cho phép ghi kết quả hợp lệ của lượt kia. Các mẫu tiếp theo vẫn được xét theo kế hoạch. `hull_size` do oracle cung cấp cho các tập điểm hợp lệ, kể cả khi cả hai lượt đo trống.

`benchmark_summary.csv` có trung bình, độ lệch chuẩn mẫu và số lượt thành công trên số dự kiến cho từng đại lượng. Ô độ lệch chuẩn trống khi chỉ có một mẫu; ô trung bình cũng trống khi không có mẫu hợp lệ. `hull_mean` là trung bình `h` của các dataset đã được oracle kiểm. Các đồ thị riêng có thanh độ lệch chuẩn. Đồ thị so sánh dùng thời gian thuần, trục tung log, nên chỉ vẽ các trung bình dương.

### OPS và đường tham chiếu

| Thuật toán | Đơn vị OPS hiện dùng | Đường tham chiếu |
| --- | --- | --- |
| Graham Scan | So sánh sort từ điển, lượt xét pivot, so sánh sort góc cực và kiểm tra hướng quay của stack. | `n log n` |
| Jarvis March | Lượt xét ứng viên, kể cả điểm trùng và chính đỉnh hiện tại. | `n × h` với `h` thực tế, và `OPS = n × h`. |
| Brute Force | Lượt kiểm tra một điểm đối với cạnh ứng viên. Có thể dừng sớm khi gặp điểm ở cả hai phía, kể cả đối với đường tròn. | `n³` trường hợp xấu nhất. |
| QuickHull | Kiểm tra hình học trong các bước tìm điểm xa nhất, phân hoạch và lọc điểm thẳng hàng. | `n log n` khi kích thước các phân hoạch có tính cân bằng phù hợp, `n²` khi phân hoạch rất lệch trong trường hợp xấu nhất. |

Các thuật toán có quy ước OPS riêng. Đồ thị OPS phân tích xu hướng của từng thuật toán. Các đường tham chiếu được co giãn tại mức lớn nhất có số đo dương của từng phân bố. Riêng đường OPS của Jarvis dùng trung bình `n × h` trên chính các mẫu có OPS hợp lệ, với hệ số bằng 1.

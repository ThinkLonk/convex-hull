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

Có hai cách kiểm tra kết quả trong `scripts/verify_correctness.py`.

- **Có đáp án.** So sánh từng thuật toán với các cặp `.txt/.ans` trong `tests/known_cases/` và 10 ca biên có đáp án viết sẵn trong `edge_cases()`. Lệnh sinh dữ liệu phía trên tạo 5 cặp mẫu. Để yêu cầu thư mục này phải có dữ liệu, thêm `--known-dir tests/known_cases` khi kiểm tra.
- **Đối chiếu chéo.** Với mỗi bộ điểm ngẫu nhiên, cả bốn thuật toán phải chạy thành công. Chương trình so sánh 6 cặp kết quả. Nếu có khác biệt, chương trình in tên các cặp không khớp và trả mã thoát 1. Các kết quả giống nhau vẫn có thể cùng mắc một lỗi.

Hai chu trình được xem là tương đương khi có cùng các đỉnh theo cùng thứ tự quanh đường bao, cho phép đổi đỉnh bắt đầu hoặc đảo chiều. Đỉnh trùng và đỉnh ngoài tập đầu vào đều bị loại. Báo cáo kiểm thử tách số ca khớp đáp án và số ca ngẫu nhiên có kết quả đồng nhất.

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
python scripts/run_benchmarks.py --experiment A --preview --out results/doi-chieu-a/raw.csv
python -m pip install matplotlib
python scripts/plot_charts.py --csv results/doi-chieu-a/raw.csv --out-dir results/doi-chieu-a/plots
```

Sau khi kiểm tra preview, bỏ `--preview` ở lệnh sinh và đo để chạy đủ thí nghiệm A. Với B, thử trước bằng `--experiment B --preview`. Bản đầy đủ B dùng nhiều thời gian và dung lượng; nhóm chốt cấu hình trước khi sinh và chạy. `--exe` chỉ định đường dẫn executable riêng. `--data-dir` thay thư mục benchmark, dùng cùng giá trị ở lệnh sinh và đo. Tệp đầu vào đã có được giữ lại và script kết quả dùng đường dẫn mới để bảo toàn CSV và PNG cũ.

### Trạng thái và cách tổng hợp

Mỗi thuật toán chạy hai lượt riêng trên cùng tệp, một lượt đo thời gian và một lượt đếm với `--ops-only`. Mỗi lượt mặc định có 15 giây cho toàn bộ tiến trình, chỉnh bằng `--time-timeout` và `--ops-timeout`. Phần đối chiếu chạy ngoài khoảng đo.

Chương trình kiểm tra định dạng đầu ra và so sánh các chu trình hợp lệ của cùng một mẫu, kể cả giữa hai lượt của cùng thuật toán. Chu trình đầu tiên chỉ dùng để so sánh lần lượt, không được mặc định là đáp án. Nếu có bất đồng, tất cả các lượt trả về chu trình hợp lệ của mẫu đó bị đánh dấu `ERROR` và bỏ số đo. Cột chi tiết ghi cặp đầu tiên có khác biệt. Không chọn kết quả theo đa số.

| Trạng thái | Ý nghĩa |
| --- | --- |
| `OK` | Có ít nhất hai thuật toán khác nhau trả về chu trình hợp lệ và tất cả các chu trình thu được đều khớp. |
| `UNVERIFIED` | Chỉ một thuật toán trả về chu trình hợp lệ. Giữ số đo trong CSV thô để tra cứu, loại khỏi trung bình và đồ thị. Hai lượt của cùng thuật toán chỉ tính là một nguồn. |
| `TIMEOUT` | Tiến trình tương ứng vượt giới hạn. Ô số đo để trống. |
| `SKIPPED` | `n` vượt ngưỡng Brute Force, mặc định 5.000, chỉnh bằng `--brute-max-n`. Ô số đo để trống. |
| `ERROR` | Lỗi dữ liệu, subprocess hoặc đầu ra. Ô số đo để trống và script trả mã thoát `1` nếu có dòng lỗi. |

Khi một lượt quá thời gian, lượt còn lại vẫn được xét độc lập. Các trạng thái `TIMEOUT`, `SKIPPED` và lỗi riêng của từng lượt được giữ nguyên. Khi đối chiếu thành công, `hull_size` là số đỉnh chung của mẫu và được ghi trên mọi dòng của mẫu, kể cả dòng bị bỏ qua. Nếu không có đủ kết quả hoặc có bất đồng, trường này để trống.

`benchmark_summary.csv` có trung bình, độ lệch chuẩn mẫu và số lượt thành công trên số dự kiến cho từng đại lượng. Ô độ lệch chuẩn trống khi chỉ có một mẫu; ô trung bình cũng trống khi không có mẫu hợp lệ. `hull_mean` là trung bình `h` của các mẫu đã đối chiếu thành công. Các đồ thị riêng có thanh độ lệch chuẩn. Đồ thị so sánh dùng thời gian thuần, trục tung log, nên chỉ vẽ các trung bình dương.

Các bảng tổng hợp chỉ tính số đo có trạng thái `OK`. Kiểm tra thêm các cột `time_unverified` và `ops_unverified` để biết số lượt chưa đủ dữ liệu đối chiếu. Giữ riêng các tệp kết quả từ quy trình cũ.

### OPS và đường tham chiếu

| Thuật toán | Đơn vị OPS hiện dùng | Đường tham chiếu |
| --- | --- | --- |
| Graham Scan | So sánh sort từ điển, lượt xét pivot, so sánh sort góc cực và kiểm tra hướng quay của stack. | `n log n` |
| Jarvis March | Lượt xét ứng viên, kể cả điểm trùng và chính đỉnh hiện tại. | `n × h` với `h` thực tế, và `OPS = n × h`. |
| Brute Force | Lượt kiểm tra một điểm đối với cạnh ứng viên. Có thể dừng sớm khi gặp điểm ở cả hai phía, kể cả đối với đường tròn. | `n³` trường hợp xấu nhất. |
| QuickHull | Kiểm tra hình học trong các bước tìm điểm xa nhất, phân hoạch và lọc điểm thẳng hàng. | `n log n` khi kích thước các phân hoạch có tính cân bằng phù hợp, `n²` khi phân hoạch rất lệch trong trường hợp xấu nhất. |

Các thuật toán có quy ước OPS riêng. Đồ thị OPS phân tích xu hướng của từng thuật toán. Các đường tham chiếu được co giãn tại mức lớn nhất có số đo dương của từng phân bố. Riêng đường OPS của Jarvis dùng trung bình `n × h` trên chính các mẫu có OPS hợp lệ, với hệ số bằng 1.

## Ghi chú các bộ kết quả trong `results/`
- Các tệp CSV và PNG nằm trực tiếp dưới `results/` là dữ liệu lịch sử (kết quả cũ) từ commit `42a0adc` (`TIME_MS` còn lẫn `OPS`, không tương thích `plot_charts.py` mới, đồ thị Jarvis cũ còn dùng tham chiếu `n^2` và nhãn `h = n`). Không dùng các tệp này để so sánh thời gian thuần trên slide.
- `results/handoff-b-preview/` chỉ là lượt chạy thử nghiệm (`n = 100, 500`).
- Báo cáo/slide sử dụng bộ Thí nghiệm A mới (MSVC) và bộ Thí nghiệm B chính thức tại `results/experiment-b-final/` (đo tại commit `ef37ff7` bằng `g++ -std=c++17 -O2`, xem thông tin máy, compiler, phiên bản Python/Matplotlib trong `results/experiment-b-final/env_info.txt`). Không so ngang `TIME_MS` hay `OPS` của Graham Scan giữa A và B vì khác máy và khác toolchain (`std::sort`).

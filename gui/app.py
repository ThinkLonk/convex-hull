import os
from pathlib import Path
import subprocess

from flask import Flask, jsonify, render_template, request


PROJECT = Path(__file__).resolve().parent.parent
PROGRAM = PROJECT / "build" / ("convex-hull.exe" if os.name == "nt" else "convex-hull")
MAX_POINTS = 5_000
PROGRAM_TIMEOUT_SECONDS = 10

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 256 * 1024


@app.get("/")
def index():
    sample = (PROJECT / "input.txt").read_text(encoding="utf-8-sig")
    return render_template("index.html", sample=sample)


@app.post("/api/hull")
def compute_hull():
    algorithm = request.form.get("algorithm")
    if algorithm not in {"graham", "jarvis", "brute_force", "quickhull"}:
        return jsonify(error="Hãy chọn thuật toán hợp lệ."), 400

    data = request.form.get("points", "").lstrip("\ufeff")
    try:
        count, *coordinates = map(int, data.split())
    except ValueError:
        return jsonify(error="Dòng đầu ghi số điểm, các dòng sau ghi tọa độ nguyên x y."), 400

    if not 0 <= count <= MAX_POINTS or len(coordinates) != 2 * count:
        return jsonify(error=f"Số cặp tọa độ phải khớp dòng đầu. Demo nhận tối đa {MAX_POINTS} điểm."), 400

    points = list(zip(coordinates[::2], coordinates[1::2]))
    input_text = f"{count}\n" + "".join(f"{x} {y}\n" for x, y in points)

    # Luôn lấy overlay để checkbox có thể bật/tắt ngay trên Canvas.
    command = [str(PROGRAM), algorithm, "-", "--overlay"]

    try:
        result = subprocess.run(
            command,
            input=input_text,
            capture_output=True,
            text=True,
            timeout=PROGRAM_TIMEOUT_SECONDS,
        )
    except FileNotFoundError:
        return jsonify(error="Hãy build chương trình C++ vào thư mục build rồi chạy lại."), 503
    except subprocess.TimeoutExpired:
        return jsonify(error=f"Chương trình chạy quá {PROGRAM_TIMEOUT_SECONDS} giây. Hãy thử tập điểm nhỏ hơn."), 504

    if result.returncode == 1 and result.stdout.strip() == "ERROR":
        return jsonify(error="Tọa độ phải nằm trong đoạn từ −10⁹ đến 10⁹."), 400
    if result.returncode != 0:
        return jsonify(error="Chương trình C++ gặp lỗi khi chạy."), 500

    lines = result.stdout.splitlines()
    # Khung dữ liệu minh họa mặc định 
    overlay = {"highlightedPoints": [], "guideLines": []}

    try:
        # Đọc 3 dòng tiêu đề: POINTS, HULL, TIME_MS
        labels, values = zip(*(line.split() for line in lines[:3]))
        if labels != ("POINTS", "HULL", "TIME_MS") or int(values[0]) != count:
            raise ValueError("Invalid C++ header")

        hull_count = int(values[1])
        time_ms = float(values[2])

        # Xác định dòng kết thúc của phần bao lồi (3 dòng header + hull_count dòng tọa độ)
        hull_end = 3 + hull_count
        hull = [list(map(int, row.split())) for row in lines[3:hull_end]]
        if (not 0 <= hull_count <= count or len(hull) != hull_count
                or any(len(point) != 2 for point in hull)):
            raise ValueError("Invalid hull")

        label, number = lines[hull_end].split()
        highlight_count = int(number)
        if label != "HIGHLIGHTS" or highlight_count < 0:
            raise ValueError("Invalid HIGHLIGHTS header")

        highlights_start = hull_end + 1
        guides_header = highlights_start + highlight_count
        for row in lines[highlights_start:guides_header]:
            x, y = map(int, row.split())
            overlay["highlightedPoints"].append([x, y])
        label, number = lines[guides_header].split()
        guide_rows = lines[guides_header + 1:]
        if label != "GUIDES" or len(guide_rows) != int(number):
            raise ValueError("Invalid GUIDES header or count")

        for row in guide_rows:
            ax, ay, bx, by = map(int, row.split())
            overlay["guideLines"].append([[ax, ay], [bx, by]])

    # Bắt thêm IndexError phòng trường hợp C++ in thiếu dòng so với khai báo
    except (ValueError, IndexError):
        return jsonify(error="Đầu ra C++ không đúng định dạng. Hãy build lại mã nguồn mới."), 500

    # Trả về JSON kèm thêm trường `overlay` cho giao diện web
    return jsonify(points=points, hull=hull, time_ms=time_ms, overlay=overlay)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
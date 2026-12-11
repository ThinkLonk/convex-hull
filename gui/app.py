import os
from pathlib import Path
import subprocess

from flask import Flask, jsonify, render_template, request


PROJECT = Path(__file__).resolve().parent.parent
PROGRAM = PROJECT / "build" / ("convex-hull.exe" if os.name == "nt" else "convex-hull")
MAX_POINTS = 5_000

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

    # C++ nhận dữ liệu qua stdin khi đối số đường dẫn là "-".
    try:
        result = subprocess.run(
            [str(PROGRAM), algorithm, "-"],
            input=input_text,
            capture_output=True,
            text=True,
            timeout=10,
        )
    except FileNotFoundError:
        return jsonify(error="Hãy build chương trình C++ vào thư mục build rồi chạy lại."), 503
    except subprocess.TimeoutExpired:
        return jsonify(error="Thuật toán chạy quá 10 giây. Hãy thử tập điểm nhỏ hơn."), 504

    if result.returncode == 1 and result.stdout.strip() == "ERROR":
        return jsonify(error="Tọa độ phải nằm trong đoạn từ −10⁹ đến 10⁹."), 400
    if result.returncode != 0:
        return jsonify(error="Chương trình C++ gặp lỗi khi chạy."), 500

    lines = result.stdout.splitlines()
    try:
        labels, values = zip(*(line.split() for line in lines[:3]))
        hull = [list(map(int, line.split())) for line in lines[3:]]
        if (labels != ("POINTS", "HULL", "TIME_MS")
                or int(values[0]) != count or int(values[1]) != len(hull)
                or any(len(point) != 2 for point in hull)):
            raise ValueError("Unexpected C++ output")
        time_ms = float(values[2])
    except ValueError:
        return jsonify(error="Đầu ra C++ không đúng định dạng. Hãy build lại mã nguồn mới."), 500

    return jsonify(points=points, hull=hull, time_ms=time_ms)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
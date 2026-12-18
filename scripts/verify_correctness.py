import argparse
from itertools import combinations
import math
import os
from pathlib import Path
import random
import subprocess


POINT = tuple[int, int]
ALGORITHMS = ("graham", "jarvis", "brute_force", "quickhull")
EXE_PATH = Path("build") / ("convex-hull.exe" if os.name == "nt" else "convex-hull")
COORD_LIMIT = 10**9


def parse_point(row: str) -> POINT:
    x, y = map(int, row.split())
    return x, y


def read_points(path: Path) -> list[POINT]:
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    if not lines or int(lines[0]) != len(lines) - 1:
        raise ValueError(f"Sai số dòng tọa độ trong {path}")
    return [parse_point(line) for line in lines[1:]]


def check_vertices(points: set[POINT], hull: list[POINT]) -> None:
    """Kiểm tra các điều kiện cơ bản, không tính lại bao lồi."""
    if len(hull) < min(2, len(points)) or len(hull) > len(points):
        raise ValueError("Số đỉnh không phù hợp với số điểm phân biệt")
    if len(set(hull)) != len(hull):
        raise ValueError("Có đỉnh trùng")
    if any(vertex not in points for vertex in hull):
        raise ValueError("Có đỉnh không thuộc tập điểm đầu vào")


def hull_error(expected: list[POINT], actual: list[POINT]) -> str | None:
    actual_set = set(actual)
    expected_set = set(expected)
    if len(actual_set) != len(actual):
        return "Có đỉnh trùng"
    if len(actual) != len(expected):
        return f"Sai số đỉnh: nhận {len(actual)}, kỳ vọng {len(expected)}"
    if actual_set != expected_set:
        return "Hai tập đỉnh khác nhau"
    if len(actual) >= 3:
        start = actual.index(expected[0])
        rotated = actual[start:] + actual[:start]
        reversed_order = expected[:1] + expected[:0:-1]
        if rotated != expected and rotated != reversed_order:
            return "Các đỉnh không theo chu trình bao lồi"
    return None


def run_cpp(exe: Path, algorithm: str, points: list[POINT], timeout: float) -> list[POINT]:
    data = f"{len(points)}\n" + "".join(f"{x} {y}\n" for x, y in points)
    proc = subprocess.run(
        [str(exe), algorithm, "-"], input=data, capture_output=True,
        text=True, timeout=timeout, check=True,
    )
    lines = proc.stdout.splitlines()
    if len(lines) < 3:
        raise ValueError("Thiếu tiêu đề POINTS, HULL hoặc TIME_MS")
    fields = [line.split() for line in lines[:3]]
    if any(len(field) != 2 for field in fields):
        raise ValueError("Sai định dạng tiêu đề")
    labels, values = zip(*fields)
    if labels != ("POINTS", "HULL", "TIME_MS") or int(values[0]) != len(points):
        raise ValueError("Sai tiêu đề hoặc số điểm đầu vào")
    hull_size, elapsed = int(values[1]), float(values[2])
    if not 0 <= hull_size <= len(points) or hull_size != len(lines) - 3:
        raise ValueError("Số dòng đỉnh khác giá trị HULL hoặc vượt số điểm đầu vào")
    if not math.isfinite(elapsed) or elapsed < 0:
        raise ValueError("TIME_MS không hợp lệ")
    return [parse_point(line) for line in lines[3:]]


def edge_cases():
    limit = COORD_LIMIT
    # Mỗi ca gồm tên, dữ liệu đầu vào và các đỉnh đã xác định trước.
    yield "empty", [], []
    yield "single", [(3, -1)], [(3, -1)]
    yield "identical", [(3, -1)] * 8, [(3, -1)]
    yield "two_unique", [(5, -2), (-4, 6), (5, -2)], [(-4, 6), (5, -2)]
    yield "vertical", [(4, -3), (4, 7), (4, 2), (4, -3)], [(4, -3), (4, 7)]
    yield "horizontal", [(-6, 4), (5, 4), (0, 4), (5, 4)], [(-6, 4), (5, 4)]
    yield "negative_slope", [(i, -2 * i + 1) for i in range(7, -8, -1)], [(-7, 15), (7, -13)]
    yield (
        "collinear_edges",
        [(0, 0), (2, 0), (4, 0), (2, 2), (0, 4), (0, 2), (1, 1)],
        [(0, 0), (4, 0), (0, 4)],
    )
    yield (
        "farthest_tie",
        [(0, 0), (8, 0), (3, 4), (1, 4), (6, 4), (4, 2), (2, -2)],
        [(0, 0), (2, -2), (8, 0), (6, 4), (1, 4)],
    )
    yield (
        "coordinate_limit",
        [(-limit, -limit), (limit, -limit), (0, 0), (limit, limit), (-limit, limit), (0, -limit)],
        [(-limit, -limit), (limit, -limit), (limit, limit), (-limit, limit)],
    )


def random_cases(seed: int, random_count: int):
    limit = COORD_LIMIT
    rng = random.Random(seed)
    for i in range(random_count):
        n = rng.randint(0, 80)
        if i % 4 == 0:
            points = [(rng.randint(-5, 5), rng.randint(-5, 5)) for _ in range(n)]
        elif i % 4 == 1:
            points = [(rng.randint(-limit, limit), rng.randint(-limit, limit)) for _ in range(n)]
        elif i % 4 == 2:
            xs = (rng.randint(-15, 15) for _ in range(n))
            points = [(x, 3 * x - 7) for x in xs]
        else:
            points = [(rng.choice((-7, 7)), rng.randint(-7, 7)) for _ in range(n)]
        rng.shuffle(points)
        yield f"random_{i + 1:03}", points, None


def main() -> int:
    parser = argparse.ArgumentParser(description="Kiểm tra bốn thuật toán bao lồi")
    parser.add_argument("--exe", type=Path, default=EXE_PATH)
    parser.add_argument("--known-dir", type=Path, help="Thư mục các cặp .txt/.ans")
    parser.add_argument("--seed", type=int, default=20261214)
    parser.add_argument("--random-cases", type=int, default=200)
    parser.add_argument("--timeout", type=float, default=10.0)
    args = parser.parse_args()
    exe = args.exe.resolve()
    if not exe.is_file():
        parser.error(f"Chưa có chương trình đã build tại {exe}")
    if args.random_cases < 0 or not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("--random-cases phải không âm và --timeout phải hữu hạn, lớn hơn 0")

    known_dir = args.known_dir or Path("tests/known_cases")
    known_paths = sorted(known_dir.glob("*.txt"))
    if args.known_dir and not known_paths:
        parser.error(f"Không có tệp kiểm thử .txt trong {known_dir}")
    cases = []
    invalid_cases = 0
    for path in known_paths:
        try:
            points = read_points(path)
            answer = read_points(path.with_suffix(".ans"))
            check_vertices(set(points), answer)
        except (OSError, ValueError) as exc:
            print(f"[FAIL] {path.name} | {exc}")
            invalid_cases += 1
            continue
        cases.append((path.stem, points, answer))
    cases.extend(edge_cases())
    cases.extend(random_cases(args.seed, args.random_cases))

    passed_known = passed_random = 0
    for name, points, answer in cases:
        inputs = set(points)
        results = {}
        for algo in ALGORITHMS:
            try:
                hull = run_cpp(exe, algo, points, args.timeout)
                check_vertices(inputs, hull)
                results[algo] = hull
            except (OSError, ValueError, subprocess.SubprocessError) as exc:
                print(f"[FAIL] {name} | {algo} | {exc}")

        if len(results) != len(ALGORITHMS):
            continue

        # Với ca ngẫu nhiên, so từng cặp để không chọn thuật toán nào làm chuẩn.
        passed = True
        if answer is None:
            for first, second in combinations(ALGORITHMS, 2):
                error = hull_error(results[first], results[second])
                if error:
                    print(f"[FAIL] {name} | {first} và {second} | {error}")
                    passed = False
            if passed:
                passed_random += 1
        else:
            for algo, hull in results.items():
                error = hull_error(answer, hull)
                if error:
                    print(f"[FAIL] {name} | {algo} | {error}")
                    passed = False
            if passed:
                passed_known += 1
                print(f"[PASS] {name} | cả bốn thuật toán khớp đáp án")

    total = len(cases) + invalid_cases
    print(f"Khớp đáp án: {passed_known}/{total - args.random_cases} ca")
    print(f"Bốn thuật toán đồng nhất: {passed_random}/{args.random_cases} ca ngẫu nhiên (seed {args.seed})")
    return int(passed_known + passed_random != total)


if __name__ == "__main__":
    raise SystemExit(main())
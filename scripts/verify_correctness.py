import argparse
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


def oracle_hull(points: list[POINT]) -> list[POINT]:
    """Andrew monotone chain với số nguyên Python, độc lập với bốn hàm C++."""
    ordered = sorted(set(points))
    if len(ordered) <= 1:
        return ordered

    def build_chain(sequence):
        chain = []
        for point in sequence:
            while len(chain) >= 2:
                ax, ay = chain[-2]
                bx, by = chain[-1]
                x, y = point
                if (bx - ax) * (y - ay) - (by - ay) * (x - ax) > 0:
                    break
                chain.pop()
            chain.append(point)
        return chain

    return build_chain(ordered)[:-1] + build_chain(reversed(ordered))[:-1]


def hull_error(expected: list[POINT], actual: list[POINT]) -> str | None:
    actual_set = set(actual)
    expected_set = set(expected)
    if len(actual_set) != len(actual):
        return "Có đỉnh trùng"
    if len(actual) != len(expected):
        return f"Sai số đỉnh: nhận {len(actual)}, kỳ vọng {len(expected)}"
    if actual_set != expected_set:
        return f"Sai tập đỉnh: thiếu {sorted(expected_set - actual_set)}, thừa {sorted(actual_set - expected_set)}"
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


def generated_cases(seed: int, random_count: int):
    limit = COORD_LIMIT
    yield "empty", []
    yield "single", [(3, -1)]
    yield "identical", [(3, -1)] * 8
    yield "two_unique", [(5, -2), (-4, 6), (5, -2)]
    yield "vertical", [(4, -3), (4, 7), (4, 2), (4, -3)]
    yield "horizontal", [(-6, 4), (5, 4), (0, 4), (5, 4)]
    yield "negative_slope", [(i, -2 * i + 1) for i in range(7, -8, -1)]
    yield "collinear_edges", [(0, 0), (2, 0), (4, 0), (2, 2), (0, 4), (0, 2), (1, 1)]
    yield "farthest_tie", [(0, 0), (8, 0), (3, 4), (1, 4), (6, 4), (4, 2), (2, -2)]
    yield "coordinate_limit", [(-limit, -limit), (limit, -limit), (0, 0),
                               (limit, limit), (-limit, limit), (0, -limit)]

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
        yield f"random_{i + 1:03}", points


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
            error = hull_error(oracle_hull(points), read_points(path.with_suffix(".ans")))
            if error:
                raise ValueError(f"Đáp án .ans khác oracle: {error}")
        except (OSError, ValueError) as exc:
            print(f"[FAIL] {path.name} | {exc}")
            invalid_cases += 1
            continue
        cases.append((path.stem, points))
    cases.extend(generated_cases(args.seed, args.random_cases))

    failed_cases = invalid_cases
    passed_by_algo = dict.fromkeys(ALGORITHMS, 0)
    for name, points in cases:
        expected = oracle_hull(points)
        case_passed = True
        for algorithm in ALGORITHMS:
            try:
                actual = run_cpp(exe, algorithm, points, args.timeout)
                error = hull_error(expected, actual)
            except (OSError, ValueError, subprocess.SubprocessError) as exc:
                error = str(exc)
            if error:
                print(f"[FAIL] {name} | {algorithm} | {error}")
                case_passed = False
            else:
                passed_by_algo[algorithm] += 1
        if case_passed:
            if not name.startswith("random_"):
                print(f"[PASS] {name} | cả bốn thuật toán, {len(expected)} đỉnh")
        else:
            failed_cases += 1

    for algorithm, passed in passed_by_algo.items():
        print(f"{algorithm}: {passed}/{len(cases)}")
    total = len(cases) + invalid_cases
    print(f"{total - failed_cases}/{total} ca đạt (seed {args.seed})")
    return int(failed_cases != 0)


if __name__ == "__main__":
    raise SystemExit(main())
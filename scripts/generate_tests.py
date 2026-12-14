import argparse
from hashlib import sha256
import math
from pathlib import Path
import random

BASE_SEED = 20261212
SIZES_COMMON = [20, 50, 100, 200, 350, 500, 750, 1000]
SIZES_LARGE = [100, 500, 1000, 5000, 10000, 50000, 100000, 1000000]
SIZES = {"A": SIZES_COMMON, "B": SIZES_LARGE}
RUNS_PER_SIZE = 5
DISTRIBUTIONS = ("square", "disk", "circle")
DATA_DIR = Path("tests/benchmark-v2")


def experiment_plan(experiment: str, preview: bool) -> tuple[list[int], int]:
    sizes = SIZES[experiment]
    return (sizes[:2], 2) if preview else (sizes, RUNS_PER_SIZE)


def dataset_seed(experiment: str, dist: str, n: int, run: int) -> int:
    key = f"{BASE_SEED}:{experiment}:{dist}:{n}:{run}".encode("ascii")
    return int.from_bytes(sha256(key).digest()[:8], "big")


def dataset_path(data_dir: Path, experiment: str, dist: str, n: int, run: int) -> Path:
    return data_dir / experiment / f"{dist}_n{n}_run{run}.txt"


def write_points(filepath: Path, points: list[tuple[int, int]]) -> bool:
    filepath.parent.mkdir(parents=True, exist_ok=True)
    try:
        stream = filepath.open("x", encoding="ascii", newline="\n")
    except FileExistsError:
        return False
    try:
        with stream:
            stream.write(f"{len(points)}\n")
            stream.writelines(f"{x} {y}\n" for x, y in points)
    except (OSError, KeyboardInterrupt):
        filepath.unlink(missing_ok=True)
        raise
    return True


def generate_known_cases(known_dir: Path) -> None:
    cases = [
        (
            "case_01_square_interior",
            [(0, 0), (2, 0), (2, 2), (0, 2), (1, 1)],
            [(0, 0), (2, 0), (2, 2), (0, 2)],
        ),
        (
            "case_02_collinear_edges",
            [(0, 0), (2, 0), (4, 0), (2, 2), (0, 4), (0, 2), (1, 1)],
            [(0, 0), (4, 0), (0, 4)],
        ),
        (
            "case_03_all_collinear",
            [(1, 1), (3, 3), (0, 0), (5, 5), (2, 2)],
            [(0, 0), (5, 5)],
        ),
        (
            "case_04_duplicates",
            [(0, 0), (0, 0), (3, 0), (3, 3), (3, 3), (0, 3), (1, 2)],
            [(0, 0), (3, 0), (3, 3), (0, 3)],
        ),
        (
            "case_05_two_points",
            [(4, 7), (-2, 1)],
            [(-2, 1), (4, 7)],
        ),
    ]

    created = 0
    for name, pts, ans in cases:
        created += write_points(known_dir / f"{name}.txt", pts)
        created += write_points(known_dir / f"{name}.ans", ans)
    print(f"{known_dir}: {created} tệp mới, {2 * len(cases) - created} tệp đã có")


def gen_square(n: int, rng: random.Random, bound: int = 10**6) -> list[tuple[int, int]]:
    return [(rng.randint(-bound, bound), rng.randint(-bound, bound)) for _ in range(n)]


def gen_disk(n: int, rng: random.Random, radius: int = 10**6) -> list[tuple[int, int]]:
    pts = []
    for _ in range(n):
        r = radius * math.sqrt(rng.random())
        theta = 2.0 * math.pi * rng.random()
        pts.append((int(round(r * math.cos(theta))), int(round(r * math.sin(theta)))))
    return pts


def gen_circle(n: int, rng: random.Random, radius: int = 10**7) -> list[tuple[int, int]]:
    # Góc gần đều với nhiễu nhẹ. Làm tròn tọa độ có thể làm giảm số đỉnh cực trị.
    offset = rng.uniform(0.0, 2.0 * math.pi)
    step = (2.0 * math.pi) / n
    pts = []
    for i in range(n):
        jitter = rng.uniform(-0.2 * step, 0.2 * step)
        theta = offset + i * step + jitter
        pts.append((int(round(radius * math.cos(theta))), int(round(radius * math.sin(theta)))))
    rng.shuffle(pts)
    return pts


def generate_benchmark_suite(data_dir: Path, experiment: str, preview: bool) -> None:
    sizes, runs = experiment_plan(experiment, preview)
    generators = {"square": gen_square, "disk": gen_disk, "circle": gen_circle}
    for dist in DISTRIBUTIONS:
        created = 0
        for n in sizes:
            for run in range(1, runs + 1):
                path = dataset_path(data_dir, experiment, dist, n, run)
                if path.exists():
                    continue
                rng = random.Random(dataset_seed(experiment, dist, n, run))
                created += write_points(path, generators[dist](n, rng))
        print(f"{data_dir / experiment} | {dist}: {created} tệp mới, {len(sizes) * runs - created} tệp đã có")


def main() -> None:
    parser = argparse.ArgumentParser(description="Sinh dữ liệu kiểm thử và benchmark bao lồi")
    parser.add_argument("--experiment", choices=SIZES, default="A")
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    parser.add_argument("--known-dir", type=Path, default=Path("tests/known_cases"))
    parser.add_argument("--preview", action="store_true", help="Hai mức đầu, hai mẫu mỗi phân bố")
    args = parser.parse_args()

    generate_known_cases(args.known_dir)
    generate_benchmark_suite(args.data_dir, args.experiment, args.preview)


if __name__ == "__main__":
    main()

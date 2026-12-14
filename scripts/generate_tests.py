import argparse
import math
import os
import random

BASE_SEED = 20261212
SIZES = [100, 500, 1000, 5000, 10000, 50000, 100000, 1000000]
RUNS_PER_SIZE = 5
DISTRIBUTIONS = ["square", "disk", "circle"]


def write_points(filepath: str, points: list[tuple[int, int]]) -> None:
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"{len(points)}\n")
        for x, y in points:
            f.write(f"{x} {y}\n")


def generate_known_cases(base_dir: str) -> None:
    known_dir = os.path.join(base_dir, "known_cases")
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

    for name, pts, ans in cases:
        write_points(os.path.join(known_dir, f"{name}.txt"), pts)
        write_points(os.path.join(known_dir, f"{name}.ans"), ans)
    print(f"[OK] Da tao {len(cases)} bo test kiem thu tinh dung tai: {known_dir}")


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
    # Chia deu goc kem nhieu nho theo seed de giu gan nhu tat ca n dinh nam tren duong tron (h ~ n)
    offset = rng.uniform(0.0, 2.0 * math.pi)
    step = (2.0 * math.pi) / n
    pts = []
    for i in range(n):
        jitter = rng.uniform(-0.2 * step, 0.2 * step)
        theta = offset + i * step + jitter
        pts.append((int(round(radius * math.cos(theta))), int(round(radius * math.sin(theta)))))
    rng.shuffle(pts)
    return pts


def generate_benchmark_suite(base_dir: str, sizes: list[int], runs: int) -> None:
    total = 0
    for dist in DISTRIBUTIONS:
        for n in sizes:
            for run in range(1, runs + 1):
                seed = hash((BASE_SEED, dist, n, run)) & 0xFFFFFFFF
                rng = random.Random(seed)
                if dist == "square":
                    pts = gen_square(n, rng)
                elif dist == "disk":
                    pts = gen_disk(n, rng)
                else:
                    pts = gen_circle(n, rng)

                filename = f"{dist}_n{n}_run{run}.txt"
                write_points(os.path.join(base_dir, filename), pts)
                total += 1
        print(f"[OK] Da sinh xong phan bo '{dist}' ({len(sizes) * runs} tep)")
    print(f"[HOAN TAT] Tong cong {total} tep du lieu thuc nghiem trong thu muc '{base_dir}/'")


def main() -> None:
    parser = argparse.ArgumentParser(description="Sinh bo du lieu kiem thu va thuc nghiem Bao loi")
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Chi sinh bo test mau nho (n=100, 1 run/phan bo) de xem thu dinh dang",
    )
    args = parser.parse_args()

    generate_known_cases("tests")
    if args.preview:
        generate_benchmark_suite("tests", sizes=[100], runs=1)
    else:
        generate_benchmark_suite("tests", sizes=SIZES, runs=RUNS_PER_SIZE)


if __name__ == "__main__":
    main()
import argparse
from collections import Counter
import csv
from hashlib import sha256
import math
from pathlib import Path
import subprocess

from generate_tests import DATA_DIR, DISTRIBUTIONS, SIZES, dataset_path, experiment_plan
from verify_correctness import ALGORITHMS, COORD_LIMIT, EXE_PATH, POINT, hull_error, oracle_hull, parse_point


BRUTE_FORCE_MAX_N = 5000
DEFAULT_TIMEOUT = 15.0
FIELDS = (
    "experiment", "algorithm", "distribution", "n", "run", "runs_expected", "dataset_id",
    "points", "hull_size", "time_ms", "time_status", "time_detail", "ops", "ops_status", "ops_detail",
)


def load_dataset(path: Path, n: int) -> tuple[str, list[POINT]]:
    digest = sha256()
    points = []
    with path.open("rb") as stream:
        header = stream.readline()
        digest.update(header)
        if int(header) != n:
            raise ValueError(f"Dòng đầu khác kích thước dự kiến {n}")
        for line in stream:
            digest.update(line)
            x, y = parse_point(line.decode("ascii"))
            if len(points) == n or abs(x) > COORD_LIMIT or abs(y) > COORD_LIMIT:
                raise ValueError("Dữ liệu thừa dòng hoặc tọa độ vượt giới hạn")
            points.append((x, y))
    if len(points) != n:
        raise ValueError(f"Có {len(points)} cặp tọa độ, dự kiến {n}")
    return digest.hexdigest(), oracle_hull(points)


def parse_result(stdout: str, algo: str, n: int, expected: list[POINT], phase: str) -> float | int:
    lines = stdout.splitlines()
    metric = "TIME_MS" if phase == "time" else "OPS"
    fields = [line.split() for line in lines[:3]]
    if len(fields) != 3 or any(len(field) != 2 for field in fields):
        raise ValueError("Thiếu hoặc sai định dạng tiêu đề CLI")
    labels, values = zip(*fields)
    if labels != ("POINTS", "HULL", metric) or int(values[0]) != n:
        raise ValueError(f"Cần lần lượt POINTS, HULL, {metric} và POINTS = {n}")
    h = int(values[1])
    if not 0 <= h <= n or h != len(lines) - 3:
        raise ValueError("HULL không khớp số dòng tọa độ hoặc vượt POINTS")

    actual = [parse_point(line) for line in lines[3:]]
    error = hull_error(expected, actual)
    if error:
        raise ValueError(error)

    if phase == "time":
        elapsed = float(values[2])
        if not math.isfinite(elapsed) or elapsed < 0:
            raise ValueError("TIME_MS phải hữu hạn và không âm")
        return elapsed

    ops = int(values[2])
    if ops < 0 or (algo == "jarvis" and ops != n * h):
        raise ValueError("OPS âm hoặc khác n × h của Jarvis March")
    return ops


def measure(exe: Path, algo: str, path: Path | None, n: int, expected: list[POINT],
            phase: str, timeout: float) -> tuple[str, float | int | None, str]:
    command = [str(exe), algo, str(path) if path is not None else "-"]
    if phase == "ops":
        command.append("--ops-only")
    try:
        result = subprocess.run(
            command, input="0\n" if path is None else None, timeout=timeout,
            capture_output=True, encoding="utf-8", errors="replace",
        )
        if result.returncode:
            detail = result.stderr.strip() or result.stdout.strip()
            return "ERROR", None, f"CLI exit {result.returncode} {detail}"[:300]
        value = parse_result(result.stdout, algo, n, expected, phase)
    except subprocess.TimeoutExpired:
        return "TIMEOUT", None, f"Quá {timeout:g} giây cho tiến trình {phase}"
    except (OSError, ValueError) as exc:
        return "ERROR", None, str(exc)[:300]
    return "OK", value, ""


def benchmark(args: argparse.Namespace, writer: csv.DictWriter, stream) -> dict:
    sizes, runs = experiment_plan(args.experiment, args.preview)
    counts = {"time": Counter(), "ops": Counter()}
    for dist in DISTRIBUTIONS:
        for n in sizes:
            for run in range(1, runs + 1):
                path = dataset_path(args.data_dir, args.experiment, dist, n, run)
                dataset_id = ""
                expected = None
                data_error = ""
                try:
                    dataset_id, expected = load_dataset(path, n)
                except (OSError, ValueError) as exc:
                    data_error = f"{path}: {exc}"[:300]

                for algo in args.algos:
                    row = dict(
                        experiment=args.experiment, algorithm=algo, distribution=dist,
                        n=n, run=run, runs_expected=runs, dataset_id=dataset_id,
                        points=n if expected is not None else None,
                        hull_size=len(expected) if expected is not None else None,
                    )
                    for phase, metric, timeout in (
                        ("time", "time_ms", args.time_timeout),
                        ("ops", "ops", args.ops_timeout),
                    ):
                        if expected is None:
                            status, value, detail = "ERROR", None, data_error
                        elif algo == "brute_force" and n > args.brute_max_n:
                            status, value, detail = "SKIPPED", None, f"Vượt giới hạn Brute Force n={args.brute_max_n}"
                        else:
                            status, value, detail = measure(args.exe, algo, path, n, expected, phase, timeout)
                        row.update({metric: value, f"{phase}_status": status, f"{phase}_detail": detail})
                        counts[phase][status] += 1
                    writer.writerow(row)
                stream.flush()
            print(f"{args.experiment} | {dist} | n={n} | đã ghi {runs} mẫu cho mỗi thuật toán", flush=True)
    return counts


def main() -> int:
    parser = argparse.ArgumentParser(description="Đo thời gian thuần và OPS bằng hai tiến trình độc lập")
    parser.add_argument("--experiment", choices=SIZES, default="A")
    parser.add_argument("--preview", action="store_true", help="Hai mức đầu, hai mẫu mỗi phân bố")
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    parser.add_argument("--exe", type=Path, default=EXE_PATH)
    parser.add_argument("--algos", choices=ALGORITHMS, nargs="+", default=ALGORITHMS)
    parser.add_argument("--time-timeout", type=float, default=DEFAULT_TIMEOUT)
    parser.add_argument("--ops-timeout", type=float, default=DEFAULT_TIMEOUT)
    parser.add_argument("--brute-max-n", type=int, default=BRUTE_FORCE_MAX_N)
    parser.add_argument("--out", type=Path, required=True, help="Tệp CSV mới")
    args = parser.parse_args()

    args.exe = args.exe.resolve()
    if not args.exe.is_file():
        parser.error(f"Chưa có executable tại {args.exe}")
    if len(set(args.algos)) != len(args.algos):
        parser.error("Mỗi thuật toán chỉ xuất hiện một lần trong --algos")
    if any(not math.isfinite(t) or t <= 0 for t in (args.time_timeout, args.ops_timeout)):
        parser.error("Timeout phải hữu hạn và lớn hơn 0")
    if args.brute_max_n < 0:
        parser.error("--brute-max-n phải không âm")
    if args.out.exists():
        parser.error(f"CSV đã tồn tại tại {args.out}. Hãy chọn tên tệp mới.")
    status, _, detail = measure(args.exe, "graham", None, 0, [], "ops", DEFAULT_TIMEOUT)
    if status != "OK":
        parser.error(f"Cần bản build hỗ trợ --ops-only. {detail}")

    try:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("x", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS)
            writer.writeheader()
            counts = benchmark(args, writer, stream)
    except OSError as exc:
        parser.error(f"Lỗi ghi CSV {args.out}: {exc}")

    for phase, totals in counts.items():
        print(f"{phase}: " + ", ".join(f"{s}={totals[s]}" for s in ("OK", "TIMEOUT", "SKIPPED", "ERROR")))
    print(f"Đã ghi {args.out}")
    return int(any(totals["ERROR"] for totals in counts.values()))


if __name__ == "__main__":
    raise SystemExit(main())

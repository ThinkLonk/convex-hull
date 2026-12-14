import argparse
import csv
import os
import subprocess
import sys

EXE_PATH = os.path.join("build", "convex-hull.exe")
SIZES = [100, 500, 1000, 5000, 10000, 50000, 100000, 1000000]
RUNS_PER_SIZE = 5
DISTRIBUTIONS = ["square", "disk", "circle"]

# Brute force O(n^3) tang rat nhanh; gioi han kich thuoc va timeout de tranh treo may
BRUTE_FORCE_MAX_N = 5000
TIMEOUT_SECONDS = 15.0


def run_single(algo: str, filepath: str) -> dict:
    try:
        proc = subprocess.run(
            [EXE_PATH, algo, filepath, "--ops"],
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
            check=True,
        )
    except subprocess.TimeoutExpired:
        return {
            "points": "",
            "hull_size": "",
            "time_ms": "",
            "ops": "",
            "status": f"TIMEOUT_{int(TIMEOUT_SECONDS)}S",
        }
    except subprocess.CalledProcessError:
        return {
            "points": "",
            "hull_size": "",
            "time_ms": "",
            "ops": "",
            "status": "ERROR",
        }

    parsed = {}
    for line in proc.stdout.splitlines():
        parts = line.strip().split()
        if len(parts) == 2 and parts[0] in {"POINTS", "HULL", "TIME_MS", "OPS"}:
            parsed[parts[0]] = parts[1]

    return {
        "points": parsed.get("POINTS", ""),
        "hull_size": parsed.get("HULL", ""),
        "time_ms": parsed.get("TIME_MS", ""),
        "ops": parsed.get("OPS", ""),
        "status": "OK",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Chay thuc nghiem va xuat CSV so lieu tho")
    parser.add_argument(
        "--algos",
        nargs="+",
        default=["graham", "jarvis", "brute_force", "quickhull"],
        help="Danh sach thuat toan can do (mac dinh: ca 4 thuat toan)",
    )
    parser.add_argument(
        "--out",
        default=os.path.join("results", "benchmark_results.csv"),
        help="Duong dan tep CSV dau ra",
    )
    args = parser.parse_args()

    if not os.path.exists(EXE_PATH):
        print(f"[LOI] Khong tim thay {EXE_PATH}. Hay bien dich C++ truoc.")
        sys.exit(1)

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    fieldnames = [
        "algorithm",
        "distribution",
        "n",
        "run",
        "points",
        "hull_size",
        "time_ms",
        "ops",
        "status",
    ]

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for algo in args.algos:
            print(f"\n=== Dang do thuat toan: {algo} ===")
            for dist in DISTRIBUTIONS:
                timed_out_at_n = None
                for n in SIZES:
                    if algo == "brute_force" and n > BRUTE_FORCE_MAX_N:
                        for run in range(1, RUNS_PER_SIZE + 1):
                            writer.writerow(
                                {
                                    "algorithm": algo,
                                    "distribution": dist,
                                    "n": n,
                                    "run": run,
                                    "points": n,
                                    "hull_size": "",
                                    "time_ms": "",
                                    "ops": "",
                                    "status": "SKIPPED_O_N3",
                                }
                            )
                        continue

                    if timed_out_at_n is not None and n >= timed_out_at_n:
                        for run in range(1, RUNS_PER_SIZE + 1):
                            writer.writerow(
                                {
                                    "algorithm": algo,
                                    "distribution": dist,
                                    "n": n,
                                    "run": run,
                                    "points": n,
                                    "hull_size": "",
                                    "time_ms": "",
                                    "ops": "",
                                    "status": "SKIPPED_PREV_TIMEOUT",
                                }
                            )
                        continue

                    times = []
                    for run in range(1, RUNS_PER_SIZE + 1):
                        filepath = os.path.join("tests", f"{dist}_n{n}_run{run}.txt")
                        if not os.path.exists(filepath):
                            print(f"[LOI] Thieu tep {filepath}. Hay chay 'python scripts\\generate_tests.py' truoc.")
                            sys.exit(1)

                        res = run_single(algo, filepath)
                        writer.writerow(
                            {
                                "algorithm": algo,
                                "distribution": dist,
                                "n": n,
                                "run": run,
                                **res,
                            }
                        )
                        f.flush()

                        if res["status"] == "OK":
                            times.append(float(res["time_ms"]))
                        elif res["status"].startswith("TIMEOUT"):
                            timed_out_at_n = n

                    if times:
                        avg_ms = sum(times) / len(times)
                        print(f"  [{dist:6s}] n={n:<7d} -> trung binh {avg_ms:10.4f} ms ({len(times)}/{RUNS_PER_SIZE} runs)")
                    else:
                        print(f"  [{dist:6s}] n={n:<7d} -> vuot nguong {TIMEOUT_SECONDS}s (da ghi nhan va bo qua cac muc lon hon)")

    print(f"\n[HOAN TAT] Da luu toan bo so lieu tho tai: {args.out}")


if __name__ == "__main__":
    main()
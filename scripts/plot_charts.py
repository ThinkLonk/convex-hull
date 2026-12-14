import argparse
import csv
import math
import os
from collections import defaultdict

import matplotlib.pyplot as plt

ALGO_LABELS = {
    "brute_force": ("Brute Force", lambda n: n**3, r"Lý thuyết $c \cdot n^3$"),
    "quickhull": ("QuickHull", lambda n: n * math.log2(max(n, 2)), r"Lý thuyết $c \cdot n \log_2 n$"),
    "graham": ("Graham Scan", lambda n: n * math.log2(max(n, 2)), r"Lý thuyết $c \cdot n \log_2 n$"),
    "jarvis": ("Jarvis March", lambda n: n**2, r"Lý thuyết xấu nhất $c \cdot n^2$"),
}

DIST_LABELS = {
    "square": "Trong hình vuông (square)",
    "disk": "Trong hình tròn (disk)",
    "circle": "Trên đường tròn (circle, h ≈ n)",
}


def load_averages(csv_path: str) -> dict:
    grouped = defaultdict(list)
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["status"] != "OK" or not row["time_ms"]:
                continue
            key = (row["algorithm"], row["distribution"], int(row["n"]))
            ops_val = float(row["ops"]) if row["ops"] else None
            grouped[key].append((float(row["time_ms"]), ops_val))

    summary = defaultdict(lambda: defaultdict(list))
    for (algo, dist, n), vals in sorted(grouped.items(), key=lambda x: x[0][2]):
        avg_time = sum(v[0] for v in vals) / len(vals)
        valid_ops = [v[1] for v in vals if v[1] is not None]
        avg_ops = (sum(valid_ops) / len(valid_ops)) if valid_ops else None
        summary[algo][dist].append((n, avg_time, avg_ops))
    return summary


def plot_individual(algo: str, dist_map: dict, out_dir: str, metric: str) -> None:
    title_name, theory_fn, theory_label = ALGO_LABELS.get(
        algo, (algo, lambda n: n * math.log2(max(n, 2)), "Đường lý thuyết")
    )
    idx = 1 if metric == "time" else 2
    y_label = "Thời gian thực thi trung bình (ms)" if metric == "time" else "Số phép toán cơ bản trung bình (ops)"

    plt.figure(figsize=(8.5, 5.2))
    all_ns = set()
    ref_points = []

    for dist, rows in dist_map.items():
        pts = [(r[0], r[idx]) for r in rows if r[idx] is not None]
        if not pts:
            continue
        ns = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        all_ns.update(ns)
        target_ref = "circle" if algo == "jarvis" else "square"
        if dist == target_ref or not ref_points:
            ref_points = pts
        plt.plot(ns, ys, marker="o", linewidth=2, label=DIST_LABELS.get(dist, dist))

    if ref_points and all_ns:
        max_ref_n = ref_points[-1][0]
        sorted_ns = sorted(n for n in all_ns if n <= max_ref_n)
        n_anchor, y_anchor = ref_points[-1]
        denom = theory_fn(n_anchor)
        if denom > 0 and y_anchor > 0:
            c = y_anchor / denom
            theory_ys = [c * theory_fn(n) for n in sorted_ns]
            plt.plot(
                sorted_ns,
                theory_ys,
                linestyle="--",
                color="black",
                linewidth=1.8,
                label=theory_label,
            )

    plt.title(f"Độ phức tạp thực nghiệm: {title_name} ({'Thời gian' if metric == 'time' else 'Số phép toán'})")
    plt.xlabel("Kích thước đầu vào n (số điểm)")
    plt.ylabel(y_label)
    plt.grid(True, linestyle=":", alpha=0.6)
    plt.legend()
    plt.tight_layout()

    base_name = f"{algo}_{metric}"
    plt.savefig(os.path.join(out_dir, f"{base_name}.png"), dpi=300)
    plt.close()


def plot_comparison_log(summary: dict, out_dir: str, metric: str, target_dist: str = "circle") -> None:
    idx = 1 if metric == "time" else 2
    y_label = "Thời gian thực thi trung bình (ms) - thang log" if metric == "time" else "Số phép toán cơ bản (ops) - thang log"

    plt.figure(figsize=(8.5, 5.2))
    has_data = False
    for algo, dist_map in summary.items():
        rows = dist_map.get(target_dist, [])
        pts = [(r[0], r[idx]) for r in rows if r[idx] is not None and r[idx] > 0]
        if not pts:
            continue
        has_data = True
        title_name = ALGO_LABELS.get(algo, (algo,))[0]
        plt.plot([p[0] for p in pts], [p[1] for p in pts], marker="s", linewidth=2, label=title_name)

    if not has_data:
        plt.close()
        return

    plt.xscale("log")
    plt.yscale("log")
    plt.title(f"So sánh các giải thuật trên phân bố '{target_dist}' ({'Thời gian' if metric == 'time' else 'Số phép toán'})")
    plt.xlabel("Kích thước đầu vào n (số điểm - thang log)")
    plt.ylabel(y_label)
    plt.grid(True, which="both", linestyle=":", alpha=0.6)
    plt.legend()
    plt.tight_layout()

    base_name = f"comparison_{target_dist}_{metric}_log"
    plt.savefig(os.path.join(out_dir, f"{base_name}.png"), dpi=300)
    plt.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Ve do thi do phuc tap tu tep CSV")
    parser.add_argument("--csv", default=os.path.join("results", "benchmark_results.csv"))
    parser.add_argument("--out-dir", default="results")
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    summary = load_averages(args.csv)

    for algo, dist_map in summary.items():
        plot_individual(algo, dist_map, args.out_dir, "time")
        plot_individual(algo, dist_map, args.out_dir, "ops")

    for dist in ["square", "disk", "circle"]:
        plot_comparison_log(summary, args.out_dir, "time", dist)
        plot_comparison_log(summary, args.out_dir, "ops", dist)

    print(f"[HOAN TAT] Da xuat toan bo do thi PNG vao thu muc '{args.out_dir}/'")


if __name__ == "__main__":
    main()
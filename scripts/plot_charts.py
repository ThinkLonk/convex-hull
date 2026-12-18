import argparse
from collections import Counter, defaultdict
import csv
import math
from pathlib import Path
from statistics import mean, stdev

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


ALGO_LABELS = {
    "graham": "Graham Scan", "jarvis": "Jarvis March",
    "brute_force": "Brute Force", "quickhull": "QuickHull",
}
DIST_LABELS = {"square": "Hình vuông", "disk": "Đĩa tròn", "circle": "Đường tròn"}
METRIC_LABELS = {"time": "Thời gian thuần trung bình (ms)", "ops": "OPS trung bình"}
RAW_FIELDS = {
    "experiment", "algorithm", "distribution", "n", "run", "runs_expected",
    "hull_size", "time_ms", "time_status", "ops", "ops_status",
}
STATUSES = ("OK", "TIMEOUT", "SKIPPED", "UNVERIFIED", "ERROR")


def summarize(path: Path) -> list[dict]:
    groups = defaultdict(dict)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not RAW_FIELDS.issubset(reader.fieldnames or []):
            raise ValueError("Cần CSV benchmark mới với trạng thái thời gian và OPS riêng")
        for row in reader:
            n, run = int(row["n"]), int(row["run"])
            key = (row["experiment"], row["algorithm"], row["distribution"], n)
            if run in groups[key] or not 1 <= run <= int(row["runs_expected"]):
                raise ValueError(f"Run trùng hoặc ngoài kế hoạch tại {key}, mẫu {run}")
            groups[key][run] = row

    summary = []
    for (experiment, algo, dist, n), group in sorted(groups.items()):
        rows = list(group.values())
        plans = {int(row["runs_expected"]) for row in rows}
        if len(plans) != 1:
            raise ValueError("Số run dự kiến không nhất quán trong nhóm")
        hull_sizes = [int(row["hull_size"]) for row in rows if row["hull_size"] != ""]
        item = dict(
            experiment=experiment, algorithm=algo, distribution=dist, n=n,
            runs_expected=plans.pop(), rows_observed=len(rows), hull_samples=len(hull_sizes),
            hull_mean=mean(hull_sizes) if hull_sizes else None,
        )
        for phase, metric in (("time", "time_ms"), ("ops", "ops")):
            statuses = Counter(row[f"{phase}_status"] for row in rows)
            if not set(statuses).issubset(STATUSES):
                raise ValueError(f"Trạng thái {phase} không hợp lệ")
            valid = [row for row in rows if row[f"{phase}_status"] == "OK"]
            parse = float if phase == "time" else int
            values = [parse(row[metric]) for row in valid]
            if any(not math.isfinite(value) or value < 0 for value in values):
                raise ValueError(f"Giá trị {metric} không hợp lệ")
            for status in STATUSES:
                item[f"{phase}_{status.lower()}"] = statuses[status]
            item[f"{phase}_mean"] = mean(values) if values else None
            item[f"{phase}_sd"] = stdev(values) if len(values) >= 2 else None
            item[f"{phase}_nh_mean"] = mean(n * int(row["hull_size"]) for row in valid) if valid else None
        summary.append(item)
    if not summary:
        raise ValueError("CSV chưa có dòng kết quả")
    return summary


def theory_curves(algo: str, phase: str, rows: list[dict]) -> list[tuple[str, list[float]]]:
    if algo == "jarvis":
        label = "n × h (OPS dự kiến)" if phase == "ops" else "n × h thực tế"
        return [(label, [row[f"{phase}_nh_mean"] for row in rows])]

    sizes = [row["n"] for row in rows]
    if algo == "brute_force":
        return [("n³ (xấu nhất)", [n**3 for n in sizes])]
    nlogn = [n * math.log2(max(n, 2)) for n in sizes]
    if algo == "quickhull":
        return [("n log n (trung bình phù hợp)", nlogn), ("n² (xấu nhất)", [n**2 for n in sizes])]
    return [("n log n", nlogn)]


def show_size_ticks(ax, rows: list[dict]) -> None:
    sizes = sorted({row["n"] for row in rows})
    ax.set_xticks(sizes, [f"{n:,}".replace(",", ".") for n in sizes])
    ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())


def plot_individual(rows: list[dict], experiment: str, algo: str, phase: str, out_dir: Path) -> None:
    fig, ax = plt.subplots(figsize=(9.4, 5.5), layout="constrained")
    jarvis_ops = algo == "jarvis" and phase == "ops"
    for dist, label in DIST_LABELS.items():
        valid = [row for row in rows if row["distribution"] == dist and row[f"{phase}_mean"] is not None]
        if not valid:
            continue
        ns = [row["n"] for row in valid]
        ys = [row[f"{phase}_mean"] for row in valid]
        line, = ax.plot(ns, ys, marker="o", linestyle="none" if jarvis_ops else "-",
                        label=label, zorder=3)
        bars = [(row["n"], row[f"{phase}_mean"], row[f"{phase}_sd"])
                for row in valid if row[f"{phase}_sd"] is not None]
        if bars:
            bx, by, sd = zip(*bars)
            ax.errorbar(bx, by, yerr=sd, fmt="none", ecolor=line.get_color(), alpha=0.65, capsize=3)

        for (theory, shape), linestyle in zip(theory_curves(algo, phase, valid), ("--", ":")):
            if jarvis_ops:
                scale = 1
            else:
                anchors = [y / x for x, y in zip(shape, ys) if x > 0 and y > 0]
                if not anchors:
                    continue
                scale = anchors[-1]
            ax.plot(ns, [scale * y for y in shape], linestyle=linestyle, linewidth=1.15,
                    color=line.get_color(), label=f"{label} · {theory}", alpha=0.8)

    if ax.lines:
        ax.set(xscale="log", xlabel="Số điểm đầu vào n", ylabel=METRIC_LABELS[phase],
               title=f"{ALGO_LABELS[algo]} · Thí nghiệm {experiment}")
        show_size_ticks(ax, rows)
        ax.grid(alpha=0.26)
        ax.legend(fontsize=8, ncol=2, loc="upper left")
        fig.savefig(out_dir / f"{experiment}_{algo}_{phase}.png", dpi=160)
    plt.close(fig)


def plot_time_comparison(rows: list[dict], experiment: str, dist: str, out_dir: Path) -> None:
    fig, ax = plt.subplots(figsize=(8.4, 5.1), layout="constrained")
    for algo, label in ALGO_LABELS.items():
        series = [(row["n"], row["time_mean"]) for row in rows
                  if row["algorithm"] == algo and row["time_mean"] is not None and row["time_mean"] > 0]
        if series:
            ns, times = zip(*series)
            ax.plot(ns, times, marker="o", linewidth=1.8, label=label)
    if ax.lines:
        ax.set(xscale="log", yscale="log", xlabel="Số điểm đầu vào n", ylabel=METRIC_LABELS["time"],
               title=f"So sánh thời gian thuần · {DIST_LABELS[dist]} · Thí nghiệm {experiment}")
        show_size_ticks(ax, rows)
        ax.grid(which="both", alpha=0.2)
        ax.legend()
        fig.savefig(out_dir / f"{experiment}_comparison_{dist}_time.png", dpi=160)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="Tổng hợp CSV benchmark và vẽ đồ thị")
    parser.add_argument("--csv", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True, help="Thư mục đầu ra mới")
    args = parser.parse_args()
    try:
        summary = summarize(args.csv)
        args.out_dir.mkdir(parents=True, exist_ok=False)
        with (args.out_dir / "benchmark_summary.csv").open("x", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(summary[0]))
            writer.writeheader()
            writer.writerows(summary)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))

    for experiment in sorted({row["experiment"] for row in summary}):
        results = [row for row in summary if row["experiment"] == experiment]
        for algo in ALGO_LABELS:
            rows = [row for row in results if row["algorithm"] == algo]
            for phase in METRIC_LABELS:
                plot_individual(rows, experiment, algo, phase, args.out_dir)
        for dist in DIST_LABELS:
            rows = [row for row in results if row["distribution"] == dist]
            plot_time_comparison(rows, experiment, dist, args.out_dir)
    print(f"Đã ghi bảng tổng hợp và đồ thị tại {args.out_dir}")


if __name__ == "__main__":
    main()
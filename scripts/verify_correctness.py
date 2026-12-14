import glob
import os
import subprocess
import sys

EXE_PATH = os.path.join("build", "convex-hull.exe")
ALGORITHMS = ["graham", "jarvis", "brute_force", "quickhull"]


def parse_points_from_file(path: str) -> list[tuple[int, int]]:
    with open(path, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]
    n = int(lines[0])
    return [tuple(map(int, lines[i + 1].split())) for i in range(n)]


def run_cpp(algo: str, input_path: str) -> list[tuple[int, int]]:
    proc = subprocess.run(
        [EXE_PATH, algo, input_path],
        capture_output=True,
        text=True,
        check=True,
    )
    lines = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    # Tim dong ghi so dinh bao loi hoac cac cap toa do o cuoi output
    coords = []
    for line in lines:
        parts = line.split()
        if len(parts) == 2:
            try:
                coords.append((int(parts[0]), int(parts[1])))
            except ValueError:
                pass
    return coords


def main() -> None:
    if not os.path.exists(EXE_PATH):
        print(f"[LOI] Khong tim thay {EXE_PATH}. Hay bien dich C++ truoc.")
        sys.exit(1)

    case_files = sorted(glob.glob(os.path.join("tests", "known_cases", "*.txt")))
    if not case_files:
        print("[LOI] Chua co tep trong tests/known_cases/. Hay chay generate_tests.py truoc.")
        sys.exit(1)

    all_passed = True
    for txt_path in case_files:
        ans_path = txt_path[:-4] + ".ans"
        expected = parse_points_from_file(ans_path)
        case_name = os.path.basename(txt_path)
        for algo in ALGORITHMS:
            actual = run_cpp(algo, txt_path)
            if actual != expected:
                print(f"[FAIL] {case_name} | {algo}: nhan {actual}, ky vong {expected}")
                all_passed = False
        print(f"[PASS] {case_name} -> ca 4 thuat toan khop dap an ({len(expected)} dinh)")

    if all_passed:
        print("\nTat ca bai kiem thu tinh dung deu DAT 100%!")
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
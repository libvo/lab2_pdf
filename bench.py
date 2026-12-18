import csv
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

DATA_DIR = Path("data")
WORK_DIR = Path("bench_work")
REPEATS = 3
HASHCAT = shutil.which("hashcat") or "hashcat"
PDF2JOHN = Path(__file__).resolve().parent / "pdf2john.py"
GEN = Path(__file__).resolve().parent / "gen.py"
CHECK = Path(__file__).resolve().parent / "check.py"


def run(cmd, timeout=None):
    t0 = time.perf_counter()
    r = subprocess.run(
        cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore",
        timeout=timeout,
    )
    dt = time.perf_counter() - t0
    return r, dt


def extract_hash(pdf_path, hash_path):
    r, _ = run([sys.executable, str(PDF2JOHN), str(pdf_path)])
    if r.returncode != 0 or not r.stdout.strip():
        raise RuntimeError(f"pdf2john failed: {r.stdout}\n{r.stderr}")
    first = r.stdout.strip().splitlines()[0]
    m = re.search(r"(\$pdf\$.*)$", first)
    if not m:
        raise RuntimeError(f"no hash in: {first}")
    hash_path.write_text(m.group(1) + "\n", encoding="utf-8")
    return m.group(1)


def mode_for(hash_str):
    if hash_str.startswith("$pdf$2*"):
        return 10500
    if hash_str.startswith("$pdf$4*"):
        return 10600
    if hash_str.startswith(("$pdf$5*", "$pdf$6*")):
        return 10700
    raise RuntimeError(f"unknown hash: {hash_str[:30]}")


def run_hashcat(hash_file, dict_path, mode, timeout):
    cmd = [
        HASHCAT, "-m", str(mode), "-a", "0",
        str(hash_file), str(dict_path),
        "--potfile-disable", "--force", "-D", "1",
        "--quiet",
    ]
    return run(cmd, timeout=timeout)


def run_check(pdf_path, dict_path, timeout):
    cmd = [sys.executable, str(CHECK), "--pdf", str(pdf_path), "--dict", str(dict_path), "--quiet"]
    return run(cmd, timeout=timeout)


def main():
    WORK_DIR.mkdir(exist_ok=True)
    dicts = sorted(DATA_DIR.glob("*.txt"), key=lambda p: int(p.stem))
    if not dicts:
        raise SystemExit("В data/ нет словарей")

    rows = []

    for dict_path in dicts:
        n = int(dict_path.stem)
        print(f"\n=== {dict_path} ({n} строк) ===")

        check_times = []
        hashcat_times = []
        found_check = []
        found_hashcat = []

        for i in range(REPEATS):
            pdf = WORK_DIR / f"secret_{n}_{i}.pdf"
            chosen = WORK_DIR / f"chosen_{n}_{i}.txt"
            hash_file = WORK_DIR / f"hash_{n}_{i}.txt"

            r, _ = run([
                sys.executable, str(GEN),
                "--out", str(pdf),
                "--pass", str(dict_path),
                "--chosen-out", str(chosen),
            ])
            if r.returncode != 0:
                print(f"  gen failed: {r.stderr}")
                continue

            hash_str = extract_hash(pdf, hash_file)
            mode = mode_for(hash_str)

            r, dt_check = run_check(pdf, dict_path, timeout=3600)
            check_times.append(dt_check)
            found_check.append(r.returncode == 0)

            r, dt_hashcat = run_hashcat(hash_file, dict_path, mode, timeout=3600)
            hashcat_times.append(dt_hashcat)
            found_hashcat.append(r.returncode == 0)

            print(f"  [{i+1}/{REPEATS}] check={dt_check:.3f}s hashcat={dt_hashcat:.3f}s")

        def avg(xs):
            return sum(xs) / len(xs) if xs else float("nan")

        row = {
            "dict": dict_path.name,
            "size": n,
            "repeats": len(check_times),
            "check_avg_s": round(avg(check_times), 4),
            "hashcat_avg_s": round(avg(hashcat_times), 4),
            "check_found": sum(found_check),
            "hashcat_found": sum(found_hashcat),
        }
        rows.append(row)
        print(f"  avg: check={row['check_avg_s']}s hashcat={row['hashcat_avg_s']}s")

    csv_path = WORK_DIR / "results.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print("\n=== ИТОГ ===")
    print(f"{'dict':<14}{'size':>8}{'check_s':>12}{'hashcat_s':>12}{'check_ok':>10}{'hashcat_ok':>12}")
    for r in rows:
        print(f"{r['dict']:<14}{r['size']:>8}{r['check_avg_s']:>12}{r['hashcat_avg_s']:>12}"
              f"{r['check_found']}/{r['repeats']:<8}{r['hashcat_found']}/{r['repeats']:<10}")
    print(f"\nCSV: {csv_path}")


if __name__ == "__main__":
    main()
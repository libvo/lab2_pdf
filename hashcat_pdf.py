import re
import shutil
import subprocess
import sys
from pathlib import Path

DICT_PATH = Path("data") / "500.txt"
HASHCAT_EXE = "hashcat"
PDF2JOHN = Path(__file__).resolve().parent / "pdf2john.py"


def find_exe(explicit, names):
    if explicit and Path(explicit).is_file():
        return explicit
    for n in names:
        p = shutil.which(n)
        if p:
            return p
    raise SystemExit(f"Не найден: {', '.join(names)}")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Использование: python3 hashcat_pdf.py <pdf>")
    pdf = Path(sys.argv[1])
    if not pdf.is_file():
        raise SystemExit(f"PDF не найден: {pdf}")
    if not PDF2JOHN.is_file():
        raise SystemExit(f"Не найден pdf2john.py: {PDF2JOHN}")
    if not DICT_PATH.is_file():
        raise SystemExit(f"Не найден словарь: {DICT_PATH}")

    hashcat = find_exe(HASHCAT_EXE, ["hashcat"])

    r = subprocess.run(
        [sys.executable, str(PDF2JOHN), str(pdf)],
        capture_output=True, text=True, encoding="utf-8", errors="ignore",
    )
    if r.returncode != 0 or not r.stdout.strip():
        raise SystemExit(f"pdf2john.py не сработал:\n{r.stdout}\n{r.stderr}")

    first = r.stdout.strip().splitlines()[0]
    m = re.search(r"(\$pdf\$.*)$", first)
    if not m:
        raise SystemExit(f"Не распознан хэш: {first}")

    hash_str = m.group(1)
    hash_file = Path("secret_clean.hash")
    hash_file.write_text(hash_str + "\n", encoding="utf-8")
    print(f"[+] Хэш: {hash_str[:60]}...")

    if hash_str.startswith("$pdf$2*"):
        mode = 10500
    elif hash_str.startswith("$pdf$4*"):
        mode = 10600
    elif hash_str.startswith(("$pdf$5*", "$pdf$6*")):
        mode = 10700
    else:
        raise SystemExit(f"Неизвестный формат: {hash_str[:30]}")
    print(f"[+] Режим: -m {mode}")

    cmd = [
        hashcat, "-m", str(mode), "-a", "0",
        str(hash_file), str(DICT_PATH),
        "--potfile-disable", "--force",
        "--status", "--status-timer", "1",
    ]
    print("[cmd]", " ".join(cmd))
    res = subprocess.run(cmd, text=True, encoding="utf-8", errors="ignore")

    if res.returncode == 0:
        print("[+] Пароль найден.")
    elif res.returncode == 1:
        print("[-] Пароль не найден.")
    else:
        print(f"[!] Hashcat код {res.returncode}")


if __name__ == "__main__":
    main()
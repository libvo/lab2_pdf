#!/usr/bin/env python3
import argparse
import time
from pathlib import Path

import pikepdf


def password_is_valid(pdf_path, password):
    """True, если пароль подходит к PDF (проверка внутри pikepdf/PDF SHS)."""
    try:
        with pikepdf.open(pdf_path, password=password):
            return True
    except pikepdf.PasswordError:
        return False


def main():
    parser = argparse.ArgumentParser(
        description="Перебрать все пароли из словаря для зашифрованного PDF."
    )
    parser.add_argument("--pdf", required=True, help="Зашифрованный PDF-файл")
    parser.add_argument(
        "--dict",
        required=True,
        dest="dict_path",
        help="Файл-словарь: по одному паролю в строке",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Ничего не печатать, кроме итогового результата",
    )

    args = parser.parse_args()

    pdf_path = Path(args.pdf)
    if not pdf_path.is_file():
        raise SystemExit(f"PDF не найден: {pdf_path}")

    lines = Path(args.dict_path).read_text(
        encoding="utf-8-sig", errors="ignore"
    ).splitlines()
    candidates = [ln.rstrip("\r\n") for ln in lines if ln.strip() != ""]

    if not candidates:
        raise SystemExit(f"Словарь пуст: {args.dict_path}")

    if not args.quiet:
        print(f"[i] PDF: {pdf_path}")
        print(f"[i] Словарь: {args.dict_path} (строк: {len(candidates)})")

    t0 = time.perf_counter()
    checked = 0
    found_at = None
    found_password = None

    for candidate in candidates:
        checked += 1
        if password_is_valid(pdf_path, candidate):
            found_at = checked
            found_password = candidate
            break

    dt = time.perf_counter() - t0

    if found_password is not None:
        print(f"[+] Пароль найден: {found_password}")
        print(f"[i] Позиция в словаре: {found_at}")
        print(f"[i] Проверено паролей: {checked}")
        print(f"[i] Время: {dt:.4f} с ({checked / dt:.1f} паролей/с)")
        return

    print(f"[-] Пароль не найден. Проверено паролей: {checked}")
    print(f"[i] Время: {dt:.4f} с ({checked / dt:.1f} паролей/с)")
    raise SystemExit(1)


if __name__ == "__main__":
    main()
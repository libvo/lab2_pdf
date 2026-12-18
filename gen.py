#!/usr/bin/env python3
import argparse
import random
import secrets
from pathlib import Path

import pikepdf


def load_passwords(path):
    """Читает словарь: одна строка = один пароль, пустые строки пропускаются."""
    lines = Path(path).read_text(encoding="utf-8-sig", errors="ignore").splitlines()
    passwords = [ln.rstrip("\r\n") for ln in lines if ln.strip() != ""]
    if not passwords:
        raise SystemExit(f"Словарь пуст: {path}")
    return passwords


def main():
    parser = argparse.ArgumentParser(
        description="Создать PDF 1.7 (R=3, RC4-128), пароль — случайная строка из файла-словаря."
    )
    parser.add_argument("--out", required=True, help="Выходной PDF-файл")
    parser.add_argument(
        "--pass",
        required=True,
        dest="pass_path",
        help="Файл-словарь: пароль будет выбран случайной строкой из него",
    )
    parser.add_argument(
        "--chosen-out",
        default="chosen_password.txt",
        help="Куда записать выбранный пароль (по умолчанию chosen_password.txt)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Опционально: seed для воспроизводимости выбора строки",
    )

    args = parser.parse_args()

    passwords = load_passwords(args.pass_path)

    rng = random.Random(args.seed) if args.seed is not None else secrets.SystemRandom()
    idx = rng.randrange(len(passwords))
    password = passwords[idx]

    Path(args.chosen_out).write_text(password + "\n", encoding="utf-8")

    encryption = pikepdf.Encryption(
        owner=password,
        user=password,
        R=3,          # Standard Security Handler, revision 3
        aes=False,    # RC4-128 (не AES)
        metadata=False,
    )

    with pikepdf.Pdf.new() as pdf:
        pdf.add_blank_page(page_size=(300, 200))
        pdf.docinfo["/Title"] = "PDF 1.7 R3 test"
        pdf.docinfo["/Producer"] = "student demo"

        pdf.save(
            args.out,
            force_version="1.7",
            encryption=encryption,
        )

    print(f"[+] Словарь: {args.pass_path} (строк: {len(passwords)})")
    print(f"[+] Выбрана строка №{idx + 1}: {password}")
    print(f"[+] Пароль сохранён в {args.chosen_out}")
    print(f"[+] Создан файл: {args.out}")


if __name__ == "__main__":
    main()
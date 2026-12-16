"""Ажил 4: users.csv-ийн чанарын энгийн шалгалт (өөрөө бичсэн).

Хэрэглээ:  python check_data.py users.csv

Шалгах зүйл:
  - мөрийн тоо (толгойг тоолохгүй)
  - хоосон талбар (зөвхөн зай агуулсныг ч хоосон гэж үзнэ)
  - и-мэйлийн формат
  - и-мэйлийн давхардал (том/жижиг үсэг, захын зай ялгахгүй)
  - нас: бүхэл тоо, 0 < age < 120
Мөрийн дугаар: толгой = 1-р мөр, эхний өгөгдөл = 2-р мөр (Ажил 5-тай адил).
Асуудал олдвол exit code 1.
"""
import csv
import re
import sys

COLUMNS = ["name", "email", "age", "country", "role"]
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


def check(path):
    problems = []  # (мөр, тайлбар)
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if header != COLUMNS:
            problems.append((1, f"толгой {header} != {COLUMNS}"))
            return 0, problems
        seen = {}  # email -> анх гарсан мөр
        n = 0
        for lineno, rec in enumerate(reader, start=2):
            n += 1
            if len(rec) != len(COLUMNS):
                problems.append((lineno, f"баганын тоо {len(rec)} != {len(COLUMNS)}"))
                continue
            row = dict(zip(COLUMNS, rec))
            for col in COLUMNS:
                if not row[col].strip():
                    problems.append((lineno, f"{col} хоосон"))

            email = row["email"].strip()
            if email and not EMAIL_RE.match(email):
                problems.append((lineno, f"email формат буруу: {row['email']!r}"))
            if email:
                key = email.lower()
                if key in seen:
                    problems.append((lineno, f"{email} давхардсан (анх мөр {seen[key]})"))
                else:
                    seen[key] = lineno

            age = row["age"].strip()
            if age:
                try:
                    a = int(age)
                except ValueError:
                    problems.append((lineno, f"age={age!r} — бүхэл тоо биш"))
                else:
                    if not 0 < a < 120:
                        problems.append((lineno, f"age={a} — муж (0<age<120)-аас гадуур"))
    return n, problems


def main(argv):
    if len(argv) != 2:
        print("Хэрэглээ: python check_data.py <file.csv>")
        return 2
    n, problems = check(argv[1])
    print(f"Файл: {argv[1]}")
    print(f"Өгөгдлийн мөр: {n}")
    for lineno, msg in sorted(problems, key=lambda p: p[0]):
        print(f"  Мөр {lineno}: {msg}")
    print(f"Нийт асуудал: {len(problems)}" if problems else "Асуудал олдсонгүй")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

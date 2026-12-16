#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------------ Туслах
REQUIRED = ["staff_id", "lastname", "firstname", "unit_id", "unit_name",
            "job_title", "education", "email", "hire_date", "updated_at"]
OPTIONAL = ["ext_phone", "room"]
JOB_TITLES = {"Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш",
              "Мэргэжилтэн", "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч",
              "Инженер", "Менежер"}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
STALE_BEFORE = date(2024, 9, 1)          # as-of 2026-09-01 - 2 жил

# Нүдэнд кирилл мэт харагддаг латин үсгийг кирилл рүү буулгана (зөвхөн орлуулагчийг
# танихад: "мэдээлэл байхгvй" -> "мэдээлэл байхгүй"). Дүрмийн шалгалтад ашиглахгүй.
_LOOKALIKE = str.maketrans("aceopxyvAEKMHOPCTXB", "асеорхуүАЕКМНОРСТХВ")
PLACEHOLDERS = {"", "-", "0", "мэдээлэл байхгүй"}

NAME_LETTER = re.compile(r"[А-Яа-яЁёӨөҮү-]")
EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[A-Za-z]{2,}")
ROOM = re.compile(r"\d{3}[а-яёөү]?")
ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def is_placeholder(value):
    """Толины "Дутуу утгын тухай тохиролцоо": хоосон, зөвхөн зай, '-', '0',
    'мэдээлэл байхгүй' (гарнаас буруу үсгээр бичсэн хувилбар орно)."""
    v = " ".join(value.split()).lower().translate(_LOOKALIKE)
    return v in PLACEHOLDERS


def parse_date(value):
    """YYYY-MM-DD бөгөөд календарьт байгаа огноо бол date, эс бөгөөс None."""
    if not ISO_DATE.fullmatch(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """U1: бүх талбараараа өмнөх мөртэй ижил мөр (доод нь зөрчил).
    U2: нэг staff_id өөр овог/нэртэй хүнд олгогдсон (доод нь зөрчил)."""
    found = []
    seen = set()
    owner = {}                                  # staff_id -> (овог, нэр) анх гарсан
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        else:
            person = (r["lastname"].strip(), r["firstname"].strip())
            first = owner.setdefault(r["staff_id"], person)
            if first != person:
                found.append((n, f"U2 {r['staff_id']} өөр хүнд давхар олгогдсон ({' '.join(first)} ≠ {' '.join(person)})"))
        seen.add(key)
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    """C1: заавал талбар хоосон/орлуулагч. C2: заавал биш талбарт орлуулагч
    ('0', '-', зөвхөн зай, 'мэдээлэл байхгүй'). Жинхэнэ хоосон заавал биш талбар зөрчил биш."""
    found = []
    for n, r in rows:
        for col in REQUIRED:
            if is_placeholder(r[col]):
                found.append((n, f"C1 {col} утгагүй ({r[col]!r})"))
        for col in OPTIONAL:
            if r[col] != "" and is_placeholder(r[col]):
                found.append((n, f"C2 {col} орлуулагч утга ({r[col]!r})"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    """Формат шалгалтыг утга байгаа (орлуулагч биш) үед л хийнэ.
    V1 staff_id, V2 нэг нүдэнд олон email, V3 email формат, V4 ext_phone,
    V5 room, V6 огнооны формат/календарь, V7 hire_date as-of-оос хойш."""
    found = []
    for n, r in rows:
        if not is_placeholder(r["staff_id"]) and not re.fullmatch(r"S\d{5}", r["staff_id"]):
            found.append((n, f"V1 staff_id формат ({r['staff_id']!r})"))

        email = r["email"]
        if not is_placeholder(email):
            parts = [p for p in re.split(r"[,;\s]+", email.strip()) if p]
            if len(parts) > 1:
                found.append((n, f"V2 нэг нүдэнд {len(parts)} email ({email!r})"))
            elif not EMAIL.fullmatch(email):
                found.append((n, f"V3 email формат ({email!r})"))

        if r["ext_phone"] and not is_placeholder(r["ext_phone"]) \
                and not re.fullmatch(r"\d{4}", r["ext_phone"]):
            found.append((n, f"V4 ext_phone 4 орон биш ({r['ext_phone']!r})"))

        if r["room"] and not is_placeholder(r["room"]) and not ROOM.fullmatch(r["room"]):
            found.append((n, f"V5 room формат ({r['room']!r})"))

        for col in ("hire_date", "updated_at"):
            if not is_placeholder(r[col]) and parse_date(r[col]) is None:
                found.append((n, f"V6 {col} YYYY-MM-DD хүчинтэй огноо биш ({r[col]!r})"))

        hired = parse_date(r["hire_date"])
        if hired and hired > AS_OF:
            found.append((n, f"V7 hire_date as-of ({AS_OF}) огнооноос хойш ({r['hire_date']})"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    """K1 нэрэнд кирилл биш үсэг (латин 'p', 'a', 'T' г.м.), K2 нэрэнд илүү зай,
    K3 education хяналттай жагсаалтаас гадуур, K4 job_title жагсаалтаас гадуур."""
    found = []
    for n, r in rows:
        for col in ("lastname", "firstname"):
            v = r[col]
            if is_placeholder(v):
                continue                        # Completeness-д тоологдсон
            foreign = sorted({ch for ch in v.strip() if ch != " " and not NAME_LETTER.fullmatch(ch)})
            if foreign:
                codes = ", ".join(f"{ch!r} U+{ord(ch):04X}" for ch in foreign)
                found.append((n, f"K1 {col} кирилл биш тэмдэгт ({v!r}: {codes})"))
            if v != v.strip() or "  " in v:
                found.append((n, f"K2 {col} илүү зай ({v!r})"))
        if not is_placeholder(r["education"]) and r["education"] not in EDUCATION:
            found.append((n, f"K3 education жагсаалтаас гадуур ({r['education']!r})"))
        if not is_placeholder(r["job_title"]) and r["job_title"] not in JOB_TITLES:
            found.append((n, f"K4 job_title жагсаалтаас гадуур ({r['job_title']!r})"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """A1 unit_id лавлахад байхгүй, A2 unit_name лавлахын нэртэй яг таарахгүй."""
    found = []
    for n, r in rows:
        uid = r["unit_id"]
        if is_placeholder(uid):
            continue
        if uid not in units:
            found.append((n, f"A1 unit_id {uid!r} units.csv-д байхгүй"))
        elif not is_placeholder(r["unit_name"]) and r["unit_name"] != units[uid]:
            found.append((n, f"A2 {uid}: {r['unit_name']!r} ≠ лавлах {units[uid]!r}"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    """T1 updated_at < 2024-09-01 (as-of-оос 2 жилээс илүү шинэчлэгдээгүй)."""
    found = []
    for n, r in rows:
        d = parse_date(r["updated_at"])
        if d and d < STALE_BEFORE:
            found.append((n, f"T1 updated_at {r['updated_at']} < {STALE_BEFORE}"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    combos = Counter(tuple(r[c] for c in qi) for _, r in rows)
    return [n for n, r in rows if combos[tuple(r[c] for c in qi)] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])

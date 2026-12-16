"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
import pytest

from check_staff import (check_uniqueness, check_completeness, check_validity,
                         check_consistency, check_accuracy, check_timeliness,
                         k_anonymity)

UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []



def codes(found):
    """[(мөр, шалтгаан)] -> [(мөр, дүрмийн код)]"""
    return [(n, why.split()[0]) for n, why in found]


# ------------------------------------------------------------------ Uniqueness
def test_u2_same_id_different_person_is_found():
    rows = rows_of(row(), row(firstname="Сүх", email="sukh.b@example.edu"))
    assert codes(check_uniqueness(rows)) == [(3, "U2")]


def test_u2_same_person_with_spaces_is_not_u2():
    # захын зай нь K2-ын асуудал; хүн өөр биш
    rows = rows_of(row(), row(firstname=" Болд", room="305"))
    assert check_uniqueness(rows) == []


# ------------------------------------------------------------------ Completeness
@pytest.mark.parametrize("value", ["", "   ", "-", "0", "мэдээлэл байхгүй", "Мэдээлэл байхгvй"])
def test_c1_required_placeholder_is_found(value):
    # сүүлийнх нь латин 'v' (U+0076)-тай — нүдэнд кирилл 'ү' мэт харагдана
    assert codes(check_completeness(rows_of(row(email=value)))) == [(2, "C1")]


def test_c2_optional_placeholder_is_found():
    found = codes(check_completeness(rows_of(row(ext_phone="0", room="-"))))
    assert found == [(2, "C2"), (2, "C2")]


def test_completeness_clean_row_and_truly_empty_optional():
    # заавал биш талбар жинхэнэ хоосон бол зөрчил биш
    assert check_completeness(rows_of(row(), row(ext_phone="", room=""))) == []


# ------------------------------------------------------------------ Validity
@pytest.mark.parametrize("kw, code", [
    ({"staff_id": "S1001"}, "V1"),
    ({"staff_id": "s10001"}, "V1"),
    ({"email": "a.b@example.edu, c.d@example.edu"}, "V2"),
    ({"email": "bold.b@example"}, "V3"),
    ({"email": "bold.b.example.edu"}, "V3"),
    ({"ext_phone": "123"}, "V4"),
    ({"room": "30A"}, "V5"),
    ({"hire_date": "2019/03/15"}, "V6"),
    ({"updated_at": "2026-13-01"}, "V6"),
    ({"hire_date": "2026-09-02"}, "V7"),
])
def test_validity_violation_is_found(kw, code):
    assert codes(check_validity(rows_of(row(**kw)))) == [(2, code)]


@pytest.mark.parametrize("kw", [
    {},
    {"room": "304а"},              # кирилл үсэгтэй өрөө зөвшөөрөгдөнө
    {"hire_date": "2026-09-01"},   # зааг: as-of өдөр өөрөө зөрчил биш
    {"hire_date": "2024-02-29"},   # өндөр жил
    {"ext_phone": "", "room": ""},  # заавал биш, хоосон
])
def test_validity_clean_row_is_not_flagged(kw):
    assert check_validity(rows_of(row(**kw))) == []


# ------------------------------------------------------------------ Consistency
@pytest.mark.parametrize("kw, code", [
    ({"lastname": "Бaт"}, "K1"),              # латин 'a' U+0061
    ({"firstname": "Бoлд"}, "K1"),            # латин 'o' U+006F
    ({"lastname": "Бат "}, "K2"),
    ({"firstname": "Бол  д"}, "K2"),
    ({"education": "MSc"}, "K3"),
    ({"education": "магистр"}, "K3"),
    ({"education": "Магистр "}, "K3"),
    ({"job_title": "Lecturer"}, "K4"),
])
def test_consistency_violation_is_found(kw, code):
    assert codes(check_consistency(rows_of(row(**kw)))) == [(2, code)]


@pytest.mark.parametrize("kw", [
    {},
    {"lastname": "Өлзий-Орших"},   # зураас, Ө үсэг зөвшөөрөгдөнө
    {"firstname": "Үүрцайх"},
    {"education": "Доктор", "job_title": "Профессор"},
])
def test_consistency_clean_row_is_not_flagged(kw):
    assert check_consistency(rows_of(row(**kw))) == []


# ------------------------------------------------------------------ Accuracy
def test_a1_unknown_unit_is_found():
    assert codes(check_accuracy(rows_of(row(unit_id="U99")), UNITS)) == [(2, "A1")]


def test_a2_unit_name_mismatch_is_found():
    found = check_accuracy(rows_of(row(unit_name="Компьютерийн Ухааны Тэнхим")), UNITS)
    assert codes(found) == [(2, "A2")]


def test_accuracy_clean_row_is_not_flagged():
    rows = rows_of(row(), row(staff_id="S10002", unit_id="U02", unit_name="Программ хангамжийн тэнхим"))
    assert check_accuracy(rows, UNITS) == []


# ------------------------------------------------------------------ Timeliness
def test_t1_stale_updated_at_is_found():
    assert codes(check_timeliness(rows_of(row(updated_at="2024-08-31")))) == [(2, "T1")]


@pytest.mark.parametrize("value", ["2024-09-01", "2026-03-01"])
def test_t1_boundary_and_fresh_are_not_flagged(value):
    # зааг: яг 2024-09-01 нь хуучирсан биш
    assert check_timeliness(rows_of(row(updated_at=value))) == []


def test_t1_invalid_date_is_left_to_validity():
    # формат буруу огноо V6-д тоологдоно, T1-д давхар тоологдохгүй
    assert check_timeliness(rows_of(row(updated_at="15.03.2019"))) == []


# ------------------------------------------------------------------ k-anonymity
def test_k_anonymity_unique_combo_is_found():
    rows = rows_of(row(), row(staff_id="S10002"), row(staff_id="S10003", education="Доктор"))
    assert k_anonymity(rows) == [4]


def test_k_anonymity_shared_combo_is_not_flagged():
    rows = rows_of(row(), row(staff_id="S10002"))
    assert k_anonymity(rows) == []

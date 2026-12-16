"""
validators.py модулийн нэгжийн тестүүд.

АНХААР: Эдгээр тест нь КОДЫН биш, docstring дахь СПЕЦИФИКАЦИЙН дагуу бичигдсэн.
Одоогийн хэрэгжүүлэлт спецификацийн 1, 2, 3-р заалтыг шалгадаггүй тул
зарим тест УНАХ нь хүлээгдэж буй үр дүн (код дахь алдааг илрүүлж байна).
"""

import pytest

import validators


# ===========================================================================
# is_valid_email
# ===========================================================================

# --- Эерэг тохиолдол: бүх 4 заалт биелсэн үед True -------------------------
@pytest.mark.parametrize(
    "email",
    [
        "user@example.com",      # Спец 1-4 бүгд биелсэн энгийн тохиолдол
        "a@b.co",                # Спец 2: docstring-д дурдсан жишээ домэйн "b.co"
        "first.last@mail.mn",    # Спец 3: өмнөх хэсэгт '.' байж болно; Спец 2: домэйнд '.'
        "u@sub.domain.org",      # Спец 2: '@'-ийн дараа олон '.' байж болно ("дор хаяж нэг")
        "a@b.c",                 # Зааг: Спец 3 — өмнөх хэсэг 1 тэмдэгт; Спец 2 — яг нэг '.'
    ],
)
def test_email_valid(email):
    # Спец: "Бүгд биелвэл True"
    assert validators.is_valid_email(email) is True


# --- Спец 1: '@' тэмдэгт яг НЭГ байх ёстой ----------------------------------
@pytest.mark.parametrize(
    "email",
    [
        "userexample.com",       # Спец 1: '@' огт байхгүй (0 ширхэг)
        "",                      # Спец 1 (мөн 3): хоосон мөр — '@' байхгүй
        "a@@b.co",               # Спец 1: дараалсан хоёр '@' (2 ширхэг)
        "a@b@c.com",             # Спец 1: тусдаа хоёр '@' (2 ширхэг)
        "a@b.co@d.com",          # Спец 1: хоёр '@', хоёр хэсэг тус бүр '.'-тэй
    ],
)
def test_email_requires_exactly_one_at(email):
    # Спец 1 зөрчигдсөн тул False
    assert validators.is_valid_email(email) is False


# --- Спец 2: '@'-ийн ДАРААХ хэсэгт дор хаяж нэг '.' -------------------------
@pytest.mark.parametrize(
    "email",
    [
        "user@example",          # Спец 2: домэйнд '.' байхгүй
        "user@localhost",        # Спец 2: домэйнд '.' байхгүй
        "user@",                 # Спец 2: '@'-ийн дараах хэсэг бүхэлдээ хоосон
        "first.last@com",        # Спец 2: '.' зөвхөн '@'-ийн ӨМНӨ байгаа нь хангалтгүй
    ],
)
def test_email_domain_requires_dot(email):
    # Спец 2 зөрчигдсөн тул False
    assert validators.is_valid_email(email) is False


# --- Спец 3: '@'-ийн өмнөх хэсэг хоосон биш ---------------------------------
@pytest.mark.parametrize(
    "email",
    [
        "@example.com",          # Спец 3: өмнөх хэсэг хоосон
        "@b.co",                 # Спец 3: өмнөх хэсэг хоосон (богино домэйн)
    ],
)
def test_email_local_part_not_empty(email):
    # Спец 3 зөрчигдсөн тул False
    assert validators.is_valid_email(email) is False


# --- Спец 4: test.com домэйныг хүлээж авахгүй -------------------------------
@pytest.mark.parametrize(
    "email",
    [
        "user@test.com",         # Спец 4: test.com домэйн, бусад заалт биелсэн
        "a@test.com",            # Спец 4: зааг — хамгийн богино өмнөх хэсэгтэй
    ],
)
def test_email_rejects_test_com(email):
    # Спец 4 зөрчигдсөн тул False
    assert validators.is_valid_email(email) is False


@pytest.mark.parametrize(
    "email",
    [
        "user@test.co",          # Спец 4-ийн зааг: test.com биш домэйн -> зөвшөөрөгдөнө
        "user@mytest.com",       # Спец 4-ийн зааг: "mytest.com" нь test.com биш
    ],
)
def test_email_similar_to_test_com_is_allowed(email):
    # Спец 4 зөвхөн яг test.com домэйныг хориглоно; бусад заалт биелсэн тул True
    assert validators.is_valid_email(email) is True


# ===========================================================================
# password_strength
# ===========================================================================

# --- 'weak' — урт < 8 -------------------------------------------------------
@pytest.mark.parametrize(
    "pw",
    [
        "",                      # Спец weak: урт 0
        "a",                     # Спец weak: урт 1
        "abc1234",               # Спец weak, зааг: урт 7, тоо+үсэгтэй ч weak
        "1234567",               # Спец weak, зааг: урт 7, зөвхөн тоо
        "abcdefg",               # Спец weak, зааг: урт 7, зөвхөн үсэг
    ],
)
def test_password_weak_when_shorter_than_8(pw):
    # Спец: 'weak' — урт < 8 (тэмдэгтийн төрлөөс үл хамаарна)
    assert validators.password_strength(pw) == "weak"


# --- 'medium' — урт >= 8, гэхдээ тоо ЭСВЭЛ үсэг дутуу -----------------------
@pytest.mark.parametrize(
    "pw",
    [
        "abcdefgh",              # Спец medium, зааг: урт 8, тоо дутуу
        "12345678",              # Спец medium, зааг: урт 8, үсэг дутуу
        "abcdefghijkl",          # Спец medium: урт > 8, тоо дутуу
        "1234567890123",         # Спец medium: урт > 8, үсэг дутуу
        "abcdefg!",              # Спец medium: урт 8, үсэг+тусгай тэмдэгт, тоо дутуу
        "!!!!!!!!",              # Спец medium: урт 8, тоо БА үсэг хоёулаа дутуу
    ],
)
def test_password_medium_when_missing_digit_or_letter(pw):
    # Спец: 'medium' — урт >= 8 боловч тоо эсвэл үсгийн аль нэг (эсвэл хоёулаа) дутуу
    assert validators.password_strength(pw) == "medium"


# --- 'strong' — урт >= 8, дор хаяж нэг тоо БА нэг үсэг ----------------------
@pytest.mark.parametrize(
    "pw",
    [
        "abcdefg1",              # Спец strong, зааг: урт 8, яг нэг тоо
        "1234567a",              # Спец strong, зааг: урт 8, яг нэг үсэг
        "Passw0rd",              # Спец strong: урт 8, том/жижиг үсэг + тоо
        "a1!!!!!!",              # Спец strong: урт 8, нэг үсэг + нэг тоо + тусгай тэмдэгт
        "longpassword123",       # Спец strong: урт > 8
    ],
)
def test_password_strong_when_has_digit_and_letter(pw):
    # Спец: 'strong' — урт >= 8, дор хаяж нэг тоо БА нэг үсэгтэй
    assert validators.password_strength(pw) == "strong"

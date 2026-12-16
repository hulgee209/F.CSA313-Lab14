# Ажил 2 — AI-аар нэгж тест бичүүлэх (validators.py)

- **AI:** Claude Opus 5.5 (Anthropic, `claude-opus-5-5`), Claude Code доторх тусдаа агент (өмнөх контекстгүй)
- **Огноо:** 2026-12-16

## 2а. Спецификаци (docstring) өгсөн prompt

AI-д зөвхөн `validators.py` файлыг (docstring + код) уншихыг зөвшөөрсөн.

```
Доорх validators.py модулийн (docstring = СПЕЦИФИКАЦИ, доор нь код) pytest нэгжийн тестүүдийг бич. Зааг утгууд, сөрөг тохиолдол, parametrize ашигла. Хэрэв код спецификациас зөрвөл тестийг КОДЫН биш, СПЕЦИФИКАЦИЙН дагуу бич. Тест бүрт ямар спецификацийн заалтыг шалгаж буйг коммент болгон бич.
```

### AI-ийн ТҮҮХИЙ гаралт (өөрчлөлтгүй)

## Тайлбар

`validators.py`-ийн docstring-ийг СПЕЦИФИКАЦИ гэж үзэн pytest тестүүдийг бичлээ (`tests_ai/test_validators.py`). `parametrize` ашиглаж, зааг утга болон сөрөг тохиолдлуудыг хамруулсан. Тест бүрийн мөрөнд ямар спецификацийн заалтыг шалгаж буйг коммент болгон бичсэн. Нийт **36 тест тохиолдол** (is_valid_email: 20, password_strength: 16).

### Спецификаци ба кодын зөрүү (тестийг СПЕЦИФИКАЦИЙН дагуу бичсэн)

`is_valid_email` нь зөвхөн "'@' байгаа эсэх" болон "`@test.com`-оор төгссөн эсэх"-ийг шалгадаг. Иймд:

1. **Спец 1 (яг НЭГ '@')**: код '@'-ийн тоог шалгадаггүй. `"a@@b.co"`, `"a@b@c.com"`, `"a@b.co@d.com"` -> код `True` буцаана, спец ёсоор `False` байх ёстой.
2. **Спец 2 ('@'-ийн дараа '.')**: код огт шалгадаггүй. `"user@example"`, `"user@localhost"`, `"user@"`, `"first.last@com"` -> код `True`, спец ёсоор `False`.
3. **Спец 3 (өмнөх хэсэг хоосон биш)**: код шалгадаггүй. `"@example.com"`, `"@b.co"` -> код `True`, спец ёсоор `False`.
4. **Спец 4 (test.com)**: код `endswith("@test.com")`-оор зөв шалгаж байна (жишээ тохиолдлуудад).

Тиймээс одоогийн кодоор ажиллуулахад **9 тест УНАНА** — энэ нь тестийн алдаа биш, кодын алдааг илрүүлж байгаа хэрэг.

`password_strength` нь спецификацитай нийцэж байгаа тул түүний 16 тест бүгд давах ёстой (зааг: урт 7 -> weak, урт 8 -> medium/strong).

Тодорхойгүй хэсэг (спецэд заагаагүй тул тест бичээгүй): том үсгээр бичсэн `TEST.COM`, `sub.test.com` зэрэг дэд домэйн, string биш оролт (`None`), Unicode тоо/үсэг (`²`, кирилл үсэг).

## Тестийн код

```python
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
```

---

## Туршилт: зөвхөн КОД өгсөн prompt (docstring-гүй)

Шинэ, контекстгүй агентад docstring-ийг хассан, зөвхөн кодыг өгсөн.

````
Доорх Python кодын pytest нэгжийн тестүүдийг бич. Зааг утгууд, сөрөг тохиолдол, parametrize ашигла.

```python
# validators.py

def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
```
````

### AI-ийн ТҮҮХИЙ гаралт (өөрчлөлтгүй)

`validators.py`-ийн хоёр функцэд зориулсан pytest тестүүдийг доор бичлээ. Бүх тестэд `@pytest.mark.parametrize` ашигласан. Хамрах хүрээ:

- **Зааг утгууд:** нууц үгийн урт 7 ба 8 (`len < 8`-ийн яг зааг), хоосон мөр, хамгийн богино имэйл (`"a@b"`, `"@"`).
- **Сөрөг тохиолдол:** `"@"` тэмдэггүй имэйл, `@test.com` домэйн, үсэг эсвэл тоо дутуу нууц үг, мөр биш оролт (`None`, int) — эдгээрт `TypeError` гарна.
- **Онцлог тохиолдол:** `endswith` том жижиг үсэг ялгадаг (`user@TEST.COM` → True), кирилл үсэг `isalpha()`-д тооцогдоно.

Анхаарах зүйл: код одоогийн байдлаараа `"@"` болон `"a@b@c"` зэрэг утгыг зөв имэйл гэж үздэг. Тестүүд кодын одоогийн үйлдлийг баримталсан тул энэ нь алдаа мөн эсэхийг шаардлагатай харьцуулж шалгаарай.

```python
import pytest

from validators import is_valid_email, password_strength


# ---------------------------------------------------------------------------
# is_valid_email
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "email",
    [
        "user@example.com",      # энгийн зөв имэйл
        "a@b",                   # хамгийн богино "@"-тай мөр
        "@",                     # зөвхөн "@" (код True буцаана)
        "user@test.com.mn",      # "@test.com"-оор төгсөхгүй
        "user@TEST.COM",         # том үсэг — endswith нь case-sensitive
        "user@test.co",          # "@test.com"-д нэг тэмдэгт дутуу
        "a@b@c",                 # олон "@"
    ],
)
def test_is_valid_email_true(email):
    assert is_valid_email(email) is True


@pytest.mark.parametrize(
    "email",
    [
        "",                      # хоосон мөр (зааг утга)
        "userexample.com",       # "@" байхгүй
        "plain",                 # "@" байхгүй
        "user@test.com",         # хориглогдсон домэйн
        "@test.com",             # зөвхөн хориглогдсон домэйн
    ],
)
def test_is_valid_email_false(email):
    assert is_valid_email(email) is False


@pytest.mark.parametrize("bad_input", [None, 123])
def test_is_valid_email_non_string_raises(bad_input):
    with pytest.raises(TypeError):
        is_valid_email(bad_input)


# ---------------------------------------------------------------------------
# password_strength
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "pw",
    [
        "",                      # хоосон (зааг утга 0)
        "a",                     # 1 тэмдэгт
        "abc1234",               # 7 тэмдэгт — зааг утгаас 1 дутуу, үсэг+тоо байсан ч weak
        "1234567",               # 7 тэмдэгт, зөвхөн тоо
    ],
)
def test_password_weak(pw):
    assert password_strength(pw) == "weak"


@pytest.mark.parametrize(
    "pw",
    [
        "abcdefg1",              # яг 8 тэмдэгт (зааг утга), үсэг+тоо
        "abc 123!",              # 8 тэмдэгт, зай болон тусгай тэмдэгттэй
        "a" * 100 + "1",         # маш урт
        "нууцүг12",              # кирилл үсэг isalpha() == True
    ],
)
def test_password_strong(pw):
    assert password_strength(pw) == "strong"


@pytest.mark.parametrize(
    "pw",
    [
        "abcdefgh",              # 8 тэмдэгт, зөвхөн үсэг
        "12345678",              # 8 тэмдэгт, зөвхөн тоо
        "!!!!!!!!",              # 8 тэмдэгт, үсэг ч тоо ч алга
        "        ",              # 8 зай
    ],
)
def test_password_medium(pw):
    assert password_strength(pw) == "medium"


@pytest.mark.parametrize("bad_input", [None, 12345678])
def test_password_non_string_raises(bad_input):
    with pytest.raises(TypeError):
        password_strength(bad_input)
```

Нийт **28 тест кейс** (7 + 5 + 2 имэйлд, 4 + 4 + 4 + 2 нууц үгэнд). Ажиллуулах: `pytest tests_ai_code_only/test_validators_code_only.py -v`

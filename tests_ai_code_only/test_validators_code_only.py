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

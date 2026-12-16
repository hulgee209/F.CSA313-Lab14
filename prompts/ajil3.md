# Ажил 3 — Self-healing локатор

- **AI:** Claude Haiku 5.5 (Anthropic), Claude Code доторх тусдаа агент (өмнөх контекстгүй, файл уншаагүй)
- **Огноо:** 2026-12-16

## Prompt

````
Миний Playwright тест хуучин хуудсан дээр `page.locator('#loginBtn').click()` гэж нэвтрэх товчийг дардаг байсан. UI шинэчлэгдээд тест TimeoutError өгч байна. Шинэ хуудасны DOM:

```html
<!DOCTYPE html>
<html lang="mn">
<head><meta charset="utf-8"><title>Нэвтрэх — v2 (шинэчилсэн дизайн)</title></head>
<body>
  <header><h1>Тавтай морил</h1></header>
  <main>
    <form class="auth-form">
      <div class="field"><input name="user_email" type="email" placeholder="И-мэйл хаяг"></div>
      <div class="field"><input name="user_password" type="password" placeholder="Нууц үг"></div>
      <button class="btn btn-primary" type="submit">Нэвтрэх</button>
    </form>
  </main>
</body>
</html>
```

Эвдэрсэн `#loginBtn` локаторын оронд шинэ локатор санал болго (self-healing). Хэд хэдэн нэр дэвшигч локатор жагсааж, тус бүрийн итгэлцлийн оноо (0–100%) болон үндэслэлийг тайлбарла, эцэст нь нэгийг сонгож Playwright кодоор өг.
````

## AI-ийн ТҮҮХИЙ гаралт (өөрчлөлтгүй)

# Эвдэрсэн `#loginBtn` локаторыг self-healing аргаар солих

## Шалтгаан

Шинэ DOM-д `id="loginBtn"` байхгүй. Нэвтрэх товч зөвхөн `<button class="btn btn-primary" type="submit">Нэвтрэх</button>` гэсэн байдлаар байгаа тул `#loginBtn` селектор хэзээ ч тохирохгүй, тиймээс Playwright TimeoutError өгч байна.

## Нэр дэвшигч локаторууд

| # | Локатор | Итгэлцлийн оноо | Үндэслэл |
|---|---------|-----------------|----------|
| 1 | `page.getByRole('button', { name: 'Нэвтрэх', exact: true })` | 92% | Товчийн харагдах текст болон дүрийг (role) хоёуланг нь ашигладаг. Текст нь харагдах UI-тай шууд холбоотой тул class эсвэл бүтэц өөрчлөгдсөн ч ажилладаг. `exact: true` нь "Нэвтрэх" гэсэн үгийг агуулсан бусад товчтой андуурахаас сэргийлнэ. Playwright-ийн хүлээн зөвшөөрсөн, хамгийн тогтвортой арга. |
| 2 | `page.locator('form.auth-form button[type="submit"]')` | 80% | Бүтцэд тулгуурласан. Form-ын класс болон `type="submit"` хоёулаа одоогийн DOM-д байгаа. Гэвч товчны текст өөрчлөгдвөл эсвэл form-ын класс солигдвол эвдэрнэ. |
| 3 | `page.locator('button:has-text("Нэвтрэх")')` | 85% | Текстээр хайдаг тул ажиллана. Гэхдээ `has-text` нь substring тохирдог тул ирээдүйд "Нэвтрэх шинэчлэх" гэх мэт товч нэмэгдвэл андуурч болно. CSS-ийн хувьд role-селектороос доогуур чанартай. |
| 4 | `page.locator('button.btn-primary')` | 50% | Класс нэлээд ерөнхий. Хуудсанд өөр `btn-primary` товч байвал буруу товчийг дарна. Тиймээс найдвартай биш. |
| 5 | `page.locator('#loginBtn')` | 0% | Хуучин локатор. DOM-д ID байхгүй. |

Оноо нь эдгээр локаторын тогтвортой байдлын үнэлгээ бөгөөд тодорхой статистикт суурилаагүй болно.

## Сонголт

**Нэр дэвшигч №1 (`getByRole` + `exact: true`)** сонгож байна. Товчийг харагдах текстээр нь олдог тул UI-ийн бусад бүтцийн өөрчлөлтөд хамгийн бага мэдрэмтгий, мөн тестийг уншихад ойлгомжтой.

```js
// Нэвтрэх товчийг дарах (self-healing)
await page.getByRole('button', { name: 'Нэвтрэх', exact: true }).click();
```

Хэрэв `getByRole` ажиллахгүй бол (жишээ нь accessible name-ийг өөр болгосон бол) нөөц болгож `page.locator('form.auth-form button[type="submit"]')` ашиглаж болно.

## Нэмэлт зөвлөмж

- Тестэд `#loginBtn` гэсэн ID-г хамаарал болгож болохгүй. Dev багтай тохиролцож, тест-тэй холбоотой товчид `data-testid="login-submit"` гэх мэт тогтвортой attribute нэмүүлбэл хамгийн найдвартай болно.
- Email болон нууц үгийн талбарт `page.getByPlaceholder('И-мэйл хаяг')` болон `page.getByPlaceholder('Нууц үг')` ашиглаж болно.

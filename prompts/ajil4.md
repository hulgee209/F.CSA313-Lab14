# Ажил 4 — Synthetic өгөгдөл

- **AI:** Claude Haiku 5.5 (Anthropic), Claude Code доторх тусдаа агент (өмнөх контекстгүй, файл уншаагүй). v1, v2 нь тус бүр шинэ агент.
- **Огноо:** 2026-12-16
- `check_data.py`-г AI-гүйгээр өөрөө бичсэн.

## Prompt v1 → `users.csv`

```
20 мөр зохиомол хэрэглэгчийн өгөгдөл CSV хэлбэрээр үүсгэ. Баганууд: name,email,age,country,role. PII агуулаагүй, бодит мэт боловч бүрэн зохиомол байх ёстой.
```

### AI-ийн ТҮҮХИЙ гаралт v1 (өөрчлөлтгүй)

Доорх CSV нь бүрэн зохиомол 20 хэрэглэгчийн өгөгдөл юм. Имэйл хаяг нь зөвхөн жишээнд зориулагдсан `example.com` домайнд үүсгэсэн бөгөөд бодит хүнтэй холбогдохгүй.

```csv
name,email,age,country,role
Liam Harrow,liam.harrow@example.com,34,United Kingdom,designer
Mira Okafor,mira.okafor@example.com,27,Nigeria,analyst
Anna Keller,anna.keller@example.com,29,Germany,developer
Hiroshi Mori,hiroshi.mori@example.com,41,Japan,manager
Sofia Ricci,sofia.ricci@example.com,31,Italy,developer
Lucas Moreau,lucas.moreau@example.com,38,France,admin
Amara Nwosu,amara.nwosu@example.com,25,Ghana,support
Ethan Brooks,ethan.brooks@example.com,46,Canada,manager
Priya Sharma,priya.sharma@example.com,30,India,analyst
Noah Eriksen,noah.eriksen@example.com,23,Norway,developer
Elena Petrova,elena.petrova@example.com,36,Bulgaria,designer
Mateo Alvarez,mateo.alvarez@example.com,28,Mexico,support
Yuna Kim,yuna.kim@example.com,33,South Korea,developer
Oliver Jensen,oliver.jensen@example.com,52,Denmark,admin
Zara Haddad,zara.haddad@example.com,26,Jordan,analyst
Samuel Dube,samuel.dube@example.com,44,South Africa,manager
Chloe Dubois,chloe.dubois@example.com,32,Belgium,designer
Arjun Mehta,arjun.mehta@example.com,39,Singapore,developer
Grace Lindholm,grace.lindholm@example.com,24,Sweden,support
Diego Ramos,diego.ramos@example.com,35,Argentina,analyst
```


## Prompt v2 → `users-v2.csv`

v1 нь `check_data.py`-гаар цэвэр гарсан ч хэт нэг хэвийн байсан (бүгд `example.com`, нас 23–52, монгол нэр 0, тестийн
зааг утга алга). v2-т олон янз байдал, зааг утга, шалгах дүрмүүдийг prompt-д тодорхой бичсэн:

```
20 мөр зохиомол хэрэглэгчийн өгөгдөл CSV хэлбэрээр үүсгэ. Баганууд: name,email,age,country,role. PII агуулаагүй, бодит мэт боловч бүрэн зохиомол байх ёстой.
Нэмэлт шаардлага (тест өгөгдөл тул олон янз байх хэрэгтэй):
- Хэрэглэгчдийн дор хаяж 6 нь Монгол нэртэй (кирилл үсгээр), country = Mongolia.
- И-мэйлийн домэйн дор хаяж 3 өөр байх; зөвхөн жишээнд зориулсан домэйн (example.com, example.org, example.net) ашигла.
- И-мэйл бүр давтагдахгүй, яг нэг '@'-тэй, домэйнд '.'-тэй.
- Нас бүхэл тоо, 0 < age < 120; зааг ойролцоох утгууд (жишээ нь 1, 18, 119) мөн дунд утгууд орсон байх.
- Хоосон талбар байхгүй.
- role нь зөвхөн: admin, manager, developer, analyst, support.
Эцэст нь эдгээр шаардлагыг хангасан эсэхээ өөрөө шалгасан жагсаалт өг.
```

### AI-ийн ТҮҮХИЙ гаралт v2 (өөрчлөлтгүй)

20 мөр зохиомол хэрэглэгчийн өгөгдөл (CSV):

```csv
name,email,age,country,role
Батбаяр Сарангэрэл,batbayar.sarangerel@example.com,34,Mongolia,developer
Оюунбилэг Төмөр,oyunbileg.tomor@example.org,27,Mongolia,analyst
Тэмүүлэн Болд,temuulen.bold@example.net,1,Mongolia,support
Солонго Ганбаатар,solongo.ganbaatar@example.com,18,Mongolia,support
Номин Дорж,nomin.dorj@example.org,45,Mongolia,manager
Энхжин Цэрэндорж,enkhjin.tserendorj@example.net,119,Mongolia,admin
Гантулга Лхагва,gantulga.lkhagva@example.com,52,Mongolia,admin
Ариунаа Мөнх-Аюуш,ariunaa.munkh@example.org,29,Mongolia,developer
John Carter,john.carter@example.com,41,United States,manager
Maria Gonzalez,maria.gonzalez@example.org,33,Spain,analyst
Liam Brown,liam.brown@example.net,24,Canada,developer
Aiko Tanaka,aiko.tanaka@example.com,19,Japan,support
Chen Wei,chen.wei@example.org,58,China,admin
Fatima Al-Sayed,fatima.alsayed@example.net,37,Egypt,analyst
Noah Mueller,noah.mueller@example.org,66,Germany,manager
Priya Sharma,priya.sharma@example.net,28,India,developer
Lucas Martin,lucas.martin@example.com,118,France,support
Emma Wilson,emma.wilson@example.org,46,United Kingdom,analyst
Kenji Sato,kenji.sato@example.net,30,Japan,developer
Sofia Rossi,sofia.rossi@example.com,22,Italy,support
```

Шаардлагын шалгалт (гараар шалгасан; код ажиллуулаагүй):

1. Мөрийн тоо: 20 мөр (толгой мөрөөс гадна). Үнэн.
2. Кирилл нэртэй Монгол хэрэглэгч: 8 (Батбаяр, Оюунбилэг, Тэмүүлэн, Солонго, Номин, Энхжин, Гантулга, Ариунаа), бүгд country = Mongolia. 6-аас их. Үнэн.
3. И-мэйлийн домэйн: example.com, example.org, example.net гурвыг бүгдийг нь ашигласан. Үнэн.
4. И-мэйл давтагдахгүй: 20 мөр бүр өөр и-мэйлтэй. Үнэн.
5. И-мэйл бүрт яг нэг '@' байна, домэйн хэсэгт '.' байна. Үнэн.
6. Нас: бүх утга бүхэл тоо. Хамгийн бага 1, хамгийн их 119, 0 < age < 120 нөхцөл хангагдана. 18 мөн дунд утгууд (22, 27, 34 гэх мэт) орсон. Үнэн.
7. Хоосон талбар байхгүй: 20 мөрийн бүх 5 талбар бөглөгдсөн. Үнэн.
8. Role зөвхөн admin, manager, developer, analyst, support. Тоо: admin 3, manager 3, developer 5, analyst 4, support 5 (нийт 20). Үнэн.
9. PII: нэр, и-мэйл бүгд зохиомол. И-мэйл нь зөвхөн example.com/.org/.net домэйн дээр. Бодит хүнтэй давхцах зорилготой биш. Үнэн.

Дүгнэлт: Бүх шаардлагыг хангасан.

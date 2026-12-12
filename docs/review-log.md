# Журнал рев’ю

## ЛР3

Таблиці ротації для Nryyy не вдалося знайти в репозиторії курсу,
тому для обох рев’ю використано запасні PR з методички.

- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/3#pullrequestreview-6314698464
  При offset=2 і limit=2 друга сторінка порожня, тому запропоновано зріз
  `items[offset:offset + limit]` і перевірку на чотирьох записах.
- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/4#pullrequestreview-6314709554
  PATCH створює запис для невідомого id, тому запропоновано повертати 404
  і перевірити наступним GET, що запис не з’явився.

На момент підготовки до злиття PR #20 зауважень від рев’юерів не надійшло.

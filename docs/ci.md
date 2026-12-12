# Пайплайн CI

## CI не запускався на pull request

У початковому `ci.yml` подія `push` стосувалася лише `main`.
Для [першого коміту PR #22](https://github.com/Nryyy/engineering-culture-2026-kn42-soboliuk/commit/a61ee86e375ce2d5109f0846d282a9f78460b2b6)
на подію відкриття PR відреагувала лише [перевірка курсу](https://github.com/Nryyy/engineering-culture-2026-kn42-soboliuk/actions/runs/49012982008).
Серед перевірок не було `lint`, `test` і `build`.

До секції `on` додано `pull_request:`. Запуск після push у `main` збережено.

## lint не знаходив файлів залежностей

У [контрольному запуску](https://github.com/Nryyy/engineering-culture-2026-kn42-soboliuk/actions/runs/49013117029/job/150756885432)
крок «Поставити Python» завершився з повідомленням
`No file in … matched to [**/requirements.txt or **/pyproject.toml]`.
Для кешування pip потрібен файл залежностей. Кожен job отримує окреме
робоче середовище, а в `lint` код репозиторію не завантажувався.

Першим кроком `lint` додано `uses: actions/checkout@v7` перед налаштуванням Python.

## test показував успіх після падіння pytest

Для перевірки в тесті запиту відсутнього бронювання очікуваний статус
тимчасово змінено з 404 на 200. У [журналі test](https://github.com/Nryyy/engineering-culture-2026-kn42-soboliuk/actions/runs/49013117029/job/150756885574)
видно `assert 404 == 200`, `1 failed, 53 passed` і `make: *** [Makefile:32: test] Error 1`.
Попри це, `test` отримав статус успіху, а [build](https://github.com/Nryyy/engineering-culture-2026-kn42-soboliuk/actions/runs/49013117029/job/150756885667)
зупинився на тестах зі звітом покриття.

Причиною був параметр `continue-on-error: true` у кроці `make test`.
Його видалено, а в тесті відновлено очікуваний статус 404.

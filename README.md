# KONTAKTS Arduino UNO

**Новая русскоязычная инженерная база знаний об Arduino UNO: от первых опытов до воспроизводимого R&D.**

[Форум Arduino UNO на KONTAKTS](http://kontakts.ru/forumdisplay.php/191) · GitHub-код и документация · YouTube-демонстрации · архивируемые релизы Zenodo

## Зачем этот проект

Arduino UNO R3 действительно относится к старому поколению микроконтроллерных плат, но остаётся удобной эталонной 8-битной лабораторией: простая архитектура, огромная база модулей, понятный форм-фактор, дешёвые совместимые платы и возможность исследовать систему от электрического сигнала до машинного кода.

Задача проекта — не повторять старые уроки, а заново выстроить проверяемую экосистему:

- рассказывать об оригинальных и совместимых UNO-платах, особенно китайских исполнениях;
- проверять реальные отличия: микроконтроллер, USB-UART, стабилизатор, кварц/резонатор, загрузчик, питание и качество монтажа;
- создавать и сопровождать код в Arduino IDE, Arduino CLI, PlatformIO и других средах;
- документировать шилды, модули, датчики и интерфейсы;
- доводить прототипы до законченных устройств;
- публиковать измерения, отрицательные результаты и исследовательские пакеты;
- связывать GitHub, статьи KONTAKTS, форумные обсуждения, YouTube и Zenodo единым идентификатором материала.

## Роли площадок

| Площадка | Каноническая роль |
|---|---|
| **GitHub** | исходный код, схемы, данные, версии, проверки, задачи и релизы |
| **KONTAKTS** | индексируемые русские статьи, долговременные страницы проектов и форумные обсуждения |
| **YouTube** | демонстрации, испытания, сравнения плат и пошаговые сборки |
| **Zenodo** | неизменяемые версии ПО, наборов данных, методик и научно-технических статей с DOI |

## Основные разделы

- [`docs/hardware/`](docs/hardware/) — платы UNO, совместимые исполнения, шилды, модули и датчики.
- [`docs/software/`](docs/software/) — IDE, CLI, toolchain, библиотеки, тестирование и автоматическая сборка.
- [`projects/`](projects/) — законченные проекты с BOM, схемой, кодом, испытаниями и материалами публикации.
- [`research/`](research/) — воспроизводимые эксперименты, данные и будущие Zenodo-пакеты.
- [`content/`](content/) — единый каталог материалов и связи между площадками.
- [`docs/legacy/`](docs/legacy/) — карта прежнего раздела форума №191 без автоматического признания старых материалов актуальными.

## Воспроизводимые примеры

[`projects/001-blink-baseline`](projects/001-blink-baseline/) — не просто Blink, а базовая проверка платы, загрузки, последовательного порта и неблокирующего таймера. Один и тот же проект представлен для Arduino IDE/CLI и PlatformIO.

[`projects/002-gui-blink`](projects/002-gui-blink/) — Windows GUI для управления встроенным светодиодом Arduino UNO через USB/Serial: включение, выключение, регулируемое мигание, журнал обмена и проверяемый текстовый протокол. Статус: `BENCH-TESTED`.

[`projects/003-gui-lcd1602`](projects/003-gui-lcd1602/) — Windows GUI для LCD1602 I2C: две строки по 16 символов, управление подсветкой, редактор восьми пользовательских символов 5×8 и расширяемая библиотека значков. Используется `markub3327/LiquidCrystal_I2C` 2.0.0. Статус: `BENCH-TESTED`.

## Видеокурс AVR

Смежный курс KONTAKTS: ISP и USBasp, анализ памяти и загрузчика, сборка на C и инструменты AVR. Практика курса использует в том числе Nano с ATmega328PB. Для UNO R3 с ATmega328P проверяйте распиновку, профиль платы и загрузчик; **не записывайте прошивки и настройки fuse-битов из опытов с ATmega328PB без проверки совместимости**.

[Основные материалы курса в Arduino-Nano](https://github.com/AIDevelopersMonster/Arduino-Nano#видеокурс-avr) · [Плейлист AVR на YouTube](https://www.youtube.com/playlist?list=PLVoFIRfTAAI7YuGq114TGkFuOenAWNWje).

### Лабораторные работы AVR-01–AVR-08

1. [AVR-01: USBasp, переход с libusbK на WinUSB через Zadig](https://www.youtube.com/watch?v=MNa_KX2bzEg) · 21:55.
2. [AVR-02: AVRDUDESS 2.20, чтение Flash, EEPROM, fuse- и lock-битов](https://www.youtube.com/watch?v=i0PSwz7ZnX0) · 47:03.
3. [AVR-03: AVRDUDE 8.3 и PowerShell, резервное копирование, клонирование и восстановление](https://www.youtube.com/watch?v=yFdz_7flXsU) · 48:26.
4. [AVR-04, часть 1: USBasp, Arduino IDE и MiniCore, прошивка ATmega328PB без загрузчика](https://www.youtube.com/watch?v=Z-waO6E8NfI) · 43:01.
5. [AVR-04, часть 2: Urboot на ATmega328PB, прошивка через UART и дизассемблирование](https://www.youtube.com/watch?v=WS_L8BGiF-M) · 39:44.
6. [AVR-05: Microchip Studio и Urboot, ATmega328PB на чистом C без Arduino IDE](https://www.youtube.com/watch?v=YSSrnBgUr5w) · 21:40.
7. [AVR-06: Microchip Studio и USBasp, автоматическое объединение приложения с Urboot](https://www.youtube.com/watch?v=koptu6LSJqk) · 12:10.
8. [AVR-07: AVR GNU Toolchain 4.0.0, установка GCC 15.1.0 и первая компиляция](https://www.youtube.com/watch?v=aU1K_TE_uRo) · 12:39.
9. [AVR-08: MPLAB for VS Code, OpenAI Codex и AVR GNU Toolchain](https://www.youtube.com/watch?v=GC1nk4ypmdc) · 44:07.

### Лекции по AVR

- [ISP: как на самом деле программируется микроконтроллер](https://www.youtube.com/watch?v=kAfE_9nGTjk) · 25:05. Вводная лекция перед AVR-01.
- [AVR GNU Toolchain 4.0.0: разработка без привязки к IDE](https://www.youtube.com/watch?v=ku94obj75CE) · 27:16. Теория перед лабораторной AVR-07.

## Статусы материалов

Каждая статья и разработка должна явно указывать статус:

- `DRAFT` — черновик;
- `BENCH-TESTED` — проверено на стенде, но ещё не воспроизведено независимо;
- `REPRODUCED` — результат повторён на другой плате или другим участником;
- `RELEASED` — зафиксированный релиз;
- `ARCHIVED` — релиз сохранён в Zenodo;
- `LEGACY-UNREVIEWED` — старый материал, ещё не прошедший повторную проверку.

## Как начать

1. Прочитать [`docs/strategy/ecosystem.md`](docs/strategy/ecosystem.md).
2. Выбрать тему в [`BACKLOG.md`](BACKLOG.md).
3. Создать карточку материала по шаблону [`docs/editorial/article-template.md`](docs/editorial/article-template.md).
4. Добавить или обновить запись в [`content/catalog.json`](content/catalog.json).
5. Проверить репозиторий командой `python tools/validate_repo.py`.
6. Открыть issue или pull request.

## Лицензирование

Решение о лицензиях ещё должно быть утверждено владельцем проекта. До этого момента материалы нельзя считать автоматически переданными под свободной лицензией. Рекомендованная модель описана в [`LICENSES/README.md`](LICENSES/README.md).

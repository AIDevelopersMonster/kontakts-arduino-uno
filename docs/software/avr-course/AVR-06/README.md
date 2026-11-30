# AVR-06 — Microchip Studio, USBasp и автоматическое объединение Urboot

Практический курс программирования AVR | Рабочая редакция 0.1 | 30.11.2026

## 1. Цель и итог

Подключить USBasp к Microchip Studio, заменить старый загрузчик на проверенный Urboot без Arduino IDE, сформировать полный образ Flash из двух независимых HEX и разработать внешний инструмент AVR_ISP_Urboot.py v0.1. Лабораторная выполнена на ATmega328PB. Подтверждены автоматическая ISP-запись и последующая связь через UART; отдельно визуальное мигание после последней автоматической записи не зафиксировано.

## 2. Стенд и исходное состояние

Microchip Studio 7.0.2594, AVR-GCC 5.4.0, ATmega_DFP 2.4.522, AVRDUDE 8.3, USBasp-clone, MiniCore 3.1.3, Python 3 (стандартная библиотека), Windows/PowerShell. MCU ATmega328PB, сигнатура 1E 95 16. UART COM3, 115200 бод. PB5 — светодиод; F_CPU 16 МГц принято по конфигурации, независимое измерение частоты не проводилось.

Исходная плата: LFUSE FF, HFUSE DA, EFUSE FD, LOCK CF. USBasp обнаружил её командой avrdude -c usbasp-clone -p m328pb -P usb -n -v. Программа Blink работала по сообщению пользователя. Считаны Flash 32768 байт (6,74 с), EEPROM 1024 байта (0,40 с), три fuse, lock, signature. Папка Desktop\DUMP\AVR-06\20261130-071652. SHA256.csv сформирован. Отдельная полная верификация исходной Flash перед первым стиранием в предоставленном журнале не подтверждена.

Карта старой верхней области Flash: 0x7800–0x7DFF — FF; страницы 0x7E00, 0x7E80, 0x7F00, 0x7F80 содержат соответственно 127, 127, 128, 114 байт, отличных от FF. Последние байты 04 04. Предположительно старый Optiboot-подобный загрузчик, точный тип не установлен. Отдельно сохранять его не стали; полный исходный образ сохранён локально.

## 3. Диагностика USBasp в Microchip Studio

Tools → External Tools → Add. Title: USBasp - ATmega328PB (Detect). Command: абсолютный путь к %USERPROFILE%\Tools\AVRDUDE\8.3\avrdude.exe. Arguments: -c usbasp-clone -p m328pb -P usb -n -v. Initial directory: $(TargetDir). Use Output window и Prompt for arguments включены. Получена сигнатура 1E 95 16 из IDE. Это только диагностика: нет операции flash:w и -n запрещает обычную запись. Старая программа поэтому не изменилась.

## 4. Установка Urboot через ISP

Использован файл MiniCore 3.1.3: %LOCALAPPDATA%\Arduino15\packages\MiniCore\hardware\avr\3.1.3\bootloaders\urboot\atmega328pb\watchdog_1_s\autobaud\uart0_rxd0_txd1\led+b5\urboot_atmega328pb_pr_ee_ce.hex. Это сторонний загрузчик Urboot из MiniCore, а не загрузчик, написанный нами.

Перед Chip Erase установили HFUSE D7 (EESAVE запрограммирован, BOOTRST не запрограммирован). Затем выполнили команды записи, меняющие устройство: 

avrdude -c usbasp-clone -p m328pb -P usb -U hfuse:w:0xd7:m

avrdude -c usbasp-clone -p m328pb -P usb -e -U lfuse:w:0xff:m -U hfuse:w:0xd7:m -U efuse:w:0xf5:m -U "flash:w:${boot}:i"

Здесь $boot — абсолютный путь к указанному HEX. Эти команды стирают прежнюю Flash; не повторять на другой плате без резервирования и проверки конфигурации.

Fuse FF D7 F5 записаны и проверены. Urboot 384 байта записан (0,13 с), проверен (0,08 с). Старая программа и загрузчик заменены. После отключения USBasp и подключения USB обнаружен COM3; avrdude -c urclock -p m328pb -P COM3 -b 115200 -n -v вернул сигнатуру 1E 95 16.

## 5. UART-загрузка из IDE и проверка EEPROM

Проект AVR05_Blink, чистый C, -Os, 252 байта. Изменяли задержки Blink. Tools → External Tools → Serial Upload - Urboot; Command — avrdude.exe; Arguments: -c urclock -p m328pb -P COM3 -b 115200 -D -xnometadata -v -U "flash:w:$(TargetDir)$(TargetName).hex:i". Initial directory $(TargetDir), Use Output window и Prompt for arguments включены. Записано и проверено 384 байта (0,04 с запись и 0,04 с чтение).

Независимая проверка через USBasp: avrdude -c usbasp-clone -p m328pb -P usb -n -U "flash:v:${boot}:i" -U "eeprom:v:${backup}\eeprom.bin:r". Urboot 384 байта совпал; EEPROM 1024 байта совпала с резервной копией. Это подтверждает сохранность EEPROM в данном эксперименте.

## 6. Реконструкция полного образа Flash

Считан эталон combined.bin, 32768 байт, SHA256 CE543867764B422D118592D3EE42ED4DC3F24516E952A8A74D1E69F083C6421F. RESET 3F CF 75 72; 0x0064: 0C 94 5A 00 (JMP к 0x00B4); начало Urboot 0x7E80. Область загрузчика 0x7E80–0x7FFF (384 байта).

Из исходных HEX получили application.bin (252 байта), urboot.bin (384 байта). Новый массив 32768 байт заполнен FF; приложение размещено от 0x0000, Urboot от 0x7E80. Исходный RESET 0C 94 5A 00 перенесён в SPM_READY по 0x64, RESET заменён на 3F CF 75 72 (RJMP к 0x7E80 и маркер ur). Исходный SPM_READY 0C 94 64 00 в этом Blink указывает на обработчик по умолчанию. generated.bin сформирован без использования combined.bin как входа; SHA256 обоих совпали полностью. Результат относится к конкретному приложению и конфигурации.

Изменили только задержки и собрали новый HEX (252 байта), SHA256 56B5A4023663EB6EAB1A8ED6CEC4A20A81CF954E7B995B187A64079360366038. generated_new.bin: SHA256 7209D4C5C976AA432329B31224C44C0687685B7400B8204A579145FB532642BC. Сравнение Urboot changes: 0. Ручная ISP-запись полного образа с -e -A; пользователь подтвердил работу и появление COM3. Сам по себе COM3 подтверждает USB-UART, не работу загрузчика.

## 7. Собственный инструмент AVR_ISP_Urboot.py, версия 0.1

Скрипт сохранён без изменений. SHA256 доступной копии: 1C0E2D22EC9BB1055EFCB02B551D617EC86A003383666555F34A447F8BCD277A. Не требует сторонних Python-библиотек; рекомендуется Python 3.10+. Два HEX разбираются с проверкой контрольных сумм, EOF, адресов, дублей и непересечения. Проверяются размер и первые 32 байта ожидаемого Urboot, таблица векторов, исходные JMP и распознаваемый общий обработчик SPM_READY. Затем формируется образ с FF, переносом RESET и маркером. Это ограниченный эвристический контроль, не доказательство корректности произвольного приложения и не криптографическая аутентификация загрузчика.

Без --program формируется только образ, manifest.json и SHA256. При --program через AVRDUDE считываются исходные Flash, EEPROM, fuse, lock, signature; проверяются длины, FF D7 F5 FF, 1E 95 16 и побайтовое совпадение имеющегося Urboot с выбранным файлом. Сохраняются before_*.bin и before_sha256.json. Затем Chip Erase и запись полного образа; fuse не записываются. После записи читаются after_*.bin, сравниваются все 32768 байт Flash, 1024 байта EEPROM и конфигурация. При ошибке файлы остаются; автоматического отката нет. Не отключать питание и не менять плату между проверкой и записью.

Использование: python -u AVR_ISP_Urboot.py --app-hex "путь\приложение.hex". Дополнительные параметры --boot-hex, --avrdude, --output-root. Параметр --program явно разрешает стирание и запись. Скрипт не устанавливает отсутствующий/другой Urboot, не исправляет fuse, не компилирует приложение, не открывает UART. Он не проверяет свежесть сборки; обязательно F7 и Build succeeded перед запуском.

## 8. Интеграция внешнего программатора

Скопировать скрипт в %USERPROFILE%\Tools\AVR-ISP\AVR_ISP_Urboot.py. Узнать абсолютный путь Python: (Get-Command python.exe).Source. Tools → External Tools → Add; Title: USBasp Upload + Urboot; Command: найденный python.exe; Arguments: -u "C:\Users\74095\Tools\AVR-ISP\AVR_ISP_Urboot.py" --app-hex "$(TargetDir)$(TargetName).hex" --program; Initial directory: $(TargetDir); Use Output window и Prompt for arguments включены. Для другой учётной записи изменить путь. Первый запуск без --program. USBasp и UART используются по очереди; исключить конфликт питания.

Три пункта меню: USBasp Detect (только диагностика), Serial Upload - Urboot (UART, обновление приложения), USBasp Upload + Urboot (полный образ, Chip Erase с повторной записью Urboot). Не путать с обычным flash:w только приложения: он может стереть загрузчик.

## 9. Аппаратное испытание и контрольная точка

Подготовка без записи: каталог ISP-UPLOAD\20261130-081348-4abfc6c6; 252 байта приложения, 384 байта Urboot, 32768 байт Flash; SHA256 7209D4C5C976AA432329B31224C44C0687685B7400B8204A579145FB532642BC совпал с ручной реконструкцией. PREPARE ONLY: no programmer contacted; no device modified.

Автоматическая запись из External Tools: каталог ISP-UPLOAD\20261130-081724-c7ba7780; Flash SHA256 CC614222ED560EDFF8DB2D9B6CA5052FF53566C67AA0EF54FA6473260204A4EE; EEPROM SHA256 5F4ECDB7B71C3E403983FE405CDDCDC2F2576B655FDB3E80D94A6F7C32E58BC2. Журнал: Verified all 32768 Flash bytes, all 1024 EEPROM bytes and configuration. Urboot bytes match. Затем после подключения UART команда urclock -n -v установила связь, сигнатура 1E 95 16. Функциональное мигание именно после этой записи отдельно не зафиксировано.

## 10. Архив и ограничения

Исходный Python-файл сохранён отдельно. Факты извлечены из диалога 30.11.2026. Оригинальные Flash/EEPROM/HEX и журналы before/after находятся на стенде и не приложены к текущему архиву; не реконструировать бинарные файлы по хэшам. Скрипт испытан на одной конфигурации; другие платы, варианты Urboot, повреждённая запись, смена устройства между вызовами и потеря питания отдельно не испытаны. Номер версии 0.1 относится к архиву неизменённого файла. AVR-06 — заключительная работа завершённой серии USBasp. Другие темы Arduino/AVR не являются её продолжением.

Источники и зависимости: Microchip Studio https://www.microchip.com/en-us/tools-resources/develop/microchip-studio; AVRDUDE https://github.com/avrdudes/avrdude; MiniCore https://github.com/MCUdude/MiniCore; Urboot https://github.com/stefanrueger/urboot.

## Файлы

- [Испытанный AVR_ISP_Urboot.py v0.1](AVR_ISP_Urboot.py)
- [Результаты испытаний](results.md)
- [Инструкция программатора](uploader.md)

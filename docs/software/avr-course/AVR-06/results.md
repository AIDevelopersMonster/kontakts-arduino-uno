# AVR-06 — результаты стенда, 30.11.2026

Выписка из диалога; не оригинальный файл журнала.

| Проверка | Результат |
|---|---|
| Сигнатура ISP/UART | 1E 95 16 |
| Flash / EEPROM | 32768 / 1024 байта |
| Fuse исходные | FF DA FD, lock CF |
| Fuse целевые | FF D7 F5, lock FF |
| Установка Urboot | 384 bytes verified, запись 0.13 s, чтение 0.08 s |
| EEPROM после установки | 1024 bytes verified |
| UART из IDE | 252 bytes input, 384 bytes verified, 0.04 s + 0.04 s |
| Реконструкция полного образа | SHA256 совпал |
| Ручное обновление ISP | Urboot changes: 0; пользователь подтвердил работу |
| Автоматическая подготовка | SHA256 совпал с ручной реконструкцией |
| Автоматическая ISP-запись | Verified all 32768 Flash bytes, all 1024 EEPROM bytes and configuration |
| UART после автоматической записи | Device signature = 1E 95 16 |

SHA256:
- combined.bin = generated.bin: CE543867764B422D118592D3EE42ED4DC3F24516E952A8A74D1E69F083C6421F
- изменённый HEX: 56B5A4023663EB6EAB1A8ED6CEC4A20A81CF954E7B995B187A64079360366038
- generated_new.bin = результат prepare-only: 7209D4C5C976AA432329B31224C44C0687685B7400B8204A579145FB532642BC
- Flash после автоматической записи: CC614222ED560EDFF8DB2D9B6CA5052FF53566C67AA0EF54FA6473260204A4EE
- EEPROM: 5F4ECDB7B71C3E403983FE405CDDCDC2F2576B655FDB3E80D94A6F7C32E58BC2
- AVR_ISP_Urboot.py: 1C0E2D22EC9BB1055EFCB02B551D617EC86A003383666555F34A447F8BCD277A

Физическое мигание после последней автоматической записи не зафиксировано отдельно. Полные оригинальные бинарные файлы и журналы остаются на ПК стенда.

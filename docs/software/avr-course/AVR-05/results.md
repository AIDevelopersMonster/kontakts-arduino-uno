# AVR-05 — выписка из фактического журнала (30.11.2026)

Не оригинальный файл лога; значения переписаны из диалога.

```text
Build succeeded.
-Og: text=264 data=0 bss=0
-Os: text=252 data=0 bss=0
Device signature = 1E 95 16 (ATmega328PB)
Reading 252 bytes for flash from input file AVR05_Blink.hex
Writing 384 bytes to flash
Writing ... 100% 0.05 s
Reading ... 100% 0.04 s
384 bytes of flash verified
Expected: 252 bytes
Actual:   384 bytes
0x0000: expected=0C actual=3F
0x0001: expected=94 actual=CF
0x0002: expected=5A actual=75
0x0003: expected=00 actual=72
0x0066: expected=64 actual=5A
Compared: 132 bytes
Different: 0
Identical: 132
```

SHA256 исходного HEX: `5B65086B3B99FFDD87489A24F97B87001028BD3263719D0A3AA4A0F7930F2276`

SHA256 реконструкции и считанного префикса (оба 252 байта): `AB71872D622CBB80D93E679363C8B5FA50128F094E5381D6FD2C379718600DB8`

External Tools: пользователь подтвердил загрузку и изменение времени мигания; отдельный лог AVRDUDE из IDE не предоставлен. Новые значения задержки не зафиксированы. 

# AVR_ISP_Urboot.py v0.1 — внешний инструмент Microchip Studio

Статус: BENCH-TESTED на ATmega328PB с MiniCore 3.1.3, Urboot 384 байта, FF D7 F5 FF, USBasp-clone и AVRDUDE 8.3. Не универсальный программатор. Сам Urboot — сторонняя разработка, не входит в этот пакет.

## Подготовка (без обращения к плате)

Python 3.10+; стандартная библиотека. Нужны свежий не модифицированный HEX приложения и проверенный HEX загрузчика. По умолчанию путь загрузчика берётся из LOCALAPPDATA/Arduino15/packages/MiniCore/hardware/avr/3.1.3/bootloaders/urboot/atmega328pb/watchdog_1_s/autobaud/uart0_rxd0_txd1/led+b5/urboot_atmega328pb_pr_ee_ce.hex.

```powershell
python -u AVR_ISP_Urboot.py --app-hex "C:\path\app.hex"
```

Параметры --boot-hex, --avrdude, --output-root задают альтернативные пути. Результат: combined.bin и manifest.json в уникальной папке.

## Запись (стирает Flash и повторно записывает Urboot)

Только после проверки совместимости, успешной свежей сборки, правильной платы и стабильного питания. Исключить два источника питания. Не менять устройство между вызовами AVRDUDE.

```powershell
python -u AVR_ISP_Urboot.py --app-hex "C:\path\app.hex" --program
```

До записи сохраняются before_*.bin; fuse, lock, signature и существующий Urboot должны совпасть. После записи сравниваются все Flash, EEPROM и конфигурация. Автоматического восстановления при аварии нет. Скрипт не меняет fuse и не устанавливает Urboot на неподготовленную плату. Проверка HEX/векторов ограниченная; не является гарантией работы произвольной программы.

## External Tools

Title: USBasp Upload + Urboot. Command: полный путь к python.exe. Arguments:
```text
-u "C:\path\AVR_ISP_Urboot.py" --app-hex "$(TargetDir)$(TargetName).hex" --program
```
Initial directory: $(TargetDir). Use Output window и Prompt for arguments включить. Сначала F7 и Build succeeded; первый запуск без --program. После записи отключить USBasp, подключить UART и проверить связь (порт уточнить):
```powershell
avrdude -c urclock -p m328pb -P COM3 -b 115200 -n -v
```

## Версия

0.1 — точная сохранённая копия скрипта из лабораторной, без изменений после теста. SHA256 1C0E2D22EC9BB1055EFCB02B551D617EC86A003383666555F34A447F8BCD277A. Лицензия проекта пока не утверждена; отдельная лицензия не назначалась.

#!/usr/bin/env python3
"""AVR-06: guarded ISP uploader for the tested ATmega328PB/MiniCore Urboot setup.

No third-party Python packages. Without --program, only creates an image.
This is deliberately NOT a generic AVR bootloader or arbitrary HEX merger.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import uuid
from datetime import datetime
from pathlib import Path

FLASH_SIZE = 0x8000
BOOT_START = 0x7E80
SPM_VECTOR = 0x64
RESET_PATCH = bytes.fromhex('3F CF 75 72')
BOOT_PREFIX = bytes.fromhex(
    '11 24 24 B6 14 BE 80 E0 79 D0 21 FE EB C0 8E E0 '
    '75 D0 E0 EC F0 E0 AF E7 BF EF 48 99 FE CF 90 96'
)
FUSES = {'lfuse': b'\xff', 'hfuse': b'\xd7', 'efuse': b'\xf5', 'lock': b'\xff', 'signature': bytes.fromhex('1E 95 16')}
BOOT_REL = Path('Arduino15/packages/MiniCore/hardware/avr/3.1.3/bootloaders/urboot/atmega328pb/watchdog_1_s/autobaud/uart0_rxd0_txd1/led+b5/urboot_atmega328pb_pr_ee_ce.hex')


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def read_hex(path: Path, lower: int, upper: int) -> dict[int, int]:
    """Read Intel HEX with checksums and absolute byte-address limits."""
    data: dict[int, int] = {}
    base = 0
    eof = False
    for n, raw in enumerate(path.read_text(encoding='ascii').splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        def fail(msg: str) -> None:
            raise ValueError(f'{path.name}:{n}: {msg}')
        if eof:
            fail('record after EOF')
        if not line.startswith(':'):
            fail('not an Intel HEX record')
        try:
            record = bytes.fromhex(line[1:])
        except ValueError:
            fail('invalid hex digits')
        if len(record) < 5 or len(record) != record[0] + 5 or sum(record) & 255:
            fail('invalid length or checksum')
        count, addr, typ = record[0], int.from_bytes(record[1:3], 'big'), record[3]
        payload = record[4:-1]
        if typ == 0:
            if addr + count > 0x10000:
                fail('record crosses a 64-KiB boundary')
            for i, b in enumerate(payload):
                at = base + addr + i
                if not lower <= at < upper:
                    fail(f'address 0x{at:X} outside allowed range')
                if at in data:
                    fail(f'duplicate address 0x{at:X}')
                data[at] = b
        elif typ == 1:
            if count or addr:
                fail('invalid EOF')
            eof = True
        elif typ in (2, 4):
            if count != 2 or addr:
                fail('invalid extended address')
            base = int.from_bytes(payload, 'big') << (4 if typ == 2 else 16)
        elif typ in (3, 5):
            if count != 4 or addr:
                fail('invalid start address record')
            # AVR starts from RESET; these optional records do not enter Flash.
        else:
            fail(f'unsupported record type {typ}')
    if not eof or not data:
        raise ValueError(f'{path.name}: missing EOF or data')
    return data


def bytes_at(data: dict[int, int], start: int, count: int) -> bytes:
    try:
        return bytes(data[a] for a in range(start, start + count))
    except KeyError as exc:
        raise ValueError(f'missing explicit byte at 0x{exc.args[0]:04X}') from exc


def jmp_target(vector: bytes) -> int:
    # On this 32-KiB part the upper bits of a normal absolute JMP are zero.
    if len(vector) != 4 or vector[:2] != b'\x0c\x94':
        raise ValueError('expected an unpatched 4-byte AVR JMP vector')
    return 2 * int.from_bytes(vector[2:4], 'little')


def merge(app_hex: Path, boot_hex: Path) -> tuple[bytes, dict]:
    app = read_hex(app_hex, 0, BOOT_START)
    boot = read_hex(boot_hex, BOOT_START, FLASH_SIZE)
    # Check the exact address range and prefix observed on the laboratory board.
    if len(boot) != FLASH_SIZE - BOOT_START or bytes_at(boot, BOOT_START, len(BOOT_PREFIX)) != BOOT_PREFIX:
        raise ValueError('unsupported Urboot image: expected the tested 384-byte MiniCore bootloader')
    # Require a conventional, complete vector table and an unused SPM_READY.
    bytes_at(app, 0, SPM_VECTOR + 4)
    reset = bytes_at(app, 0, 4)
    reset_target = jmp_target(reset)
    spm_target = jmp_target(bytes_at(app, SPM_VECTOR, 4))
    for at in (reset_target, spm_target):
        if not SPM_VECTOR + 4 <= at < BOOT_START - 1:
            raise ValueError(f'vector target outside application: 0x{at:04X}')
        bytes_at(app, at, 2)
    # Conservative default-handler test: JMP 0 or RJMP 0. Never silently
    # overwrite an application ISR in the vector used by Urboot.
    handler = bytes_at(app, spm_target, 2)
    is_default = False
    if handler == b'\x0c\x94':
        is_default = bytes_at(app, spm_target, 4) == b'\x0c\x94\x00\x00'
    else:
        op = int.from_bytes(handler, 'little')
        if op & 0xF000 == 0xC000:
            delta = op & 0x0FFF
            if delta & 0x0800:
                delta -= 0x1000
            is_default = (spm_target + 2 + 2 * delta) % FLASH_SIZE == 0
    # Also require a second vector sharing that default handler, as in avr-libc.
    shared = any(bytes_at(app, v, 4) == bytes_at(app, SPM_VECTOR, 4)
                 for v in range(4, SPM_VECTOR, 4))
    if not is_default or not shared or spm_target == reset_target:
        raise ValueError('SPM_READY is not a recognised shared default ISR; refusing to patch')
    image = bytearray(b'\xff' * FLASH_SIZE)
    for at, b in app.items():
        image[at] = b
    for at, b in boot.items():
        image[at] = b
    image[SPM_VECTOR:SPM_VECTOR + 4] = reset
    image[:4] = RESET_PATCH
    info = {
        'application_hex': str(app_hex), 'application_sha256': sha(app_hex.read_bytes()),
        'application_data_bytes': len(app), 'application_end_exclusive': max(app) + 1,
        'boot_hex': str(boot_hex), 'boot_hex_sha256': sha(boot_hex.read_bytes()),
        'boot_binary_sha256': sha(image[BOOT_START:]), 'boot_start': '0x7E80',
        'original_reset': reset.hex(' ').upper(), 'reset_target_byte_address': f'0x{reset_target:04X}',
        'original_spm_target': f'0x{spm_target:04X}', 'new_reset': RESET_PATCH.hex(' ').upper(),
        'flash_size': len(image), 'image_sha256': sha(image),
    }
    return bytes(image), info


def run_avrdude(exe: Path, *args: str) -> None:
    cmd = [str(exe), '-c', 'usbasp-clone', '-p', 'm328pb', '-P', 'usb', *args]
    print('\n' + subprocess.list2cmdline(cmd), flush=True)
    subprocess.run(cmd, check=True)


def read_spec(memory: str, path: Path) -> list[str]:
    return ['-U', f'{memory}:r:{path}:r']


def upload(exe: Path, folder: Path, image: bytes, image_path: Path) -> None:
    if not exe.is_file():
        raise ValueError(f'AVRDUDE not found: {exe}')
    print('Preflight: read existing Flash, EEPROM, fuses, lock and signature.', flush=True)
    names = ['flash', 'eeprom', *FUSES]
    args = ['-n', '-A']
    for name in names:
        args += read_spec(name, folder / f'before_{name}.bin')
    run_avrdude(exe, *args)
    old_flash = (folder / 'before_flash.bin').read_bytes()
    old_eeprom = (folder / 'before_eeprom.bin').read_bytes()
    if len(old_flash) != FLASH_SIZE or len(old_eeprom) != 1024:
        raise ValueError('invalid backup length; no write performed')
    for name, expected in FUSES.items():
        actual = (folder / f'before_{name}.bin').read_bytes()
        if actual != expected:
            raise ValueError(f'{name}: expected {expected.hex()}, got {actual.hex()}; no write performed')
    if old_flash[BOOT_START:] != image[BOOT_START:]:
        raise ValueError('existing Urboot does not match selected boot HEX; no write performed')
    (folder / 'before_sha256.json').write_text(json.dumps({name: sha((folder / f'before_{name}.bin').read_bytes()) for name in names}, indent=2), encoding='utf-8')
    print('Preflight OK. Chip Erase and write of entire application + Urboot image.', flush=True)
    print('Fuses will not be written; EESAVE is verified enabled. Keep USBasp connected.', flush=True)
    run_avrdude(exe, '-e', '-A', '-U', f'flash:w:{image_path}:r')
    args = ['-n', '-A']
    for name in names:
        args += read_spec(name, folder / f'after_{name}.bin')
    run_avrdude(exe, *args)
    actual_flash = (folder / 'after_flash.bin').read_bytes()
    if actual_flash != image:
        raise ValueError('post-write Flash differs from generated image')
    if (folder / 'after_eeprom.bin').read_bytes() != old_eeprom:
        raise ValueError('post-write EEPROM differs from backup')
    for name, expected in FUSES.items():
        if (folder / f'after_{name}.bin').read_bytes() != expected:
            raise ValueError(f'post-write {name} differs from expected configuration')
    print(f'Flash SHA256: {sha(actual_flash)}')
    print(f'EEPROM SHA256: {sha(old_eeprom)}')
    print('Verified all 32768 Flash bytes, all 1024 EEPROM bytes and configuration.')
    print('Urboot bytes match. UART handshake and application behavior require a board test.')


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--app-hex', type=Path, required=True, help='Fresh, unpatched application Intel HEX')
    parser.add_argument('--boot-hex', type=Path, default=Path(os.environ.get('LOCALAPPDATA', Path.home() / 'AppData/Local')) / BOOT_REL)
    parser.add_argument('--avrdude', type=Path, default=Path.home() / 'Tools/AVRDUDE/8.3/avrdude.exe')
    parser.add_argument('--output-root', type=Path, default=Path.home() / 'Desktop/DUMP/AVR-06/ISP-UPLOAD')
    parser.add_argument('--program', action='store_true', help='Explicitly enable hardware programming (Chip Erase + full image)')
    opts = parser.parse_args()
    folder: Path | None = None
    try:
        image, info = merge(opts.app_hex.resolve(strict=True), opts.boot_hex.resolve(strict=True))
        folder = opts.output_root.resolve() / (datetime.now().strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex[:8])
        folder.mkdir(parents=True, exist_ok=False)
        image_path = folder / 'combined.bin'
        image_path.write_bytes(image)
        (folder / 'manifest.json').write_text(json.dumps(info, indent=2), encoding='utf-8')
        print(f'Image: {image_path}\nApplication bytes: {info["application_data_bytes"]}\nUrboot: 384 bytes at 0x7E80\nFull Flash: 32768 bytes\nSHA256: {info["image_sha256"]}', flush=True)
        if not opts.program:
            print('PREPARE ONLY: no programmer contacted; no device modified.')
        else:
            upload(opts.avrdude.resolve(), folder, image, image_path)
        return 0
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr, flush=True)
        if folder is not None:
            print(f'Files retained: {folder}', file=sys.stderr, flush=True)
        return 1


if __name__ == '__main__':
    sys.exit(main())

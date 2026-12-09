#!/usr/bin/env bash
# Flash only the app partition (0x200000) of the factory firmware.
set -euo pipefail

PY="C:/Espressif/tools/python/v5.5.6/venv/Scripts/python.exe"
PROJECT_DIR="${PROJECT_DIR:-D:/Downloads/ESP32-S3-Touch-AMOLED-2.06/examples/factory}"
PORT="${PORT:-COM5}"

"$PY" -m esptool --chip esp32s3 -p "$PORT" -b 460800 \
    --before default_reset --after hard_reset \
    write_flash --flash_mode dio --flash_size 16MB --flash_freq 80m \
    0x200000 "$PROJECT_DIR/build/esp32-s3-touch-amoled-2-06-brookesia.bin"

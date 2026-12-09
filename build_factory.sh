#!/usr/bin/env bash
set -euo pipefail

export IDF_PATH="D:/ESP-IDF/v5.5.6/esp-idf"
export IDF_TOOLS_PATH="C:/Espressif/tools"
export IDF_PYTHON_ENV_PATH="C:/Espressif/tools/python/v5.5.6/venv"
export PATH="C:/Espressif/tools/xtensa-esp-elf/esp-14.2.0_20260121/xtensa-esp-elf/bin:\
C:/Espressif/tools/cmake/3.30.2/bin:\
C:/Espressif/tools/ninja/1.12.1:\
C:/Espressif/tools/ccache/4.12.1/ccache-4.12.1-windows-x86_64:\
C:/Espressif/tools/python/v5.5.6/venv/Scripts:$PATH"

PROJECT_DIR="D:/Downloads/ESP32-S3-Touch-AMOLED-2.06/examples/factory"
PYTHON="C:/Espressif/tools/python/v5.5.6/venv/Scripts/python.exe"
cd "$PROJECT_DIR"

if [ "${1:-}" = "full" ]; then
    echo ">>> full clean build"
    "$PYTHON" "$IDF_PATH/tools/idf.py" fullclean
fi

"$PYTHON" "$IDF_PATH/tools/idf.py" build

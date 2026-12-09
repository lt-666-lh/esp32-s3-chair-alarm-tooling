#!/usr/bin/env bash
# Build the factory firmware with the locally installed ESP-IDF v5.5.6.
# Usage: bash build_firmware.sh [extra idf.py args]
set -euo pipefail

export IDF_PATH="D:/ESP-IDF/v5.5.6/esp-idf"
export IDF_TOOLS_PATH="C:/Espressif/tools"
export IDF_PYTHON_ENV_PATH="C:/Espressif/tools/python/v5.5.6/venv"
export PATH="C:/Espressif/tools/ccache/4.12.1;C:/Espressif/tools/cmake/3.30.2/bin;C:/Espressif/tools/ninja/1.12.1;C:/Espressif/tools/xtensa-esp-elf/esp-14.2.0_20260121/xtensa-esp-elf/bin;${IDF_PYTHON_ENV_PATH}/Scripts;${PATH}"

PROJECT_DIR="${PROJECT_DIR:-D:/Downloads/ESP32-S3-Touch-AMOLED-2.06/examples/factory}"
cd "${PROJECT_DIR}"
"${IDF_PYTHON_ENV_PATH}/Scripts/python.exe" "${IDF_PATH}/tools/idf.py" build "$@"

#!/usr/bin/env bash
# 起坐报警器固件增量编译（限制并行度，避免 OOM）
set -uo pipefail
export IDF_PATH="D:/ESP-IDF/v5.5.6/esp-idf"
export IDF_TOOLS_PATH="D:/ESP-IDF/Espressif"
export IDF_PYTHON_ENV_PATH="D:/ESP-IDF/Espressif/python_env/idf5.5_py3.11_env"
export PYTHONUTF8=1
export PYTHONIOENCODING=utf-8
export PATH="D:/ESP-IDF/Espressif/tools/riscv32-esp-elf/esp-14.2.0_20260121/riscv32-esp-elf/bin:D:/ESP-IDF/Espressif/tools/xtensa-esp-elf/esp-14.2.0_20260121/xtensa-esp-elf/bin:D:/ESP-IDF/Espressif/tools/cmake/3.30.2/bin:D:/ESP-IDF/Espressif/tools/ninja/1.12.1:D:/ESP-IDF/Espressif/tools/ccache/4.12.1/ccache-4.12.1-windows-x86_64:D:/ESP-IDF/Espressif/python_env/idf5.5_py3.11_env/Scripts:$PATH"
JOBS="${1:-4}"
cd "D:/chair-alarm/firmware/build"
ninja -j "$JOBS" 2>&1
rc=$?
echo "NINJA_RC=$rc"
exit $rc

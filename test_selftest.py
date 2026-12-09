#!/usr/bin/env python3
# 自测：重启手表，录 45 s 串口，同时后台用 TCP 拉取快照。
import os
import subprocess
import sys
import threading
import time

BASE = r"D:/Downloads/ESP32-S3-Factory-Firmware"
PY = sys.executable
OUT = BASE + "/selftest_snap"
WATCH = "192.168.0.221"

ser_lines = []
snap_out = []


def serial():
    r = subprocess.run([PY, BASE + "/ser_reset.py", "COM5", "2000000", "45", BASE + "/selftest_run.log"],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    ser_lines.extend(r.stdout.splitlines())


def snap():
    r = subprocess.run([PY, BASE + "/snap_pull.py", OUT, "45", WATCH, "2.5"],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    snap_out.extend(r.stdout.splitlines())


t1 = threading.Thread(target=serial, daemon=True)
t2 = threading.Thread(target=snap, daemon=True)
t1.start()
time.sleep(1.0)
t2.start()

t1.join(timeout=70)
t2.join(timeout=70)

print("=== SNAP ===")
for l in snap_out:
    print(l)
print("=== SER (filtered) ===")
keys = ("chair_alarm", "SELFTEST", "ERROR", "Guru", "Backtrace", "stack overflow",
        "screen_power", "Panel", "First frame", "Installed", "ready")
for l in ser_lines:
    if any(k in l for k in keys):
        print(l)
print("=== FILES ===")
for f in sorted(os.listdir(BASE)):
    if f.startswith("selftest_snap_"):
        print(f)

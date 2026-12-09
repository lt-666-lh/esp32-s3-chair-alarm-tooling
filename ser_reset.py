#!/usr/bin/env python3
"""Reset the watch over RTS and capture its boot log.

Usage: python ser_reset.py PORT BAUD DURATION_SECONDS [OUT_FILE]
"""
import sys
import time

import serial

port = sys.argv[1]
baud = int(sys.argv[2])
duration = float(sys.argv[3])
out_path = sys.argv[4] if len(sys.argv) > 4 else None

lines = []
with serial.Serial(port, baud, timeout=0.2) as ser:
    ser.reset_input_buffer()
    # EN is wired to RTS on the USB Serial/JTAG bridge: low = reset.
    ser.setDTR(False)
    ser.setRTS(True)
    time.sleep(0.1)
    ser.setRTS(False)
    time.sleep(0.05)

    deadline = time.time() + duration
    while time.time() < deadline:
        try:
            chunk = ser.read(4096)
        except Exception as exc:  # pragma: no cover - serial hiccup
            print(f"[read error] {exc}", file=sys.stderr)
            break
        if not chunk:
            continue
        text = chunk.decode("utf-8", errors="replace")
        lines.append(text)
        sys.stdout.write(text)
        sys.stdout.flush()

data = "".join(lines)
if out_path:
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(data)
print(f"\n[done] {len(data)} bytes", file=sys.stderr)

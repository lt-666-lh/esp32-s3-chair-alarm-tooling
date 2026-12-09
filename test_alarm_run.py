#!/usr/bin/env python3
# 发报警包并完整录下手表串口（含 panic 回溯）。
import socket, sys, threading, time
import serial

port = sys.argv[1] if len(sys.argv) > 1 else "COM5"
baud = int(sys.argv[2]) if len(sys.argv) > 2 else 2000000
watch_ip = sys.argv[3] if len(sys.argv) > 3 else "192.168.0.221"
dev = sys.argv[4] if len(sys.argv) > 4 else "5662542512"
out_path = sys.argv[5] if len(sys.argv) > 5 else r"D:/Downloads/ESP32-S3-Factory-Firmware/alarm_run.log"
hold = float(sys.argv[6]) if len(sys.argv) > 6 else 12.0

def sender():
    time.sleep(5.0)
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    p = "CA1,%s,1,1,1,9100,180,60\n" % dev
    for _ in range(3):
        s.sendto(p.encode(), ("255.255.255.255", 32100))
        s.sendto(p.encode(), (watch_ip, 32100))
        time.sleep(0.06)
    print("[send] " + p.strip(), flush=True)
    time.sleep(hold)
    c = "CA1,%s,3,1,1,9100,180,60\n" % dev
    for _ in range(3):
        s.sendto(c.encode(), ("255.255.255.255", 32100))
        s.sendto(c.encode(), (watch_ip, 32100))
        time.sleep(0.06)
    print("[send] " + c.strip(), flush=True)
    s.close()

threading.Thread(target=sender, daemon=True).start()

out = []
with serial.Serial(port, baud, timeout=0.2) as ser:
    ser.reset_input_buffer()
    deadline = time.time() + hold + 16
    while time.time() < deadline:
        chunk = ser.read(4096)
        if chunk:
            txt = chunk.decode("utf-8", errors="replace")
            out.append(txt)

data = "".join(out)
with open(out_path, "w", encoding="utf-8") as fh:
    fh.write(data)
print("[done] %d bytes -> %s" % (len(data), out_path), flush=True)

#!/usr/bin/env python3
import socket, subprocess, sys, threading, time, os
BASE = r"D:/Downloads/ESP32-S3-Factory-Firmware"
PY = sys.executable
WATCH_IP = "192.168.0.221"
DEV = "1111222233"
OUT = BASE + "/alarm_snap.png"

ser_lines = []

def serial():
    r = subprocess.run([PY, BASE + "/ser.py", "COM5", "2000000", "30", BASE + "/snap_run.log"],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    ser_lines.extend(r.stdout.splitlines())

def sender():
    time.sleep(7.0)
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    p = "CA1,%s,1,1,1,7001,180,60\n" % DEV
    for _ in range(3):
        s.sendto(p.encode(), ("255.255.255.255", 32100))
        s.sendto(p.encode(), (WATCH_IP, 32100))
        time.sleep(0.06)
    print("[send] " + p.strip(), flush=True)
    s.close()

threading.Thread(target=serial, daemon=True).start()
threading.Thread(target=sender, daemon=True).start()

r = subprocess.run([PY, BASE + "/snap_recv.py", OUT, "32"],
                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
print("[recv] " + r.stdout.strip(), flush=True)
time.sleep(2)
for l in ser_lines:
    if ("chair_alarm" in l or "screen_power" in l or "ERROR" in l or "Guru" in l or "Backtrace" in l
            or "First frame" in l or "Panel left" in l):
        print(l, flush=True)
print("[exists] %s" % os.path.exists(OUT), flush=True)
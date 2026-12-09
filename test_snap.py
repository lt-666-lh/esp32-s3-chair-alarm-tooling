#!/usr/bin/env python3
# 联调：后台收快照 + 触发报警包 + 读手表串口。
import socket, subprocess, sys, threading, time, os

WATCH_IP = "192.168.0.221"
DEV = "5662542512"
OUT = r"D:/Downloads/ESP32-S3-Factory-Firmware/alarm_snap.png"

def sender():
    time.sleep(6.0)
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    p = "CA1,%s,1,1,1,9002,180,60\n" % DEV
    for _ in range(3):
        s.sendto(p.encode(), ("255.255.255.255", 32100))
        s.sendto(p.encode(), (WATCH_IP, 32100))
        time.sleep(0.06)
    print("[send] " + p.strip(), flush=True)
    s.close()

def receiver():
    subprocess.run([sys.executable, r"D:/Downloads/ESP32-S3-Factory-Firmware/snap_recv.py", OUT, "30"],
                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

threading.Thread(target=sender, daemon=True).start()
receiver()
print("[exists] %s" % os.path.exists(OUT), flush=True)

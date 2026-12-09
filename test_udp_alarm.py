#!/usr/bin/env python3
# 手表报警联调：向手表发模拟 CA1 报警包，同时读手表串口日志。
# 用法: python test_udp_alarm.py COM_PORT BAUD WATCH_IP DEV
import socket, sys, threading, time
import serial

port = sys.argv[1] if len(sys.argv) > 1 else "COM5"
baud = int(sys.argv[2]) if len(sys.argv) > 2 else 2000000
watch_ip = sys.argv[3] if len(sys.argv) > 3 else "192.168.0.221"
dev = sys.argv[4] if len(sys.argv) > 4 else "5662542512"

PKTS = [
    "CA1,%s,1,1,1,9001,180,60\n" % dev,   # 离座未归 L1 新报警
    "CA1,%s,2,1,2,9001,180,60\n" % dev,   # 升级 L2
    "CA1,%s,3,1,2,9001,180,60\n" % dev,   # 解除
]

def sender():
    time.sleep(3.0)
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    for i, p in enumerate(PKTS):
        for _ in range(3):
            s.sendto(p.encode(), ("255.255.255.255", 32100))
            s.sendto(p.encode(), (watch_ip, 32100))
            time.sleep(0.06)
        print("[send] %s" % p.strip(), flush=True)
        time.sleep(6.0)
    s.close()

t = threading.Thread(target=sender, daemon=True)
t.start()

out = []
with serial.Serial(port, baud, timeout=0.2) as ser:
    ser.reset_input_buffer()
    deadline = time.time() + 30
    while time.time() < deadline:
        chunk = ser.read(4096)
        if chunk:
            txt = chunk.decode("utf-8", errors="replace")
            out.append(txt)
            sys.stdout.write(txt)
            sys.stdout.flush()

data = "".join(out)
with open("D:/Downloads/ESP32-S3-Factory-Firmware/test_udp_alarm.log", "w", encoding="utf-8") as fh:
    fh.write(data)
print("\n[done] %d bytes" % len(data), flush=True)

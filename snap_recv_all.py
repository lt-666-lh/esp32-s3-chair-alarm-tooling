#!/usr/bin/env python3
# 接收手表 UDP 快照（RGB565），滑动窗口 ACK + 缺口重传，把每一帧完整快照存成 PNG。
import socket, sys, time, os
from PIL import Image

outprefix = sys.argv[1] if len(sys.argv) > 1 else "snap"
timeout = float(sys.argv[2]) if len(sys.argv) > 2 else 60.0
PORT = 32101
WIN = 1400 * 8

s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
try:
    s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 4 * 1024 * 1024)
except OSError:
    pass
s.bind(("0.0.0.0", PORT))
s.settimeout(0.5)

w = h = stride = total = 0
buf = None
have = None
cont = 0
last_ack = 0
peer = None
start = time.time()
last_req = 0.0
idx = 0

def save():
    global idx
    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        row = y * stride
        for x in range(w):
            v = buf[row + x * 2] | (buf[row + x * 2 + 1] << 8)
            r = (v >> 11) & 0x1F; g = (v >> 5) & 0x3F; b = v & 0x1F
            px[x, y] = (r * 255 // 31, g * 255 // 63, b * 255 // 31)
    name = "%s_%02d.png" % (outprefix, idx)
    img.save(name)
    print("[saved] %s %dx%d" % (name, w, h), flush=True)
    idx += 1

while time.time() - start < timeout:
    try:
        data, addr = s.recvfrom(4096)
        peer = addr
    except socket.timeout:
        if buf is None:
            continue
        if cont >= total:
            s.sendto(b"DONE", peer)
            save()
            buf = None
            continue
        if time.time() - last_req > 0.3:
            n = min(WIN, total - cont)
            s.sendto(("REQ1 %d %d" % (cont, n)).encode(), peer)
            last_ack = cont
            last_req = time.time()
        continue
    if data.startswith(b"SNAP1 "):
        parts = data.decode("ascii", "replace").split()
        w, h, stride, total = int(parts[1]), int(parts[2]), int(parts[3]), int(parts[4])
        buf = bytearray(total)
        have = bytearray(total)
        cont = 0
        last_ack = 0
        print("[head] %dx%d stride=%d total=%d from %s" % (w, h, stride, total, addr[0]), flush=True)
        continue
    if len(data) < 5 or buf is None:
        continue
    off = data[0] | (data[1] << 8) | (data[2] << 16) | (data[3] << 24)
    n = len(data) - 4
    if off + n > total:
        continue
    buf[off:off + n] = data[4:]
    have[off:off + n] = b"\x01" * n
    while cont < total and have[cont]:
        cont += 1
    if cont > last_ack:
        s.sendto(("ACK1 %d" % cont).encode(), peer)
        last_ack = cont
    if cont >= total:
        s.sendto(b"DONE", peer)
        save()
        buf = None

print("[done] frames=%d" % idx, flush=True)

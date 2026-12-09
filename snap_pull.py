#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TCP 拉取手表快照。

手表侧 ca_snap 任务在 32101 上 listen，收到 "SNAPREQ" 后把整帧 RGB565 推回来再关连接。
之前用 UDP 由手表主动推，PC 侧防火墙（Public + BlockInbound）把入站包全丢了，
改成由 PC 主动建连后回包属于已建立连接，状态防火墙会放行。

用法: python snap_pull.py OUT_PREFIX [DURATION_S] [HOST] [INTERVAL_S]
"""
import os
import socket
import sys
import time

from PIL import Image

OUT = sys.argv[1] if len(sys.argv) > 1 else "snap"
DURATION = float(sys.argv[2]) if len(sys.argv) > 2 else 45.0
HOST = sys.argv[3] if len(sys.argv) > 3 else "192.168.0.221"
INTERVAL = float(sys.argv[4]) if len(sys.argv) > 4 else 2.5
PORT = 32101

idx = 0


def recv_exact(sock, n):
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(min(65536, n - len(buf)))
        if not chunk:
            break
        buf += chunk
    return bytes(buf)


def recv_line(sock):
    buf = bytearray()
    while len(buf) < 256:
        ch = sock.recv(1)
        if not ch:
            break
        if ch == b"\n":
            break
        buf += ch
    return bytes(buf).decode("ascii", "replace")


def pull_once():
    """成功返回 True 并存一张 PNG。"""
    global idx
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(4.0)
    try:
        sock.connect((HOST, PORT))
        sock.sendall(b"SNAPREQ")
        head = recv_line(sock)
        if not head.startswith("SNAP1 "):
            print("[warn] bad head %r" % head, flush=True)
            return False
        parts = head.split()
        w, h, stride, total = int(parts[1]), int(parts[2]), int(parts[3]), int(parts[4])
        print("[head] %dx%d stride=%d total=%d" % (w, h, stride, total), flush=True)
        data = recv_exact(sock, total)
        if len(data) != total:
            print("[warn] short read %d/%d" % (len(data), total), flush=True)
            return False
    except OSError as exc:
        print("[retry] %s" % exc, flush=True)
        return False
    finally:
        try:
            sock.close()
        except OSError:
            pass

    img = Image.new("RGB", (w, h))
    px = img.load()
    mv = memoryview(data)
    for y in range(h):
        row = y * stride
        for x in range(w):
            o = row + x * 2
            v = mv[o] | (mv[o + 1] << 8)
            r = (v >> 11) & 0x1F
            g = (v >> 5) & 0x3F
            b = v & 0x1F
            px[x, y] = (r * 255 // 31, g * 255 // 63, b * 255 // 31)
    name = "%s_%02d.png" % (OUT, idx)
    img.save(name)
    print("[saved] %s %dx%d" % (name, w, h), flush=True)
    idx += 1
    return True


start = time.time()
while time.time() - start < DURATION:
    t0 = time.time()
    pull_once()
    rest = INTERVAL - (time.time() - t0)
    if rest > 0:
        time.sleep(rest)

print("[done] frames=%d" % idx, flush=True)

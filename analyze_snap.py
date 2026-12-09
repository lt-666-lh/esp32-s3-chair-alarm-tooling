#!/usr/bin/env python3
# 分析报警界面截图：各元素包围盒、是否越界、文本行分布。
import sys
from PIL import Image

path = sys.argv[1] if len(sys.argv) > 1 else r"D:/Downloads/ESP32-S3-Factory-Firmware/alarm_snap.png"
im = Image.open(path).convert("RGB")
W, H = im.size
px = im.load()
print("size %dx%d" % (W, H))

def near(c, target, tol=40):
    return all(abs(c[i] - target[i]) <= tol for i in range(3))

TARGETS = {
    "title_red": (255, 59, 48),
    "big_yellow": (255, 214, 10),
    "btn_teal": (15, 118, 110),
    "level_orange": (255, 159, 10),
}
boxes = {k: [W, H, -1, -1, 0] for k in TARGETS}
white = [W, H, -1, -1, 0]
grey = [W, H, -1, -1, 0]
any_nz = [W, H, -1, -1, 0]
rows = [0] * H

for y in range(H):
    for x in range(W):
        c = px[x, y]
        if c[0] + c[1] + c[2] > 30:
            rows[y] += 1
            for b in (any_nz,):
                if x < b[0]: b[0] = x
                if y < b[1]: b[1] = y
                if x > b[2]: b[2] = x
                if y > b[3]: b[3] = y
                b[4] += 1
        for k, t in TARGETS.items():
            if near(c, t):
                b = boxes[k]
                if x < b[0]: b[0] = x
                if y < b[1]: b[1] = y
                if x > b[2]: b[2] = x
                if y > b[3]: b[3] = y
                b[4] += 1
        if c[0] > 200 and c[1] > 200 and c[2] > 200:
            b = white
            if x < b[0]: b[0] = x
            if y < b[1]: b[1] = y
            if x > b[2]: b[2] = x
            if y > b[3]: b[3] = y
            b[4] += 1
        if 130 < c[0] < 200 and 130 < c[1] < 200 and 130 < c[2] < 210 and abs(c[0]-c[2]) < 40:
            b = grey
            if x < b[0]: b[0] = x
            if y < b[1]: b[1] = y
            if x > b[2]: b[2] = x
            if y > b[3]: b[3] = y
            b[4] += 1

def show(name, b):
    if b[4] == 0:
        print("%-14s none" % name)
    else:
        print("%-14s x %d..%d (w=%d)  y %d..%d (h=%d)  px=%d" % (name, b[0], b[2], b[2]-b[0]+1, b[1], b[3], b[3]-b[1]+1, b[4]))

for k in TARGETS:
    show(k, boxes[k])
show("white", white)
show("grey", grey)
show("any", any_nz)

print("--- row bands (y: count) ---")
inband = False
start = 0
for y in range(H + 1):
    v = rows[y] if y < H else 0
    if v > 0 and not inband:
        inband = True; start = y
    elif v == 0 and inband:
        inband = False
        seg = rows[start:y]
        print("y %3d..%3d  h=%3d  maxpx=%4d" % (start, y - 1, y - start, max(seg)))

print("--- edge clipping check ---")
print("top row nonzero:", rows[0], " bottom row nonzero:", rows[H-1])
left = sum(1 for y in range(H) if sum(px[0, y]) > 30)
right = sum(1 for y in range(H) if sum(px[W-1, y]) > 30)
print("left col nonzero rows:", left, " right col nonzero rows:", right)

print("--- ascii map (each char = 4x8 block) ---")
chars = " .:-=+*#%@"
for by in range(0, H, 8):
    line = ""
    for bx in range(0, W, 4):
        s = 0
        for yy in range(by, min(by + 8, H)):
            for xx in range(bx, min(bx + 4, W)):
                c = px[xx, yy]
                s += (c[0] + c[1] + c[2])
        avg = s / (8 * 4 * 3)
        idx = min(9, int(avg / 26))
        line += chars[idx]
    print("%3d |%s" % (by, line))

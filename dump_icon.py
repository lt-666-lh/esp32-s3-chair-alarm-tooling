import re, sys

src = open(sys.argv[1], 'r', encoding='utf-8', errors='ignore').read()
m = re.search(r'\{(.*?)\};', src, re.S)
body = m.group(1)
vals = [int(x, 16) for x in re.findall(r'0x([0-9a-fA-F]{2})', body)]
print('total bytes', len(vals))
w = 112
for (x, y) in [(56, 56), (56, 20), (20, 56), (5, 5)]:
    o = (y * w + x) * 4
    print((x, y), 'bytes', vals[o:o+4], 'as BGRA->rgba', (vals[o+2], vals[o+1], vals[o], vals[o+3]))

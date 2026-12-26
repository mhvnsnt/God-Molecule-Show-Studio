#!/usr/bin/env python3
"""Before/after flatness gate: luminance spread, saturation, colorfulness, edge energy.
Fail if after is flatter (lower lum_sd AND lower saturation) than before."""
import colorsys, math, statistics, sys
from PIL import Image

def metrics(path):
    im = Image.open(path).convert('RGB').resize((320, 180))
    px = list(im.getdata())
    lum = [sum(p) / 3 / 255 for p in px]
    sat = [colorsys.rgb_to_hsv(p[0]/255, p[1]/255, p[2]/255)[1] for p in px]
    rg = [p[0] - p[1] for p in px]; yb = [(p[0] + p[1]) / 2 - p[2] for p in px]
    colorfulness = math.sqrt(statistics.pstdev(rg)**2 + statistics.pstdev(yb)**2) \
        + 0.3 * math.sqrt(statistics.mean(rg)**2 + statistics.mean(yb)**2)
    g = im.convert('L'); gp = list(g.getdata()); w = 320
    edge = statistics.mean(abs(gp[i] - gp[i+1]) for i in range(len(gp)-1) if i % w != w-1) / 255
    return dict(lum=round(statistics.mean(lum), 3), lum_sd=round(statistics.pstdev(lum), 3),
                sat=round(statistics.mean(sat), 3), colorfulness=round(colorfulness, 1),
                edge=round(edge, 4))

if __name__ == '__main__':
    pairs = []
    for spec in sys.argv[1:]:
        label, before, after = spec.split(':')
        b, a = metrics(before), metrics(after)
        flat = a['lum_sd'] < b['lum_sd'] * 0.97 and a['sat'] < b['sat'] * 0.97
        print(label, 'BEFORE', b)
        print(label, 'AFTER ', a, 'FLATTER-FAIL' if flat else 'NOT-FLAT PASS')
        pairs.append(not flat)
    sys.exit(0 if all(pairs) else 1)

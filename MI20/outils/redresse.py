"""photo -> top view of a plane of the cab (metric): python redresse.py cam.json photo out z [ppm]
the desk top plane z, seen from above, forward (x) up, left (y) to the left; grid every 10 cm, origin X(cx) (driver centre, x = 7.375)"""
import sys, json, numpy as np
sys.path.insert(0, '.'); import superpose as s
from PIL import Image, ImageDraw
cam = json.load(open(sys.argv[1])); im = np.asarray(Image.open(sys.argv[2]).convert('RGB')); z = float(sys.argv[4]); ppm = float(sys.argv[5]) if len(sys.argv) > 5 else 500
X0 = 7.375; xs = np.arange(1.35, .15, -1 / ppm); ys = np.arange(1.15, -1.15, -1 / ppm)
G = np.array([(X0 + x, y, z) for x in xs for y in ys]); P, zc = s.project(cam, G)
H, W = im.shape[:2]; u = np.round(P[:, 0]).astype(int); v = np.round(P[:, 1]).astype(int); ok = (zc > 0) & (u >= 0) & (u < W) & (v >= 0) & (v < H)
out = np.zeros((len(G), 3), np.uint8); out[ok] = im[v[ok], u[ok]]
img = Image.fromarray(out.reshape(len(xs), len(ys), 3)); d = ImageDraw.Draw(img)
for k in range(-22, 23):
    c = (255, 255, 0) if k % 10 == 0 else (255, 0, 0) if k % 2 == 0 else (110, 0, 0); xpx = (1.15 - k / 20) * ppm; d.line([(xpx, 0), (xpx, img.size[1])], fill=c)
    if k % 2 == 0: d.text((xpx + 2, 2), f'{k/20:+.1f}', fill=c)
for k in range(4, 28):
    c = (255, 255, 0) if k % 10 == 0 else (255, 0, 0) if k % 2 == 0 else (110, 0, 0); ypx = (1.35 - k / 20) * ppm; d.line([(0, ypx), (img.size[0], ypx)], fill=c)
    if k % 2 == 0: d.text((2, ypx + 2), f'{k/20:.1f}', fill=c)
img.save(sys.argv[3])

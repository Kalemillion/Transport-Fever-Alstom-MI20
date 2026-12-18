"""draw reference lines of the lead car over a photo: windscreen glass outline, air vents, track centre line
usage: python lignes.py cam.json photo out"""
import sys, json, numpy as np, collections
sys.path.insert(0, '.'); import superpose as s
from PIL import Image, ImageDraw
def glass_edges():
    T, N = s.load_tris()
    G = [t for t, n in zip(T, N) if n[0] == 'glass' and t[:, 0].mean() > 8.3]
    E = collections.Counter()
    key = lambda p: tuple(np.round(p, 4))
    for t in G:
        for a, b in ((0, 1), (1, 2), (2, 0)):
            E[tuple(sorted((key(t[a]), key(t[b]))))] += 1
    return [np.array(e) for e, c in E.items() if c == 1]
def lines(cam, photo, out, extra=()):
    im = Image.open(photo).convert('RGB'); d = ImageDraw.Draw(im)
    segs = [(e, (255, 0, 0)) for e in glass_edges()]
    for sg in (1, -1):
        a = np.linspace(0, 2 * np.pi, 25); segs += [(np.array([(8.465 + .1 * np.cos(u), sg * 1.242, 2.50 + .1 * np.sin(u)) for u in a]), (0, 255, 255))]
    segs += [(np.array([(x, 0, .0) for x in np.linspace(10, 300, 60)]), (255, 255, 0))]
    for e, c in list(segs) + list(extra):
        P, z = s.project(cam, np.asarray(e, float))
        for i in range(len(P) - 1):
            if z[i] > .05 and z[i + 1] > .05: d.line([tuple(P[i]), tuple(P[i + 1])], fill=c, width=3)
    im.save(out)
if __name__ == '__main__':
    lines(json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3])

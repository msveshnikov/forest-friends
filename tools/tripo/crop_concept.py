# Cuts each animal out of concept/characters/animals_sheet.png (side views in the top row,
# front views in the bottom row) into tools/tripo/input/<name>_<side|front>.png for Tripo.
# Each animal is a connected blob on the flat grey background; neighbours (the other animals'
# tails and noses) are painted over with the background so every crop holds one animal.
import os

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "..", "concept", "characters", "animals_sheet.png")
OUT = os.path.join(HERE, "input")
NAMES = ["bear", "wolf", "fox", "hare", "squirrel", "hedgehog"]

img = Image.open(SRC).convert("RGB")
a = np.asarray(img).astype(np.int32)
h, w, _ = a.shape
bg = np.median(np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3)]), axis=0)
mask = np.abs(a - bg).sum(axis=2) > 55
mask = ndimage.binary_opening(mask, iterations=1)
mask = ndimage.binary_closing(mask, iterations=3)
mask = ndimage.binary_fill_holes(mask)
lab, n = ndimage.label(mask)
sizes = ndimage.sum(mask, lab, range(1, n + 1))
big = [i + 1 for i in np.argsort(sizes)[::-1][:12]]
objs = ndimage.find_objects(lab)
blobs = []
for i in big:
    sy, sx = objs[i - 1]
    blobs.append((i, sy, sx))
assert len(blobs) == 12, len(blobs)
mid = h / 2
top = sorted([b for b in blobs if (b[1].start + b[1].stop) / 2 < mid], key=lambda b: b[2].start)
bot = sorted([b for b in blobs if (b[1].start + b[1].stop) / 2 >= mid], key=lambda b: b[2].start)
assert len(top) == 6 and len(bot) == 6, (len(top), len(bot))
os.makedirs(OUT, exist_ok=True)
bgc = tuple(int(x) for x in bg)
for view, row in (("side", top), ("front", bot)):
    for name, (i, sy, sx) in zip(NAMES, row):
        keep = ndimage.binary_dilation(lab == i, iterations=4)
        arr = np.asarray(img).copy()
        arr[~keep] = bgc
        pad = int(max(sx.stop - sx.start, sy.stop - sy.start) * 0.08) + 6
        box = (max(0, sx.start - pad), max(0, sy.start - pad), min(w, sx.stop + pad), min(h, sy.stop + pad))
        crop = Image.fromarray(arr).crop(box)
        side = max(crop.size)
        sq = Image.new("RGB", (side, side), bgc)
        sq.paste(crop, ((side - crop.size[0]) // 2, (side - crop.size[1]) // 2))
        if side < 768:
            sq = sq.resize((768, 768), Image.LANCZOS)
        p = os.path.join(OUT, f"{name}_{view}.png")
        sq.save(p)
        print(p, box, sq.size)

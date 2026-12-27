"""Join the strips, fading each into the next where they overlap. python renders/join.py <scratch folder> <width> <out.png>"""
import sys, pathlib, numpy as np
from PIL import Image
S, W, O = pathlib.Path(sys.argv[1])/"strips", int(sys.argv[2]), sys.argv[3]; H = round(W/1.5); a = np.zeros((H, W, 3)); w = np.zeros((H, 1, 1))
for i, (lo, hi) in enumerate(((0, .215), (.19, .335), (.31, .52), (.50, .76), (.74, 1))):
    im = np.asarray(Image.open(S/f"{i}.png").convert("RGB"), float); n = len(im); top = min(H-n, max(0, round(H*(1-hi)))); k = np.minimum(np.arange(n)+1, n-np.arange(n)).clip(1, 30)[:, None, None]/30.
    a[top:top+n] += im[:, :W]*k; w[top:top+n] += k
Image.fromarray((a/w).round().astype("u1")).save(O); print(O, W, H)

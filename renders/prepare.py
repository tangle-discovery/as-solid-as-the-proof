"""Step 1: our own solids (cad/out/model.glb, placements.json) and a cloud of steam, as plain arrays Blender can read. python renders/prepare.py <scratch folder> [mesh|steam]"""
import json, pathlib, sys
import numpy as np, trimesh
from scipy.ndimage import zoom, gaussian_filter
M = pathlib.Path(__file__).resolve().parent.parent; OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True); what = sys.argv[2:] or ["mesh", "steam"]
if "mesh" in what:
    sc = trimesh.load(M/"cad/out/model.glb", process=False); arr = {}
    for n, m in sc.geometry.items():
        m = trimesh.Trimesh(m.vertices, m.faces, process=False); m.merge_vertices(merge_tex=True, merge_norm=True, digits_vertex=4); m.update_faces(m.nondegenerate_faces()); m.fix_normals()
        arr[n+"/v"] = m.vertices.astype("f4"); arr[n+"/f"] = m.faces.astype("i4")
    np.savez(OUT/"mesh.npz", **arr)
if "steam" in what:   # The fire leaves the mount by two sides (-y and +y). How far, how high and what shape is drawn by eye after SpaceX's picture of 15 April 2026, not computed
    rng = np.random.default_rng(11); VX = .45; lo = np.array([-62, -112, 0.]); n = np.array([276, 498, 142]); g = json.load(open(M/"cad/out/placements.json"))["zg0"]
    x, y, z = (lo[i]+VX*np.arange(n[i], dtype="f4") for i in range(3)); d = np.full(n, -9., "f4")
    def noise(cell):
        s = np.ceil(n*VX/cell).astype(int)+3; a = zoom(rng.normal(size=s).astype("f4"), n/s+.02, order=2, mode="nearest", grid_mode=True)[:n[0], :n[1], :n[2]]; return a/a.std()
    def ball(D, c, r):                                    # signed depth inside a round puff, metres
        i0 = np.maximum(0, ((c-r-3-lo)/VX).astype(int)); i1 = np.minimum(n, ((c+r+3-lo)/VX).astype(int)+1)
        if (i1 <= i0).any(): return
        s = tuple(slice(a, b) for a, b in zip(i0, i1)); dx, dy, dz = x[s[0]]-c[0], y[s[1]]-c[1], z[s[2]]-c[2]; D[s] = np.maximum(D[s], r-np.sqrt(dx[:, None, None]**2+dy[None, :, None]**2+dz[None, None, :]**2))
    def unit(): v = rng.normal(size=3); v[2] = abs(v[2])*.9-.25; return v/np.linalg.norm(v)
    for k in range(150):
        sd = rng.choice([-1, 1]); r = min(96, (33 if sd < 0 else 26)+rng.gamma(2.2, 13)); a = rng.normal(0, .34)*(1 if r > 45 else .6); c = np.array([np.sin(a)*r, sd*np.cos(a)*r, 0]); top = 6+30*np.exp(-((r-58)/26)**2)+4*sd; top = min(top, max(3, (r-27)*.9)) if sd < 0 else top; R = rng.uniform(4, 8.5)*(1+r/160); c[2] = rng.uniform(0, 1)**.8*top
        ball(d, c, R)
        for _ in range(13):
            u = unit(); R2 = R*rng.uniform(.28, .52); c2 = c+u*R*.92; ball(d, c2, R2)
            for _ in range(6): u2 = unit(); R3 = R2*rng.uniform(.28, .5); ball(d, c2+(u2+u*.5)*R2*.85, R3)
    for k in range(260):                                  # low mist on the flats
        a = rng.uniform(0, 2*np.pi); r = rng.uniform(22, 80); ball(d, np.array([np.cos(a)*r, np.sin(a)*r, -1.5]), rng.uniform(2, 4.2))
    d += .8*noise(6.)+.75*noise(2.6)+.55*noise(1.3)+.32*noise(.8)-.55
    den = np.clip(d/.8, 0, 1); den[:, :, 0] *= .7
    v = np.full(n, -9., "f4")                              # thin cold vapour sliding down the frosted tank
    for k in range(230):
        a = rng.uniform(0, 2*np.pi); h = rng.uniform(17.5, 60); ball(v, np.array([np.cos(a)*(4.4+(60-h)*.05), np.sin(a)*(4.4+(60-h)*.05)-(60-h)*.03, h]), rng.uniform(.7, 2.0+(60-h)*.05))
    v += .9*noise(4.)+.8*noise(1.6); den = np.maximum(den, .055*np.clip(v/1.6, 0, 1)*(np.hypot(x[:, None, None], y[None, :, None]) > 4.6)*(z[None, None, :] > 16.5))
    X, Y, Zz = np.meshgrid(x, y, z, indexing="ij", sparse=True); ay = np.abs(Y); w = 4.2+.20*np.maximum(0, ay-8); core = 1-np.sqrt((X/w)**2+((Zz-3.5-.10*np.maximum(0, ay-14))/(4.2+.15*np.maximum(0, ay-8)))**2)   # the fire itself, running out along the trench
    f = np.clip(core*1.1+.34*noise(4.)+.26*noise(1.7)+.12*noise(.9), 0, 1)*np.clip((66-ay)/34, 0, 1)*(ay > 4); inside = (np.maximum(np.abs(X), ay) < 17.2-.609*Zz)&(ay > 4.9)*(np.abs(X) > 4.9); solid = (np.maximum(np.abs(X), ay) < 17.6-.609*Zz)&(np.abs(X) > 4.8)
    den = np.maximum(den*np.clip(1-2.2*f, 0, 1), .25*f); den[np.broadcast_to(solid, den.shape)] = 0; f[np.broadcast_to(solid, f.shape)] = 0
    den = gaussian_filter(den, .4).astype("f4"); den[den < .012] = 0; f = gaussian_filter(f, .4).astype("f4"); f[f < .02] = 0
    np.savez(OUT/"steam.npz", d=den, f=f, lo=np.array([lo[0], lo[1], g], "f4"), vx=VX); print(den.shape, (den > 0).mean(), (f > 0).mean())

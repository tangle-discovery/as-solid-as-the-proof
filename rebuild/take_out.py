#!/usr/bin/env python3
"""Take pieces out of the detailed Starship. Needs Python 3 and numpy, nothing else.

  python3 take_out.py                                 the fifteen groups, with their pieces
  python3 take_out.py hotstage                        every kind of piece in one group, with size and grade
  python3 take_out.py hotstage strut ring.glb         the pieces whose name holds "strut", where they stand
  python3 take_out.py gridfins "" fins.glb            a whole group
  python3 take_out.py gridfins blade one.stl --one    one copy of each kind, as it was drawn, not placed

Several groups at once: hotstage,gridfins or all. Files: .glb (Blender, three.js, most viewers) or .stl. Everything is in metres, z up;
in a .glb the model is turned so that y is up, as that format wants. Grades: A published, B seen or measured in a photograph, C reasoned, D our guess.
--grade AB keeps only those grades. The shapes come from rebuild/parts/*.py; change them there and run  python -m rebuild.run <group>."""
import collections, json, pathlib, struct, sys
import numpy as np
D = pathlib.Path(__file__).resolve().parent/"solids"/"mod"
# colour and metalness by material name, for viewing only
LOOK = dict(skin=(.6, .59, .57, 1), steel=(.5, .49, .47, 1), weld=(.38, .36, .33, 1), machined=(.62, .62, .62, 1), cast=(.12, .12, .12, 1), forged=(.25, .24, .23, 1), tile=(.03, .03, .035, 0), tile_new=(.42, .42, .41, 0), tile_old=(.05, .05, .052, 0), felt=(.35, .33, .29, 0),
            paint_black=(.02, .02, .022, 0), paint_white=(.62, .62, .6, 0), paint_grey=(.22, .23, .24, 0), paint_tower=(.1, .105, .115, 0), galv=(.46, .47, .48, 1), rust=(.17, .075, .035, 0), concrete=(.3, .285, .26, 0), concrete_clad=(.25, .225, .19, 0), copper=(.72, .36, .2, 1), brass=(.65, .48, .2, 1),
            rubber=(.02, .02, .02, 0), cable=(.02, .02, .022, 0), braid=(.42, .42, .42, 1), bell=(.05, .06, .08, 1), bell_hot=(.28, .2, .16, 1), insul=(.7, .69, .65, 0), red=(.5, .03, .02, 0), yellow=(.62, .42, .03, 0), soil=(.16, .12, .08, 0), water=(.02, .035, .04, 0))
def group(n):
    return [dict(q, v=Z[f"{i}v"], f=Z[f"{i}f"], at=Z[f"{i}a"].astype(float), group=n) for Z in [np.load(D/f"{n}.npz")] for i, q in enumerate(json.loads((D/f"{n}.json").read_text()))]
def sheared(a): m = a[:3, :3]; g = m.T@m; d = np.sqrt(np.diag(g)); return bool(np.abs(g/np.outer(d, d)-np.eye(3)).max() > 1e-3)
def stl(P, out, one):
    T = [((q["v"]@a[:3, :3].T+a[:3, 3])[q["f"][:, ::-1] if np.linalg.det(a[:3, :3]) < 0 else q["f"]]) for q in P for a in ([np.eye(4)] if one else q["at"])]
    T = np.concatenate(T).astype("<f4"); n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-20)[:, None]
    r = np.zeros(len(T), dtype=[("n", "<f4", 3), ("t", "<f4", (3, 3)), ("a", "<u2")]); r["n"], r["t"] = n, T; out.write_bytes(b"starship, metres, z up".ljust(80)+struct.pack("<I", len(T))+r.tobytes()); return len(T)
def glb(P, out, one):
    b = bytearray(); views, acc, meshes, nodes, mats, mi, tri = [], [], [], [], [], {}, 0
    def put(a, target, typ, comp, box=False):
        while len(b) % 4: b.append(0)
        views.append(dict(buffer=0, byteOffset=len(b), byteLength=a.nbytes, target=target)); b.extend(a.tobytes()); c = dict(bufferView=len(views)-1, componentType=comp, count=a.size if typ == "SCALAR" else len(a), type=typ)
        if box: c["min"], c["max"] = a.min(0).tolist(), a.max(0).tolist()
        acc.append(c); return len(acc)-1
    def mesh(q, v, f):
        if q["mat"] not in mi: r, g, bl, me = LOOK.get(q["mat"], (.5, .5, .5, 0)); mi[q["mat"]] = len(mats); mats.append(dict(name=q["mat"], pbrMetallicRoughness=dict(baseColorFactor=[r, g, bl, 1], metallicFactor=me, roughnessFactor=.4)))
        meshes.append(dict(name=q["name"], primitives=[dict(attributes=dict(POSITION=put(v.astype("<f4"), 34962, "VEC3", 5126, True)), indices=put(f.astype("<u2" if len(v) < 65535 else "<u4").ravel(), 34963, "SCALAR", 5123 if len(v) < 65535 else 5125), material=mi[q["mat"]])], extras=dict(grade=q["grade"], group=q["group"]))); return len(meshes)-1
    for q in P:
        k = None
        for a in ([np.eye(4)] if one else q["at"]):
            tri += len(q["f"]); n = dict(name=q["name"], extras=dict(grade=q["grade"], group=q["group"]))
            if sheared(a): n["mesh"] = mesh(q, q["v"]@a[:3, :3].T+a[:3, 3], q["f"][:, ::-1] if np.linalg.det(a[:3, :3]) < 0 else q["f"])      # this format cannot slant a copy, so it gets a shape of its own
            else:
                if k is None: k = mesh(q, q["v"], q["f"])
                n["mesh"] = k
                if not np.array_equal(a, np.eye(4)): n["matrix"] = [round(float(x), 6) for x in a.T.ravel()]
            nodes.append(n)
    nodes.append(dict(name="starship", rotation=[-.5**.5, 0, 0, .5**.5], children=list(range(len(nodes)))))
    j = json.dumps(dict(asset=dict(version="2.0", generator="take_out.py"), scene=0, scenes=[dict(nodes=[len(nodes)-1])], nodes=nodes, meshes=meshes, materials=mats, accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(b)+(-len(b)) % 4)]), separators=(",", ":")).encode(); j += b" "*(-len(j) % 4); b.extend(b"\0"*(-len(b) % 4))
    out.write_bytes(struct.pack("<4sIIII", b"glTF", 2, 12+8+len(j)+8+len(b), len(j), 0x4E4F534A)+j+struct.pack("<II", len(b), 0x004E4942)+bytes(b)); return tri
def main():
    a = sys.argv[1:]; one = "--one" in a; g = a[a.index("--grade")+1] if "--grade" in a else "ABCD"; a = [x for i, x in enumerate(a) if x != "--one" and x != "--grade" and (i == 0 or a[i-1] != "--grade")]; names = sorted(p.stem for p in D.glob("*.json"))
    if a and a[0] in ("-h", "--help"): sys.exit(__doc__)
    if not a:
        for n in names: J = json.loads((D/f"{n}.json").read_text()); c = collections.Counter(); [c.update({q["grade"]: q["n"]}) for q in J]; print(f"{n:16s}{sum(c.values()):8,} pieces  "+"  ".join(f"{k} {c[k]:,}" for k in "ABCD" if c[k]))
        return print("\npython3 take_out.py --help")
    pick = names if a[0] == "all" else a[0].split(",")
    for n in pick:
        if n not in names: sys.exit(f"no group called {n!r}. There are: "+", ".join(names))
    w = a[1].lower() if len(a) > 1 else ""; P = [q for n in pick for q in group(n) if w in q["name"].lower() and q["grade"] in g]
    if not P: sys.exit("no piece by that name; run it with the group alone to see them all")
    if len(a) < 3:
        for q in P: s = q["v"].max(0)-q["v"].min(0); print(f"{q['n']:6,} x {q['name']:52.52s} {q['grade']}  {q['mat']:14s}{s[0]:7.3f} x {s[1]:6.3f} x {s[2]:6.3f} m")
        return
    out = pathlib.Path(a[2]); n = sum(1 if one else len(q["at"]) for q in P)
    if out.suffix.lower() not in (".glb", ".stl"): sys.exit("the file must end in .glb or .stl")
    t = (stl if out.suffix.lower() == ".stl" else glb)(P, out, one); print(f"{out}: {n:,} pieces, {len(P)} shapes, {t:,} triangles, {out.stat().st_size/1e6:.1f} MB")
if __name__ == "__main__":
    try: main(); sys.stdout.flush()
    except BrokenPipeError: sys.stderr.close()

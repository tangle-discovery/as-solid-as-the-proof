"""The seven pictures. blender -b -t 24 -P rebuild/pictures.py -- <hero|cutaway|exploded|closeup-engines|closeup-tiles|closeup-truss|closeup-mount> out=... px=900 spp=32 [frost=.8] [mods=a,b] [skip=c] [bevel=.004] [steam=0] [thr=.5]
Everything solid is ours, from rebuild/parts. Sky, land, water, steam, fire, hall and lamps belong to the picture. Pieces smaller than thr dots on the picture are left out of that picture.
The cutaway needs `python` with manifold3d on the PATH: this same file, run as `python rebuild/pictures.py cut <module> ...`, takes the slice out of the real solids and keeps the cut faces apart so that they can be painted."""
import json, math, os, pathlib, re, subprocess, sys, time, numpy as np
RB = pathlib.Path(os.environ.get("STARSHIP_OUT") or pathlib.Path(__file__).resolve().parent/"solids"); MOD = RB/"mod"; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent))
from rebuild import layout as LA
G = LA.GROUND; rad = math.radians; t00 = time.time()
SLICE = (88., 212.)                                    # the wedge taken out of the cutaway
PAD = r"mount|tower|arm|carriage|ground|plant|pad|chop|sqd"    # modules that stay at the site
WHOLE = r"satellite|simulator|dispenser|transfer tube|end collar|bellows|limit rod|hoop joint|end flare|methane landing"; DROP = r"^(gridfins|flaps)$"; BAY = dict(booster_engines=4.3, ship_engines=3.7)   # kept whole; modules whose parts are taken away whole if they sit in the slice; engines stay whole inside this radius
def say(*a): print(f"[{time.time()-t00:5.0f} s]", *a, flush=True)
def parts(names=None, skip=""):                        # kept a second time as one block per module, because opening thousands of small arrays takes long
    import pickle
    import numpy.core as nc; [sys.modules.setdefault("numpy._core"+k, v) for k, v in (("", nc), (".multiarray", nc.multiarray), (".numeric", nc.numeric), ("._multiarray_umath", nc._multiarray_umath))] if np.__version__ < "2" else None   # blocks may come from the newer numpy outside Blender
    out = []; (RB/"block").mkdir(exist_ok=True)
    for p in sorted(MOD.glob("*.json")):
        n = p.stem; z = p.with_suffix(".npz"); k = RB/"block"/f"{n}.pkl"
        if names and n not in names or skip and re.search(skip, n) or not z.exists() or ".tmp" in n: continue
        try:
            if not k.exists() or k.stat().st_mtime < z.stat().st_mtime:
                J = json.loads(p.read_text()); Z = np.load(z); q = [dict(mod=n, i=i, name=j["name"], mat=j["mat"], v=Z[f"{i}v"], f=Z[f"{i}f"], at=Z[f"{i}a"].astype(float)) for i, j in enumerate(J)]; t = k.with_suffix(f".{os.getpid()}"); t.write_bytes(pickle.dumps(q, 5)); t.replace(k)
            out += pickle.loads(k.read_bytes())
        except Exception as e: say("could not read", n, e)
    return out
# ---- cutting, in plain python
def cut_module(n):
    import manifold3d as m3
    src = MOD/f"{n}.npz"; dst = RB/"cut"/f"{n}.npz"; dst.parent.mkdir(exist_ok=True)
    if dst.exists() and dst.stat().st_mtime > src.stat().st_mtime: return
    a0, a1 = (rad(a) for a in SLICE); wedge = m3.Manifold.extrude(m3.CrossSection([[(0, 0)]+[(40*math.cos(a), 40*math.sin(a)) for a in np.linspace(a0, a1, 9)]]), 160).translate((0, 0, -20)).as_original(); wid = wedge.original_id(); n0 = np.array([-math.sin(a0), math.cos(a0)]); n1 = np.array([math.sin(a1), -math.cos(a1)]); A = {}; k = nc = 0
    for q in parts([n]):
        P = np.einsum("nij,vj->nvi", q["at"][:, :3, :3], q["v"].astype(float))+q["at"][:, None, :3, 3] if len(q["at"])*len(q["v"]) < 4e7 else None; keep = []; tag = n+" "+q["name"]
        for j, a in enumerate(q["at"]):
            w = P[j] if P is not None else q["v"]@a[:3, :3].T+a[:3, 3]; d0, d1 = w[:, :2]@n0, w[:, :2]@n1; inside = (d0 > 0) & (d1 > 0)
            if re.search(WHOLE, tag, re.I) or n in BAY and math.hypot(*w[:, :2].mean(0)) < BAY[n]: keep.append(j); continue
            if re.search(DROP, n) or len(q["at"]) > 400:
                c = w.mean(0)
                if not (c[:2]@n0 > 0 and c[:2]@n1 > 0): keep.append(j)
                continue
            if inside.all(): continue
            if (d0 <= 0).all() or (d1 <= 0).all(): keep.append(j); continue
            s = m3.Manifold(m3.Mesh(w.astype(np.float32), q["f"].astype(np.uint32) if np.linalg.det(a[:3, :3]) > 0 else q["f"][:, ::-1].astype(np.uint32)))
            if s.status() != m3.Error.NoError or s.is_empty(): (keep.append(j) if inside.mean() < .5 else None); continue
            r = (s.as_original()-wedge).to_mesh(); nc += 1; ids = np.repeat(np.asarray(r.run_original_id), np.diff(np.asarray(r.run_index))//3)
            f = np.asarray(r.tri_verts)
            if not len(f): continue
            sec = ids == wid; o = np.argsort(sec, kind="stable"); A[f"c{k}v"], A[f"c{k}f"], A[f"c{k}s"], A[f"c{k}i"] = np.asarray(r.vert_properties)[:, :3].astype("f4"), f[o].astype("i4"), int((~sec).sum()), q["i"]; k += 1
        A[f"k{q['i']}"] = np.array(keep, int)
    A["n"] = k; np.savez(dst, **A); say("cut", n, nc, "pieces")
if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "cut": __import__("multiprocessing").Pool(6).map(cut_module, sys.argv[2:], 1); sys.exit()
# ---- steam, in plain python: heaps of round heads, each made of smaller heads, rolling out of the two open sides of the mount. Shape by eye after photographs, not computed
def make_steam(dst, VX=.25, seed=11):
    from scipy.ndimage import zoom
    g = np.random.default_rng(seed); lo = np.array([-64., -118., 0.]); n = np.ceil(np.array([128., 236., 50.])/VX).astype(int); x, y, z = (lo[i]+VX*np.arange(n[i], dtype="f4") for i in range(3)); d = np.full(n, -9., "f4")
    def ball(c, r):
        i0 = np.maximum(0, ((c-r-1-lo)/VX).astype(int)); i1 = np.minimum(n, ((c+r+1-lo)/VX).astype(int)+1)
        if (i1 <= i0).any(): return
        s = tuple(slice(a, b) for a, b in zip(i0, i1)); dx, dy, dz = x[s[0]]-c[0], y[s[1]]-c[1], z[s[2]]-c[2]; np.maximum(d[s], r-np.sqrt(dx[:, None, None]**2+dy[None, :, None]**2+dz[None, None, :]**2), out=d[s])
    def unit(up=.75): v = g.normal(size=3); v[2] = abs(v[2])*up-.2; return v/np.linalg.norm(v)
    def head(c, R, lev, out):
        ball(c, R)
        if lev == 0 or R < .5: return
        for _ in range((0, 9, 11, 12)[lev]): u = unit()+out*.35; u /= np.linalg.norm(u); q = R*g.uniform(.30, .56); head(c+u*(R*1.02-q*.35), q, lev-1, u)
    for k in range(230):                                   # many heads, half sunk in one another, so that they merge into one bank on each side
        sd = -1 if k % 2 else 1; r = 20+g.gamma(2.6, 13); r = min(r, 100); a = g.normal(0, .42)*min(1, r/40); top = 9+31*math.exp(-((r-48)/24)**2); R = g.uniform(3.2, 6.2)*(1+r/85); R = min(R, 12.5, top*.55+1); c = np.array([math.sin(a)*r, sd*math.cos(a)*r, 0]); c[2] = max(R*.2, g.uniform(0, 1)**.7*(top-R)); head(c, R, 2, np.array([math.sin(a), sd*math.cos(a), .1]))
    def noise(cell):
        s = np.ceil(n*VX/cell).astype(int)+3; a = zoom(g.normal(size=s).astype("f4"), n/s+.02, order=1, mode="nearest", grid_mode=True)[:n[0], :n[1], :n[2]]; return a/a.std()
    for cell, amp in ((3.2, .80), (1.7, .50), (.9, .30), (.5, .17)): d += amp*(1-1.5*np.abs(noise(cell)))      # puckered like cauliflower: round outside, sharp in the folds
    thin = np.clip((d+1.6)/2.2, 0, 1)*np.clip(.8*noise(4.)+.5*noise(1.4)-.2, 0, 1)*.05                         # thin veils between the heads
    print("heads", flush=True)
    X, Y, Z = x[:, None, None], y[None, :, None], z[None, None, :]; ay = np.abs(Y); half = np.maximum(np.abs(X), ay); keep = (half > 17.4-.609*Z); w = 4.2+.22*np.maximum(0, ay-8); core = 1-np.sqrt((X/w)**2+((Z-3.5-.12*np.maximum(0, ay-14))/(4.2+.16*np.maximum(0, ay-8)))**2); f = np.clip(core*1.2+.25*noise(2.5)+.18*noise(.9), 0, 1)*np.clip((33-ay)/10, 0, 1)*(ay > 4); f[np.broadcast_to((~keep) & (np.abs(X) > 4.8), f.shape)] = 0
    den = np.maximum(np.clip(d/.4, 0, 1), thin); den = np.maximum(den*np.clip(1-2.2*f, 0, 1), .25*f); den[np.broadcast_to((~keep) & (np.abs(X) > 4.8), den.shape)] = 0; den[den < .006] = 0; f[f < .02] = 0; np.savez(dst, d=den.astype("f4"), f=f.astype("f4"), lo=np.array([lo[0], lo[1], G], "f4"), vx=VX); print(den.shape, (den > 0).mean(), flush=True)
if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "steam": make_steam(RB/"steam.npz", float(sys.argv[2]) if len(sys.argv) > 2 else .25); sys.exit()
import bpy
from mathutils import Matrix, Vector
from rebuild import look
SKY = r'''
float fbm(point p, int oct){ float a=.5,s=0; point q=p; for(int i=0;i<oct;i++){ s+=a*noise("perlin",q); q=q*2.03+vector(3.1,1.7,5.3); a*=.5;} return s; }
float puff(point p){ float a=.5,s=0; point q=p; for(int i=0;i<6;i++){ s+=a*(1-1.9*fabs(noise("perlin",q))); q=q*2.07+vector(3.1,1.7,.7); a*=.5;} return s*.62; }
shader sky(vector D=0, int kind=0, float az=0, output color C=0)
{ vector d=normalize(D); float hu=max(d[2],0); float ca=cos(az), sa=sin(az); point q=point((d[0]*ca+d[1]*sa)/(hu+.10),(-d[0]*sa+d[1]*ca)/(hu+.10),0);
  if(kind==0){ color s=mix(color(.40,.185,.11),color(.27,.150,.135),smoothstep(0,.05,hu)); s=mix(s,color(.105,.098,.140),smoothstep(.04,.14,hu)); s=mix(s,color(.038,.055,.105),smoothstep(.12,.30,hu)); s=mix(s,color(.013,.024,.060),smoothstep(.3,.8,hu));
    float w=fbm(point(q[0]*.42,q[1]*.95,1)+.6*vector(noise("perlin",q*.5),noise("perlin",q*.5+7),0),7); float cl=smoothstep(.0,.36,w+.04)*smoothstep(.02,.12,hu); color lit=mix(color(.50,.22,.12),color(.30,.17,.16),smoothstep(.05,.3,hu)); lit=mix(lit,color(.10,.095,.135),smoothstep(.3,.8,hu)); C=mix(s,lit,.72*cl);
    if(d[2]<0) C=mix(C,color(.045,.036,.030),smoothstep(0,.02,-d[2])); }
  else if(kind==1){ color s=mix(color(.50,.67,.90),color(.165,.37,.82),smoothstep(0,.15,hu)); s=mix(s,color(.10,.26,.66),smoothstep(.10,.45,hu)); s=mix(s,color(.04,.12,.42),smoothstep(.4,1.,hu));
    float el=asin(clamp(d[2],-1,1))*57.29578, A=atan2(d[1],d[0])*57.29578;                      /* degrees: heaps of far cloud with flat feet, thin high cloud above */
    float w=fbm(point(q[0]*.55,q[1]*1.1,3)+.5*vector(noise("perlin",q*.5),noise("perlin",q*.5+7),0),7); C=mix(s,color(.74,.77,.81),.55*smoothstep(.05,.42,w)*smoothstep(.10,.30,hu));
    float bases[3]={1.0,2.6,5.8}; float ks[3]={.62,.34,.19}; float hz[3]={.62,.36,.16};
    for(int i=2;i>=0;i--){ point c=point(A*ks[i]*.62,el*ks[i]*1.25,i*7.7+az*.13); float D=puff(c), top=puff(c+vector(.10,.16,.05)); float ht=(el-bases[i])*ks[i]; float cov=D-.30-.30*ht-.42*(1-smoothstep(-.02,.10,ht))+.26*noise("perlin",point(A*.05*(i+1),i*3.1,2)); float al=smoothstep(.0,.10,cov); float lit=clamp(.55+2.6*(D-top)+.30*ht,0,1); color cc=mix(color(.44,.51,.62),color(1.02,.99,.95),lit); cc=mix(cc,s*1.05,hz[i]); C=mix(C,cc,al); }
    C=mix(C,color(.60,.69,.80),.65*exp(-pow(max(el,0)/.9,2)));
    if(d[2]<0) C=mix(color(.42,.42,.40),color(.20,.17,.13),smoothstep(0,.06,-d[2])); }
  else { float a=atan2(d[1],d[0]); C=mix(color(.020,.024,.032),color(.006,.007,.009),smoothstep(-.2,.6,d[2])); C+=color(.055,.065,.085)*exp(-pow(d[2]/.05,2)); C+=color(.12,.11,.10)*smoothstep(.80,.95,sin(a*3+az))*smoothstep(.05,.2,d[2])*(1-smoothstep(.35,.6,d[2])); } }
'''
LAND = r'''
float fbm(point p, int oct){ float a=.5,s=0; point q=p; for(int i=0;i<oct;i++){ s+=a*noise("perlin",q); q=q*2.03+vector(3.1,1.7,5.3); a*=.5;} return s; }
shader land(point Q=0, output color Col=0, output float Rough=.8, output float Height=0)
{ point p=point(Q[0],Q[1],0); float d=hypot(p[0],p[1]); float w=fbm(point(p[0]*.0030,p[1]*.0062,2)+.35*vector(fbm(p*.008,3),fbm(p*.008+9,3),0),6); float chan=fabs(fbm(p*.0045+vector(4,9,0),6)); float dry=smoothstep(260,120,d);
  float water=smoothstep(.02,.055,w+.10*(1-smoothstep(0,.05,chan))-.35*dry); float grass=smoothstep(-.03,.10,-w+.5*fbm(p*.03,5)-.06)*smoothstep(120,240,d); float g2=fbm(p*.35,5), g3=fbm(p*3.,4);
  color mud=mix(color(.21,.165,.120),color(.33,.285,.225),clamp(.5+1.6*fbm(p*.05,5),0,1)); mud*=1+.35*g2+.25*g3; color gr=mix(color(.055,.060,.018),color(.125,.120,.040),clamp(.5+1.6*g2,0,1))*(1+.6*g3); color c=mix(mud,gr,grass); float wet=smoothstep(.0,.9,water); c=mix(c,color(.045,.050,.048),wet);
  Col=c; Rough=mix(.92,.07,wet); Height=(1-wet)*(.10*g2+.03*g3)+wet*.012*noise("perlin",p*1.7); }
'''
def osl(tree, name, src):
    tx = bpy.data.texts.get(name) or bpy.data.texts.new(name); tx.clear(); tx.write(src); s = tree.nodes.new("ShaderNodeScript"); s.mode = "INTERNAL"; s.script = tx; s.update(); return s
def link(ob): bpy.context.scene.collection.objects.link(ob); return ob
def sky(az, strength=1., kind=1):                      # az = where the clouds point, degrees
    sc = bpy.context.scene; w = bpy.data.worlds.new("sky"); sc.world = w; w.use_nodes = True; t = w.node_tree; s = osl(t, "sky.osl", SKY); s.inputs["kind"].default_value = kind; s.inputs["az"].default_value = rad(az); tc = t.nodes.new("ShaderNodeTexCoord"); t.links.new(tc.outputs["Generated"], s.inputs["D"]); b = t.nodes["Background"]; t.links.new(s.outputs["C"], b.inputs["Color"]); b.inputs["Strength"].default_value = strength; w.cycles.sampling_method = "MANUAL"; w.cycles.sample_map_resolution = 512
def ground(z=G-.05):
    me = bpy.data.meshes.new("land"); s = 30000; me.from_pydata([(-s, -s, z), (s, -s, z), (s, s, z), (-s, s, z)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new("land"); m.use_nodes = True; t = m.node_tree; o = osl(t, "land.osl", LAND); g = t.nodes.new("ShaderNodeNewGeometry"); t.links.new(g.outputs["Position"], o.inputs["Q"]); b = t.nodes["Principled BSDF"]; bu = t.nodes.new("ShaderNodeBump"); bu.inputs["Distance"].default_value = 1.
    for a, c in (("Col", b.inputs["Base Color"]), ("Rough", b.inputs["Roughness"]), ("Height", bu.inputs["Height"])): t.links.new(o.outputs[a], c)
    t.links.new(bu.outputs[0], b.inputs["Normal"]); me.materials.append(m); return link(bpy.data.objects.new("land", me))
def sun(az, el, e, col=(1, .93, .84), size=.53): s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); s.data.energy = e; s.data.color = col; s.data.angle = rad(size); a, b = rad(az), rad(el); s.rotation_euler = Vector((math.cos(a)*math.cos(b), math.sin(a)*math.cos(b), math.sin(b))).to_track_quat("Z", "Y").to_euler(); return link(s)
def area(p, aim, e, sx, sy, c=(1, 1, 1), seen=False): l = bpy.data.objects.new("lamp", bpy.data.lights.new("lamp", "AREA")); l.data.shape = "RECTANGLE"; l.data.size, l.data.size_y = sx, sy; l.data.energy = e; l.data.color = c; l.location = p; l.rotation_euler = (Vector(p)-Vector(aim)).to_track_quat("Z", "Y").to_euler(); l.visible_camera = seen; return link(l)
def point(p, e, r, c): l = bpy.data.objects.new("glow", bpy.data.lights.new("glow", "POINT")); l.data.energy = e; l.data.shadow_soft_size = r; l.data.color = c; l.location = p; l.visible_camera = False; return link(l)
def camera(eye, aim, lens, asp, fstop=None, shift=(0, 0), level=False):
    sc = bpy.context.scene; c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); link(c); sc.camera = c; c.location = eye; d = Vector(eye)-Vector(aim)
    if level: d.z = 0
    c.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); c.data.sensor_width = 36; c.data.lens = lens; c.data.clip_start = .05; c.data.clip_end = 1e5; c.data.shift_x, c.data.shift_y = shift
    if fstop: c.data.dof.use_dof = True; c.data.dof.focus_distance = (Vector(eye)-Vector(aim)).length; c.data.dof.aperture_fstop = fstop
    bpy.context.view_layer.update(); return c
CROP = None                                            # x0,x1,y0,y1 as fractions: one strip of a large picture (renders/join.py puts them together)
def film(out, px, spp, asp, exposure=0., bounces=5):
    sc = bpy.context.scene; r = sc.render; r.engine = "CYCLES"; c = sc.cycles; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.adaptive_min_samples = min(spp, 12); c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = bounces; c.diffuse_bounces = 4; c.glossy_bounces = bounces; c.transparent_max_bounces = 24; c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False; c.blur_glossy = .5
    r.resolution_x, r.resolution_y, r.resolution_percentage = px, round(px/asp), 100; r.image_settings.file_format = "PNG"; r.filepath = str(out); sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = exposure
    if CROP: r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = CROP; return
    sc.use_nodes = True; t = sc.node_tree; N, L = t.nodes, t.links; rl = next(n for n in N if n.type == "R_LAYERS"); co = next(n for n in N if n.type == "COMPOSITE")      # a real lens: slightly dark corners, a trace of colour at the edges
    ld = N.new("CompositorNodeLensdist"); ld.inputs["Dispersion"].default_value = .004; el = N.new("CompositorNodeEllipseMask"); el.width = .95; el.height = .95; bl = N.new("CompositorNodeBlur"); bl.use_relative = True; bl.factor_x = bl.factor_y = 34; bl.filter_type = "FAST_GAUSS"; mx = N.new("CompositorNodeMixRGB"); mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = .28; L.new(rl.outputs["Image"], ld.inputs["Image"]); L.new(el.outputs[0], bl.inputs[0]); L.new(ld.outputs[0], mx.inputs[1]); L.new(bl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], co.inputs[0])
# ---- putting the pieces down
MESH = {}; HIDE = np.bool_(True)                    # HIDE: what lies inside the closed hull cannot be seen, so it is left out (not in the cutaway or the exploded picture)
def mesh(key, v, f, mats, nsec=None, angle=32):
    if key in MESH: return MESH[key]
    me = bpy.data.meshes.new(str(key)); me.vertices.add(len(v)); me.vertices.foreach_set("co", np.asarray(v, np.float32).ravel()); me.loops.add(len(f)*3); me.loops.foreach_set("vertex_index", np.asarray(f, np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, len(f)*3, 3, dtype=np.int32)); me.polygons.foreach_set("loop_total", np.full(len(f), 3, np.int32)); [me.materials.append(m) for m in mats]
    if nsec is not None: me.polygons.foreach_set("material_index", (np.arange(len(f)) >= nsec).astype(np.int32))
    me.update(calc_edges=True); me.shade_smooth(); me.set_sharp_from_angle(angle=rad(angle)); MESH[key] = me; return me
def put(key, me, at, col):
    for i, a in enumerate(at): o = bpy.data.objects.new(f"{me.name[:40]} {i}", me); o.matrix_world = Matrix(a.tolist()); col.objects.link(o)
def seen(q, at, px, thr):                              # which copies are large enough on the picture, and near enough to its edge, to be worth keeping
    sc = bpy.context.scene; cam = sc.camera; lo, hi = q["v"].min(0), q["v"].max(0); c, R = (lo+hi)/2, float(np.linalg.norm(hi-lo))/2; e = np.sort(hi-lo); s = np.linalg.norm(at[:, :3, 0], axis=1); P = at[:, :3, :3]@c+at[:, :3, 3]; M = np.array(cam.matrix_world.inverted()); Q = P@M[:3, :3].T+M[:3, 3]; D = np.maximum(np.linalg.norm(Q, axis=1)-R*s, .3); f = cam.data.lens/36*px; big = 2*R*s/D*f; wide = max(e[1], .3*e[2])*s/D*f; ok = (big > thr*2) & (wide > thr*.5); hx = 18/cam.data.lens; hy = hx/1.0; z = np.maximum(-Q[:, 2], .01); m = 1.25; out = ((Q[:, 2] > R*s) | (np.abs(Q[:, 0]/z-2*hx*cam.data.shift_x) > hx*m+2*R*s/z) | (np.abs(Q[:, 1]/z-2*hx*cam.data.shift_y) > hy*m+2*R*s/z)); vv = q["v"][np.linspace(0, len(q["v"])-1, min(len(q["v"]), 240)).astype(int)]; r_ = np.zeros(len(at))
    for k in range(0, len(at), 500): W = np.einsum("nij,vj->nvi", at[k:k+500, :2, :3], vv)+at[k:k+500, None, :2, 3]; r_[k:k+500] = np.hypot(W[..., 0], W[..., 1]).max(1)      # the farthest point of each piece from the axis
    zz = P[:, 2]+R*s; h_ = np.clip(zz-LA.S_RINGS_TOP, 0, 13); wall = np.sqrt(LA.NOSE_RHO**2-h_**2)-(LA.NOSE_RHO-4.5); hid = HIDE & (R*s < 1.2) & (r_ < wall-.09) & (((P[:, 2] > 8.5) & (P[:, 2] < 67.5)) | ((P[:, 2] > 79) & (zz < 122))); return ok & ~hid & (~out | (R*s > 1.2))
def lay_down(ps, M, px, thr=.5, move=None, key=""):    # move(q, at) -> new placements
    n = tot = 0; cols = {}
    for q in ps:
        at = q["at"] if move is None else move(q, q["at"]); tot += len(at)
        if not len(at): continue
        at = at[seen(q, at, px, thr)]
        if not len(at): continue
        if q["mod"] not in cols: cols[q["mod"]] = bpy.data.collections.new(q["mod"])
        ma = "grass" if q["mod"] == "plant" and re.search(r"grass|turf|scrub|bush|tuft|reed", q["name"]) else "dune" if q["mod"] == "plant" and re.search(r"dune|sand|beach", q["name"]) else "tint" if re.search(r"heat tint|weld halo", q["name"]) else "paint_grey" if q["mod"] == "tower" and "armour" in q["name"] and q["mat"] in ("rust", "concrete_clad") else q["mat"]; me = mesh((q["mod"], q["i"], key), q["v"], q["f"], [M[ma]]); put(q["name"], me, at, cols[q["mod"]]); n += len(at)
    for c in cols.values(): bpy.context.scene.collection.children.link(c)      # only now: hanging each object into a scene one by one costs time that grows with the square of their number
    say("placed", n, "of", tot, "copies from", len({q["mod"] for q in ps}), "modules"); return n
def render(): say("render"); bpy.ops.render.render(write_still=True); say("done")
# ---- fire and steam
def steam(density=1.5, glow=3.2):
    Z = np.load(RB/"steam.npz"); vx = float(Z["vx"]); f = RB/f"steam-{vx:.2f}.vdb"
    if not f.exists() or f.stat().st_mtime < (RB/"steam.npz").stat().st_mtime:
        try: import openvdb
        except ImportError: import pyopenvdb as openvdb
        gs = []
        for k, n in (("d", "density"), ("f", "fire")): g = openvdb.FloatGrid(); g.copyFromArray(Z[k]); g.prune(.01); g.name = n; g.transform = openvdb.createLinearTransform([[vx, 0, 0, 0], [0, vx, 0, 0], [0, 0, vx, 0], [0, 0, 0, 1]]); g.gridClass = openvdb.GridClass.FOG_VOLUME; gs.append(g)
        openvdb.write(str(f), grids=gs)
    vo = bpy.data.volumes.new("steam"); vo.filepath = str(f); ob = link(bpy.data.objects.new("steam", vo)); ob.location = Z["lo"].tolist(); m = bpy.data.materials.new("steam"); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links; N.remove(N["Principled BSDF"]); pv = N.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value = density; pv.inputs["Anisotropy"].default_value = .0
    ge = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(ge.outputs["Position"], sp.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = G; mr.inputs["From Max"].default_value = G+15; L.new(sp.outputs["Z"], mr.inputs["Value"]); cr = N.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements; e[0].color = (.985, .955, .90, 1); e[1].color = (1., .980, .945, 1); L.new(mr.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], pv.inputs["Color"])      # tan dust low down, white above
    a = N.new("ShaderNodeAttribute"); a.attribute_name = "fire"
    def mt(op, x, y): n = N.new("ShaderNodeMath"); n.operation = op; [L.new(v, n.inputs[i]) if not isinstance(v, float) else setattr(n.inputs[i], "default_value", v) for i, v in enumerate((x, y))]; return n.outputs[0]
    L.new(mt("MULTIPLY", mt("POWER", a.outputs["Fac"], 1.5), 9.*glow), pv.inputs["Emission Strength"]); r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].color = (1, .24, .035, 1); e[1].position = .95; e[1].color = (1, .50, .15, 1); L.new(a.outputs["Fac"], r.inputs["Fac"]); L.new(r.outputs["Color"], pv.inputs["Emission Color"]); L.new(pv.outputs[0], N["Material Output"].inputs["Volume"]); vo.materials.append(m); vo.render.step_size = 1.; c = bpy.context.scene.cycles; c.volume_step_rate = 1.; c.volume_max_steps = 192; c.volume_bounces = 14; c.max_bounces = 14; return ob
def jets(engines, z0=0., n=9., r=.95):                 # one soft cone of light under each bell
    fl = bpy.data.materials.new("fire"); fl.use_nodes = True; t = fl.node_tree; N, L = t.nodes, t.links; N.remove(N["Principled BSDF"]); em, tr, mi, lw, tc, sp, ra = (N.new("ShaderNode"+k) for k in ("Emission", "BsdfTransparent", "MixShader", "LayerWeight", "TexCoord", "SeparateXYZ", "ValToRGB")); lw.inputs["Blend"].default_value = .35; L.new(tc.outputs["Generated"], sp.inputs[0]); e = ra.color_ramp.elements; e[0].color = (1, .34, .08, 1); e[1].color = (.80, .72, 1, 1); k = e.new(.45); k.color = (1, .55, .2, 1); L.new(sp.outputs["Z"], ra.inputs["Fac"]); L.new(ra.outputs["Color"], em.inputs["Color"]); em.inputs["Strength"].default_value = 60; a = N.new("ShaderNodeMath"); a.operation = "SUBTRACT"; a.inputs[0].default_value = 1; L.new(lw.outputs["Facing"], a.inputs[1]); b = N.new("ShaderNodeMath"); b.operation = "MULTIPLY"; L.new(a.outputs[0], b.inputs[0]); L.new(sp.outputs["Z"], b.inputs[1]); L.new(b.outputs[0], mi.inputs[0]); L.new(tr.outputs[0], mi.inputs[1]); L.new(em.outputs[0], mi.inputs[2]); L.new(mi.outputs[0], N["Material Output"].inputs["Surface"])
    w = [2*math.pi*k/24 for k in range(24)]; me = bpy.data.meshes.new("jet"); me.from_pydata([(q*math.cos(t), q*math.sin(t), h) for q, h in ((r, -n/2), (.60, n/2)) for t in w], [], [(k, (k+1) % 24, 24+(k+1) % 24, 24+k) for k in range(24)]); me.materials.append(fl); me.shade_smooth()
    for x, y in engines: f = link(bpy.data.objects.new("jet", me)); f.location = (x*1.05, y*1.05, z0-n/2); f.visible_diffuse = f.visible_shadow = f.visible_volume_scatter = False
# ---- the pictures
def frame_at(name, M): e = link(bpy.data.objects.new(name, None)); e.matrix_world = M; bpy.context.view_layer.update(); return e
def hero(o, px, spp):                                  # daylight, 1,500 m away, long lens, eye 3.2 m above the ground
    AZ, FR, PX, PZ = (float(x) for x in o.get("view", "218,175,20,60").split(",")); a = rad(AZ); DIST = float(o.get("dist", 1500)); asp = 1.5; eye = Vector((math.cos(a)*DIST, math.sin(a)*DIST, G+3.2)); camera(eye, (0, 0, eye.z), 36*DIST/(FR*asp), asp, 8, (PX/(FR*asp), (PZ-eye.z)/(FR*asp)), True); M = look.mats(frost=float(o.get("frost", 1))); film(o["out"], px, spp, asp, float(o.get("expo", .8))); ps = parts(o.get("mods") and o["mods"].split(","), o.get("skip", "tanks|payload"))
    for q in ps:                                       # the lorry beside the mount would not stand there now
        if q["mod"] == "plant" and re.search(r"^(truck|cab |trailer|steel pipe load|tyre$|wheel rim)", q["name"]): q["at"] = q["at"][np.hypot(q["at"][:, 0, 3], q["at"][:, 1, 3]) > 60]
    lay_down(ps, M, px, float(o.get("thr", .5))); ground()
    sky(AZ, .92, 1); sun(AZ+75, 20, 5.4, (1, .94, .85)); point((0, 0, -4), 1.5e5, 2.5, (1, .42, .13)) if o.get("steam", "1") != "0" else None
    next(n for n in M["lamp"].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = 3.
    if o.get("steam", "1") != "0": steam(); jets(LA.B_ENGINES); [point((x, y*k, G+h), e, 3., (1, .40, .10)) for y in (-1, 1) for x, k, h, e in ((0, 19, 7, 3.5e5), (-6, 26, 11, 3.2e5), (4, 34, 12, 1.6e5))]      # one glow inside the cloud at each opening
    render()
def hall():
    M = {}
    def m(n, c, r, me=0): x = bpy.data.materials.new(n); x.use_nodes = True; b = x.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = me; return x
    kw = dict(look.S["concrete"]); look.S["concrete"] = dict(kw, base=(.085, .085, .088), base2=(.062, .062, .065), rough=.42, chip=0, rust=0., streak=0.); fl = look.mats(tag=" hall", only=("concrete", "paint_grey", "paint_black", "rubber")); look.S["concrete"] = kw; wl = m("hall wall", (.20, .225, .245), .8); fc = fl["concrete"]
    def box(c, s, ma, bv=.04): me = bpy.data.meshes.new("box"); q = [(i*s[0]/2, j*s[1]/2, k*s[2]/2) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]; me.from_pydata(q, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.materials.append(ma); o = link(bpy.data.objects.new("box", me)); o.location = c; b = o.modifiers.new("edge", "BEVEL"); b.width = bv; b.segments = 2; return o
    box((30, 0, -.5), (400, 300, 1), fc); box((30, 62, 25), (400, 1, 80), wl)
    for x in range(-60, 160, 11): box((x, 60.6, 25), (.5, 1.2, 80), fl["paint_grey"])
    return fl, box
def cutaway(o, px, spp):
    global HIDE; HIDE = np.bool_(False)
    asp = 1.6; ZC = 9.6; ST = dict(b=(0., -4.77), s=(27., -58.)); names = [p.stem for p in sorted(MOD.glob("*.json")) if not re.search(PAD, p.stem) and not re.search(o.get("skip") or "^$", p.stem)]; subprocess.run(["python", str(HERE/"pictures.py"), "cut", *names], check=False, env=dict(os.environ, SLOT_HELD="geo")); film(o["out"], px, spp, asp, float(o.get("expo", .3)))
    camera((-31, -56, 45), (30, 9.5, 6.8), 47, asp, None); LAY = {k: np.array([[0, 0, 1, xo], [1, 0, 0, y0], [0, 1, 0, ZC], [0, 0, 0, 1.]]) for k, (y0, xo) in ST.items()}; Ms = {k: look.mats(frame_at("axes "+k, Matrix(LAY[k].tolist())), tag=" "+k, inside=True) for k in ST}; thr = float(o.get("thr", .5)); ps = parts(names); by = {(q["mod"], q["i"]): q for q in ps}
    for k in ST:
        side = (lambda z: z < 72.0) if k == "b" else (lambda z: z >= 72.0)
        def mv(q, at, k=k, side=side): at = at[KEEP.get((q["mod"], q["i"]), slice(None))]; z = (at[:, :3, :3]@((q["v"].min(0)+q["v"].max(0))/2)+at[:, :3, 3])[:, 2]; A = LAY[k].copy(); A[0, 3] += 5.*(q["mod"] == "hotstage"); return A@at[side(z)]      # the lattice ring stands 5 m clear of the booster, or its dome would hide it
        KEEP = {}; CUTS = []
        for n in names:
            f = RB/"cut"/f"{n}.npz"
            if not f.exists(): continue
            Z = np.load(f)
            for key in Z.files:
                if key[0] == "k": KEEP[(n, int(key[1:]))] = Z[key]
            for c in range(int(Z["n"])):
                v = Z[f"c{c}v"]
                if side((v[:, 2].min()+v[:, 2].max())/2): CUTS.append((n, c, int(Z[f"c{c}i"]), v, Z[f"c{c}f"], int(Z[f"c{c}s"])))
        lay_down(ps, Ms[k], px, thr, mv, k); col = bpy.data.collections.new("cut "+k)
        for n, c, i, v, f, s in CUTS: put("cut", mesh((n, "cut", c), v, f, [Ms[k][by[(n, i)]["mat"]], Ms[k]["section"]], s), [LAY[k]+np.array([[0, 0, 0, 5.*(n == "hotstage")]]+[[0]*4]*3)], col)
        bpy.context.scene.collection.children.link(col); say("cut pieces", k, len(CUTS))
    fl, box = hall()
    def saddle(x, y0, w=1.3):                          # a curved steel cradle with a rubber pad, on two legs and a foot
        for r0, r1, ma, ww in ((4.62, 4.72, "rubber", w), (4.72, 5.02, "paint_grey", w*.8)):
            t = np.radians(np.linspace(222, 318, 33)); P = [(x+d, y0+r*math.cos(a), ZC+r*math.sin(a)) for a in t for r in (r0, r1) for d in (-ww/2, ww/2)]; F = [(4*i+p, 4*i+q, 4*i+4+q, 4*i+4+p) for i in range(32) for p, q in ((0, 1), (1, 3), (3, 2), (2, 0))]+[(0, 2, 3, 1), (128, 129, 131, 130)]; me = bpy.data.meshes.new("saddle"); me.from_pydata(P, [], F); me.materials.append(fl[ma]); link(bpy.data.objects.new("saddle", me))
        for d in (-2.5, 2.5): h = ZC-math.sqrt(4.95**2-2.5**2); box((x, y0+d, h/2), (.5, .5, h), fl["paint_grey"]); box((x, y0+d, .12), (1.1, 1.1, .24), fl["paint_grey"])
        box((x, y0, .45), (.4, 5.4, .4), fl["paint_grey"]); box((x, y0, 2.6), (.3, 5., .3), fl["paint_grey"])
    [saddle(x, ST[k][0]) for k, xs in (("b", (29.5, 53.)), ("s", (31., 45.))) for x in xs]
    em = bpy.data.materials.new("strip lamp"); em.use_nodes = True; pb = em.node_tree.nodes["Principled BSDF"]; pb.inputs["Emission Color"].default_value = (.92, .96, 1, 1); pb.inputs["Emission Strength"].default_value = 5.
    for y, z in ((61., 17), (61., 27), (30, 40), (10, 42), (-12, 42), (-34, 40)): [box((x, y, z), (9., .35, .2), em, .02) for x in range(-50, 150, 12)]
    j = bpy.data.materials.new("joint"); j.use_nodes = True; j.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.012, .012, .012, 1); [box((x, 0, .001), (.03, 200, .004), j, 0) for x in range(-60, 150, 6)]; [box((40, y, .001), (240, .03, .004), j, 0) for y in range(-60, 60, 6)]
    area((40, -40, 46), (32, 10, 8), 2.6e5, 90, 22, (1, .93, .84)); area((-40, -20, 16), (10, 6, 8), 26000, 18, 10, (.62, .76, 1)); area((34, 52, 36), (34, 16, 8), 34000, 70, 3, (.80, .88, 1)); sky(0, .35, 2); render()
ROW = dict(tanks=(0, 0, 19), payload=(0, -4, 19), booster_hull=(0, 0, 0), booster_engines=(-15, 0, 0), gridfins=(0, 0, 0), booster_ext=(0, -4, -19), hotstage=(8, 0, 0), ship_engines=(17, 0, 0), ship_hull=(28, 0, 0), heatshield=(28, -4, -19), flaps=(28, 0, 0), mount=(176, 0, -34), tower=(12, 14, -48), arms=(-28, -6, -48))       # exploded: metres along the rocket's axis, away from us, and up the picture
def exploded(o, px, spp):                              # the rocket's axis lies along the picture; every module floats off along its own direction
    global HIDE; HIDE = np.bool_(False); asp = 1.6; film(o["out"], px, spp, asp, float(o.get("expo", .3))); names = o["mods"].split(",") if "mods" in o else list(ROW); ps = parts(names, o.get("skip", "")); lay = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])
    camera(tuple(float(x) for x in o.get("eye", "34,-245,60").split(",")), tuple(float(x) for x in o.get("aim", "82,0,-17").split(",")), float(o.get("lens", 45)), asp); used = {q["mat"] for q in ps}
    def off(m): T = np.eye(4); T[:3, 3] = ROW.get(m, (0, 0, 40)); return T
    sets = {k: look.mats(frame_at("axes "+k, Matrix((off(m)@lay).tolist())), tag=" "+k, only=used|{"tint"}) for k, m in (("b", "booster_hull"), ("s", "ship_hull"), ("h", "heatshield"))}
    for m in names:
        def mv(q, at, m=m):
            if m in ("gridfins", "flaps"):             # these also step outward, each on its own side
                c = at[:, :3, :3]@((q["v"].min(0)+q["v"].max(0))/2)+at[:, :3, 3]; a = np.degrees(np.arctan2(c[:, 1], c[:, 0]))%360; w = np.radians(np.round(a/90)*90 if m == "gridfins" else np.where(c[:, 2] > 100, np.where(a < 180, 112, 248), np.where(a < 180, 90, 270))); T = np.repeat(np.eye(4)[None], len(at), 0); d = 4.5 if m == "gridfins" else 4.; T[:, 0, 3], T[:, 1, 3] = d*np.cos(w), d*np.sin(w); at = T@at
            return off(m)@lay@at
        lay_down([q for q in ps if q["mod"] == m], sets["h" if m == "heatshield" else "s" if m in ("ship_hull", "flaps") else "b"], px, float(o.get("thr", .5)), mv, m)
    sky(0, .9, 2); area((40, -130, 130), (80, 0, -15), 1.8e6, 190, 60, (1, .95, .88)); area((230, 60, 50), (80, 0, -15), 4e5, 60, 90, (.6, .75, 1)); area((60, 120, 10), (75, 0, -20), 2e5, 180, 20, (.75, .85, 1)); render()
def close(o, px, spp, eye, aim, lens, asp=1.5, frost=0., sun_=(300, 32, 4.2), expo=.8, skip="", fstop=None, sky_=1.1):
    if "eye" in o: eye = tuple(float(x) for x in o["eye"].split(","))
    if "aim" in o: aim = tuple(float(x) for x in o["aim"].split(","))
    camera(eye, aim, float(o.get("lens", lens)), asp, fstop); film(o["out"], px, spp, asp, float(o.get("expo", expo))); sk = "|".join(x for x in (skip, o.get("skip", "")) if x); lay_down(parts(o.get("mods") and o["mods"].split(","), sk), look.mats(frost=float(o.get("frost", frost)), bevel=float(o.get("bevel", .004))), px, float(o.get("thr", .5))); ground(); sky(210, sky_, 1); sun(*(float(x) for x in o["sun"].split(",")) if "sun" in o else sun_)
P = {"hero": hero, "cutaway": cutaway, "exploded": exploded}
def closeup_engines(o, px, spp): close(o, px, spp, (-8.5, -9.5, -6.2), (.2, 0, 2.0), 48, sun_=(265, 14, 5.), skip="mount|tanks|payload"); area((0, 0, G+1.5), (0, 0, 0), 420, 18, 18, (1, .82, .62)); render()      # the lamp is the light thrown back by the pad
def closeup_tiles(o, px, spp): a, b = rad(252), rad(263); close(o, px, spp, (12*math.cos(a), 12*math.sin(a), 99.4), (4.3*math.cos(b), 4.3*math.sin(b), 101.4), 50, sun_=(300, 28, 5.), skip="tanks|payload"); render()
def closeup_truss(o, px, spp): a = rad(218); close(o, px, spp, (300*math.cos(a), 300*math.sin(a), G+3), (.6, -.8, 69.9), 600, sun_=(293, 20, 5.2), skip="tanks|payload"); render()      # 300 m away, 600 mm lens, 18 m wide
def closeup_mount(o, px, spp): a = rad(230); close(o, px, spp, (27*math.cos(a), 27*math.sin(a), 9.5), (0, 0, 2.4), 42, sun_=(285, 30, 5.), skip="tanks|payload"); render()
P.update({"closeup-engines": closeup_engines, "closeup-tiles": closeup_tiles, "closeup-truss": closeup_truss, "closeup-mount": closeup_mount})
if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--")+1:]; o = dict(a.split("=", 1) for a in A[1:]); o.setdefault("out", str(RB/"pics"/f"{A[0]}.png")); pathlib.Path(o["out"]).parent.mkdir(exist_ok=True); CROP = [float(x) for x in o["crop"].split(",")] if "crop" in o else None; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.engine = "CYCLES"; bpy.context.scene.cycles.shading_system = True; P[A[0]](o, int(o.get("px", 900)), int(o.get("spp", 32)))

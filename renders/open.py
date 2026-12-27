"""The same machine lying in two halves in a dark hall, cut open along the side that faces us. blender -b -P renders/open.py -- <scratch folder> <out.png> <width> <samples>
White parts are the ones we found no public proof for: their shape is a guess. The hall, the cradles, the light and the person belong to the picture."""
import pathlib, sys
H0 = pathlib.Path(__file__).resolve().parent; __file__ = str(H0/"hero.py"); exec(open(H0/"hero.py").read().split("SHOW_UNK =")[0])
ZC = 9.6; ST = {"b": (0., -4.77), "s": (27., -72.+14)}      # each stage: how far back it lies, where along the hall it starts
A0, A1 = math.radians(88), math.radians(212)                 # the slice we took out
def opened(m, y0):
    m = m.copy(); t = m.node_tree; N, L = t.nodes, t.links; out = N["Material Output"]; sh = out.inputs["Surface"].links[0].from_socket; g = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Position"], sp.inputs[0])
    def f(op, a, b=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    an = f("ARCTAN2", f("SUBTRACT", sp.outputs["Z"], ZC), f("SUBTRACT", sp.outputs["Y"], y0)); an = f("MODULO", f("ADD", an, 2*math.pi), 2*math.pi)
    k = f("MULTIPLY", f("GREATER_THAN", an, A0), f("LESS_THAN", an, A1)); tr = N.new("ShaderNodeBsdfTransparent"); mi = N.new("ShaderNodeMixShader"); L.new(k, mi.inputs["Fac"]); L.new(sh, mi.inputs[1]); L.new(tr.outputs[0], mi.inputs[2]); L.new(mi.outputs[0], out.inputs["Surface"]); return m
CUT = {"ring", "dome_up", "dome_dn", "dome_layer", "nose", "nosetip", "nstr", "strB", "strP", "ribF", "ribC", "ribA", "ribB", "dbl", "baf", "closeout", "paint", "rim", "ia", "port", "strutL", "strutR", "fitting", "patch_up", "patch_low", "pline", "hcone", "shield_b", "race", "brace", "cover_aft", "cover_fwd", "hinge_aft", "hinge_fwd"}; SKIP = {"door"}
MAT.update(unk=mat("no public proof", (.62, .61, .58), .55), tube=dirt(mat("tube", (.50, .48, .45), .26, 1.), .6, .25), power=dirt(mat("power head", (.34, .32, .30), .32, 1.), 3., .4), sat=mat("model satellites", (.10, .11, .13), .35, .6), sat2=mat("model satellites 2", (.10, .11, .13), .35, .6), bell=dirt(mat("bell", (.42, .33, .25), .24, 1.), 2, .3))
for k, (y0, xo) in ST.items():
    m = hull.copy(); o = next(n for n in m.node_tree.nodes if n.type == "SCRIPT"); [setattr(o.inputs[a], "default_value", v) for a, v in dict(frosty=0., lie=1., y0=y0, zc=ZC, xo=xo).items()]; MAT["hull"+k] = m
cache, cm = {}, {}
def mesh(n):
    if n not in cache: m = bpy.data.meshes.new(n); m.from_pydata(Z[n+"/v"].tolist(), [], Z[n+"/f"].tolist()); m.update(); m.shade_smooth(); m.set_sharp_from_angle(angle=math.radians(28)); m.materials.append(None); cache[n] = m
    return cache[n]
def rot(r): X, Y, Q = (Matrix.Rotation(math.radians(a), 4, ax) for a, ax in zip(r, "XYZ")); return X @ Y @ Q
for q in P["objects"]:
    k, s, c = q["id"][0], q["shape"], q["col"]
    if k not in ST or s in SKIP: continue
    y0, xo = ST[k]; lay = Matrix(((0, 0, 1, xo), (1, 0, 0, y0), (0, 1, 0, ZC), (0, 0, 0, 1))); c = "hull"+k if c in ("steel", "dome") and s not in ("strutL", "strutR") else c
    if c not in MAT: c = "steel2"
    key = (c, k, s in CUT)
    if key not in cm: cm[key] = opened(MAT[c], y0) if s in CUT else MAT[c]
    ob = bpy.data.objects.new(q["id"], mesh(s)); ob.matrix_world = lay @ Matrix.Translation(q["pos"]) @ rot(q["rot"]); sc.collection.objects.link(ob); ob.material_slots[0].link = "OBJECT"; ob.material_slots[0].material = cm[key]
# ---- the hall
fl = dirt(mat("hall floor", (.075, .075, .078), .36), .9, .16); wl = dirt(mat("hall wall", (.035, .037, .042), .8), .1, .4); cr = dirt(mat("cradle", (.05, .05, .055), .5, .4), .6, .4)
def box(c, s, m): bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.scale = s; o.data.materials.append(m); bpy.ops.object.transform_apply(location=False, scale=True); bv = o.modifiers.new("edge", "BEVEL"); bv.width = .04; bv.segments = 2; return o
box((30, 0, -.5), (400, 300, 1), fl); box((30, 62, 25), (400, 1, 80), wl)
for x in range(-60, 160, 11): box((x, 60.6, 25), (.7, 1.6, 80), cr)
for k, xs in (("b", (9, 33, 55)), ("s", (22, 39, 52))):
    y0, _ = ST[k]
    for x in xs: box((x, y0, 2.52), (.9, 6.4, 5.04), cr); box((x, y0, .25), (1.8, 9.5, .5), cr)
pm = mat("person", (.03, .03, .035), .8); hv = mat("vest", (.75, .22, .03), .7); foot = Vector((9., -12., 0))
def blob(p, sx, m): bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, location=foot+Vector((p[0], 0, p[1]))); o = bpy.context.object; o.scale = sx; o.data.shade_smooth(); o.data.materials.append(m)
for q in ((-.12, .45), (.12, .45)): blob(q, (.10, .11, .48), pm)
blob((0, 1.16), (.22, .16, .36), hv); blob((-.27, 1.10), (.06, .07, .34), pm); blob((.27, 1.10), (.06, .07, .34), pm); blob((0, 1.64), (.11, .12, .14), pm)
def area(p, aim, e, sx, sy, c): l = bpy.data.objects.new("lamp", bpy.data.lights.new("lamp", "AREA")); l.data.shape = "RECTANGLE"; l.data.size, l.data.size_y = sx, sy; l.data.energy = e; l.data.color = c; l.location = p; l.rotation_euler = (Vector(p)-Vector(aim)).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(l)
area((52, -34, 40), (34, 8, 8), 70000, 60, 6, (1, .90, .78)); area((-40, -20, 16), (10, 6, 8), 15000, 18, 10, (.62, .76, 1)); area((34, 52, 36), (34, 16, 8), 34000, 70, 3, (.80, .88, 1))
w = bpy.data.worlds.new("dark"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs["Color"].default_value = (.010, .012, .016, 1)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.location = (-31, -56, 45); aim = Vector((29.5, 9.5, 6.4)); cam.rotation_euler = (cam.location-aim).to_track_quat("Z", "Y").to_euler(); cam.data.sensor_width = 36; cam.data.lens = 43; cam.data.clip_end = 1000; cam.data.dof.use_dof = True; cam.data.dof.focus_distance = (cam.location-Vector((12, 0, 8))).length; cam.data.dof.aperture_fstop = .35
cy.samples = SPP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .04; cy.adaptive_min_samples = min(SPP, 12); cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.max_bounces = 6; cy.transparent_max_bounces = 16; cy.sample_clamp_indirect = 5; cy.caustics_reflective = False
r = sc.render; r.resolution_x, r.resolution_y = WPX, round(WPX/1.6); r.resolution_percentage = 100; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = float(os.environ.get("EXPO", .3)); r.image_settings.file_format = "PNG"; r.filepath = OUT; bpy.ops.render.render(write_still=True)

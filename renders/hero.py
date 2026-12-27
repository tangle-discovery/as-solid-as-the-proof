"""Step 2: the photograph. blender -b -P renders/hero.py -- <scratch folder> <out.png> <width> <samples> [x0 x1 y0 y1 as fractions] [save.blend]
Everything solid is ours, from cad/. Ground, water, sky, steam and light belong to the picture."""
import bpy, json, math, os, pathlib, sys, numpy as np
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index("--")+1:]; S = pathlib.Path(A[0]); OUT = A[1]; WPX = int(A[2]); SPP = int(A[3]); CROP = [float(x) for x in A[4:8]] if len(A) >= 8 else None; BLEND = next((a for a in A if a.endswith(".blend")), None)
H = pathlib.Path(__file__).resolve().parent; P = json.load(open(H.parent/"cad/out/placements.json")); Z = np.load(S/"mesh.npz"); G = P["zg0"]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.shading_system = True
def mat(name, col=(.5, .5, .5), rough=.5, metal=0., **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    for k, v in kw.items(): b.inputs[k.replace("_", " ")].default_value = v
    return m
def dirt(m, scale=1.2, amt=.5, bump=.0):          # uneven colour and roughness, so nothing is one flat tone
    t = m.node_tree; N, L = t.nodes, t.links; b = N["Principled BSDF"]; g = N.new("ShaderNodeNewGeometry"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 6; L.new(g.outputs["Position"], n.inputs["Vector"])
    c = tuple(b.inputs["Base Color"].default_value); r = b.inputs["Roughness"].default_value; ra = N.new("ShaderNodeValToRGB"); e = ra.color_ramp.elements; e[0].position, e[1].position = .32, .68; e[0].color = tuple(x*(1-amt) for x in c[:3])+(1,); e[1].color = tuple(min(1, x*(1+amt*.6)) for x in c[:3])+(1,); L.new(n.outputs["Fac"], ra.inputs["Fac"]); L.new(ra.outputs["Color"], b.inputs["Base Color"])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = r-.1; mr.inputs["To Max"].default_value = min(1, r+.18); L.new(n.outputs["Fac"], mr.inputs["Value"]); L.new(mr.outputs["Result"], b.inputs["Roughness"]); return m
def osl(name, file, **ex):
    m = mat(name); t = m.node_tree; o = t.nodes.new("ShaderNodeScript"); o.mode = "EXTERNAL"; o.filepath = str(H/file); o.update(); b = t.nodes["Principled BSDF"]
    for a, c in (("Col", "Base Color"), ("Metal", "Metallic"), ("Rough", "Roughness")):
        if a in o.outputs: t.links.new(o.outputs[a], b.inputs[c])
    bp = t.nodes.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = 1.; bp.inputs["Strength"].default_value = 1.; t.links.new(o.outputs["Height"], bp.inputs["Height"]); t.links.new(bp.outputs["Normal"], b.inputs["Normal"]); return m
hull, clad = osl("hull", "hull.osl"), osl("cladding", "clad.osl")
apron = dirt(mat("wet apron", (.075, .068, .058), .42), .11, .7); MAT = dict(steel=hull, clad=clad, apron=apron, steel2=dirt(mat("plain steel", (.46, .45, .43), .34, 1.), .8, .3), tile=dirt(mat("tile", (.02, .021, .024), .5), 2.5, .4), flap=dirt(mat("flap steel", (.42, .41, .39), .36, 1.), .7, .3), dark=dirt(mat("dark", (.045, .045, .05), .5, .6), 1., .4), fin=dirt(mat("fin", (.20, .20, .20), .45, 1.), 1.5, .4),
  arm=dirt(mat("arm paint", (.052, .055, .062), .5, .1), .6, .5), tower=dirt(mat("tower paint", (.075, .078, .085), .52, .15), .35, .5), steelwork=dirt(mat("steelwork", (.16, .15, .14), .55, .5), .5, .5), concrete=dirt(mat("concrete", (.21, .20, .185), .85), .25, .45), bell=dirt(mat("bell", (.35, .28, .22), .3, 1.), 2, .3), dome=mat("dome", (.5, .5, .5), .3, 1.), unk=dirt(mat("unlabelled", (.18, .18, .18), .5, .7), 1., .3))
SHOW_UNK = {"bqd", "clamp", "qd", "closeout", "actu", "catchpin"}; SKIP = {"nstr", "strB", "strP", "sim", "pezframe", "pcol", "baf", "xband", "xfer", "manifold", "puck", "power_sl", "power_vac", "bell_vac", "shield_b", "thrust_plate", "dome_dn", "drogue"}
cache = {}; bells = []
def mesh(n):
    if n not in cache:
        m = bpy.data.meshes.new(n); m.from_pydata(Z[n+"/v"].tolist(), [], Z[n+"/f"].tolist()); m.update(); m.shade_smooth(); m.set_sharp_from_angle(angle=math.radians(28)); cache[n] = m
    return cache[n]
def rot(r): X, Y, Q = (Matrix.Rotation(math.radians(a), 4, ax) for a, ax in zip(r, "XYZ")); return X @ Y @ Q
for q in P["objects"]:
    s, c = q["shape"], q["col"]
    if s == "bell_sl" and q["pos"][2] < 5: bells.append(q["pos"])
    if s in SKIP or (c == "unk" and s not in SHOW_UNK) or c in ("sat", "sat2"): continue
    if s == "mount": c = "clad"
    if s == "ground": c = "apron"
    if c == "steel" and s in ("rim", "strutL", "strutR"): c = "steel2"
    me = mesh(s); ob = bpy.data.objects.new(q["id"], me); ob.matrix_world = Matrix.Translation(q["pos"]) @ rot(q["rot"]); sc.collection.objects.link(ob)
    if not me.materials: me.materials.append(None)
    ob.material_slots[0].link = "OBJECT"; ob.material_slots[0].material = MAT[c if c in MAT else "steel2"]
# ---- place: wet flats to the horizon
bpy.ops.mesh.primitive_plane_add(size=60000, location=(0, 0, G-.05)); gr = bpy.context.object; wet = mat("wet flats", (.035, .032, .028), .6); gr.data.materials.append(wet); t = wet.node_tree; N, L = t.nodes, t.links; b = N["Principled BSDF"]
geo = N.new("ShaderNodeNewGeometry"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.045, .045, .045); L.new(geo.outputs["Position"], mp.inputs["Vector"]); n1 = N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.; n1.inputs["Detail"].default_value = 9; n1.inputs["Roughness"].default_value = .68; L.new(mp.outputs["Vector"], n1.inputs["Vector"])
r1 = N.new("ShaderNodeValToRGB"); r1.color_ramp.elements[0].position = .40; r1.color_ramp.elements[1].position = .56; L.new(n1.outputs["Fac"], r1.inputs["Fac"]); mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = .10; mr.inputs["To Max"].default_value = .75; L.new(r1.outputs["Color"], mr.inputs["Value"]); L.new(mr.outputs["Result"], b.inputs["Roughness"])
mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["A"].default_value = (.012, .014, .016, 1); mx.inputs["B"].default_value = (.060, .052, .040, 1); L.new(r1.outputs["Color"], mx.inputs["Factor"]); L.new(mx.outputs["Result"], b.inputs["Base Color"])
n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = .9; n2.inputs["Detail"].default_value = 4; L.new(geo.outputs["Position"], n2.inputs["Vector"]); ml = N.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; L.new(n2.outputs["Fac"], ml.inputs[0]); L.new(r1.outputs["Color"], ml.inputs[1]); bu = N.new("ShaderNodeBump"); bu.inputs["Distance"].default_value = .25; bu.inputs["Strength"].default_value = .6; L.new(ml.outputs["Value"], bu.inputs["Height"]); L.new(bu.outputs["Normal"], b.inputs["Normal"])
# ---- camera: level, far off, long lens
AZ, FR, PX, PZ = (float(x) for x in os.environ.get("VIEW", "222,156,20,57").split(","))   # where we stand (degrees), height of the frame, its middle (metres right of the ship, metres up)
az = math.radians(AZ); DIST = 520.; eye = Vector((math.cos(az)*DIST, math.sin(az)*DIST, G+13)); right = Vector((-math.sin(az), math.cos(az), 0)); 
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.location = eye; cam.rotation_euler = (math.pi/2, 0, az+math.pi/2); cam.data.sensor_width = 36; ASP = 1.5; cam.data.lens = 36*DIST/(FR*ASP); cam.data.shift_y = (PZ-eye.z)/(FR*ASP); cam.data.shift_x = PX/(FR*ASP); cam.data.clip_end = 1e5; cam.data.clip_start = 1; cam.data.dof.use_dof = True; cam.data.dof.focus_distance = DIST; cam.data.dof.aperture_fstop = 2.8
# ---- light: a low sun behind the camera's right shoulder, the evening sky, the engines
w = bpy.data.worlds.new("sky"); sc.world = w; w.use_nodes = True; t = w.node_tree; N, L = t.nodes, t.links; saz = az+math.radians(66)
def node(kind, **kw):
    n = N.new(kind)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def math_(op, a, b_=None):
    n = node("ShaderNodeMath", operation=op)
    for i, v in enumerate((a, b_)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n.outputs[0]
def ramp(f, *st):
    n = node("ShaderNodeValToRGB"); e = n.color_ramp.elements; L.new(f, n.inputs["Fac"])
    while len(e) < len(st): e.new(.5)
    for q, (p_, c_) in zip(e, st): q.position = p_; q.color = (*c_, 1)
    return n.outputs["Color"]
tc = node("ShaderNodeTexCoord"); sp = node("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sp.inputs["Vector"]); up = math_("MAXIMUM", sp.outputs["Z"], .0)
base = ramp(up, (0, (.34, .165, .115)), (.035, (.25, .150, .135)), (.10, (.105, .098, .135)), (.22, (.040, .055, .098)), (.6, (.014, .024, .055)))
k_ = math_("ADD", up, .06); cb = node("ShaderNodeCombineXYZ"); L.new(math_("DIVIDE", sp.outputs["X"], k_), cb.inputs[0]); L.new(math_("DIVIDE", sp.outputs["Y"], k_), cb.inputs[1])
mp0 = node("ShaderNodeMapping"); mp0.inputs["Rotation"].default_value = (0, 0, az+.35); mp0.inputs["Scale"].default_value = (.50, .24, 1); L.new(cb.outputs[0], mp0.inputs["Vector"]); cn = node("ShaderNodeTexNoise"); cn.inputs["Scale"].default_value = 1.5; cn.inputs["Detail"].default_value = 12; cn.inputs["Roughness"].default_value = .70; cn.inputs["Distortion"].default_value = 1.1; L.new(mp0.outputs[0], cn.inputs["Vector"])
cl = ramp(cn.outputs["Fac"], (.47, (0, 0, 0)), (.76, (1, 1, 1))); lit = ramp(up, (0, (.42, .19, .12)), (.10, (.34, .185, .155)), (.35, (.10, .095, .13))); mx = node("ShaderNodeMix", data_type="RGBA"); L.new(math_("MULTIPLY", cl, .75), mx.inputs["Factor"]); L.new(base, mx.inputs["A"]); L.new(lit, mx.inputs["B"]); bg = N["Background"]; L.new(mx.outputs["Result"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 1.05
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun); sun.data.energy = 2.6; sun.data.color = (1, .66, .42); sun.data.angle = math.radians(.6); d = Vector((math.cos(saz)*math.cos(math.radians(5)), math.sin(saz)*math.cos(math.radians(5)), math.sin(math.radians(5)))); sun.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "SUN")); sc.collection.objects.link(fill); fill.data.energy = .55; fill.data.color = (.62, .74, 1); fill.data.angle = math.radians(25); faz = az-math.radians(48); fill.rotation_euler = Vector((math.cos(faz)*.9, math.sin(faz)*.9, .42)).to_track_quat("Z", "Y").to_euler()   # the weak light
def lamp(p, e, r, c):
    l = bpy.data.objects.new("glow", bpy.data.lights.new("glow", "POINT")); l.data.energy = e; l.data.shadow_soft_size = r; l.data.color = c; l.location = p; sc.collection.objects.link(l); l.visible_camera = False
lamp((0, 0, -5), 3.5e5, 3.2, (1, .42, .13))
for y_, e_ in ((-23, 2.6e5), (23, 2.6e5), (-40, 2.2e5), (40, 2.2e5)): lamp((0, y_, G+9), e_, 3., (1, .24, .04))
# ---- the fire: one soft cone under each of the 33 bells
fl = bpy.data.materials.new("fire"); fl.use_nodes = True; t = fl.node_tree; N, L = t.nodes, t.links; N.remove(N["Principled BSDF"]); em = N.new("ShaderNodeEmission"); tr = N.new("ShaderNodeBsdfTransparent"); mi = N.new("ShaderNodeMixShader"); lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .35; tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sp.inputs["Vector"]); ra = N.new("ShaderNodeValToRGB"); e = ra.color_ramp.elements; e[0].color = (1, .34, .08, 1); e[1].color = (.80, .72, 1, 1); k = e.new(.8); k.color = (1, .80, .55, 1); k = e.new(.45); k.color = (1, .55, .20, 1); L.new(sp.outputs["Z"], ra.inputs["Fac"]); L.new(ra.outputs["Color"], em.inputs["Color"]); em.inputs["Strength"].default_value = 60
iv = N.new("ShaderNodeMath"); iv.operation = "MULTIPLY"; o1 = N.new("ShaderNodeMath"); o1.operation = "SUBTRACT"; o1.inputs[0].default_value = 1; L.new(lw.outputs["Facing"], o1.inputs[1]); L.new(o1.outputs["Value"], iv.inputs[0]); L.new(sp.outputs["Z"], iv.inputs[1]); L.new(iv.outputs["Value"], mi.inputs["Fac"]); L.new(tr.outputs[0], mi.inputs[1]); L.new(em.outputs[0], mi.inputs[2]); L.new(mi.outputs[0], N["Material Output"].inputs["Surface"])
bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=.95, radius2=.60, depth=9, end_fill_type="NOTHING"); c0 = bpy.context.object; c0.data.materials.append(fl); cm = c0.data; cm.shade_smooth(); bpy.data.objects.remove(c0)
for p in bells: f = bpy.data.objects.new("jet", cm); f.location = (p[0]*1.05, p[1]*1.05, p[2]-4.5); sc.collection.objects.link(f); f.visible_diffuse = f.visible_shadow = f.visible_volume_scatter = False
# ---- steam
CLEAR = os.environ.get("CLEAR")   # leave the steam out, to look at the machine
V = np.load(S/"steam.npz"); vd = S/f"steam-{os.getpid()}.vdb"   # one each, so that strips can run side by side
try: import openvdb
except ImportError: import pyopenvdb as openvdb
vx = float(V["vx"]); gs = []
for k_, n_ in (("d", "density"), ("f", "fire")):
    gd = openvdb.FloatGrid(); gd.copyFromArray(V[k_]); gd.prune(0.01); gd.name = n_; gd.transform = openvdb.createLinearTransform([[vx, 0, 0, 0], [0, vx, 0, 0], [0, 0, vx, 0], [0, 0, 0, 1]]); gd.gridClass = openvdb.GridClass.FOG_VOLUME; gs.append(gd)
openvdb.write(str(vd), grids=gs)
vo = bpy.data.volumes.new("steam"); vo.filepath = str(vd); vob = bpy.data.objects.new("steam", vo); vob.location = V["lo"].tolist(); vob.hide_render = bool(CLEAR); sc.collection.objects.link(vob); vm = bpy.data.materials.new("steam"); vm.use_nodes = True; t = vm.node_tree; t.nodes.remove(t.nodes["Principled BSDF"]); pv = t.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = (.985, .985, .99, 1); pv.inputs["Density"].default_value = .75; N, L = t.nodes, t.links; at = N.new("ShaderNodeAttribute"); at.attribute_name = "fire"; de = N.new("ShaderNodeAttribute"); de.attribute_name = "density"; L.new(math_("ADD", math_("MULTIPLY", math_("POWER", at.outputs["Fac"], 1.5), 2.6), math_("MULTIPLY", de.outputs["Fac"], .030)), pv.inputs["Emission Strength"]); L.new(ramp(at.outputs["Fac"], (0, (.60, .58, .72)), (.05, (1, .13, .015)), (.5, (1, .24, .03)), (.95, (1, .40, .085))), pv.inputs["Emission Color"]); pv.inputs["Anisotropy"].default_value = .1; t.links.new(pv.outputs[0], t.nodes["Material Output"].inputs["Volume"]); vo.materials.append(vm); vo.render.step_size = 2.8
cy.volume_step_rate = 1.; cy.volume_max_steps = 256; cy.volume_bounces = 1; cy.max_bounces = 6; cy.diffuse_bounces = 2; cy.glossy_bounces = 3; cy.transparent_max_bounces = 24; cy.sample_clamp_indirect = 6; cy.sample_clamp_direct = 0; cy.caustics_reflective = False
# ---- a person, for scale only: nobody may stand there when the engines light
pm = mat("person", (.03, .03, .035), .8); hv = mat("vest", (.75, .22, .03), .7); foot = right*-56+Vector((math.cos(az), math.sin(az), 0))*70; foot.z = G
def blob(p, sx, m, r=(0, 0, 0)): bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, location=foot+right*p[0]+Vector((0, 0, p[1])), rotation=r); o = bpy.context.object; o.scale = sx; o.data.shade_smooth(); o.data.materials.append(m)
for q in ((-.13, .42), (.13, .42)): blob(q, (.10, .10, .46), pm)
blob((0, 1.14), (.23, .17, .36), hv); blob((-.27, 1.10), (.065, .07, .34), pm); blob((.27, 1.10), (.065, .07, .34), pm); blob((0, 1.64), (.115, .12, .14), pm)
# ---- film
cy.samples = SPP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .06; cy.adaptive_min_samples = min(SPP, 8); cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; r = sc.render; r.resolution_x = WPX; r.resolution_y = round(WPX/ASP); r.resolution_percentage = 100; r.film_transparent = False; r.threads_mode = "AUTO"; r.use_persistent_data = True; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .3; r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "8"; r.filepath = OUT
if CROP: r.use_border = True; r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = CROP
if BLEND: bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)
bpy.ops.render.render(write_still=True)

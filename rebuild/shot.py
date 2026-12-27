"""Look at modules. blender -b -t 2 -P rebuild/shot.py -- out=x.png mods=mount,tower [az=230 el=12 at=0,0,60 wide=40] [px=700] [spp=12] [cut=az0,az1] [slab=x|y] [look=1]
az = where you stand (degrees, 0 = +x, 180 = heat-shield side, 270 = -y), el = how high above, at = what you look at, wide = metres across the picture. cut = leave out a slice of angle round the rocket's axis (e.g. 200,300).
only=text shows parts whose name holds the text; hide=text hides them. look=1 uses the picture-maker's rebuild/look.py materials."""
import bpy, json, math, os, pathlib, sys, numpy as np
from mathutils import Matrix, Vector
A = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--")+1:]); W = pathlib.Path(os.environ.get("STARSHIP_OUT") or pathlib.Path(__file__).resolve().parent/"solids")/"mod"; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; F = lambda k, d: [float(x) for x in A.get(k, d).split(",")]
C = dict(skin=(.60, .59, .57, .18, 1), steel=(.50, .49, .47, .32, 1), weld=(.38, .36, .33, .45, 1), machined=(.62, .62, .62, .15, 1), cast=(.33, .32, .31, .5, 1), forged=(.25, .24, .23, .45, 1), tile=(.025, .026, .03, .5, 0), tile_new=(.42, .42, .41, .6, 0), tile_old=(.05, .05, .052, .7, 0), felt=(.35, .33, .29, .95, 0), paint_black=(.02, .02, .022, .4, 0), paint_white=(.62, .62, .6, .4, 0), paint_grey=(.22, .23, .24, .45, 0), paint_tower=(.10, .105, .115, .5, 0), galv=(.46, .47, .48, .42, .9), rust=(.17, .075, .035, .85, 0), concrete=(.30, .285, .26, .9, 0), concrete_clad=(.25, .225, .19, .85, 0), concrete_new=(.42, .41, .39, .9, 0), asphalt=(.05, .05, .052, .9, 0), soil=(.16, .12, .08, .95, 0), copper=(.72, .36, .2, .3, 1), brass=(.65, .48, .2, .3, 1), rubber=(.02, .02, .02, .7, 0), glass=(.1, .12, .13, .05, 0), braid=(.42, .42, .42, .4, 1), cable=(.02, .02, .022, .6, 0), bell=(.34, .27, .21, .3, 1), bell_hot=(.28, .2, .22, .28, 1), insul=(.7, .69, .65, .8, 0), plate=(.6, .6, .58, .3, .8), red=(.5, .03, .02, .4, 0), yellow=(.62, .42, .03, .45, 0), wire=(.6, .6, .6, .3, 1), lamp=(1, .95, .85, .3, 0), water=(.02, .035, .04, .06, 0), plastic=(.1, .1, .1, .5, 0), satellite=(.12, .13, .15, .4, .5), section=(.55, .1, .04, .5, 0))
def mats():
    out = {}
    for k, (r, g, b, ro, me) in C.items():
        m = bpy.data.materials.new(k); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (r, g, b, 1); p.inputs["Roughness"].default_value = ro; p.inputs["Metallic"].default_value = me; out[k] = m
        if k == "lamp": p.inputs["Emission Color"].default_value = (1, .9, .7, 1); p.inputs["Emission Strength"].default_value = 6
    return out
def load(names, M, angles=None, only="", hide=""):  # every module's parts as linked copies
    n = 0; import re
    for name in names:
        if not (W/f"{name}.npz").exists(): print("no module", name); continue
        Z = np.load(W/f"{name}.npz"); J = json.loads((W/f"{name}.json").read_text()); col = bpy.data.collections.new(name)
        for i, j in enumerate(J):
            if only and only not in j["name"] or hide and re.search(hide, j["name"]): continue
            v, f, at = Z[f"{i}v"], Z[f"{i}f"], Z[f"{i}a"]; me = bpy.data.meshes.new(j["name"]); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel()); me.loops.add(len(f)*3); me.loops.foreach_set("vertex_index", f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, len(f)*3, 3)); me.polygons.foreach_set("loop_total", np.full(len(f), 3)); me.update(calc_edges=True); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(32)); me.materials.append(M[j["mat"]]); c = v.mean(0)
            for a in at:
                if angles:
                    w = a[:3, :3]@c+a[:3, 3]; q = math.degrees(math.atan2(w[1], w[0])) % 360
                    if angles[0] <= q <= angles[1]: continue
                o = bpy.data.objects.new(j["name"], me); o.matrix_world = Matrix(a.tolist()); col.objects.link(o); n += 1
        sc.collection.children.link(col)      # hung into the scene once, when full: one by one costs the square of the number
    return n
def camera(az, el, at, wide, asp=1.5, lens=85):
    az, el = math.radians(az), math.radians(el); d = Vector((math.cos(az)*math.cos(el), math.sin(az)*math.cos(el), math.sin(el))); dist = wide*lens/36; cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); cam.location = Vector(at)+d*dist; cam.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); cam.data.lens = lens; cam.data.clip_start = .05; cam.data.clip_end = 5000; sc.camera = cam; return cam
def main():
    M = mats()
    if A.get("look"): from rebuild import look; M = look.mats()
    n = load(A["mods"].split(","), M, F("cut", "0,0") if "cut" in A else None, A.get("only", ""), A.get("hide", "")); print("placed", n); az, el, wide, at = F("az", "230")[0], F("el", "12")[0], F("wide", "40")[0], F("at", "0,0,60"); camera(az, el, at, wide)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sp.inputs[0]); ra = N.new("ShaderNodeValToRGB"); e = ra.color_ramp.elements; e[0].position = .44; e[0].color = (.22, .21, .20, 1); e[1].position = .52; e[1].color = (.65, .68, .74, 1); q = e.new(.85); q.color = (.16, .24, .42, 1); mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -1; L.new(sp.outputs["Z"], mr.inputs["Value"]); L.new(mr.outputs[0], ra.inputs["Fac"]); L.new(ra.outputs["Color"], N["Background"].inputs["Color"]); N["Background"].inputs["Strength"].default_value = .8
    s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); s.data.energy = 3; s.data.angle = .02; a = math.radians(az+55); s.rotation_euler = Vector((math.cos(a), math.sin(a), .7)).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(s)
    r = sc.render; r.engine = "CYCLES"; c = sc.cycles; c.samples = int(A.get("spp", 12)); c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 4; r.resolution_x = int(A.get("px", 700)); r.resolution_y = round(r.resolution_x/1.5); r.filepath = A["out"]; sc.view_settings.view_transform = "AgX"; bpy.ops.render.render(write_still=True)
if __name__ == "__main__": main()

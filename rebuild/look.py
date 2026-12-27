"""Cycles materials at true scale for every name in kit.MATS. mats(frame=None, frost=0., bevel=0., tag="", inside=False) -> {name: material}.
frame = an empty that carries the rocket's own axes when a stage lies down or floats away (None = the rocket stands where the layout says). frost 0..1 = white over the booster's two cold tanks. inside=True makes tank walls and ribs dull for the cutaway. bevel = radius in metres of the soft edge on thick parts (0 = off, quicker). Three more names than the kit: grass, dune and tint (steel coloured by welding heat).
Tints, stains and dents follow rebuild/LOOK.md; their exact pattern is drawn by eye.
Test: blender -b -t 4 -P rebuild/look.py -- out.png [px=480 spp=8 bevel=.004]"""
import bpy
class X:                                               # a number inside the material: ordinary sums and functions become shader nodes
    T = None
    def __init__(s, k): s.k = k
    def __add__(a, b): return op("ADD", a, b)
    def __sub__(a, b): return op("SUBTRACT", a, b)
    def __rsub__(a, b): return op("SUBTRACT", b, a)
    def __mul__(a, b): return op("MULTIPLY", a, b)
    def __truediv__(a, b): return op("DIVIDE", a, b)
    def __neg__(a): return op("MULTIPLY", a, -1.)
    __radd__, __rmul__ = __add__, __mul__
def new(kind, **kw):
    n = X.T.nodes.new("ShaderNode"+kind)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def feed(sock, v):
    if isinstance(v, X): X.T.links.new(v.k, sock)
    elif isinstance(v, tuple): sock.default_value = (*v, 1) if len(sock.default_value) == 4 else v
    else: sock.default_value = v
def op(o, a, b=None, clamp=False):
    n = new("Math", operation=o, use_clamp=clamp); feed(n.inputs[0], a)
    if b is not None: feed(n.inputs[1], b)
    return X(n.outputs[0])
sin, cos, ab, fl, fr, ex, sq = (lambda a, o=o: op(o, a) for o in ("SINE", "COSINE", "ABSOLUTE", "FLOOR", "FRACT", "EXPONENT", "SQRT"))
lo, hi, gt, lt, md = (lambda a, b, o=o: op(o, a, b) for o in ("MINIMUM", "MAXIMUM", "GREATER_THAN", "LESS_THAN", "FLOORED_MODULO"))
def gauss(d, w): q = d*(1/w); return ex(-(q*q))
def clamp(a): return op("ADD", a, 0., True)
def step(a, b, x): n = new("MapRange", interpolation_type="SMOOTHSTEP"); feed(n.inputs["Value"], x); n.inputs["From Min"].default_value = a; n.inputs["From Max"].default_value = b; return X(n.outputs[0])
def lerp(a, b, t): return a+(b-a)*t
def mix(a, b, t): n = new("Mix", data_type="RGBA"); feed(n.inputs[0], t); feed(n.inputs[6], a); feed(n.inputs[7], b); return X(n.outputs[2])
def mul(a, b, t=1.): n = new("Mix", data_type="RGBA", blend_type="MULTIPLY"); feed(n.inputs[0], t); feed(n.inputs[6], a); feed(n.inputs[7], b); return X(n.outputs[2])
def gain(c, g): n = new("VectorMath", operation="SCALE"); feed(n.inputs[0], c); feed(n.inputs["Scale"], g); return X(n.outputs[0])
def vec(x, y, z): n = new("CombineXYZ"); [feed(i, v) for i, v in zip(n.inputs, (x, y, z))]; return X(n.outputs[0])
def xyz(v): n = new("SeparateXYZ"); feed(n.inputs[0], v); return tuple(X(q) for q in n.outputs)
def plus(v, w): n = new("VectorMath", operation="ADD"); feed(n.inputs[0], v); feed(n.inputs[1], w); return X(n.outputs[0])
def noise(v, scale=1., detail=3, w=None):              # about -.4 .. .4
    n = new("TexNoise", noise_dimensions="3D" if w is None else "4D"); feed(n.inputs["Vector"], v); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail
    if w is not None: feed(n.inputs["W"], w)
    return X(n.outputs[0])*2.-1.
def rnd(a, b=0.): n = new("TexWhiteNoise", noise_dimensions="2D"); feed(n.inputs[0], vec(a, b, 0.)); return X(n.outputs["Value"])
def hull(P, O, R, frost, inside=False):                        # thin rolled steel. Dots, stitches, tints and tone only on the hull itself (radius 4.5), plain bright sheet elsewhere
    x, y, z = xyz(P); r = sq(x*x+y*y); th = op("ARCTAN2", y, x); up = gt(z, 70.); on = gt(r, 4.462)*lt(r, 4.56)*gt(z, 4.7); on = hi(on, gt(z, 110.6)*gt(r, .6)); arc = th*4.5; RH = 1.834
    q = (z-lerp(4.77, 72., up))*(1/RH); k = fl(q); u = (q-k)*RH; ds = lo(u, RH-u)+gt(z, 68.93)*lt(z, 72.)+(1.-on); kk = lerp(R*97., k+up*50., on); hk = rnd(kk, 3.); h2 = rnd(kk, 9.)
    c = gain((.53, .517, .497), (hk-.5)*.15+1.+noise(vec(th*3., z*.35, 2.), 1.6, 2)*.08); ro = (hk-.5)*.06+.21+noise(vec(arc*1.3, z*.8, 4.), 1., 3)*.05
    fade = step(0., .16, ds); wob = sin(th*3.+hk*40.)*.0060+sin(th*7.+h2*40.)*.0032+(hk-.5)*.004*sin(u*1.7); shift = (sin(th*3.+h2*40.)*.022+sin(th*8.+hk*40.)*.013)*on; dent = noise(vec(x*.62, y*.62, z*.45), 1., 2, kk)*.0050+noise(vec(x, y, z*.8), 2.9, 1, kk)*.0013; h = shift+(wob+dent)*fade*lerp(.35, 1., on)-(1.-step(0., .10, ds))*.0025
    seam = 1.-step(.009, .022, ds); halo = gauss(ds, .034); wide = gauss(ds, .13); c = mul(c, (.88, .80, .68), halo*.4); c = mul(c, (.96, .92, .85), wide*.5); c = mix(c, (.34, .30, .26), seam*.4); ro = ro+seam*.22+halo*.05
    s = (th*(1/6.2831853)+.5)*200.; h = h+cos(s*6.2831853)*.00026*fade*on          # shallow pillows between the ribs inside; the weld dots, seam strips and beads themselves are real solids now
    w = noise(vec(arc*5., z*.10, 8.), 1.3, 4); run = step(.10, .40, w)*step(-.1, .3, noise(vec(th*2., z*.25, 5.), 1., 2)); c = mul(c, (.70, .60, .48), run*.6*on); ro = ro+run*.12
    smud = step(.08, .38, noise(vec(arc*2.2, z*2., 9.), 1., 4)); ro = ro+smud*.09; c = gain(c, 1.-smud*.10); foot = lerp(1.-step(5., 16., z), (1.-step(72., 78.5, z))*.8, up); c = mul(c, (.70, .58, .46), foot*(w*.6+.45)*on); ro = ro+foot*.09; m = 1.
    if frost > 0:                                      # one solid white belt under the fins, z 49 to 61.6: dead stop at a ring above, ragged below; a bare band z 44 to 49; under that white again, thinner and patchy
        rag = noise(vec(x*.33, y*.33, z*.22), 1., 4)*2.4+noise(vec(x*1.1, y*1.1, z*.8), 1.6, 3)*.7; belt = step(49.0, 49.4, z+rag*1.2)*(1.-step(61.58, 61.62, z))*on; low = step(7., 12., z+rag*2.5)*(1.-step(44.0, 44.06, z))*step(-1.9, -.7, rag+(z-26.)*.02)*.97*on; curd = noise(vec(x*1.3, y*1.3, z*1.2), 1.1, 4); f = hi(belt, low)*frost
        c = mix(c, gain((.84, .855, .87), curd*.25+.95), f); ro = ro+gt(z, 43.9)*lt(z, 49.6)*on*(1.-f)*.16; m = 1.-lo(f*1.15, 1.); ro = lerp(ro, .9, lo(f*1.6, 1.)); h = lerp(h, curd*.07, hi(belt, low*.7))
    if inside: t = lt(r, 1.7); ro = lerp(ro+.21, ro, t); h = h*lerp(.10, .5, t); c = gain(c, 1.12)            # tank walls seen from inside: dull rolled sheet; only the transfer tube stays a mirror
    return c, m, ro, h
def stuff(P, O, R, e, kind=0, base=(.5,)*3, base2=(.4,)*3, metal=0., rough=.5, var=.2, objvar=.15, streak=0., rust=0., chip=0., amp=0., scale=20.):
    x, y, z = xyz(P); J = plus(O, vec(R*37., R*91., R*53.)); tone = 1.+(R-.5)*2*objvar; m = float(metal); h = None
    if kind == 4:                                      # one tile per object
        g = rnd(R*913.7, 5.); band = noise(vec(0., 0., z), .55, 0); ox, oy, oz = xyz(J); c = gain(base, tone+band*.35); ro = (g-.5)*.24+rough; sc = step(.16, .30, noise(vec(ox*9., oy*9., oz*4.), 1., 3)); c = mix(c, (.050, .048, .047), sc*.35); ro = ro+sc*.12
        th = op("ARCTAN2", y, x); run = step(.10, .42, noise(vec(th*22., z*.18, 2.), 1.3, 3)); c = mix(c, (.060, .056, .050), run*.30); n = noise(J, 34., 2); h = n*.0006; c = mix(c, base2, step(.34, .40, n)*.5); return c, 0., ro, h
    if kind == 7:                                      # bell: even satin blue-black; the inside darker with soot the deeper it goes
        ox, oy, oz = xyz(O); n = noise(vec(ox*2., oy*2., oz*.3), 40., 1); soot = noise(vec(ox*3., oy*3., oz*2.5+R*9.), 1., 3); c = gain(mix(base, base2, step(0., .9, oz+soot*.25)), 1.+(R-.5)*.06+soot*.10); return c, m, n*.04+soot*.05+rough, n*.0002
    if kind == 6:                                      # concrete and weathered cladding
        a, b = x+y, x-y; big = noise(P, .22, 4); st = noise(vec(a*1.9, b*1.9, z*.13), 1., 4); fine = noise(P, 9., 4); pore = step(.22, .36, noise(P, 37., 0)); lift = md(z+14.43, 1.5); pour = 1.-step(.008, .03, lo(lift, 1.5-lift)); nz = xyz(X(new("NewGeometry").outputs["Normal"]))[2]; wall = lt(ab(nz), .8)
        c = gain(mix(base, base2, clamp(big*1.6+.5)), tone+fine*.25); c = mul(c, (.42, .36, .30), clamp(st*2.2*streak)); c = mix(c, (.055, .045, .04), clamp((big+.10)*1.7*rust)); c = gain(c, 1.-pore*.25-pour*wall*.35*streak); ro = fine*.12+rough; h = fine*.0025-pore*.002-pour*wall*.004*streak
        if chip: pud = step(.10, .18, noise(plus(P, (5., 2., 0.)), .13, 4))*gt(nz, .9); c = gain(c, 1.-pud*.5); ro = lerp(ro, .16, pud*.8); h = h*(1.-pud)
        return c, 0., ro, h
    n = noise(J, 6., 3); n1 = noise(P, .9, 3); c = gain(mix(base, base2, clamp((n1*4.+n*.8)*(var/.2)*.8+.5)), tone); ro = n*.12+n1*.05+rough
    if kind == 2: v = new("TexVoronoi"); feed(v.inputs["Vector"], J); v.inputs["Scale"].default_value = scale; i = xyz(X(v.outputs["Color"]))[0]; c = gain(mix(base2, base, i), tone); ro = ro+(i-.5)*.16; h = i*.0002          # zinc spangle
    elif kind == 3: ox, oy, oz = xyz(J); w = hi(sin((ox+oy+oz)*scale)*sin((ox+oy-oz)*scale), 0.); c = gain(c, w*.8+.45); h = w*amp          # braid
    elif kind == 5: oz = xyz(J)[2]; l = noise(vec(0., 0., oz), scale*20, 2); ro = ro+l*.06; h = l*amp          # turned
    elif amp: h = noise(J, scale, 2)*amp
    if streak: st = noise(vec((x+y)*7., (x-y)*7., z*.35), 1., 3); c = mul(c, (.52, .42, .33), clamp(st*2.4*streak)); ro = ro+hi(st, 0.)*.2*streak
    if rust: k_ = noise(plus(P, J), 2.3, 5); ru = step(.40-.42*rust, .55-.42*rust, k_+(e*.3 if e is not None else 0.)); c = mix(c, gain((.17, .070, .030), n*.8+1.), ru*.85); m = (1.-ru)*m; ro = lerp(ro, .88, ru)
    if chip: ch = step(.40-.2*chip, .43-.2*chip, noise(J, 14., 3)+(e*.5*chip if e is not None else 0.)); c = mix(c, (.30, .28, .26), ch); ro = lerp(ro, .5, ch); nz = xyz(X(new("NewGeometry").outputs["Normal"]))[2]; du = step(-.2, .7, nz); c = mix(c, (.24, .20, .155), du*(n1*.4+.24)); ro = ro+du*.12
    if e is not None and metal > .5: c = mix(c, (.75, .73, .70), e*.35); ro = ro-e*.06
    return c, m, ro, h
K = dict  # kind 0 plain, 2 spangle, 3 braid, 4 tile, 5 turned, 6 concrete, 7 bell
S = dict(skin=K(), steel=K(base=(.56,.545,.52), base2=(.44,.42,.39), metal=1, rough=.27, streak=.25, amp=.0004, scale=9), weld=K(base=(.36,.31,.25), base2=(.20,.15,.11), metal=.9, rough=.42, amp=.0012, scale=70), machined=K(kind=5, base=(.66,.65,.64), base2=(.58,.57,.55), metal=1, rough=.17, amp=.00002, scale=60),
  cast=K(base=(.21,.20,.19), base2=(.13,.125,.12), metal=.85, rough=.46, amp=.0009, scale=55, streak=.2), forged=K(base=(.17,.16,.15), base2=(.10,.095,.09), metal=.9, rough=.40, amp=.0006, scale=25, streak=.2), tile=K(kind=4, base=(.011,.0125,.016), base2=(.12,.11,.10), rough=.46, objvar=.30), tile_new=K(kind=4, base=(.30,.295,.28), base2=(.12,.115,.11), rough=.6), tile_old=K(kind=4, base=(.028,.027,.027), base2=(.20,.19,.17), rough=.62), felt=K(base=(.40,.37,.32), base2=(.30,.27,.23), rough=.95, amp=.0008, scale=180),
  paint_black=K(base=(.018,.019,.021), base2=(.030,.030,.031), rough=.36, streak=.3, chip=.06, amp=.0003, scale=12), paint_white=K(base=(.68,.67,.64), base2=(.58,.56,.52), rough=.38, streak=.55, rust=.16, chip=.3), paint_grey=K(base=(.24,.25,.26), base2=(.18,.185,.19), rough=.42, streak=.4, chip=.4), paint_tower=K(base=(.075,.080,.088), base2=(.115,.115,.115), rough=.44, streak=.6, rust=.22, chip=.45), galv=K(kind=2, base=(.56,.57,.58), base2=(.40,.415,.43), metal=.92, rough=.40, streak=.35, rust=.10, scale=38), rust=K(base=(.22,.095,.040), base2=(.11,.045,.022), rough=.85, amp=.0012, scale=40, streak=.3),
  concrete=K(kind=6, base=(.34,.315,.28), base2=(.24,.22,.195), rough=.88, streak=.35, rust=.25, objvar=.08, chip=1), concrete_clad=K(kind=6, base=(.42,.345,.26), base2=(.31,.255,.19), rough=.80, streak=.6, rust=.18, objvar=.10), concrete_new=K(kind=6, base=(.46,.44,.41), base2=(.37,.35,.32), rough=.88, streak=.3, rust=.08, objvar=.06), asphalt=K(kind=6, base=(.055,.053,.050), base2=(.085,.080,.074), rough=.9, objvar=.05, chip=1), tint=K(base=(.56,.53,.475), base2=(.50,.46,.39), metal=1, rough=.26, objvar=.1), grass=K(kind=6, base=(.095,.097,.028), base2=(.150,.140,.052), rough=.95, objvar=.12), dune=K(kind=6, base=(.36,.29,.19), base2=(.27,.215,.14), rough=.95, objvar=.08), soil=K(kind=6, base=(.28,.216,.159), base2=(.19,.150,.108), rough=.95, objvar=.1, chip=1),
  copper=K(base=(.78,.40,.24), base2=(.50,.22,.13), metal=1, rough=.28), brass=K(base=(.70,.52,.24), base2=(.50,.35,.15), metal=1, rough=.30), rubber=K(base=(.018,.018,.018), base2=(.035,.033,.031), rough=.72, amp=.0003, scale=60), glass=K(base=(.02,.03,.035), base2=(.02,.03,.035), rough=.04, var=0, objvar=0), braid=K(kind=3, base=(.62,.61,.59), base2=(.46,.45,.43), metal=1, rough=.33, amp=.0011, scale=420), cable=K(base=(.018,.018,.020), base2=(.030,.029,.028), rough=.5, objvar=.6),
  bell=K(kind=7, base=(.070,.080,.108), base2=(.074,.084,.112), metal=.70, rough=.40), bell_hot=K(kind=7, base=(.120,.112,.104), base2=(.045,.042,.040), metal=.5, rough=.52), insul=K(base=(.70,.68,.62), base2=(.52,.49,.43), rough=.8, streak=.35, amp=.003, scale=14), plate=K(base=(.62,.61,.58), base2=(.55,.54,.51), metal=.8, rough=.30), red=K(base=(.48,.030,.022), base2=(.36,.028,.020), rough=.40, streak=.3, chip=.45), yellow=K(base=(.62,.40,.030), base2=(.50,.31,.030), rough=.42, streak=.3, chip=.5), wire=K(base=(.62,.61,.59), base2=(.5,.49,.47), metal=1, rough=.3),
  lamp=K(base=(1,.94,.84), base2=(1,.94,.84), rough=.3), water=K(base=(.020,.032,.036), base2=(.030,.036,.034), rough=.06, amp=.01, scale=1.5), plastic=K(base=(.09,.09,.092), base2=(.12,.12,.12), rough=.48, objvar=.5), satellite=K(base=(.16,.17,.19), base2=(.09,.095,.11), metal=.5, rough=.34, objvar=.3), section=K(base=(.68,.075,.030), base2=(.62,.068,.028), rough=.42, var=.05, objvar=0))
THIN = set("skin tint grass dune tile tile_new tile_old weld wire glass lamp water felt soil asphalt braid cable section concrete concrete_new concrete_clad".split())   # no soft-edge node on these
SMOOTHED = set("tile tile_new tile_old".split())
def mats(frame=None, frost=0., bevel=0., tag="", only=None, inside=False):
    sc = bpy.context.scene
    if frame is None: frame = bpy.data.objects.get("rocket axes")
    if frame is None: frame = bpy.data.objects.new("rocket axes", None); sc.collection.objects.link(frame)
    out = {}
    for name, kw in S.items():
        if only and name not in only: continue
        kw = {k: (float(v) if isinstance(v, int) and k != "kind" else v) for k, v in kw.items()}; kw = dict(kw, rough=max(kw["rough"], .40), streak=0., amp=0.) if inside and name in ("steel", "galv") else kw; m = bpy.data.materials.new(name+tag); m.use_nodes = True; X.T = m.node_tree; b = m.node_tree.nodes["Principled BSDF"]; L = X.T.links; P = X(new("TexCoord", object=frame).outputs["Object"]); O = X(new("TexCoord").outputs["Object"]); R = X(new("ObjectInfo").outputs["Random"]); bev = e = None
        if bevel and name not in THIN: bev = new("Bevel", samples=3); bev.inputs["Radius"].default_value = bevel; dt = new("VectorMath", operation="DOT_PRODUCT"); L.new(bev.outputs[0], dt.inputs[0]); L.new(new("NewGeometry").outputs["Normal"], dt.inputs[1]); e = step(.02, .16, 1.-X(dt.outputs["Value"]))
        c, me, ro, h = hull(P, O, R, frost, inside) if name == "skin" else stuff(P, O, R, e, **kw); feed(b.inputs["Base Color"], c); feed(b.inputs["Metallic"], me); feed(b.inputs["Roughness"], op("MAXIMUM", ro, .05, True))
        if h is not None:
            bu = new("Bump"); bu.inputs["Strength"].default_value = 1; bu.inputs["Distance"].default_value = 1; feed(bu.inputs["Height"], h); L.new(bu.outputs[0], b.inputs["Normal"])
            if bev: L.new(bev.outputs[0], bu.inputs["Normal"])
        elif bev: L.new(bev.outputs[0], b.inputs["Normal"])
        if name == "skin":                             # rolled grain runs round the hull, so highlights stretch upright
            b.inputs["Anisotropic"].default_value = .55; cr = [new("VectorMath", operation="CROSS_PRODUCT") for _ in "ab"]; cr[0].inputs[0].default_value = frame.matrix_world.to_3x3().col[2]; nn = new("NewGeometry").outputs["Normal"]; L.new(nn, cr[0].inputs[1]); L.new(nn, cr[1].inputs[0]); L.new(cr[0].outputs[0], cr[1].inputs[1]); L.new(cr[1].outputs[0], b.inputs["Tangent"])
        if name in SMOOTHED: b.inputs["Specular IOR Level"].default_value = .32
        if name == "felt": b.inputs["Sheen Weight"].default_value = .4
        if name == "lamp": b.inputs["Emission Color"].default_value = (1, .80, .55, 1); b.inputs["Emission Strength"].default_value = 14
        if name == "glass": b.inputs["Coat Weight"].default_value = 1; b.inputs["Coat Roughness"].default_value = .02
        out[name] = m
    return out
def _test():                                          # a ball and a block of every material in front of a piece of hull
    import sys, pathlib; A = sys.argv[sys.argv.index("--")+1:]; V = dict(a.split("=") for a in A[1:]); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; M = mats(bevel=float(V.get("bevel", .004)), frost=float(V.get("frost", 0))); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent)); from rebuild import pictures as Q
    for i, n in enumerate(n for n in M if n != "skin"):
        y, z = -1.7+(i % 9)*.42, 7.95-(i//9)*.55; bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=.12, location=(-6.4, y, z)); a = bpy.context.object; a.data.shade_smooth(); a.data.materials.append(M[n]); bpy.ops.mesh.primitive_cube_add(size=.16, location=(-6.4, y+.18, z-.16), rotation=(.3, .5, .4)); bpy.context.object.data.materials.append(M[n])
    zc = float(V.get("z", 19.77)); bpy.ops.mesh.primitive_cylinder_add(vertices=256, radius=4.5, depth=30, location=(0, 0, 19.77)); c = bpy.context.object; c.data.shade_smooth(); c.data.materials.append(M["skin"]); Q.sky(180, .85); Q.ground(); Q.sun(250, 28, 4.2); Q.camera((-16, 1.5, 8.6), (0, 0, 8.4), 50, 1.5); Q.film(A[0], int(V.get("px", 900)), int(V.get("spp", 24)), 1.5, -.35); bpy.ops.render.render(write_still=True)
if __name__ == "__main__": _test()

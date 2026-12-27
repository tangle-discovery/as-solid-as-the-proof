"""One shared layout. Metres. z up, 0 at the lowest engine exit of the booster. The rocket's axis is x = y = 0.
Angles are degrees from +x, anticlockwise seen from above. The tower is at +x. The heat shield (windward) faces -x. The fire leaves the mount toward -y and +y.
P = published, M = measured off public photographs, A = assumed. Builders: keep to your envelope; meet your neighbours at the faces named here."""
R = 4.5                 # P hull outside radius (9 m)
SKIN = .004             # M/A wall. Draw it as a closed sheet 8 mm thick so that a cut shows
RING = 1.834            # M height of one welded ring
GROUND = -14.43         # ground level round the mount
# ---- booster
B_BOT, B_TOP = 4.77, 68.96                       # lowest and highest edge of its rings; welds every RING from B_BOT (35 rings)
B_AFT_DOME, B_COMMON, B_FWD_DOME = 6.40, 46.89, 68.86   # joint planes of the domes. Aft and common bulge DOWN 2.36 m, forward bulges UP 2.36 m
B_TUBE = (5.14, 44.53, 1.475)                    # transfer tube: z from, z to, radius (M, 2.95 m wide)
B_LOX_LANDING = (7.0, 16.0, 2.2)                 # A z from, to, outer radius, around the tube
B_CH4_LANDING = (37.5, 43.5, .9)                 # A
B_ENGINES = [(.87,.5),(-.87,.5),(0,-1.)] + [(2.45,0),(1.98,1.44),(.76,2.33),(-.76,2.33),(-1.98,1.44),(-2.45,0),(-1.98,-1.44),(-.76,-2.33),(.76,-2.33),(1.98,-1.44)] + [(3.87,.61),(3.49,1.78),(2.77,2.77),(1.78,3.49),(.61,3.87),(-.61,3.87),(-1.78,3.49),(-2.77,2.77),(-3.49,1.78),(-3.87,.61),(-3.87,-.61),(-3.49,-1.78),(-2.77,-2.77),(-1.78,-3.49),(-.61,-3.87),(.61,-3.87),(1.78,-3.49),(2.77,-2.77),(3.49,-1.78),(3.87,-.61)]
ENGINE_SL = dict(exit_d=1.30, bell_h=1.30, h=2.9)       # P/M sea-level engine: bell from z=0 to 1.3, everything above to 2.9 inside r = .62
ENGINE_VAC = dict(exit_d=2.30, bell_h=2.9, h=4.4)
B_SHIELD_Z = 4.45                                # flat shielding between the engines' heads and the bay
B_FINS = [90, 180, 270]; B_FIN_Z = 65.09         # P three grid fins; shaft axis height
B_FIN = dict(span=4.07, chord=3.53, depth=.46, root_r=4.80)   # M lattice from r=4.80 to 8.87, chord across, depth in z
B_CATCH = [90, 270]                              # catch points on these fins' shafts, r 5.9 to 6.4, z 64.7 to 65.2
B_CHINE_LONG = dict(at=[26.6, 333.4], z=(5.0, 36.4)); B_CHINE_SHORT = dict(at=[120.3, 239.0], z=(5.7, 28.1)); B_CHINE = dict(w=1.23, proud=.90)
B_RACEWAY = dict(at=[4], z=(27.8, 68.0), w=.40, proud=.16); B_PRESSLINE = dict(at=[352], z=(36.9, 62.9), r=.09)
B_QD = dict(lox=20, ch4=340, z=5.97)             # booster's quick-disconnect plates, .9 wide 1.2 high, against the mount's hoods
# ---- hot-stage truss: bottom ring on B_TOP, top ring under the ship
T_BOT, T_TOP, T_NODES = 68.96, 72.0, 20          # M 20 bays, node k at 18*k degrees on r = 4.42; ship's skirt sits on z = 72.0
# ---- ship: ring 0 starts at z = 72.0
S_BOT, S_RINGS_TOP, S_TIP = 72.0, 110.514, 124.0 # 21 rings, then the nose: ogive radius rho = 22.458, nose radius r(z) below
NOSE_RHO = 22.458
def nose_r(z):                                   # outside radius of the ship at height z (works for the whole ship)
    import math
    h = min(max(z-S_RINGS_TOP, 0), 13.486); base = math.sqrt(max(NOSE_RHO**2-h*h, 0))-(NOSE_RHO-R); return max(base, .55*math.sqrt(max(0., 1-(h/13.486)**2)) if h > 12.9 else base, 0.)
S_AFT_DOME, S_COMMON, S_FWD_DOME = 78.3, 94.6, 103.9    # aft and common bulge DOWN, forward bulges UP, 2.36 m
S_LOX_HEADER = (0, 0, 118.6, 1.5); S_CH4_HEADER = (0, 0, 114.7, 1.3)   # A centre and radius of the two balls in the nose
S_ENG_SL = [(.91,.53),(-.91,.53),(0,-1.05)]; S_ENG_SL_Z = 72.65         # exit plane of the three middle engines
S_ENG_VAC = [(0,3.0),(-2.6,-1.5),(2.6,-1.5)]; S_ENG_VAC_Z = 72.06
S_TILE_HALF, S_STRIP_HALF = 78, 103              # M hexagon tiles cover 180 +- 78 deg; a smooth black strip runs on to 180 +- 103
S_TILE_AF, S_TILE_GAP, S_TILE_T = .253, .004, .06 # M across flats; A gap and thickness. Point up. z from 72.3 to 124
S_PATCH_UP = dict(at=[40, -40], z=(101.7, 104.1)); S_PATCH_LOW = dict(at=[40, -40], z=(84.8, 88.0))   # black tile patches on the steel side
S_FWD_FLAP = dict(at=[180-68, 180+68], root=[(2.34, 120.6), (4.4, 114.4)], tip=[(7.69, 113.9), (7.69, 116.0)], t=.45)  # (radius, z) corners, M
S_AFT_FLAP = dict(at=[90, 270], root=[(5.2, 84.2), (5.2, 72.15)], tip=[(8.16, 72.15), (8.16, 79.7)], t=.60)
S_RACEWAY = dict(at=[17.6, 342.4], z=(75.9, 105.8)); S_QD = dict(at=[9, 351], z=74.4); S_DOOR = dict(at=0, z=107.0, w=8.4, h=.9)
S_LIFT = [32, -32]; S_LIFT_Z = [75.2, 105.6]; S_CATCH = dict(at=[90, 270], z=(110.6, 111.4))
S_PAYLOAD = (105.0, 111.5)                       # payload bay floor sits on the forward dome's top; dispenser x -1.2..2.4, y +-3.1
# ---- pad
MOUNT_DECK_Z = 3.57; MOUNT_HOLE_R = 5.1; MOUNT_TOP_HALF = 6.4; MOUNT_BASE_HALF = 17.0    # M flat-topped block with sloping clad sides; deck top, hole, half widths at top and at the ground
MOUNT_TUNNEL = dict(half_w=4.8, h=11.2)          # A fire tunnel along y, open on the -y and +y faces
MOUNT_CLAMPS = 20                                # A hold-down arms round the hole, under the booster's lowest ring (z 4.77, r 4.3 to 5.6)
MOUNT_HOODS = dict(lox=20, ch4=340, r=(5.3, 7.0), z=(3.6, 7.4))
TOWER = dict(cx=27.0, cy=0.0, w=12.0, bay=6.0, base=GROUND, top=131.6)   # M columns at x 21 and 33, y -6 and +6; a floor every bay
ARM = dict(z=108.0, open_deg=17, hinge_x=19.5, hinge_y=5.4, length=24.7)   # M at lift-off the catch arms are up beside the nose, top beam 8 to 10 m under the tip, each swung open 17 degrees about its hinge (tips 8 m clear of the hull)
CARRIAGE = dict(z=(95.0, 114.6), x=(18.7, 20.7)); SQD = dict(z=(73.3, 77.3), x=(4.8, 19.5), y=3.2)      # carriage rides the two -x columns, its slanting struts reach down to z 95; ropes arrive at z 115. Ship arm reaches S_QD
B_FROST = (49.0, 61.0)                           # M one solid white frost belt on the booster, ragged lower edge
PLANT = dict(tank_farm=(120, -25), tanks=12, tank_h=25, second_tower=(290, 150), road_y=-60, reach=160)   # A ground builder's own; the second tower stands about 300 m behind as seen from az 218

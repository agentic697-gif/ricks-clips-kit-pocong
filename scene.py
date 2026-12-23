# Original horror scene for ricks-clips-kit: "Pocong Keliling"
# Built only from kit parts (part_head, w_mats_sky, w_builders, w_lantern,
# w_lights, part_camcard, c_class, c_fx, c_look, part_tail) + new pocong
# character card in kit cast.py (white shroud, knot on head, pale face).
# Beat frames from narration sentence starts (38.0 s, 30 fps, TOTAL 1200).
s = 1
TOTAL = 1200
LEN[1] = TOTAL

poc = Char("pocong", ARMS + ["surat", "suratup", "knock"])
poc2 = Char("pocong2", ARMS + ["surat", "suratup", "knock"], src="pocong")
vilA = Char("vilA", ARMS, src="carp")
vilB = Char("vilB", ARMS, src="rival")
vilC = Char("vilC", ARMS, src="carp")
vilD = Char("vilD", ARMS, src="rival")
CHARS = [poc, poc2, vilA, vilB, vilC, vilD]
TINTS = []
for m_ in bpy.data.materials:
    if m_.use_nodes and m_.node_tree.nodes.get("TINT"):
        TINTS.append(m_.node_tree.nodes["TINT"].outputs[0])

LOOKS = {
    "night": dict(sun_e=1.6, sun_c="#A8C4FF", sun_q=sunq((0.4, -0.6, -0.75)), wc="#141C3E", ws=0.5,
                  fill=170, fill_c="#7E97D8", lamps=320, hor="#2A3358", zen="#0B1026", cloud="#39466E",
                  sky=1.25, fog=0.010, fog_c="#232C4E", tint=(0.86, 0.90, 1.06), sundisk=(26, 150, 74)),
    "deep": dict(sun_e=1.15, sun_c="#8FB0F2", sun_q=sunq((0.4, -0.6, -0.75)), wc="#0D1330", ws=0.42,
                 fill=130, fill_c="#6E86C4", lamps=380, hor="#1E2748", zen="#070C20", cloud="#2C3758",
                 sky=1.15, fog=0.014, fog_c="#1A2242", tint=(0.80, 0.86, 1.08), sundisk=(26, 150, 74)),
    "grey": dict(sun_e=2.4, sun_c="#C4CFE4", sun_q=sunq((0.5, -0.7, -0.45)), wc="#39415E", ws=0.55,
                 fill=210, fill_c="#9AA8C8", lamps=120, hor="#6A7290", zen="#232C4A", cloud="#565F7E",
                 sky=1.3, fog=0.012, fog_c="#454E6E", tint=(0.92, 0.94, 1.02), sundisk=(30, 150, 58)),
}
def look_at(f, name):
    L = LOOKS[name]; g = G(s, f)
    key(sun_d, "energy", g, L["sun_e"]); key(sun_d, "color", g, srgb(L["sun_c"])); key(sun, "rotation_quaternion", g, L["sun_q"])
    key(bg.inputs["Color"], "default_value", g, (*srgb(L["wc"]), 1)); key(bg.inputs["Strength"], "default_value", g, L["ws"])
    key(fill_d, "energy", g, L["fill"]); key(fill_d, "color", g, srgb(L["fill_c"]))
    for lt in LAMPS: key(lt, "energy", g, L["lamps"])
    for nm, k in (("HOR", "hor"), ("ZEN", "zen"), ("CLOUD", "cloud")):
        key(SKY.nodes[nm].outputs[0], "default_value", g, (*srgb(L[k]), 1))
    key(SKY.nodes["EM"].inputs["Strength"], "default_value", g, L["sky"])
    if FOG:
        key(FOG.inputs["Density"], "default_value", g, L["fog"]); key(FOG.inputs["Color"], "default_value", g, (*srgb(L["fog_c"]), 1))
    for t in TINTS: key(t, "default_value", g, (*L["tint"], 1))
    key(sun_disk, "location", g, Vector(L["sundisk"]))

# ================================================================ world: night village lane
M_GROUND = mat_proc("nightGround", "#1E3320", "#33502E", 0.4, bump=0.3, rough=1.0, c3="#28402A")
M_LANE = mat_proc("lane", "#4A3A28", "#6E5638", 0.8, bump=0.4, rough=0.95, c3="#5A4630")
M_WALL = mat_proc("wallNight", "#8E8272", "#B4A892", 1.2, bump=0.1, rough=0.9)
M_WALL2 = mat_proc("wallNight2", "#6E6258", "#94867A", 1.2, bump=0.1, rough=0.9)
M_BLACKENV = mat_flat("blackEnv", srgb("#17121E"), 0.7, emit=0.06)
M_SEAL = mat_flat("seal", srgb("#B02A30"), 0.6, emit=0.3)
M_MIRROR = mat_flat("mirror", srgb("#B9CCE8"), 0.15, emit=0.85, emit_rgb=srgb("#8FA8CC"), metal=0.6)
M_COFFIN = mat_proc("coffin", "#3A2416", "#5E3C22", 2.0, (1, 1, 8), 0.3, 0.7)
box("ground", -34, 34, -20, 52, -0.6, 0.0, M_GROUND)
box("lane", -1.25, 1.25, -18, 30, 0.0, 0.05, M_LANE)
for i in range(16):
    st = ball(f"stone{i}", RND.uniform(0.12, 0.22), M_STONED, ink=0.008)
    st.location = (RND.choice([-1, 1]) * RND.uniform(1.45, 1.9), -12 + i * 2.4, 0.05); st.scale = (1.2, 1, 0.5)
for i, (hx, hy, hr) in enumerate(((-28, 56, 22), (10, 62, 28), (32, 52, 18))):
    h = ball(f"hill{i}", hr, M_HILLF, sub=3); h.location = (hx, hy, -hr * 0.55); h.scale = (1.25, 0.8, 0.62)

def dead_tree(nm, x, y, sc=1.0):
    beam(nm + "_tr", (x, y, 0), (x + 0.25 * sc, y, 2.6 * sc), 0.16 * sc, M_BARK, 9)
    for j, (dx, dz) in enumerate(((-1.15, 3.5), (1.2, 3.8), (-0.5, 4.3), (0.65, 4.6))):
        beam(f"{nm}_b{j}", (x + 0.22 * sc, y, 2.45 * sc), (x + dx * sc, y, dz * sc), 0.065 * sc, M_BARK, 7)
        beam(f"{nm}_t{j}", (x + dx * sc, y, dz * sc), (x + dx * 1.45 * sc, y, (dz + 0.55) * sc), 0.032 * sc, M_BARK, 6)
for i, (tx, ty, ts) in enumerate(((-6.8, -4.5, 1.15), (7.0, -5.5, 1.3), (-7.6, 4.5, 1.4), (7.8, 6.0, 1.25),
                                   (-8.4, 13.5, 1.5), (8.8, 15.0, 1.45), (-6.2, 21.0, 1.3), (6.6, 22.5, 1.35))):
    dead_tree(f"tree{i}", tx, ty, ts)

WINDOWS = []
def house(nm, x, y, sc=1.0, roof=M_TILE, wall=M_WALL):
    rbox(nm + "_b", x - 1.6 * sc, x + 1.6 * sc, y - 1.15 * sc, y + 1.15 * sc, 0, 2.0 * sc, wall, r=0.05, ink=0.012)
    for sd in (-1, 1):
        o = lbox(nm + f"_r{sd}", 3.9 * sc, 1.85 * sc, 0.15 * sc, roof, ink=0.012)
        o.location = (x, y + sd * 0.63 * sc, 2.42 * sc)
        o.rotation_euler = (math.radians(-sd * 33), 0, 0)
    box(nm + "_d", x - 0.34 * sc, x + 0.34 * sc, y - 1.2 * sc, y - 1.1 * sc, 0, 1.35 * sc, M_WOODD)
    lit = box(nm + "_wlit", x + 0.68 * sc, x + 1.28 * sc, y - 1.2 * sc, y - 1.11 * sc, 0.9 * sc, 1.55 * sc, M_PAPER)
    dark = box(nm + "_wdark", x + 0.68 * sc, x + 1.28 * sc, y - 1.21 * sc, y - 1.115 * sc, 0.9 * sc, 1.55 * sc, M_DARK)
    box(nm + "_wf", x + 0.95 * sc, x + 1.01 * sc, y - 1.22 * sc, y - 1.1 * sc, 0.9 * sc, 1.55 * sc, M_WOODD)
    WINDOWS.append((lit, dark))
    return lit, dark
house("houseA", -4.4, 1.5, 1.1, M_TILE2)
house("houseB", 4.5, 3.0, 1.0, M_TILE)
house("houseC", -4.9, 9.5, 1.05, M_TILE, M_WALL2)
house("houseD", 5.0, 11.0, 1.12, M_TILE2, M_WALL2)
house("houseE", -5.3, 17.5, 1.0, M_TILE2)
house("houseF", 5.4, 19.0, 1.05, M_TILE)
house("houseLast", 0, 26.5, 1.35, M_TILE2, M_WALL2)
box("lastDoorHole", -0.52, 0.52, 24.86, 24.98, 0, 1.95, mat_flat("holeM", srgb("#05060C"), 0.9))
door = lbox("lastDoor", 0.95, 0.08, 1.9, M_WOODD, ink=0.012)
door.location = (-0.95, 24.72, 0.95); door.rotation_euler = (0, 0, math.radians(38))
rbox("coffin", -2.35, -1.15, 21.7, 23.5, 0.12, 0.62, M_COFFIN, r=0.06, ink=0.014)
box("coffinIn", -2.22, -1.28, 21.85, 23.35, 0.55, 0.66, mat_flat("coffinInM", srgb("#120A08"), 0.95))
lid = lbox("coffinLid", 1.15, 1.8, 0.1, M_COFFIN, ink=0.012)
lid.location = (-2.85, 22.6, 0.75); lid.rotation_euler = (0, math.radians(64), 0)
rbox("mirrorFrame", 1.35, 2.55, 22.15, 22.32, 0.25, 2.55, M_WOODD, r=0.04, ink=0.014)
box("mirrorGlass", 1.48, 2.42, 22.1, 22.18, 0.42, 2.38, M_MIRROR)
beam("mirrorLegL", (1.5, 22.25, 0.3), (1.35, 21.8, 0), 0.045, M_WOODD, 7)
beam("mirrorLegR", (2.4, 22.25, 0.3), (2.55, 21.8, 0), 0.045, M_WOODD, 7)
for i, (gx, gy, gs) in enumerate(((-3.4, 23.8, 1.0), (3.6, 24.2, 1.15), (-3.9, 20.5, 0.85), (4.1, 20.8, 0.9), (-3.2, 14.8, 0.8), (3.4, 15.6, 0.85))):
    g = rbox(f"grave{i}", gx - 0.3 * gs, gx + 0.3 * gs, gy - 0.09, gy + 0.09, 0, 0.95 * gs, M_STONE, r=0.16, ink=0.01)
    g.rotation_euler = (0, 0, math.radians(RND.uniform(-6, 6)))
for sd in (-1, 1):
    for i in range(9):
        fy = -6 + i * 3.4
        box(f"fence{sd}_{i}", sd * 2.35 - 0.05, sd * 2.35 + 0.05, fy, fy + 0.1, 0, 0.85, M_WOODD)
    beam(f"frail{sd}", (sd * 2.35, -6.2, 0.68), (sd * 2.35, 22.5, 0.68), 0.04, M_WOODD, 7)
lantern_post("lantA", -2.0, -3.5, h=2.7, side=1)
lantern_post("lantB", 2.0, 2.5, h=2.7, side=-1)
lantern_post("lantC", -2.0, 9.0, h=2.7, side=1)
lantern_post("lantD", 2.0, 15.5, h=2.7, side=-1)
lantern_post("lantE", -2.1, 21.5, h=2.8, side=1)
def black_env(nm, x, y, appear_f, rot=12):
    o = lbox(nm, 0.62, 0.05, 0.42, M_BLACKENV, ink=0.01)
    o.location = (x, y, 0.24); o.rotation_euler = (math.radians(-72), 0, math.radians(rot))
    seal = ball(nm + "_seal", 0.075, M_SEAL); seal.location = (x, y - 0.09, 0.26); seal.scale = (1, 0.45, 1)
    vis(o, G(s, appear_f), G(s, TOTAL + 60)); vis(seal, G(s, appear_f), G(s, TOTAL + 60))
black_env("envA", -4.4, 0.05, 235)
black_env("envB", 4.5, 1.55, 640, -10)
black_env("envLast", 0.15, 20.35, 1145, 4)
for idx, (lit, dark) in enumerate(WINDOWS):
    dark_f = 299 if idx == 0 else 407
    if idx == 6:
        dark_f = 0
    VIS[lit.name] = (lit, [(G(s, -45), G(s, dark_f))])
    VIS[dark.name] = (dark, [(G(s, dark_f), G(s, TOTAL + 60))])

look_at(-40, "night"); look_at(290, "night"); look_at(305, "grey"); look_at(400, "grey")
look_at(415, "deep"); look_at(1060, "deep"); look_at(1090, "grey"); look_at(TOTAL, "grey")
jkey(cam, "location", s, Vector((0, 0, 0)))

# ================================================================ camera beats (pocong big, centred)
BEATS = [
    (0,    (2.6, -7.8, 2.1), (0, -1.6, 1.25), -4, 25),
    (148,  (-0.6, -5.6, 1.9), (-2.6, 0.2, 1.2), -5, 25),
    (299,  (2.9, -6.4, 2.3), (-1.4, 0.6, 1.15), 4, 24),
    (407,  (-3.1, -6.8, 2.6), (0.3, 3.2, 1.2), -4, 23),
    (548,  (1.4, -3.4, 1.85), (3.1, 1.9, 1.25), 5, 26),
    (690,  (-2.7, 8.6, 2.4), (0.2, 15.5, 1.25), -4, 24),
    (834,  (2.5, 15.2, 2.2), (0, 21.8, 1.3), 4, 24),
    (970,  (-1.7, 16.9, 1.95), (0.35, 21.3, 1.35), -3, 26),
    (1070, (0.2, 15.6, 2.1), (0.4, 21.6, 1.3), 0, 25),
]
cam_keys(s, [(0, BEATS[0][1], BEATS[0][2], BEATS[0][3], "S")], lens=25)
for i, (f, cp, tp, roll, lens) in enumerate(BEATS):
    endf = BEATS[i + 1][0] - 7 if i + 1 < len(BEATS) else TOTAL
    push = Vector(cp) + (Vector(tp) - Vector(cp)) * 0.06
    if i > 0:
        pf, pcp, ptp, proll, plens = BEATS[i - 1]
        ppush = Vector(pcp) + (Vector(ptp) - Vector(pcp)) * 0.06
        key(rig, "location", G(s, f - 7), ppush); key(tgt, "location", G(s, f - 7), Vector(ptp))
        key(cam, "rotation_euler", G(s, f - 7), math.radians(proll), 2); key(cam_d, "lens", G(s, f - 7), plens)
        CAM_MODES[G(s, f - 7)] = "SINE"
    key(rig, "location", G(s, f), Vector(cp)); key(tgt, "location", G(s, f), Vector(tp))
    key(cam, "rotation_euler", G(s, f), math.radians(roll), 2); key(cam_d, "lens", G(s, f), lens)
    CAM_MODES[G(s, f)] = "SINE"
    key(rig, "location", G(s, endf), push); key(tgt, "location", G(s, endf), Vector(tp))
    CAM_MODES[G(s, endf)] = "SINE"
    focus_keys(s, [(f, tp), (endf, tp)])

# ================================================================ performances
for ch in CHARS:
    ch.off(s)

def hop_travel(ch, f0, f1, p0, p1, hops=None, h=0.34):
    p0, p1 = Vector(p0), Vector(p1)
    dist = (p1 - p0).length
    hops = hops or max(2, int(round(dist / 0.85)))
    step = (f1 - f0) / hops
    for i in range(hops + 1):
        f = f0 + i * step
        pos = p0.lerp(p1, i / hops)
        key(ch.root, "location", G(s, int(round(f))), pos)
        if i < hops:
            key(ch.flip, "location", G(s, int(round(f + step * 0.5))), h, 2)
            key(ch.flip, "location", G(s, int(round(f + step))), 0.0, 2)
            key(ch.ctl, "rotation_euler", G(s, int(round(f + step * 0.5))), math.radians(2.5 if i % 2 else -2.5), 1)
    key(ch.flip, "location", G(s, f1), 0.0, 2)
    key(ch.ctl, "rotation_euler", G(s, f1 + 3), 0.0, 1)
    return f1

poc.place(s, (0, -3.4, 0), facing=1, arms="surat", face="deadpan")
poc2.place(s, (1.95, 21.75, 0), facing=-1, arms="hang", face="deadpan")
vilA.place(s, (-3.1, 0.1, 0), facing=1, arms="cheek", face="sus")
vilB.place(s, (3.35, 1.7, 0), facing=-1, arms="hang", face="sus")
vilC.place(s, (-3.5, 8.2, 0), facing=1, arms="hang", face="sus")
vilD.place(s, (3.6, 9.7, 0), facing=-1, arms="cheek", face="sus")
poc2.legs(s, -44, None); poc2.pose(s, -44, None, False); poc2.face(s, -44, None, False)
poc2.legs(s, 975, "stand"); poc2.pose(s, 975, "hang", False); poc2.face(s, 975, "deadpan", False)

hop_travel(poc, 6, 140, (0, -3.4, 0), (-0.7, -0.9, 0), hops=5)
poc.face(s, 60, "sus"); poc.face(s, 120, "deadpan")
dust(s, 40, (0, -2.6, 0.25), n=3, size=0.5)
hop_travel(poc, 152, 205, (-0.7, -0.9, 0), (-3.55, -0.15, 0), hops=4)
poc.pose(s, 212, "suratup"); poc.lean(s, 222, 9); poc.lean(s, 242, 0); poc.pose(s, 248, "surat")
vilA.face(s, 215, "shock"); vilA.pose(s, 218, "cheek"); vilA.hop(s, 228, 0.16, 8)
hop_travel(poc, 252, 292, (-3.55, -0.15, 0), (-1.2, -0.7, 0), hops=3)
vilA.face(s, 310, "shock"); vilA.lean(s, 330, 8); vilA.lean(s, 395, 8)
vilB.face(s, 330, "shock"); vilB.pose(s, 335, "cheek")
hop_travel(poc, 305, 398, (-1.2, -0.7, 0), (0.9, 1.3, 0), hops=5)
poc.face(s, 350, "deadpan")
for ch, f in ((vilB, 420), (vilC, 438), (vilD, 456)):
    ch.face(s, f, "shock"); ch.pose(s, f + 2, "cheek"); ch.hop(s, f + 10, 0.18, 8)
vilC.walk(s, 470, (-3.5, 8.2, 0), (-4.15, 8.35, 0), arms_after="cheek", speed=0.8)
vilD.walk(s, 486, (3.6, 9.7, 0), (4.25, 9.85, 0), arms_after="cheek", speed=0.8)
hop_travel(poc, 412, 540, (0.9, 1.3, 0), (2.35, 1.55, 0), hops=4)
poc.pose(s, 530, "suratup")
for i, f in enumerate((565, 592, 619)):
    poc.pose(s, f, "knock"); poc.lean(s, f + 4, 10); poc.lean(s, f + 14, 0)
    poc.pose(s, f + 16, "suratup")
    vilB.hop(s, f + 5, 0.2, 8); vilB.face(s, f + 5, "shock")
poc.face(s, 580, "sus"); poc.face(s, 645, "deadpan"); poc.pose(s, 650, "surat")
hop_travel(poc, 655, 685, (2.35, 1.55, 0), (0.7, 4.6, 0), hops=3)
hop_travel(poc, 692, 826, (0.7, 4.6, 0), (0, 13.8, 0), hops=11)
poc.face(s, 760, "sus")
dust(s, 740, (0.3, 8.5, 0.25), n=3, size=0.5)
hop_travel(poc, 838, 925, (0, 13.8, 0), (-0.25, 20.55, 0), hops=7, h=0.28)
poc.face(s, 880, "shock"); poc.pose(s, 905, "suratup")
dust(s, 920, (-0.25, 20.4, 0.25), n=4, size=0.6)
poc.pose(s, 975, "suratup"); poc.face(s, 985, "shock")
for f in range(990, 1062, 9):
    poc.lean(s, f, 2.2); poc.lean(s, f + 4, -2.2)
poc.lean(s, 1066, 0)
poc2.face(s, 990, "shock"); poc2.pose(s, 995, "suratup")
poc.pose(s, 1080, "hang"); poc.face(s, 1085, "shock")
poc2.pose(s, 1085, "hang"); poc2.face(s, 1090, "shock")
hop_travel(poc, 1095, 1140, (-0.25, 20.55, 0), (-1.05, 20.9, 0), hops=2, h=0.22)
poc.lean(s, 1155, 6); poc.lean(s, 1195, 6)
dust(s, 1148, (0.1, 20.4, 0.3), n=4, size=0.65)
fx("pow", s, 1078, 1102, (0.3, 20.9, 2.3), 1.0, rise=(0, 0, 0.2))
log("scene built, beats", len(BEATS))

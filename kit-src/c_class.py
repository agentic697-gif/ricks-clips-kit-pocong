
# ================================================================ characters (legs / body / arms / head layers)
CW, CH, PIV, NECK = 740, 1600, (370, 1563), (370, 716)
ARMS = ["hang", "hip", "up", "cheek", "point", "hip1", "walkA", "walkB"]
FACES = ["deadpan", "blink", "sus", "smug", "shock", "happy"]
class Char:
    def __init__(self, tag, arms, tint=(1, 1, 1), src=None):
        self.tag = tag; src = src or tag
        self.root = empty(tag + "_root"); face_cam(self.root)
        self.flip = empty(tag + "_flip", self.root)
        self.ctl = empty(tag + "_ctl", self.flip)
        self.neck_z = (PIV[1] - NECK[1]) * S
        self.neck = empty(tag + "_neck", self.ctl, (0, 0, self.neck_z)); self.neck.scale = (HEADS,) * 3
        self.T = {"l": {}, "a": {}, "h": {}}
        for k in ("stand", "a", "b", "wide"):
            o = card(f"{tag}_legs_{k}", f"ch/legs_{k}.png", CW, CH, PIV, tint, 0.006); o.parent = self.ctl; self.T["l"][k] = o
        b = card(f"{tag}_body", f"ch/{tag}_body.png", CW, CH, PIV, tint, 0.0); b.parent = self.ctl; self.body = b
        for k in arms:
            o = card(f"{tag}_a_{k}", f"ch/{src}_a_{k}.png", CW, CH, PIV, tint, -0.008); o.parent = self.ctl; self.T["a"][k] = o
        for k in FACES:
            o = card(f"{tag}_h_{k}", f"ch/{src}_h_{k}.png", CW, CH, NECK, tint, -0.016); o.parent = self.neck; self.T["h"][k] = o
        self.ev = {"l": [], "a": [], "h": []}
        self.blob = no_shadow(quad(tag + "_blob", (0, 0, 0.015), 1.0, 1.0, M_BLOB, rot=(math.radians(90), 0, 0))); self.blob.scale = (0.85, 0.5, 1); self.blob.parent = self.root
        self.root.location = (0, 0, -60)
    def _ev(self, kind, s, f, name): self.ev[kind].append((G(s, f), name))
    def pose(self, s, f, name, squash=True):
        self._ev("a", s, f, name)
        if squash and name:
            g = G(s, f)
            for dg, v in ((-1, (1, 1, 1)), (0, (1.06, 1, 0.93)), (3, (0.98, 1, 1.03)), (6, (1, 1, 1))):
                key(self.ctl, "scale", g + dg, Vector(v))
    def legs(self, s, f, name): self._ev("l", s, f, name)
    def face(self, s, f, name, pop=True):
        self._ev("h", s, f, name)
        if pop and name:
            g = G(s, f)
            for dg, v in ((-1, 1.0), (0, 1.08), (2, 1.0)):
                key(self.neck, "scale", g + dg, Vector((HEADS * v,) * 3))
    def blink(self, s, f, back): self.face(s, f, "blink", False); self.face(s, f + 3, back, False)
    def talk(self, s, f0, f1, a, b, step=5):
        f, i = f0, 0
        while f < f1:
            self.face(s, f, a if i % 2 == 0 else b, False); f += step; i += 1
            key(self.neck, "location", G(s, f), self.neck_z + (0.014 if i % 2 else 0.0), 2)
        key(self.neck, "location", G(s, f + step), self.neck_z, 2)
    def place(self, s, pos, facing=1, arms="hang", face="deadpan", legs="stand"):
        jkey(self.root, "location", s, Vector(pos)); jkey(self.flip, "scale", s, Vector((facing, 1, 1)))
        self.pose(s, -45, arms, False); self.face(s, -45, face, False); self.legs(s, -45, legs)
    def move(self, s, f, pos): key(self.root, "location", G(s, f), Vector(pos))
    def lean(self, s, f, deg): key(self.ctl, "rotation_euler", G(s, f), math.radians(deg), 1)
    def hop(self, s, f, h=0.25, n=8):
        for df, z in ((0, 0), (n // 2, h), (n, 0)):
            key(self.flip, "location", G(s, f + df), z, 2)
    def walk(self, s, f0, p0, p1, arms_after="hang", speed=0.9):
        """real steps: legs swap every 4 frames, the body bobs and travels one stride per 16 frames"""
        p0, p1 = Vector(p0), Vector(p1); n = max(8, int(round((p1 - p0).length / speed * 16 / 4)) * 4)
        key(self.root, "location", G(s, f0), p0); key(self.root, "location", G(s, f0 + n), p1)
        seq = ["a", "stand", "b", "stand"]
        for i in range(n // 4):
            f = f0 + i * 4
            self.legs(s, f, seq[i % 4])
            if i % 2 == 0: self.pose(s, f, "walkA" if (i // 2) % 2 == 0 else "walkB", False)
            key(self.flip, "location", G(s, f), 0.0, 2); key(self.flip, "location", G(s, f + 2), 0.05, 2)
            key(self.ctl, "rotation_euler", G(s, f), math.radians(3 if i % 2 == 0 else -3), 1)
        key(self.flip, "location", G(s, f0 + n), 0.0, 2); key(self.ctl, "rotation_euler", G(s, f0 + n + 3), 0.0, 1)
        self.legs(s, f0 + n, "stand"); self.pose(s, f0 + n, arms_after)
        return f0 + n
    def off(self, s):
        for k in "lah": self._ev(k, s, -45, None)
        self.vis_body(s, False)
    def vis_body(self, s, on): self.body_ev = getattr(self, "body_ev", []) + [(G(s, -45), on)]
    def finalize(self):
        for kind in "lah":
            ev = sorted(self.ev[kind], key=lambda e: e[0])
            for i, (g, name) in enumerate(ev):
                g1 = ev[i + 1][0] if i + 1 < len(ev) else 99999
                if name and g1 > g: vis(self.T[kind][name], g, g1)
            for o in self.T[kind].values(): VIS.setdefault(o.name, (o, []))
        # body + blob follow the legs layer (visible whenever any legs are)
        ev = sorted(self.ev["l"], key=lambda e: e[0])
        for i, (g, name) in enumerate(ev):
            g1 = ev[i + 1][0] if i + 1 < len(ev) else 99999
            if name and g1 > g: vis(self.body, g, g1); vis(self.blob, g, g1)
        VIS.setdefault(self.body.name, (self.body, [])); VIS.setdefault(self.blob.name, (self.blob, []))
        set_interp(self.root, "location", "LINEAR")
        key(self.ctl, "location", 1, 0.0, 2); key(self.ctl, "location", 13500, 0.0, 2); add_noise(self.ctl, "location", 2, 0.012, 20)
        key(self.neck, "rotation_euler", 1, 0.0, 1); key(self.neck, "rotation_euler", 13500, 0.0, 1); add_noise(self.neck, "rotation_euler", 1, 0.06, 26)
M_BLOB = mat_emit_img("blobM", "fx/blob.png", strength=1.0)

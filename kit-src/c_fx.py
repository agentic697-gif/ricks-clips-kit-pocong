FXM = {}
def fx(tex, s, f0, f1, pos, size, rise=(0, 0, 0.12), aspect=1.0, strength=1.5, grow=1.0, spin=0.0):
    if tex not in FXM:
        FXM[tex] = mat_emit_img("fx_" + tex, f"fx/{tex}.png", strength=strength)
    o = no_shadow(quad(f"fx_{tex}_{s}_{f0}_{len(bpy.data.objects)}", pos, size * aspect, size, FXM[tex])); face_cam(o)
    key(o, "location", G(s, f0), Vector(pos)); key(o, "location", G(s, f1), Vector(pos) + Vector(rise))
    for f, v in ((f0 - 1, 0.2), (f0, 1.15), (f0 + 3, 1.0), (f1, grow)):
        key(o, "scale", G(s, f), Vector((v, v, v)))
    vis(o, G(s, f0), G(s, f1))
    return o
def dust(s, f, pos, n=4, size=0.7, spread=0.8):
    for i in range(n):
        a = i / n * 6.28 + 0.4
        fx("dust", s, f + i % 2, f + 16 + i, (pos[0] + math.cos(a) * spread * 0.4, pos[1] - 0.05 * i, pos[2] + 0.15), size * (0.8 + 0.2 * (i % 3)),
           rise=(math.cos(a) * spread, 0, 0.35 + 0.15 * (i % 2)), grow=1.5, strength=1.25)

# ================================================================ lighting looks
def sunq(v): return Vector(v).to_track_quat("-Z", "Y")

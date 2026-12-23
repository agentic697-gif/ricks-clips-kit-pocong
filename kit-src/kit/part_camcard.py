# ================================================================ camera rig
cam_d = bpy.data.cameras.new("cam"); cam_d.lens = 21; cam_d.clip_start = 0.03; cam_d.clip_end = 250
cam = link(bpy.data.objects.new("cam", cam_d)); sc.camera = cam
rig = link(bpy.data.objects.new("CamRig", None)); tgt = link(bpy.data.objects.new("CamTarget", None)); foc = link(bpy.data.objects.new("Focus", None))
cam.parent = rig
c_ = rig.constraints.new("TRACK_TO"); c_.target = tgt; c_.track_axis = "TRACK_NEGATIVE_Z"; c_.up_axis = "UP_Y"
cam_d.dof.use_dof = True; cam_d.dof.focus_object = foc; cam_d.dof.aperture_fstop = 3.2
CAM_MODES = {}
def cam_keys(s, keys, lens=21):
    f0, r0, t0, roll0, _ = keys[0]
    jkey(rig, "location", s, Vector(r0)); jkey(tgt, "location", s, Vector(t0))
    jkey(cam, "rotation_euler", s, math.radians(roll0), 2); jkey(cam_d, "lens", s, lens)
    for f, rp, tp, roll, mode in keys:
        g = G(s, f)
        key(rig, "location", g, Vector(rp)); key(tgt, "location", g, Vector(tp)); key(cam, "rotation_euler", g, math.radians(roll), 2)
        CAM_MODES[g] = "LINEAR" if mode == "L" else "SINE"
def focus_keys(s, keys):
    jkey(foc, "location", s, Vector(keys[0][1]))
    for f, p in keys:
        key(foc, "location", G(s, f), Vector(p))

# ================================================================ characters
def empty(name, parent=None, loc=(0, 0, 0)):
    e = link(bpy.data.objects.new(name, None)); e.parent = parent; e.location = loc
    return e
def face_cam(o):
    c = o.constraints.new("LOCKED_TRACK"); c.target = cam; c.track_axis = "TRACK_NEGATIVE_Y"; c.lock_axis = "LOCK_Z"
def card(name, rel, W, H, piv, tint, layer_y=0.0):
    px, py = piv
    bm = bmesh.new()
    vs = [bm.verts.new(((cx - px) * S, layer_y, (py - cy) * S)) for cx, cy in [(0, H), (W, H), (W, 0), (0, 0)]]
    f = bm.faces.new(vs); lay = bm.loops.layers.uv.new("UVMap")
    for lp, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        lp[lay].uv = uv
    o = mesh_obj(name, bm); o.data.materials.append(mat_char(name + "_M", rel, tint))
    return o


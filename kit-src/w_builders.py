# ================================================================ small builders
def P(name, loc=(0, 0, 0)):
    e = link(bpy.data.objects.new(name, None)); e.location = loc; return e
def par(o, p):
    o.parent = p; return o
def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
    return o
def beam(name, p0, p1, r, mat, verts=10):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=d.length)
    o = smooth(mesh_obj(name, bm)); o.data.materials.append(mat)
    o.location = (p0 + p1) / 2; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    return o

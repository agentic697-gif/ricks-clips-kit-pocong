# Ricks-style Short "The Tower Built Loose" (~37 s, 12 shots). Everything is built by this script.
# Run:  blender -b --factory-startup -y -P build_full.py -- stills <tag> 1:20,2:60,...
#       blender -b --factory-startup -y -P build_full.py -- anim   <tag> 1,2,3
import bpy, bmesh, math, os, sys, random, traceback
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = argv[0] if argv else "stills"
TAG = argv[1] if len(argv) > 1 else "f1"
ARG = argv[2] if len(argv) > 2 else ""
BASE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(BASE, "assets")
OUT = os.path.join(BASE, "render"); os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, f"log_{MODE}_{TAG}_{ARG.replace(':','-').replace(',','_')[:40]}.txt"), "w")
def log(*a):
    LOG.write(" ".join(str(x) for x in a) + "\n"); LOG.flush()

LEN = {1: 94, 2: 89, 3: 99, 4: 91, 5: 96, 6: 96, 7: 55, 8: 97, 9: 144, 10: 58, 11: 145, 12: 105}
MARGIN = 6
def G(s, f):
    return s * 1000 + 100 + int(round(f))
RND = random.Random(3)
INKW = 1.7          # set outlines thicker, like the reference ink sets
S = 0.0013          # metres per character pixel
HEADS = 1.2         # heads bigger than drawn (Mabel/Gus proportions)

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 30
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = 100
sc.render.engine = "BLENDER_EEVEE"
ee = sc.eevee
def tryset(obj, attr, val):
    try:
        setattr(obj, attr, val)
    except Exception as e:
        log("skip", attr, e)
tryset(ee, "taa_render_samples", 32)
tryset(ee, "use_raytracing", True)
tryset(ee, "use_shadows", True)
tryset(ee, "shadow_ray_count", 2)
tryset(ee, "shadow_step_count", 8)
tryset(ee, "fast_gi_method", "GLOBAL_ILLUMINATION")
tryset(ee, "use_fast_gi", True)
tryset(sc.render, "use_motion_blur", True)
tryset(sc.render, "motion_blur_shutter", 0.25)
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"

# ================================================================ animation helpers
def fcurves_of(idblock):
    ad = idblock.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    try:
        return list(act.fcurves)
    except Exception:
        pass
    try:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(act, ad.action_slot)
        return list(cb.fcurves) if cb else []
    except Exception as e:
        log("fcurves fail", e)
        return []

def set_interp(idblock, path=None, interp="BEZIER"):
    for fc in fcurves_of(idblock):
        if path is None or fc.data_path == path:
            for kp in fc.keyframe_points:
                kp.interpolation = interp

def add_noise(idblock, path, index, strength, scale):
    for fc in fcurves_of(idblock):
        if fc.data_path == path and fc.array_index == index:
            m = fc.modifiers.new("NOISE")
            m.strength, m.scale = strength, scale
            m.phase = RND.uniform(0, 100)
            return True
    log("noise: no fcurve", idblock.name, path, index)
    return False

def key(obj, path, g, val, idx=None):
    if idx is None:
        setattr(obj, path, val)
        obj.keyframe_insert(path, frame=g)
    else:
        getattr(obj, path)[idx] = val
        obj.keyframe_insert(path, index=idx, frame=g)

def jkey(obj, path, s, val, idx=None):
    """hold the previous value until just before scene s, then jump to val"""
    g = G(s, -40)
    if idx is None:
        obj.keyframe_insert(path, frame=g - 1)
    else:
        obj.keyframe_insert(path, index=idx, frame=g - 1)
    key(obj, path, g, val, idx)

VIS = {}
def vis(obj, g0, g1):
    VIS.setdefault(obj.name, (obj, []))[1].append((g0, g1))
def span(s, f0=None, f1=None):
    return (G(s, -45 if f0 is None else f0), G(s, LEN[s] + 45 if f1 is None else f1))
def vis_scene(obj, s, f0=None, f1=None):
    vis(obj, *span(s, f0, f1))
def vis_finalize():
    for name, (obj, ranges) in VIS.items():
        frames = sorted({0} | {r[0] for r in ranges} | {r[1] for r in ranges})
        for f in frames:
            on = any(a <= f < b for a, b in ranges)
            obj.hide_render = not on; obj.hide_viewport = not on
            obj.keyframe_insert("hide_render", frame=f); obj.keyframe_insert("hide_viewport", frame=f)
        set_interp(obj, "hide_render", "CONSTANT"); set_interp(obj, "hide_viewport", "CONSTANT")

# ================================================================ mesh + material helpers
IMG = {}
def img(rel):
    if rel not in IMG:
        IMG[rel] = bpy.data.images.load(os.path.join(A, rel), check_existing=True)
    return IMG[rel]
def link(o):
    sc.collection.objects.link(o); return o
def mesh_obj(name, bm):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return link(bpy.data.objects.new(name, me))
def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)
def no_shadow(o):
    tryset(o, "visible_shadow", False); return o

def new_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    return m, nt, nt.nodes.new("ShaderNodeOutputMaterial")
def _mat_ink():
    m, nt, out = new_mat("ink")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.0262, 0.0137, 0.0284, 1)
    nt.links.new(em.outputs[0], out.inputs[0]); m.use_backface_culling = True
    tryset(m, "use_backface_culling_shadow", True)
    return m
INK = _mat_ink()
def outline(o, w):
    o.data.materials.append(INK)
    md = o.modifiers.new("ink", "SOLIDIFY")
    md.thickness = w * INKW; md.offset = 1.0; md.use_flip_normals = True; md.use_rim = False
    md.material_offset = len(o.data.materials) - 1; md.material_offset_rim = len(o.data.materials) - 1

def box(name, x0, x1, y0, y1, z0, z1, mat, ink=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = (x0 + x1) / 2 + v.co.x * (x1 - x0); v.co.y = (y0 + y1) / 2 + v.co.y * (y1 - y0); v.co.z = (z0 + z1) / 2 + v.co.z * (z1 - z0)
    o = mesh_obj(name, bm); o.data.materials.append(mat)
    if ink: outline(o, ink)
    return o
def rbox(name, x0, x1, y0, y1, z0, z1, mat, r=0.03, ink=0.0, seg=4):
    """box with rounded, smooth edges (bevel + weighted normals), then the ink hull"""
    o = box(name, x0, x1, y0, y1, z0, z1, mat)
    bv = o.modifiers.new("bevel", "BEVEL"); bv.width = min(r, 0.49 * min(x1 - x0, y1 - y0, z1 - z0)); bv.segments = seg
    for p in o.data.polygons: p.use_smooth = True
    try:
        o.modifiers.new("wn", "WEIGHTED_NORMAL")
    except Exception as e:
        log("wn", e)
    if ink: outline(o, ink)
    return o
def lbox(name, sx, sy, sz, mat, ink=0.0):
    """box centred on its own origin (for animated props)"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= sx; v.co.y *= sy; v.co.z *= sz
    o = mesh_obj(name, bm); o.data.materials.append(mat)
    if ink: outline(o, ink)
    return o
def cyl(name, x, y, z0, z1, r, mat, verts=24, r_top=None, ink=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r if r_top is None else r_top, depth=z1 - z0)
    for v in bm.verts:
        v.co += Vector((x, y, (z0 + z1) / 2))
    o = mesh_obj(name, bm); o.data.materials.append(mat)
    if ink: outline(o, ink)
    return o
def ball(name, r, mat, ink=0.0, sub=2):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    o = mesh_obj(name, bm); o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    if ink: outline(o, ink)
    return o
def quad(name, loc, w, h, mat, rot=(0, 0, 0)):
    """quad in its local XZ plane, centred on its origin, facing -Y"""
    bm = bmesh.new()
    vs = [bm.verts.new((-w / 2, 0, -h / 2)), bm.verts.new((w / 2, 0, -h / 2)), bm.verts.new((w / 2, 0, h / 2)), bm.verts.new((-w / 2, 0, h / 2))]
    f = bm.faces.new(vs); lay = bm.loops.layers.uv.new("UVMap")
    for lp, c in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        lp[lay].uv = c
    o = mesh_obj(name, bm); o.data.materials.append(mat); o.location = loc; o.rotation_euler = rot
    return o

REF = bpy.data.objects.new("TexRef", None); link(REF)
def mat_tex(name, rel, scale=1.0, tint=(1, 1, 1), rough=0.85, emit=0.0, box_proj=True, alpha=False):
    m, nt, out = new_mat(name)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Roughness"].default_value = rough
    tryset(bsdf.inputs["Specular IOR Level"], "default_value", 0.15)
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = img(rel); ti.interpolation = "Cubic"
    if box_proj:
        tc = nt.nodes.new("ShaderNodeTexCoord"); tc.object = REF
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
        nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], ti.inputs[0])
        ti.projection = "BOX"; ti.projection_blend = 0.1
    else:
        ti.extension = "CLIP"
    mul = nt.nodes.new("ShaderNodeVectorMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = tint
    nt.links.new(ti.outputs["Color"], mul.inputs[0]); nt.links.new(mul.outputs[0], bsdf.inputs["Base Color"])
    if emit:
        nt.links.new(mul.outputs[0], bsdf.inputs["Emission Color"]); bsdf.inputs["Emission Strength"].default_value = emit
    if alpha:
        nt.links.new(ti.outputs["Alpha"], bsdf.inputs["Alpha"]); tryset(m, "use_transparent_shadow", True)
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m
def mat_flat(name, rgb, rough=0.8, emit=0.0, emit_rgb=None, alpha=1.0, metal=0.0):
    m, nt, out = new_mat(name)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1); bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    tryset(bsdf.inputs["Specular IOR Level"], "default_value", 0.15)
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*(emit_rgb or rgb), 1); bsdf.inputs["Emission Strength"].default_value = emit
    bsdf.inputs["Alpha"].default_value = alpha
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m
def mat_emit_img(name, rel, strength=1.0, tint=(1, 1, 1), alpha=True):
    m, nt, out = new_mat(name)
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = img(rel); ti.extension = "CLIP"
    mul = nt.nodes.new("ShaderNodeVectorMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = tint
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ti.outputs["Color"], mul.inputs[0]); nt.links.new(mul.outputs[0], em.inputs["Color"])
    if alpha: nt.links.new(ti.outputs["Alpha"], mix.inputs[0])
    else: mix.inputs[0].default_value = 1.0
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0])
    tryset(m, "use_transparent_shadow", True)
    return m
def mat_char(name, rel, tint):
    """self-lit toon card: emission 0.86 * tex * tint + lit base at 18%; alpha-clipped so it casts a silhouette shadow"""
    m, nt, out = new_mat(name)
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = img(rel); ti.extension = "CLIP"
    rgb = nt.nodes.new("ShaderNodeRGB"); rgb.name = "TINT"; rgb.outputs[0].default_value = (*tint, 1)
    mul = nt.nodes.new("ShaderNodeVectorMath"); mul.operation = "MULTIPLY"
    nt.links.new(ti.outputs["Color"], mul.inputs[0]); nt.links.new(rgb.outputs[0], mul.inputs[1])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 0.86
    nt.links.new(mul.outputs[0], em.inputs["Color"])
    dim = nt.nodes.new("ShaderNodeVectorMath"); dim.operation = "SCALE"; dim.inputs["Scale"].default_value = 0.18
    nt.links.new(ti.outputs["Color"], dim.inputs[0])
    bsdf = nt.nodes.new("ShaderNodeBsdfDiffuse"); nt.links.new(dim.outputs[0], bsdf.inputs["Color"])
    add = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(em.outputs[0], add.inputs[0]); nt.links.new(bsdf.outputs[0], add.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ti.outputs["Alpha"], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(add.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0]); tryset(m, "use_transparent_shadow", True)
    return m
def mat_gradient_emit(name, top, bottom, a_top=1.0, a_bot=1.0, strength=1.0):
    m, nt, out = new_mat(name)
    uv = nt.nodes.new("ShaderNodeUVMap"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(uv.outputs[0], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*bottom, a_bot); ramp.color_ramp.elements[1].color = (*top, a_top)
    nt.links.new(sep.outputs["Y"], ramp.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ramp.outputs["Alpha"], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    return m


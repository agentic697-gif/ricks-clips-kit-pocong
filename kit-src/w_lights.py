# ================================================================ lights
sun_d = bpy.data.lights.new("sun", "SUN"); sun_d.angle = math.radians(5)
tryset(sun_d, "shadow_maximum_resolution", 0.012)
sun = link(bpy.data.objects.new("sun", sun_d)); sun.rotation_mode = "QUATERNION"
fill_d = bpy.data.lights.new("fill", "AREA"); fill_d.color = srgb("#8FA6FF"); fill_d.size = 14; fill_d.use_shadow = False
fo = link(bpy.data.objects.new("fill", fill_d)); fo.location = (0, -7, 6); fo.rotation_euler = (math.radians(62), 0, 0)
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get("Background")
# haze box (never a world volume)
def _fog():
    m = bpy.data.materials.new("fogM"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); v = nt.nodes.new("ShaderNodeVolumePrincipled"); v.name = "VOL"
    v.inputs["Density"].default_value = 0.006; v.inputs["Color"].default_value = (*srgb("#FFE2C0"), 1)
    nt.links.new(v.outputs[0], out.inputs["Volume"])
    o = box("fogbox", -90, 90, -30, 130, 0, 30, m); tryset(o, "visible_shadow", False)
    tryset(ee, "volumetric_end", 150.0); tryset(ee, "volumetric_tile_size", "8"); tryset(ee, "volumetric_samples", 32)
    return v
try:
    FOG = _fog()
except Exception as e:
    FOG = None; log("fog fail", e)

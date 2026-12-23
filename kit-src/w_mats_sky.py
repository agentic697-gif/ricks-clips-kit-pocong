
# ================================================================ procedural materials (sharp at any distance)
def _rgb(c):
    return srgb(c) if isinstance(c, str) else c
def mat_proc(name, c1, c2, scale=3.0, stretch=(1, 1, 1), bump=0.25, rough=0.8, detail=6.0, emit=0.0, c3=None, metal=0.0):
    m, nt, out = new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale * stretch[0], scale * stretch[1], scale * stretch[2])
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = detail
    tryset(nz.inputs["Roughness"], "default_value", 0.62)
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.34; ramp.color_ramp.elements[1].position = 0.68
    ramp.color_ramp.elements[0].color = (*_rgb(c1), 1); ramp.color_ramp.elements[1].color = (*_rgb(c2), 1)
    if c3:
        e = ramp.color_ramp.elements.new(0.52); e.color = (*_rgb(c3), 1)
    nt.links.new(nz.outputs[0], ramp.inputs[0])
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Roughness"].default_value = rough; bsdf.inputs["Metallic"].default_value = metal
    tryset(bsdf.inputs["Specular IOR Level"], "default_value", 0.25)
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    if bump:
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.02
        nt.links.new(nz.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], bsdf.inputs["Normal"])
    if emit:
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"]); bsdf.inputs["Emission Strength"].default_value = emit
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m
def mat_stripes(name, c1, c2, scale=6.0, axis=2, bump=0.5, rough=0.6):
    """bands along one axis of the object (roof tiles, planks)"""
    m, nt, out = new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    wv = nt.nodes.new("ShaderNodeMath"); wv.operation = "MULTIPLY"; wv.inputs[1].default_value = scale
    nt.links.new(sep.outputs[axis], wv.inputs[0])
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"; nt.links.new(wv.outputs[0], fr.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (*_rgb(c1), 1); ramp.color_ramp.elements[1].color = (*_rgb(c2), 1)
    ramp.color_ramp.elements[0].position = 0.08; ramp.color_ramp.elements[1].position = 0.75
    nt.links.new(fr.outputs[0], ramp.inputs[0])
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Roughness"].default_value = rough
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.04
    nt.links.new(fr.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m

M_WOOD = mat_proc("wood", "#8A5A2E", "#C98F52", 2.2, (1, 1, 14), 0.35, 0.6, c3="#A8733C")
M_WOODD = mat_proc("woodDark", "#4A2C1A", "#7A4A28", 2.2, (1, 1, 14), 0.35, 0.6)
M_WOODR = mat_proc("woodRed", "#7A261E", "#B8452F", 2.0, (1, 1, 10), 0.25, 0.5)
M_WOODP = mat_proc("woodPale", "#C9A070", "#F0D3A0", 2.4, (14, 1, 1), 0.3, 0.6, c3="#DDB888")
M_PLAST = mat_proc("plaster", "#E9DEC6", "#FBF4E2", 1.2, bump=0.08, rough=0.9)
M_STONE = mat_proc("stone", "#7C7A78", "#C6BFB2", 1.6, bump=0.55, rough=0.85, c3="#A39C92")
M_STONED = mat_proc("stoneDark", "#55524E", "#8E877C", 2.0, bump=0.6, rough=0.9)
M_DIRT = mat_proc("dirt", "#8C6A44", "#C9A26C", 0.55, bump=0.5, rough=0.95, c3="#AA8456", detail=9)
M_PATH = mat_proc("path", "#B89468", "#E2C592", 0.9, bump=0.35, rough=0.95)
M_GRASSG = mat_proc("grassGround", "#4C7A34", "#8DB04A", 0.35, bump=0.3, rough=1.0, c3="#6A9A3E")
M_TILE = mat_stripes("tile", "#23364A", "#4A7088", 26.0, 0, 0.8, 0.45)
M_TILE2 = mat_stripes("tile2", "#4A2530", "#8A4450", 22.0, 0, 0.8, 0.5)
M_GOLD = mat_flat("gold", srgb("#F2C24A"), 0.3, emit=0.25, metal=0.9)
M_RED = mat_flat("redcloth", srgb("#C8322C"), 0.75, emit=0.12)
M_REDD = mat_flat("redDark", srgb("#7E1C22"), 0.8)
M_INDIGO = mat_flat("indigo", srgb("#2C3E9A"), 0.75, emit=0.12)
M_CREAM = mat_flat("cream", srgb("#F4E9CF"), 0.8, emit=0.1)
M_PAPER = mat_flat("paper", srgb("#FFE2A0"), 0.6, emit=3.2, emit_rgb=srgb("#FFB85A"))
M_PAPERW = mat_flat("paperW", srgb("#FFF3D6"), 0.6, emit=0.9, emit_rgb=srgb("#FFD9A0"))
M_DARK = mat_flat("darkwin", srgb("#2A2030"), 0.6)
M_BAMBOO = mat_stripes("bamboo", "#6E8A30", "#C2CC6A", 9.0, 2, 0.5, 0.4)
M_ROPE = mat_proc("rope", "#B08A4A", "#E2C07A", 30, bump=0.6, rough=0.9)
M_PINE = mat_proc("pine", "#1F5A3A", "#4C9A52", 5.0, bump=0.5, rough=0.95, emit=0.05)
M_CHERRY = mat_proc("cherry", "#F08AB0", "#FFD6E6", 6.0, bump=0.4, rough=0.9, emit=0.22)
M_BARK = mat_proc("bark", "#3A2620", "#6A4A38", 6, (1, 1, 0.2), 0.7, 0.9)
M_HILL = mat_proc("hill", "#3E6E50", "#7FA86A", 0.05, bump=0.0, rough=1.0, emit=0.12)
M_HILLF = mat_proc("hillFar", "#5A78B0", "#8FA8D8", 0.03, bump=0.0, rough=1.0, emit=0.35)
M_IRON = mat_flat("iron", srgb("#3A3A48"), 0.4, metal=0.8)
M_SNOW = mat_flat("snowcap", srgb("#F4F6FF"), 0.8, emit=0.5)

# ================================================================ sky dome (gradient + drifting clouds), keyed per look
def _sky():
    m, nt, out = new_mat("skyM")
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.5; mr.inputs[2].default_value = 0.85
    nt.links.new(sep.outputs["Z"], mr.inputs[0])
    hor = nt.nodes.new("ShaderNodeRGB"); hor.name = "HOR"; zen = nt.nodes.new("ShaderNodeRGB"); zen.name = "ZEN"; cl = nt.nodes.new("ShaderNodeRGB"); cl.name = "CLOUD"
    mix = nt.nodes.new("ShaderNodeMixRGB"); nt.links.new(mr.outputs[0], mix.inputs[0]); nt.links.new(hor.outputs[0], mix.inputs[1]); nt.links.new(zen.outputs[0], mix.inputs[2])
    mp = nt.nodes.new("ShaderNodeMapping"); mp.name = "CLMAP"; mp.inputs["Scale"].default_value = (2.2, 2.2, 9.0)
    nt.links.new(tc.outputs["Generated"], mp.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.6; nz.inputs["Detail"].default_value = 9
    tryset(nz.inputs["Roughness"], "default_value", 0.62)
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.name = "CLRAMP"; cr.color_ramp.elements[0].position = 0.5; cr.color_ramp.elements[1].position = 0.68
    nt.links.new(nz.outputs[0], cr.inputs[0])
    mix2 = nt.nodes.new("ShaderNodeMixRGB"); nt.links.new(cr.outputs[0], mix2.inputs[0]); nt.links.new(mix.outputs[0], mix2.inputs[1]); nt.links.new(cl.outputs[0], mix2.inputs[2])
    em = nt.nodes.new("ShaderNodeEmission"); em.name = "EM"; nt.links.new(mix2.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0])
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=190)
    for f in bm.faces: f.normal_flip()
    o = no_shadow(mesh_obj("skydome", bm)); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return nt
SKY = _sky()
key(SKY.nodes["CLMAP"].inputs["Location"], "default_value", 1, (0, 0, 0)); key(SKY.nodes["CLMAP"].inputs["Location"], "default_value", 13000, (1.6, 0.5, 0))
sun_disk = no_shadow(ball("sundisk", 7.0, mat_flat("sunM", (1, 0.9, 0.6), 0.5, emit=9.0, emit_rgb=(1.0, 0.82, 0.5)), sub=3))

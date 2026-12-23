TINTS = []
for m_ in bpy.data.materials:
    if m_.use_nodes and m_.node_tree.nodes.get("TINT"): TINTS.append(m_.node_tree.nodes["TINT"].outputs[0])
def look(s, name):
    L = LOOKS[name]
    jkey(sun_d, "energy", s, L["sun_e"]); jkey(sun_d, "color", s, srgb(L["sun_c"])); jkey(sun, "rotation_quaternion", s, L["sun_q"])
    jkey(bg.inputs["Color"], "default_value", s, (*srgb(L["wc"]), 1)); jkey(bg.inputs["Strength"], "default_value", s, L["ws"])
    jkey(fill_d, "energy", s, L["fill"]); jkey(fill_d, "color", s, srgb(L["fill_c"]))
    for lt in LAMPS: jkey(lt, "energy", s, L["lamps"])
    for nm, k in (("HOR", "hor"), ("ZEN", "zen"), ("CLOUD", "cloud")):
        jkey(SKY.nodes[nm].outputs[0], "default_value", s, (*srgb(L[k]), 1))
    jkey(SKY.nodes["EM"].inputs["Strength"], "default_value", s, L["sky"])
    if FOG:
        jkey(FOG.inputs["Density"], "default_value", s, L["fog"]); jkey(FOG.inputs["Color"], "default_value", s, (*srgb(L["fog_c"]), 1))
    for t in TINTS: jkey(t, "default_value", s, (*L["tint"], 1))
    jkey(sun_disk, "location", s, Vector(L["sundisk"]))
for nm, c in (("HOR", "#FFD8A6"), ("ZEN", "#3F6FD8"), ("CLOUD", "#FFF1E2")):
    SKY.nodes[nm].outputs[0].default_value = (*srgb(c), 1)

# petals (spring): looped fall

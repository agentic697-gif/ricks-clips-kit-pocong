def lantern_post(nm, x, y, h=2.5, lit=True, side=1):
    rbox(nm + "_p", x - 0.06, x + 0.06, y - 0.06, y + 0.06, 0, h, M_WOODD, r=0.015)
    rbox(nm + "_arm", min(x, x + side * 0.6) - 0.02, max(x, x + side * 0.6) + 0.02, y - 0.035, y + 0.035, h - 0.2, h - 0.12, M_WOODD, r=0.01)
    sw = P(nm + "_sw", (x + side * 0.5, y, h - 0.2))
    par(beam(nm + "_str", (0, 0, 0), (0, 0, -0.25), 0.008, M_IRON, 6), sw)
    par(smooth(cyl(nm + "_cap", 0, 0, -0.3, -0.25, 0.1, M_DARK, verts=16)), sw)
    lb = par(ball(nm + "_ball", 0.2, M_PAPER, sub=3), sw); lb.location = (0, 0, -0.5); lb.scale = (0.85, 0.85, 1.2)
    par(smooth(cyl(nm + "_bot", 0, 0, -0.76, -0.72, 0.09, M_DARK, verts=16)), sw)
    for k in range(4):
        rg = par(smooth(cyl(nm + f"_rib{k}", 0, 0, -0.66 + k * 0.1, -0.652 + k * 0.1, 0.175 - abs(k - 1.5) * 0.02, M_REDD, verts=16)), sw)
    ld = bpy.data.lights.new(nm + "_L", "POINT"); ld.color = srgb("#FFB060"); ld.energy = 0; ld.shadow_soft_size = 0.25
    tryset(ld, "shadow_maximum_resolution", 0.006); ld.use_shadow = False
    lo = link(bpy.data.objects.new(nm + "_L", ld)); lo.parent = sw; lo.location = (0, -0.05, -0.5)
    LAMPS.append(ld); SWINGS.append(sw)
    return sw
LAMPS = []; SWINGS = []

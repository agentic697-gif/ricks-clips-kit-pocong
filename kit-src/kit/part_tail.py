
# ================================================================ finalize animation
for ch in CHARS:
    ch.finalize()
for idb in (rig, tgt, cam):
    for fc in fcurves_of(idb):
        if idb is cam and fc.data_path == "location":
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
            continue
        for kp in fc.keyframe_points:
            g = int(round(kp.co[0]))
            if g in CAM_MODES:
                kp.interpolation = CAM_MODES[g]
                if CAM_MODES[g] == "SINE":
                    kp.easing = "EASE_IN_OUT"
            else:
                kp.interpolation = "LINEAR"
for i in range(3):
    add_noise(rig, "location", i, 0.05, 50); add_noise(tgt, "location", i, 0.035, 42)
add_noise(cam, "rotation_euler", 2, 0.02, 45)
for lt in LAMPS:
    add_noise(lt, "energy", 0, 22, 2.5)
vis_finalize()

# ================================================================ output
if MODE == "stills" or ARG == "":
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, f"tower_{TAG}.blend"))
log("built")
try:
    if MODE == "stills":
        sc.render.resolution_percentage = 45
        tryset(sc.render.image_settings, "media_type", "IMAGE")
        sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 90
        for item in ARG.split(","):
            s, f = (int(x) for x in item.split(":"))
            sc.frame_set(G(s, f))
            sc.render.filepath = os.path.join(OUT, f"still_{TAG}_s{s:02d}_f{f:03d}.jpg")
            bpy.ops.render.render(write_still=True); log("still", s, f)
    else:
        tryset(sc.render.image_settings, "media_type", "VIDEO")
        sc.render.image_settings.file_format = "FFMPEG"
        sc.render.ffmpeg.format = "MPEG4"; sc.render.ffmpeg.codec = "H264"
        sc.render.ffmpeg.constant_rate_factor = "PERC_LOSSLESS"; sc.render.ffmpeg.ffmpeg_preset = "GOOD"
        for s in (int(x) for x in ARG.split(",")):
            sc.frame_start, sc.frame_end = G(s, -MARGIN), G(s, LEN[s] + MARGIN - 1)
            sc.render.filepath = os.path.join(OUT, f"sc{s:02d}_{TAG}_")
            bpy.ops.render.render(animation=True); log("scene done", s)
            open(os.path.join(OUT, f"sc{s:02d}_{TAG}.done"), "w").write("ok")
except Exception:
    log(traceback.format_exc())
open(os.path.join(OUT, f"{MODE}_{TAG}_{ARG.replace(':','-').replace(',','_')[:40]}.done"), "w").write("ok")
LOG.close()

"""Finish: join render chunks, grade, 1-2 word captions (kit post style),
procedural river/hammer/cheer SFX + soft pluck music, loudness -14 LUFS.
Word timing: sentences timed from narration silences, words spread by length."""
import sys, subprocess, glob, os, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R, OUT = sys.argv[1], sys.argv[2]          # chunk dir, final.mp4
HERE = os.path.dirname(os.path.abspath(__file__))
W_, H_, FPS, TOTAL = 1080, 1920, 30, 1200
SENT = [  # (start_s, end_s, text) from silencedetect on narasi.mp3
    (0.00, 4.37, "Setiap tengah malam, pocong itu melompat keliling kampung, membawa setumpuk surat hitam."),
    (4.94, 9.43, "Ia berhenti di depan rumah yang lampunya masih menyala, lalu menyelipkan satu surat di bawah pintu."),
    (9.98, 13.07, "Besok paginya, penghuni rumah itu selalu ditemukan sudah meninggal."),
    (13.58, 17.70, "Warga mengunci pintu, mematikan lampu, dan berpura-pura tidur sebelum tengah malam."),
    (18.27, 22.55, "Tapi pocong itu tetap datang. Tok, tok, tok. Namamu tertulis di amplopnya."),
    (23.01, 27.33, "Malam ini, suratnya tinggal satu. Ia melompat ke rumah terakhir di ujung kampung."),
    (27.81, 31.81, "Pintu terbuka sendiri. Di dalam, hanya ada cermin tua dan peti kosong."),
    (32.34, 35.13, "Tangannya gemetar saat membaca nama di amplop terakhir itu."),
    (35.65, 37.95, "Ternyata, surat itu untuk dirinya sendiri."),
]
WORDS = []
for a, b, txt in SENT:
    ws = txt.split(); weights = np.array([len(w) + 2.2 for w in ws], float)
    edges = a + np.concatenate([[0], np.cumsum(weights) / weights.sum() * (b - a)])
    for w, x, y in zip(ws, edges[:-1], edges[1:]):
        WORDS.append((w, float(x), float(y)))
chunks_w, cur = [], []
for w, a, b in WORDS:
    if cur and (len(cur) == 2 or len(" ".join(x[0] for x in cur)) + len(w) > 13 or cur[-1][0][-1] in ".,!?"):
        chunks_w.append(cur); cur = []
    cur.append((w, a, b))
chunks_w.append(cur)
CAPS = [(" ".join(x[0] for x in c), c[0][1]) for c in chunks_w]
CAPS = [(t, a, CAPS[i + 1][1] if i + 1 < len(CAPS) else a + 0.9) for i, (t, a) in enumerate(CAPS)]

FONT_CANDS = ["/usr/share/fonts/truetype/montserrat/Montserrat-ExtraBold.ttf",
              "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
F = next((p for p in FONT_CANDS if os.path.exists(p)), None)
assert F, "no caption font found"
font = ImageFont.truetype(F, 74)
try: font.set_variation_by_name("ExtraBold")
except Exception: pass
print("font", F)
cache = {}
def cap_img(txt):
    if txt not in cache:
        im = Image.new("RGBA", (W_, 180), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.text((W_ // 2 + 4, 94), txt, font=font, fill=(20, 12, 24, 150), anchor="mm", stroke_width=9, stroke_fill=(20, 12, 24, 150))
        im = im.filter(ImageFilter.GaussianBlur(4)); d = ImageDraw.Draw(im)
        d.text((W_ // 2, 90), txt, font=font, fill="white", anchor="mm", stroke_width=8, stroke_fill="#1E1424")
        a = np.asarray(im).astype(np.float32); cache[txt] = (a[..., :3], a[..., 3:] / 255)
    return cache[txt]
def caption(fr, t):
    for txt, a, b in CAPS:
        if a <= t < b:
            rgb, al = cap_img(txt); y0 = int(H_ * 0.70) - 90
            fr[y0:y0 + 180] = fr[y0:y0 + 180] * (1 - al) + rgb * al
            break
    return fr
yy, xx = np.mgrid[0:H_, 0:W_]
VIG = (1 - 0.2 * (((xx - W_ / 2) / (W_ / 2)) ** 2 * 0.6 + ((yy - H_ / 2) / (H_ / 2)) ** 2 * 0.5)).astype(np.float32)[..., None]
x = np.linspace(0, 1, 256); LUT = np.clip(255 * (x ** 0.95 + 0.05 * (x ** 0.95 - 0.5) * (1 - abs(2 * x ** 0.95 - 1)) * 2), 0, 255)
def grade(fr):
    small = np.asarray(Image.fromarray(np.clip(fr, 0, 255).astype(np.uint8)).resize((W_ // 4, H_ // 4))).astype(np.float32)
    hi = np.clip(small - 185, 0, 255) * 1.3
    bloom = np.asarray(Image.fromarray(np.clip(hi, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9)).resize((W_, H_))).astype(np.float32)
    fr = (fr + bloom * 0.35 - 128) * 1.06 + 128
    fr = np.interp(np.clip(fr, 0, 255), np.arange(256), LUT)
    g = fr.mean(axis=2, keepdims=True); fr = g + (fr - g) * 1.12
    return np.clip(fr * VIG, 0, 255)

chunk_files = sorted(glob.glob(f"{R}/ch*_*.mp4"))
print("chunks", chunk_files)
assert chunk_files, "no chunk mp4s"
def frames():
    for c in chunk_files:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", c, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        while True:
            b = p.stdout.read(W_ * H_ * 3)
            if len(b) < W_ * H_ * 3: break
            yield np.frombuffer(b, np.uint8).reshape(H_, W_, 3)
        p.wait()
silent = os.path.join(HERE, "silent.mp4")
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_}x{H_}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
n = 0
for fr in frames():
    if n >= TOTAL: break
    out = caption(grade(fr.astype(np.float32)), n / FPS)
    enc.stdin.write(np.clip(out, 0, 255).astype(np.uint8).tobytes()); n += 1
enc.stdin.close(); assert enc.wait() == 0
print("video frames", n, "expected", TOTAL); assert n == TOTAL

# ---- procedural SFX + music (own, numpy)
SR = 44100; N = int(TOTAL / FPS * SR) + SR; rng = np.random.default_rng(11)
def T(f): return int(f / FPS * SR)
def lp(x, k): return np.convolve(x, np.ones(k) / k, "same")
def env(n, a, d):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
sfx = np.zeros(N)
def put(f, x, g=1.0):
    i = T(f); m = min(len(x), N - i); sfx[i:i + m] += x[:m] * g
# night wind + crickets bed
t = np.arange(N) / SR; noise = rng.standard_normal(N)
sfx += (lp(noise, 160) * (0.8 + 0.45 * np.sin(2 * np.pi * 0.11 * t)) * 1.5) * np.minimum(1, t / 1.2) * np.minimum(1, (TOTAL / FPS - t) / 1.5 + 0.2)
chirp = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 13 * t) > 0.55) * 0.05
sfx += chirp * np.minimum(1, t / 1.0)
def clack(f0=820):
    n = int(0.16 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f0 * tt) + 0.6 * np.sin(2 * np.pi * f0 * 2.31 * tt)) * np.exp(-tt / 0.035)
def thud():
    n = int(0.3 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (68 * tt + 22 * (1 - np.exp(-tt / 0.08)))) * np.exp(-tt / 0.12)
def pop(f0=880):
    n = int(0.18 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * f0 * tt * (1 + 0.6 * np.exp(-tt * 30))) * env(n, 0.002, 0.05)
def ding(f0=1175):
    n = int(0.9 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f0 * tt) + 0.4 * np.sin(2 * np.pi * f0 * 2.01 * tt)) * np.exp(-tt / 0.32)
for f in (565, 592, 619): put(f, thud(), 0.9); put(f, clack(240), 0.7)   # tok tok tok
for f in range(30, 1140, 27): put(f, thud(), 0.16)                        # soft hops
put(235, pop(520), 0.3); put(640, pop(520), 0.3)                          # envelope left
put(920, thud(), 0.55); put(1148, thud(), 0.7)
put(1078, ding(1568), 0.4); put(1090, ding(784), 0.5)                     # twist sting
# soft pentatonic pluck loop
music = np.zeros(N); scale = [220.0, 261.6, 311.1, 349.2, 440.0, 466.2]
mel = [0, 2, 1, 0, 4, 3, 2, 1, 0, 2, 5, 4, 3, 2, 1, 0]
for i in range(64):
    f0 = scale[mel[i % len(mel)]]; n = int(0.85 * SR); tt = np.arange(n) / SR
    note = (np.sin(2 * np.pi * f0 * tt) + 0.35 * np.sin(2 * np.pi * f0 * 2 * tt)) * np.exp(-tt / 0.38)
    j = int(i * 0.66 * SR)
    if j >= N: break
    m = min(n, N - j); music[j:j + m] += note[:m] * 0.5
    if i % 4 == 0:
        bf = scale[mel[i % len(mel)]] / 2; n2 = int(1.6 * SR); tt2 = np.arange(n2) / SR
        bass = np.sin(2 * np.pi * bf * tt2) * np.exp(-tt2 / 0.8)
        m2 = min(n2, N - j); music[j:j + m2] += bass[:m2] * 0.45
def save_wav(name, x):
    x = x[:T(TOTAL)]; x = x / (np.abs(x).max() + 1e-9) * 0.9
    with wave.open(name, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
save_wav(os.path.join(HERE, "sfx.wav"), sfx)
save_wav(os.path.join(HERE, "music.wav"), music)
dur = TOTAL / FPS
fc = (f"[1:a]aresample=44100,volume=3dB,apad=whole_dur={dur}[v];"
      f"[2:a]aresample=44100,volume=-17dB,afade=t=out:st={dur - 0.8:.2f}:d=0.8,apad=whole_dur={dur}[m];"
      f"[3:a]aresample=44100,volume=-13dB[s];"
      f"[v][m][s]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.2:LRA=11[a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", os.path.join(HERE, "narasi.mp3"),
                "-i", os.path.join(HERE, "music.wav"), "-i", os.path.join(HERE, "sfx.wav"),
                "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.3f}", "-movflags", "+faststart", OUT], check=True)
print("done", OUT, len(CAPS), "caption cards")

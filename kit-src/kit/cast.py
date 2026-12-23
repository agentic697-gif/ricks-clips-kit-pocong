import sys, re, os, copy, io, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen
from PIL import Image
INK = "#2B1F2D"
def SO(sw=12): return f'stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"'
L = f'fill="none" stroke="{INK}" stroke-linecap="round" stroke-linejoin="round"'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'ch'
os.makedirs(OUT, exist_ok=True)
Z = 1.5
def R(svg, name):
    svg = svg.replace('<g filter="url(#glow)">', '<g>')
    Image.open(io.BytesIO(subprocess.run(['rsvg-convert', '-z', str(Z)], input=svg.encode(), capture_output=True, check=True).stdout)).convert('RGBA').save(f'{OUT}/{name}.png', optimize=True)
HDR = '<svg xmlns="http://www.w3.org/2000/svg" width="740" height="1600" viewBox="0 -120 740 1720">'
SH = f'<ellipse cx="240" cy="682" rx="38" ry="50" fill="{INK}"/>'
def hand(x, y): return f'<circle cx="{x}" cy="{y}" r="31" fill="{INK}"/>'
LA = dict(hang=('M232,660 C160,716 84,820 78,910 C74,990 92,1056 112,1104', (118, 1132)),
          hip=('M232,660 C150,700 52,790 46,860 C52,930 120,985 178,1004', (184, 1006)),
          up=('M232,660 C150,720 60,700 48,610 C44,560 54,520 68,486', (70, 474)),
          cheek=('M232,660 C140,740 70,700 110,600 C120,580 134,566 150,556', (156, 548)),
          point=('M232,660 C170,650 100,610 40,566', (36, 562)),
          fwd=('M232,660 C170,720 120,800 110,880', (108, 892)))
RA = dict(hang=('M560,650 C612,730 646,830 650,910 C654,990 632,1050 606,1100', (600, 1128)),
          hip=('M536,612 C554,648 574,690 600,716 C640,742 692,790 700,830 C704,880 650,950 566,1005', (562, 1008)),
          up=('M560,650 C640,700 708,690 712,610 C714,570 708,530 700,496', (698, 484)),
          cheek=('M560,650 C650,740 700,690 650,600 C636,580 620,566 604,556', (598, 548)),
          out=('M560,650 C620,700 670,760 700,840', (702, 850)),
          fwd=('M560,650 C620,720 660,800 668,880', (670, 892)))
def arms(l, r, prop='', rot=0):
    lp, lh = LA[l]; rp, rh = RA[r]
    return HDR + SH + f'<path d="{lp}" {L} stroke-width="38"/>' + hand(*lh) + f'<g transform="rotate({rot} 560 650)"><path d="{rp}" {L} stroke-width="38"/>' + prop + hand(*rh) + '</g></svg>'
LEGS_RE = r'<path d="M290,1110 C282,1250.*?stroke-width="32"/><path d="M442,1110.*?stroke-width="32"/>'
def legs(kind):
    P = dict(stand=('M290,1110 C282,1250 266,1400 252,1560 l-44,4', 'M442,1110 C464,1200 500,1340 527,1560 l44,4'),
             a=('M300,1110 C250,1230 190,1380 150,1540 l-46,-8', 'M440,1110 C500,1220 520,1320 500,1420 C490,1470 520,1520 566,1548 l40,-18'),
             b=('M300,1110 C330,1240 330,1340 300,1430 C280,1480 240,1520 190,1540 l-40,-22', 'M440,1110 C500,1230 560,1380 600,1540 l46,-6'),
             wide=('M290,1110 C250,1250 200,1400 170,1560 l-46,2', 'M442,1110 C500,1220 560,1380 590,1560 l46,2'))[kind]
    return HDR + ''.join(f'<path d="{p}" {L} stroke-width="32"/>' for p in P) + '</svg>'
def split(svg):
    head = re.search(r'<!--H0-->(.*?)<!--H1-->', svg, re.S).group(1)
    pre = svg[:svg.index('<g filter="url(#glow)">') + len('<g filter="url(#glow)">')]; end = '</g></svg>'
    body = re.sub(r'<!--H0-->.*?<!--H1-->', '', svg, flags=re.S); body = re.sub(r'<!--A0-->.*?<!--A1-->', '', body, flags=re.S)
    body, n = re.subn(r'<ellipse cx="240" cy="682".*?<circle cx="118" cy="1132" r="30" fill="[^"]+"/>', '', body, flags=re.S); assert n == 1
    body, n = re.subn(LEGS_RE, '', body, flags=re.S); assert n == 1
    return body, pre + head + end
def make(tag, sp, heads, poses):
    sp = dict(sp, pose='none'); body, _ = split(gen.char(sp)); R(body, f'{tag}_body')
    for hn, ov in heads.items():
        c = copy.deepcopy(sp); c.update(ov); R(split(gen.char(c))[1], f'{tag}_h_{hn}')
    for pn, a in poses.items(): R(arms(*a), f'{tag}_a_{pn}')
for k in ('stand', 'a', 'b', 'wide'): R(legs(k), f'legs_{k}')

# ---- Mabel/Gus head: wide and slightly square at eye level, narrower rounded chin, heavier ink below and on the left
gen.HO="M146,238 C214,192 524,186 600,232 C646,262 664,330 656,404 C644,506 584,596 502,636 C440,664 298,668 232,638 C146,594 92,504 82,404 C76,330 98,268 146,238 Z"
gen.HI="M172,262 C236,226 512,220 580,258 C616,282 632,338 626,398 C614,484 562,560 488,596 C434,620 316,622 260,598 C188,560 136,486 128,404 C122,342 136,290 172,262 Z"
def _brow(x1,y1,x2,y2,th,bow):
    mx,my=(x1+x2)/2,(y1+y2)/2-16-abs(bow)*1.5
    return f'<path d="M{x1},{y1} Q{mx:.0f},{my:.0f} {x2},{y2}" fill="none" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>'
gen.leaf=_brow
grad = gen.grad
# ---------- carpenter: indigo happi coat, white headband, topknot, short stubble
HAIR = '#231A26'
carp = dict(name='carp', bounce='#DCE6FA', body=('#5E7FE0', '#4868CC', '#3A58B8', '#2A4496', '#223A84'),
    clothes=f'<path d="M300,600 L372,820 L452,600Z" fill="#F4EEDD" {SO(8)}/><path d="M296,604 L250,1110 M456,604 L500,1110" stroke="#1E2F6E" stroke-width="30"/><path d="M296,604 L250,1110 M456,604 L500,1110" stroke="#F4EEDD" stroke-width="5" stroke-dasharray="26 22"/>'
            f'<circle cx="250" cy="800" r="34" fill="none" stroke="#F4EEDD" stroke-width="9"/><path d="M232,800 h36 M250,782 v36" stroke="#F4EEDD" stroke-width="8"/>'
            f'<path d="M120,960 C260,974 470,970 610,956 L610,1024 C470,1038 260,1040 130,1030Z" fill="#E8B84A"/><path d="M340,1030 l-14,90 l40,-10 l14,-80Z" fill="#E8B84A" {SO(7)}/>',
    behind=f'<path d="M326,250 C314,170 344,112 378,108 C414,112 444,170 426,250Z" fill="{HAIR}" {SO(13)}/><path d="M332,176 h90" stroke="#D8463C" stroke-width="14"/>',
    inhead=f'<path d="M100,200 L650,200 L650,250 C520,216 240,220 100,262Z" fill="{HAIR}"/><path d="M100,220 C104,300 120,350 150,390 C156,330 180,280 220,236Z" fill="{HAIR}"/><path d="M640,220 C640,300 630,350 606,384 C600,330 580,280 550,236Z" fill="{HAIR}"/>',
    hat=f'<path d="M100,262 C240,220 520,216 650,250 L648,300 C520,266 240,270 104,312Z" fill="#FBF8F2" {SO(11)}/><path d="M640,270 C700,250 730,290 716,340 M640,290 C690,300 706,350 680,390" fill="none" stroke="{INK}" stroke-width="26" stroke-linecap="round"/><path d="M640,270 C700,250 730,290 716,340 M640,290 C690,300 706,350 680,390" fill="none" stroke="#FBF8F2" stroke-width="13" stroke-linecap="round"/>')
# ---------- rival mason: plum robe, grey apron, tall cap, thin moustache
rival = dict(name='rival', bounce='#EBD6F0', body=('#B25AC8', '#9C46B4', '#8A3AA0', '#6A2880', '#5A2070'),
    clothes=f'<path d="M300,600 L372,790 L452,600Z" fill="#F4E7B8" {SO(8)}/><path d="M290,610 L372,800 L462,606" fill="none" stroke="#3E1650" stroke-width="26"/>'
            f'<path d="M210,840 H540 L560,1140 H190Z" fill="#B9B4C6" {SO(8)}/><path d="M250,900 h90 v70 h-90Z" fill="none" stroke="#7A7590" stroke-width="6"/><path d="M120,836 C260,850 470,846 610,832" stroke="{INK}" stroke-width="30" fill="none"/><path d="M120,836 C260,850 470,846 610,832" stroke="#E8B84A" stroke-width="18" fill="none"/>',
    behind=f'<path d="M180,230 L210,10 C300,-30 450,-30 540,10 L566,230Z" fill="#2E2A3E" {SO(14)}/><path d="M204,60 C300,30 450,30 548,60" fill="none" stroke="#E8B84A" stroke-width="12"/>',
    inhead=f'<path d="M100,200 L650,200 L650,246 C520,226 240,226 100,250Z" fill="{HAIR}"/>',
    hat=f'<path d="M110,256 C240,228 520,226 640,250" fill="none" {SO(18)}/>',
    face=f'<path d="M372,430 C340,414 300,420 262,446 M378,430 C410,414 450,418 492,440" fill="none" stroke="{INK}" stroke-width="13" stroke-linecap="round"/><path d="M366,520 l8,40 l10,-40Z" fill="{INK}"/>')
# ---------- emperor: gold-and-red robe, tall black court hat
emp = dict(name='emp', bounce='#FBE9C0', body=('#F6CE5A', '#EDBE3E', '#E2AE2C', '#BC8A1A', '#A67814'),
    clothes=f'<path d="M300,600 L372,860 L452,600Z" fill="#D8463C" {SO(8)}/><path d="M286,612 L372,880 L466,606" fill="none" stroke="#8E1F24" stroke-width="22"/>'
            + ''.join(f'<circle cx="{x}" cy="{y}" r="30" fill="none" stroke="#D8463C" stroke-width="8"/><circle cx="{x}" cy="{y}" r="10" fill="#D8463C"/>' for x, y in ((220, 760), (540, 780), (250, 1060), (500, 1070)))
            + f'<path d="M120,930 C260,944 470,940 610,926 L610,1000 C470,1014 260,1016 130,1006Z" fill="#D8463C"/><path d="M120,930 C260,944 470,940 610,926" fill="none" stroke="#8E1F24" stroke-width="6"/>',
    behind=f'<path d="M310,150 L300,-90 C330,-116 420,-116 440,-90 L436,150Z" fill="#231A26" {SO(14)}/><path d="M436,-40 C520,-80 600,-40 640,40" fill="none" stroke="{INK}" stroke-width="34" stroke-linecap="round"/><path d="M436,-40 C520,-80 600,-40 640,40" fill="none" stroke="#3A3046" stroke-width="18" stroke-linecap="round"/>',
    inhead=f'<path d="M100,200 L650,200 L650,240 C520,224 240,224 100,246Z" fill="{HAIR}"/>',
    hat=f'<path d="M170,246 C180,150 280,120 372,120 C470,120 560,150 574,240 C460,222 280,224 170,246Z" fill="#231A26" {SO(14)}/>',
    face=f'<path d="M372,516 C364,560 366,600 374,640 C384,600 386,560 380,516Z" fill="{INK}"/>')

# ---------- pocong: white burial shroud, knot bundle on top of head, pale face, rope ties
ENV = f'<g transform="rotate(-10 670 880)"><rect x="540" y="790" width="270" height="180" rx="10" fill="#F2E3C2" {SO(12)}/><path d="M540,800 L675,905 L810,800" fill="none" stroke="#8A6A3A" stroke-width="10"/><path d="M540,960 L650,875 M810,960 L700,875" fill="none" stroke="#8A6A3A" stroke-width="7"/><circle cx="675" cy="898" r="30" fill="#B02A30" {SO(8)}/><path d="M662,898 h26 M675,885 v26" stroke="#F2E3C2" stroke-width="7"/></g>'
ENVUP = f'<g transform="rotate(8 700 470)"><rect x="575" y="385" width="260" height="175" rx="10" fill="#F2E3C2" {SO(12)}/><path d="M575,395 L705,495 L835,395" fill="none" stroke="#8A6A3A" stroke-width="10"/><circle cx="705" cy="488" r="29" fill="#B02A30" {SO(8)}/><path d="M692,488 h26 M705,475 v26" stroke="#F2E3C2" stroke-width="7"/></g>'
pocong = dict(name='pocong', nobrows=True, bounce='#D8D2C4',
    body=('#FFFFFF', '#F6F2E9', '#E8E1D1', '#CFC5AE', '#B3A78D'),
    clothes=f'<path d="M250,640 C235,800 240,960 262,1110 M370,650 C365,820 368,980 372,1115 M492,640 C508,800 502,960 482,1110" fill="none" stroke="#B9AE94" stroke-width="11" stroke-linecap="round"/>'
            f'<path d="M170,700 C300,730 450,730 585,695" fill="none" stroke="#8A6A3A" stroke-width="26" stroke-linecap="round"/><circle cx="378" cy="724" r="30" fill="#A8843E" {SO(9)}/>'
            f'<path d="M165,985 C300,1015 455,1015 590,980" fill="none" stroke="#8A6A3A" stroke-width="24" stroke-linecap="round"/><circle cx="380" cy="1006" r="27" fill="#A8843E" {SO(9)}/>'
            f'<ellipse cx="270" cy="900" rx="52" ry="80" fill="#9A8A68" opacity="0.35"/><ellipse cx="500" cy="820" rx="42" ry="66" fill="#9A8A68" opacity="0.3"/>',
    over=f'<path d="M196,985 C215,1180 228,1380 238,1568 L512,1568 C524,1380 536,1180 556,985 C450,1022 300,1022 196,985Z" fill="#EFE9DA" {SO(13)}/>'
         f'<path d="M292,1030 C288,1220 292,1400 300,1555 M378,1045 C378,1240 378,1410 380,1560 M464,1030 C470,1220 466,1400 458,1555" fill="none" stroke="#B9AE94" stroke-width="11" stroke-linecap="round"/>'
         f'<path d="M232,1448 C330,1478 430,1478 520,1445" fill="none" stroke="#8A6A3A" stroke-width="24" stroke-linecap="round"/><circle cx="378" cy="1472" r="27" fill="#A8843E" {SO(9)}/>'
         f'<ellipse cx="320" cy="1330" rx="58" ry="95" fill="#9A8A68" opacity="0.32"/><ellipse cx="470" cy="1200" rx="44" ry="72" fill="#9A8A68" opacity="0.28"/>',
    behind=f'<g transform="rotate(-24 295 78)"><ellipse cx="295" cy="78" rx="105" ry="56" fill="#F6F2E9" {SO(14)}/><path d="M225,78 C270,58 325,58 368,78" fill="none" stroke="#B9AE94" stroke-width="10"/></g>'
           f'<g transform="rotate(24 452 78)"><ellipse cx="452" cy="78" rx="105" ry="56" fill="#F6F2E9" {SO(14)}/><path d="M382,78 C427,58 482,58 525,78" fill="none" stroke="#B9AE94" stroke-width="10"/></g>'
           f'<circle cx="374" cy="128" r="62" fill="#EFE9DA" {SO(14)}/><path d="M330,105 C360,88 395,88 420,108 M332,150 C362,166 392,166 418,148" fill="none" stroke="#B9AE94" stroke-width="10" stroke-linecap="round"/>'
           f'<path d="M340,175 C330,225 338,262 356,292 M408,175 C418,225 410,262 392,292" fill="none" stroke="#8A6A3A" stroke-width="17" stroke-linecap="round"/>',
    inhead=f'<path d="M100,240 C130,380 140,520 190,620 L250,620 C205,500 198,370 215,250Z" fill="#E8E1D1"/><path d="M650,240 C625,380 612,520 562,620 L502,620 C548,500 554,370 538,250Z" fill="#E8E1D1"/>',
    hat=f'<path d="M96,268 C240,214 520,210 656,256 L650,332 C515,288 245,292 104,340Z" fill="#FBF8F1" {SO(12)}/>'
        f'<path d="M150,300 C300,262 470,260 610,292 M170,330 C310,296 460,294 590,320" fill="none" stroke="#B9AE94" stroke-width="9" stroke-linecap="round"/>'
        f'<path d="M104,330 C118,450 140,560 190,640 L246,618 C205,520 196,420 200,318Z" fill="#F1EBDC" {SO(11)}/>'
        f'<path d="M650,322 C638,450 614,560 564,640 L508,618 C550,520 558,420 554,312Z" fill="#F1EBDC" {SO(11)}/>',
    face=f'<ellipse cx="303" cy="378" rx="58" ry="72" fill="none" stroke="#3A3340" stroke-width="17" opacity="0.55"/>'
         f'<ellipse cx="455" cy="372" rx="60" ry="74" fill="none" stroke="#3A3340" stroke-width="17" opacity="0.55"/>'
         f'<ellipse cx="250" cy="500" rx="46" ry="30" fill="#8E9A8A" opacity="0.45"/><ellipse cx="510" cy="494" rx="46" ry="30" fill="#8E9A8A" opacity="0.45"/>')

HN = dict(deadpan={}, blink=dict(blink=True), sus=dict(expr='sus'), smug=dict(expr='smug'), shock=dict(expr='shock'), happy=dict(expr='happy'))
HAMMER = f'<g transform="translate(-52 0) rotate(6 700 496)"><path d="M700,520 L700,250" stroke="{INK}" stroke-width="30" stroke-linecap="round"/><path d="M700,520 L700,250" stroke="#C98A4A" stroke-width="16" stroke-linecap="round"/><rect x="630" y="190" width="150" height="80" rx="14" fill="#B8894E" {SO(12)}/><path d="M650,206 v48 M762,206 v48" stroke="#7A5630" stroke-width="6"/></g>'
POSES = dict(hang=('hang', 'hang'), hip=('hip', 'hip'), up=('up', 'up'), cheek=('cheek', 'cheek'), point=('point', 'hip'), hip1=('hip', 'hang'), walkA=('fwd', 'hang'), walkB=('hang', 'fwd'))
make('carp', carp, HN, dict(POSES, hammer=('hip', 'up', HAMMER), hammer2=('hip', 'up', HAMMER, -28), shrug=('up', 'out')))
make('rival', rival, HN, POSES)
make('emp', emp, HN, POSES)
make('pocong', pocong, HN, dict(POSES, surat=('hang', 'fwd', ENV), suratup=('hang', 'up', ENVUP), knock=('hang', 'up')))
import colorsys, shutil
import numpy as np
def hue_copy(src, dst, shift):
    im = Image.open(f'{OUT}/{src}_body.png').convert('RGBA'); a = np.asarray(im).astype(float) / 255
    hsv = np.asarray(im.convert('RGB').convert('HSV')).astype(float)
    m = hsv[..., 1] > 70
    hsv[..., 0] = np.where(m, (hsv[..., 0] + shift * 255) % 255, hsv[..., 0])
    rgb = np.asarray(Image.fromarray(hsv.astype('uint8'), 'HSV').convert('RGB'))
    out = np.dstack([rgb, (a[..., 3] * 255).astype('uint8')]); Image.fromarray(out.astype('uint8'), 'RGBA').save(f'{OUT}/{dst}_body.png')
hue_copy('pocong', 'pocong2', 0.0); hue_copy('carp', 'vilA', 0.30); hue_copy('rival', 'vilB', 0.62); hue_copy('carp', 'vilC', 0.55); hue_copy('rival', 'vilD', 0.25)
def comp(tag, h, a, lg='stand'):
    im = Image.open(f'{OUT}/legs_{lg}.png').copy()
    for n in (f'{tag}_body', f'{tag}_a_{a}', f'{tag}_h_{h}'): im.alpha_composite(Image.open(f'{OUT}/{n}.png'))
    return im
cs = [('carp', 'deadpan', 'hammer'), ('carp', 'happy', 'walkA', 'a'), ('carp', 'sus', 'hip', 'b'), ('rival', 'smug', 'hip'), ('rival', 'happy', 'point', 'wide'), ('rival', 'shock', 'cheek'), ('emp', 'deadpan', 'hang'), ('emp', 'shock', 'up'), ('emp', 'happy', 'hip1')]
W = Image.new('RGBA', (300 * len(cs), 650), '#C9B88E')
for i, c in enumerate(cs): W.alpha_composite(comp(*c).resize((300, 649)), (i * 300, 0))
W.convert('RGB').save('sheet.jpg', quality=88); print(len(os.listdir(OUT)))

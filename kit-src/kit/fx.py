import subprocess, io
from PIL import Image
INK="#2B1F2D"
def R(body,name,w=400,h=400,defs=''):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs><filter id="b" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="26"/></filter>{defs}</defs>{body}</svg>'
    Image.open(io.BytesIO(subprocess.run(['rsvg-convert','-z','1.5'],input=svg.encode(),capture_output=True,check=True).stdout)).convert('RGBA').save(f'fx/{name}.png')
R(f'<ellipse cx="200" cy="200" rx="130" ry="130" fill="#1A1024" opacity="0.62" filter="url(#b)"/>','blob')
R(f'<path d="M70,270 C20,260 20,190 80,186 C70,120 160,90 200,130 C230,70 330,90 322,160 C390,160 396,250 330,266 C320,320 240,330 210,296 C170,336 80,326 70,270Z" fill="#EFE2CC" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/><path d="M120,230 q30,-30 60,0 M220,200 q34,-30 64,4" fill="none" stroke="#C9B79A" stroke-width="9" stroke-linecap="round"/>','dust')
import math
pts=' '.join(f'{200+ (180 if i%2==0 else 92)*math.cos(i*math.pi/9):.0f},{200+(180 if i%2==0 else 92)*math.sin(i*math.pi/9):.0f}' for i in range(18))
R(f'<polygon points="{pts}" fill="#FFD23E" stroke="{INK}" stroke-width="13" stroke-linejoin="round"/><polygon points="{pts}" fill="#FFF6C8" transform="translate(200 200) scale(0.52) translate(-200 -200)"/>','pow')
R(f'<path d="M200,60 C290,120 300,260 200,340 C100,260 110,120 200,60Z" fill="#FFC2D6" stroke="#E98AA8" stroke-width="10"/>','petal')
R(f'<path d="M60,200 L150,170 L190,230 L260,150 L340,200" fill="none" stroke="{INK}" stroke-width="16" stroke-linejoin="round" stroke-linecap="round"/>','crack')
R(''.join(f'<path d="M{200+60*math.cos(a):.0f},{200+60*math.sin(a):.0f} L{200+170*math.cos(a):.0f},{200+170*math.sin(a):.0f}" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>' for a in (-2.6,-2.0,-1.3,-0.7)),'lines')

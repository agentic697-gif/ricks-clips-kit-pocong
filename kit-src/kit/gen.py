import math, io, subprocess
from PIL import Image, ImageDraw, ImageFont
INK="#2B1F2D"
L=f'fill="none" stroke="{INK}" stroke-linecap="round" stroke-linejoin="round"'
HO="M131,240 C108,280 88,330 89,384 C91,440 118,494 164,564 C200,616 262,650 340,650 C420,650 486,632 528,600 C580,556 640,470 647,384 C650,330 636,280 600,236 C540,200 200,196 131,240Z"
HI="M163,240 C140,280 119,330 122,384 C125,440 150,494 185,528 C205,560 240,600 300,618 C340,628 400,626 457,600 C520,572 600,500 628,420 C640,380 640,330 615,270 C605,255 600,248 596,244 C540,214 220,210 163,240Z"
TOR="M236,630 C196,700 160,800 156,900 C154,985 172,1064 216,1100 C262,1120 480,1124 534,1104 C582,1070 600,984 598,900 C596,800 588,700 556,600 Z"
def leaf(x1,y1,x2,y2,th,bow):
    dx,dy=x2-x1,y2-y1; l=math.hypot(dx,dy); nx,ny=-dy/l,dx/l; mx,my=(x1+x2)/2+nx*bow,(y1+y2)/2+ny*bow
    return f'<path d="M{x1},{y1} Q{mx+nx*th:.1f},{my+ny*th:.1f} {x2},{y2} Q{mx-nx*th:.1f},{my-ny*th:.1f} {x1},{y1}Z" fill="{INK}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
def grad(id,cols,x0=160,x1=600):
    st=''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o,c in zip((0,0.14,0.55,0.86,1),cols))
    return f'<linearGradient id="{id}" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{x1}" y2="0">{st}</linearGradient>'
def char(sp):
    e=sp.get('expr','deadpan'); pose=sp.get('pose','hip')
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="740" height="1600" viewBox="0 -120 740 1720">','<defs><filter id="b16" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="16"/></filter><filter id="b8"><feGaussianBlur stdDeviation="8"/></filter>'
       '<filter id="glow" x="-20%" y="-10%" width="140%" height="120%"><feGaussianBlur in="SourceGraphic" stdDeviation="10" result="b"/><feColorMatrix in="b" type="matrix" values="0.5 0 0 0 0.6  0 0.5 0 0 0.56  0 0 0.5 0 0.5  0 0 0 0.5 0" result="bb"/><feMerge><feMergeNode in="bb"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
       f'<clipPath id="head"><path d="{HI}"/></clipPath><clipPath id="torso"><path d="{TOR}"/></clipPath>'+grad('body',sp['body'])+sp.get('defs','')+
       '<radialGradient id="hd" gradientUnits="userSpaceOnUse" cx="420" cy="380" r="330"><stop offset="0.62" stop-color="#FEF9F6"/><stop offset="0.86" stop-color="#F3E9F1"/><stop offset="1" stop-color="#E9DCEC"/></radialGradient></defs>','<g filter="url(#glow)">']
    s.append(f'<path d="M290,1110 C282,1250 266,1400 252,1560 l-44,4" {L} stroke-width="32"/><path d="M442,1110 C464,1200 500,1340 527,1560 l44,4" {L} stroke-width="32"/>')
    if pose=='hip': s.append(f'<path d="M536,612 C554,648 574,690 600,716 C640,742 692,790 709,830 C717,870 662,940 566,1005" {L} stroke-width="38"/>')
    s.append(f'<path d="{TOR}" fill="url(#body)"/><g clip-path="url(#torso)">'+sp['clothes']+'<path d="M150,1000 C260,1090 480,1100 610,1000 L610,1140 L150,1140Z" fill="#000" opacity="0.18" filter="url(#b16)"/><ellipse cx="370" cy="640" rx="220" ry="40" fill="#000" opacity="0.28" filter="url(#b16)"/>'
             f'<path d="M172,760 C160,860 164,980 196,1060" fill="none" stroke="#fff" stroke-width="8" opacity="0.5" filter="url(#b8)"/><path d="M578,926 L581,954" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity="0.85"/></g>')
    s.append(f'<path d="{TOR}" fill="none" stroke="{INK}" stroke-width="13" stroke-linejoin="round"/><path d="M216,1100 C262,1120 480,1124 534,1104" {L} stroke-width="20"/>'+sp.get('over',''))
    if pose=='hip': s.append(f'<circle cx="562" cy="1008" r="30" fill="{INK}"/>')
    elif pose=='hang': s.append(f'<path d="M560,650 C612,730 646,830 650,910 C654,990 632,1050 606,1100" {L} stroke-width="38"/><circle cx="600" cy="1128" r="30" fill="{INK}"/>')
    s.append(f'<ellipse cx="240" cy="682" rx="38" ry="50" fill="{INK}"/><path d="M232,660 C160,716 84,820 78,910 C74,990 92,1056 112,1104" {L} stroke-width="38"/><circle cx="118" cy="1132" r="30" fill="{INK}"/>')
    s.append('<!--H0-->'); s.append(f'<g transform="translate({sp.get("hdx",0)},{sp.get("hdy",0)}) rotate({sp.get("tilt",0)+sp.get("hrot",0)} 360 650) translate(360 420) scale({sp.get("hsc",1)}) translate(-360 -420)">')
    s.append(sp.get('behind','')+f'<path d="{HO}" fill="{INK}"/><path d="{HI}" fill="url(#hd)"/>')
    s.append(f'<g clip-path="url(#head)"><path d="M100,200 L700,200 L700,270 C560,294 260,288 100,270Z" fill="#9A8FB0" opacity="0.4" filter="url(#b8)"/><ellipse cx="340" cy="664" rx="270" ry="96" fill="{sp["bounce"]}" opacity="0.7" filter="url(#b16)"/><ellipse cx="118" cy="430" rx="46" ry="150" fill="#DDD0EA" opacity="0.8" filter="url(#b16)"/>'+sp.get('inhead','')+'</g>')
    s.append(sp.get('hat',''))
    by={'shock':-30,'happy':-14}.get(e,0)
    if sp.get('nobrows'): pass
    elif e in ('sus','smug'): s.append(leaf(256,292,350,296,17,-3)+leaf(389,256,480,246,17,-6))
    else: s.append(leaf(256,284+by,350,280+by,17,-5)+leaf(389,276+by,480,274+by,17,-5))
    if sp.get('blink'):
        s.append(f'<path d="M262,372 q40,14 80,0 M412,366 q42,14 84,0" {L} stroke-width="13"/>'+(f'<circle cx="303" cy="372" r="50" fill="none" stroke="{INK}" stroke-width="11"/><circle cx="455" cy="366" r="52" fill="none" stroke="{INK}" stroke-width="11"/><path d="M353,368 q26,-12 50,0 M253,366 L150,350" {L} stroke-width="10"/>' if sp.get('glasses') else ''))
    elif sp.get('glasses') and e=='shock':
        s.append(f'<circle cx="303" cy="372" r="50" fill="#fff" stroke="{INK}" stroke-width="11"/><circle cx="455" cy="366" r="52" fill="#fff" stroke="{INK}" stroke-width="11"/><path d="M353,368 q26,-12 50,0 M253,366 L150,350" {L} stroke-width="10"/><circle cx="306" cy="376" r="8" fill="{INK}"/><circle cx="459" cy="370" r="8" fill="{INK}"/>')
    elif sp.get('glasses'):
        s.append(f'<circle cx="303" cy="372" r="50" fill="#fff" fill-opacity="0.35" stroke="{INK}" stroke-width="11"/><circle cx="455" cy="366" r="52" fill="#fff" fill-opacity="0.35" stroke="{INK}" stroke-width="11"/><path d="M353,368 q26,-12 50,0 M253,366 L150,350" {L} stroke-width="10"/><circle cx="306" cy="376" r="13" fill="{INK}"/><circle cx="459" cy="370" r="14" fill="{INK}"/>')
    elif e=='shock':
        s.append(f'<circle cx="303" cy="368" r="40" fill="#FFFFFF" stroke="{INK}" stroke-width="12"/><circle cx="455" cy="362" r="42" fill="#FFFFFF" stroke="{INK}" stroke-width="12"/><circle cx="308" cy="372" r="9" fill="{INK}"/><circle cx="460" cy="366" r="9.5" fill="{INK}"/>')
    elif e=='happy':
        s.append(f'<ellipse cx="303" cy="372" rx="22" ry="32" fill="{INK}"/><ellipse cx="455" cy="366" rx="24" ry="34" fill="{INK}"/><circle cx="296" cy="360" r="6" fill="#fff"/><circle cx="447" cy="353" r="6.5" fill="#fff"/>')
    else:
        dy=14 if e in('sus','smug') else 0
        s.append(f'<path d="M283,{349+dy} L327,{349+dy} C330,376 320,401 305,401 C290,401 280,376 283,{349+dy}Z" fill="{INK}"/><path d="M434,344 L476,343 C479,370 469,396 455,396 C441,396 431,370 434,344Z" fill="{INK}"/><path d="M250,{348+dy} L344,{348+dy}" {L} stroke-width="18"/><path d="M396,343 L494,340" {L} stroke-width="18"/>')
    if e=='happy': s.append(f'<path d="M300,452 Q375,470 450,438 Q388,522 300,452Z" fill="{INK}"/>')
    elif e=='shock': s.append(f'<ellipse cx="378" cy="476" rx="20" ry="26" fill="{INK}"/>')
    elif e=='smug': s.append(f'<path d="M316,470 Q380,480 448,452" {L} stroke-width="20"/>')
    elif e=='sus': s.append(f'<path d="M306,466 Q380,452 452,470" fill="none" stroke="#342833" stroke-width="22" stroke-linecap="round"/>')
    else: s.append(f'<path d="M292,461 Q372,440 458,457 Q374,482 292,461Z" fill="#342833" stroke="#342833" stroke-width="8" stroke-linejoin="round"/>')
    s.append(sp.get('face','')+'</g><!--H1-->')
    if pose=='raise': s.append(f'<!--A0--><g transform="rotate({sp.get("armrot",0)} 560 650)"><path d="M560,650 C640,700 716,690 724,610 C728,570 722,530 714,496" {L} stroke-width="38"/>'+sp.get('prop','')+f'<circle cx="712" cy="486" r="30" fill="{INK}"/></g><!--A1-->')
    s.append('</g></svg>'); return '\n'.join(s)
def pockets(c): return ''.join(f'<path d="M{x0},{y0} h106 v96 q0,8 -8,8 h-90 q-8,0 -8,-8Z" fill="#000" fill-opacity="0.12" stroke="{c}" stroke-width="6" stroke-linejoin="round"/><path d="M{x0},{y0+22} h106" stroke="{c}" stroke-width="5"/>' for x0,y0 in ((222,720),(425,724)))
# ---------------- the cast ----------------
net=''.join(f'<path d="M{x},-60 l230,330 M{x+230},-60 l-230,330" stroke="#8E9D5C" stroke-width="5" fill="none"/>' for x in range(-160,700,58))
HELM="M66,250 C60,80 220,6 372,6 C524,6 680,80 668,246 Z"
marine=dict(name='MARINE',expr='deadpan',pose='hang',bounce='#C9D4A8',body=('#9BAA66','#87965A','#75844C','#5A683A','#4C5830'),
 defs=grad('helm',('#7C8C4E','#6E7E44','#5F6E3C','#46532C','#3C4826'),66,668)+f'<clipPath id="hm"><path d="{HELM}"/></clipPath>',
 clothes=''.join(f'<path d="M{x},600 l260,560 M{x+260},600 l-260,560" stroke="#5F6C3C" stroke-width="4" opacity="0.7"/>' for x in range(-40,640,86))+pockets('#4C5830')
   +f'<path d="M120,988 C260,1000 470,996 610,982 L610,1048 C470,1060 260,1062 130,1052Z" fill="#4A3524"/><rect x="344" y="988" width="62" height="64" rx="6" fill="#E0BC55" stroke="{INK}" stroke-width="7"/><path d="M540,610 L190,990" stroke="{INK}" stroke-width="44"/><path d="M540,610 L190,990" stroke="#B58A4E" stroke-width="30"/><path d="M540,610 L190,990" stroke="#6E4E28" stroke-width="3" stroke-dasharray="14 9"/>',
 over=f'<path d="M222,664 C280,620 480,612 566,650 C540,716 280,728 222,664Z" fill="#EADFC6" stroke="{INK}" stroke-width="11" stroke-linejoin="round"/>'+''.join(f'<path d="M{x},658 q5,16 0,30" stroke="#B9A888" stroke-width="5" fill="none" stroke-linecap="round"/>' for x in range(262,540,34)),
 inhead='<path d="M100,220 C104,300 120,350 150,380 C156,330 180,280 220,236Z" fill="#3A2A2E"/>',
 hat=f'<g transform="rotate(-4 370 250)"><path d="{HELM}" fill="url(#helm)"/><g clip-path="url(#hm)">{net}<path d="M560,40 C640,110 660,180 650,250" stroke="#fff" stroke-width="6" opacity="0.35" fill="none"/></g><path d="{HELM}" fill="none" stroke="{INK}" stroke-width="15" stroke-linejoin="round"/><path d="M46,254 C250,276 480,270 690,246" {L} stroke-width="24"/><path d="M640,262 C650,340 640,420 610,480" {L} stroke-width="8"/></g>')
chef=dict(name='CHEF',expr='happy',pose='raise',tilt=-3,bounce='#EDE6F2',body=('#FFFFFF','#FAF7FB','#F0EAF2','#D6CCE0','#C6BAD4'),
 clothes=f'<rect x="100" y="1010" width="560" height="140" fill="#3B3646"/>'+''.join(f'<path d="M{x},1010 v140" stroke="#8A84A0" stroke-width="4"/>' for x in range(170,600,34))+f'<path d="M100,1010 h560" stroke="{INK}" stroke-width="8"/><path d="M430,640 C400,760 400,900 420,1010" fill="none" stroke="#B9AFC9" stroke-width="6"/>'
   +''.join(f'<circle cx="{x}" cy="{y}" r="15" fill="#4A4458" stroke="{INK}" stroke-width="5"/>' for y in (740,830,920) for x in (300,480)),
 over=f'<path d="M286,650 L378,720 L470,646 L452,700 L400,760 L380,720 L352,764 L300,700Z" fill="#E0463C" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>',
 inhead='<path d="M100,220 C104,290 116,330 140,350 C150,310 170,270 200,236Z" fill="#6B3A22"/><path d="M640,220 C640,290 632,320 616,340 C606,300 590,264 560,236Z" fill="#6B3A22"/>',
 hat=f'<path d="M118,150 C30,90 110,-50 236,0 C290,-90 450,-90 500,-4 C630,-50 710,90 620,150 C610,180 130,184 118,150Z" fill="#FFFFFF" stroke="{INK}" stroke-width="15" stroke-linejoin="round"/><path d="M540,20 C620,10 650,90 600,140" fill="none" stroke="#D6CCE0" stroke-width="26" stroke-linecap="round" opacity="0.8"/><path d="M250,10 C240,60 250,110 270,140 M490,6 C500,56 490,110 470,140" stroke="#B9AFC9" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M140,150 L156,250 L598,240 L604,146Z" fill="#F4F0F6" stroke="{INK}" stroke-width="15" stroke-linejoin="round"/><path d="M560,152 l-4,84" stroke="#C6BAD4" stroke-width="22" opacity="0.7"/>',
 face=f'<path d="M300,420 C330,404 360,408 372,424 C388,408 420,404 452,418 C430,436 400,440 374,432 C350,442 320,438 300,420Z" fill="{INK}"/>',
 prop=f'<path d="M708,500 L690,250" stroke="{INK}" stroke-width="22" stroke-linecap="round"/><path d="M708,500 L690,250" stroke="#C9CCD6" stroke-width="10" stroke-linecap="round"/><path d="M630,170 C630,270 750,270 750,170Z" fill="#B9BCC8" stroke="{INK}" stroke-width="13" stroke-linejoin="round"/><ellipse cx="690" cy="170" rx="60" ry="16" fill="#E9843A" stroke="{INK}" stroke-width="10"/>')
sci=dict(name='SCIENTIST',expr='smug',pose='raise',glasses=True,tilt=3,bounce='#DDEBF0',body=('#FFFFFF','#F8F6FA','#EEE8F2','#D2C8DE','#C2B6D2'),
 defs=grad('hairg',('#D9703A','#C85F2E','#B04E26','#8A3A1C','#742E16'),90,650),
 clothes=f'<path d="M300,600 L378,790 L460,600Z" fill="#2FA79A" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/><path d="M290,610 L240,720 L378,800 M470,606 L520,716 L378,800 L378,1120" {L} stroke-width="7"/>'
   +f'<path d="M430,840 h110 v110 h-110Z" fill="#000" fill-opacity="0.06" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/><path d="M452,840 v-34 M480,840 v-40 M508,840 v-30" stroke-width="12" stroke-linecap="round" stroke="#E0463C"/><path d="M480,840 v-40" stroke="#2E9BE6" stroke-width="12" stroke-linecap="round"/><rect x="230" y="850" width="84" height="104" rx="8" fill="#F6E7B8" stroke="{INK}" stroke-width="6"/><circle cx="272" cy="886" r="16" fill="{INK}"/><path d="M246,926 h52 M246,940 h36" stroke="{INK}" stroke-width="5"/><path d="M272,850 L300,700" stroke="#2E9BE6" stroke-width="7"/>'
   +''.join(f'<circle cx="352" cy="{y}" r="9" fill="{INK}"/>' for y in (880,960,1040)),
 behind=f'<circle cx="430" cy="130" r="92" fill="url(#hairg)" stroke="{INK}" stroke-width="15"/><path d="M380,90 C420,60 470,70 490,110" fill="none" stroke="#F0A070" stroke-width="9" stroke-linecap="round" opacity="0.8"/>',
 inhead=f'<path d="M80,400 C70,260 100,200 180,196 L620,196 C660,220 660,300 640,360 C600,300 520,262 420,256 C330,250 250,262 200,290 C150,318 110,360 80,400Z" fill="url(#hairg)"/><path d="M190,240 C300,214 470,214 580,250 M170,270 C240,244 330,236 420,240" fill="none" stroke="#F0A070" stroke-width="7" stroke-linecap="round" opacity="0.75"/><path d="M640,360 C600,300 520,262 420,256 C330,250 250,262 200,290 C150,318 110,360 80,400" {L} stroke-width="14"/>',
 prop=f'<path d="M660,470 L680,330 L680,270 L736,270 L736,330 L780,470 C790,500 650,500 660,470Z" fill="#DFF3FA" fill-opacity="0.75" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/><path d="M672,410 L770,410 L780,470 C790,500 650,500 660,470Z" fill="#59D06A"/><circle cx="700" cy="440" r="8" fill="#DFFFE0"/><circle cx="738" cy="456" r="6" fill="#DFFFE0"/><path d="M670,270 h76" {L} stroke-width="14"/><path d="M660,470 L680,330 L680,270 L736,270 L736,330 L780,470 C790,500 650,500 660,470Z" fill="none" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/>')
HH="M104,246 C96,96 230,34 372,34 C514,34 644,96 636,244 Z"
worker=dict(name='BUILDER',expr='shock',pose='hip',bounce='#FFD8B0',body=('#FFA24A','#F98A2E','#F07A22','#C85C18','#A84C14'),
 defs=grad('hh',('#FFE36A','#FFD53A','#F7C21E','#D99A12','#C08410'),100,640),
 clothes=f'<path d="M300,600 L378,720 L460,600Z" fill="#2E6FD0" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/><path d="M378,720 V990" stroke="{INK}" stroke-width="7"/>'
   +''.join(f'<path d="M{x},600 V990" stroke="{INK}" stroke-width="46"/><path d="M{x},600 V990" stroke="#F4F1C8" stroke-width="34"/><path d="M{x},600 V990" stroke="#C9CCD6" stroke-width="12"/>' for x in (262,496))
   +f'<path d="M120,900 C260,912 470,908 610,894" stroke="{INK}" stroke-width="46" fill="none"/><path d="M120,900 C260,912 470,908 610,894" stroke="#F4F1C8" stroke-width="34" fill="none"/><path d="M120,900 C260,912 470,908 610,894" stroke="#C9CCD6" stroke-width="12" fill="none"/>'
   +f'<rect x="100" y="996" width="560" height="160" fill="#2B5FB8"/><path d="M100,996 h560" stroke="{INK}" stroke-width="8"/><path d="M378,996 v140 M300,1010 q-30,40 -70,40" stroke="#17408C" stroke-width="6" fill="none"/>',
 inhead='<path d="M100,220 C104,300 122,356 156,390 C160,330 186,280 226,236Z" fill="#2A1D1F"/>',
 hat=f'<g transform="rotate(5 370 250)"><path d="{HH}" fill="url(#hh)" stroke="{INK}" stroke-width="15" stroke-linejoin="round"/><path d="M330,38 C330,110 330,180 334,244 L410,244 C414,180 414,110 414,38" fill="#FFF0A0" fill-opacity="0.55" stroke="{INK}" stroke-width="9"/><path d="M560,80 C610,130 624,190 620,236" stroke="#fff" stroke-width="7" opacity="0.5" fill="none" stroke-linecap="round"/><path d="M70,240 C250,214 520,208 700,250 C560,286 280,284 70,240Z" fill="#E0A818" stroke="{INK}" stroke-width="13" stroke-linejoin="round"/></g>')
CAST=[marine,chef,sci,worker]
def rast(s,z=1.0): return Image.open(io.BytesIO(subprocess.run(['rsvg-convert','-z',str(z)],input=s.encode(),capture_output=True,check=True).stdout)).convert('RGBA')
if __name__=='__main__':
    F='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'; f=ImageFont.truetype(F,54); f.set_variation_by_name('ExtraBold')
    S=Image.new('RGB',(3100,1900),(238,232,218)); d=ImageDraw.Draw(S)
    for i,c in enumerate(CAST):
        im=rast(char(c)); im.save(f'{c["name"].lower()}.png'); S.paste(im,(60+i*760,90),im); d.text((60+i*760+370,1810),c['name'],font=f,anchor='mm',fill=(43,31,45))
    S.save('new_cast.png'); S.resize((1550,950)).save('cast_small.jpg',quality=90)

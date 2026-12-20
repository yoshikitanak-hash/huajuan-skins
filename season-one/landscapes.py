"""Draw five original geometric landscapes. Requires Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw
from random import Random
from math import sin,cos,pi
root=Path(__file__).resolve().parent
def circle(x,y,r,c):
    pen.ellipse((x-r,y-r,x+r,y+r),fill=c)
def line(points,c,w=3):
    pen.line(points,fill=c,width=w)
def poly(points,c):
    pen.polygon(points,fill=c)
for key,colors in {
 'tape':'22261D 536243 A6B45E F3F599 323C29',
 'fortress':'10191D 254854 628796 FF7947 162D35',
 'winter':'F4E9D6 E2C5A4 BB8974 A33624 254443',
 'autumn':'F3EFF9 CEC8E4 9396BD D44826 445373',
 'school':'EFEAF1 CEBED2 9688A6 FFE6C5 524766'}.items():
    rng=Random(37)
    bg,far,mid,sun,ink=['#'+c for c in colors.split()]
    canvas=Image.new('RGB',(1920,1080),bg)
    pen=ImageDraw.Draw(canvas)
    circle(1440,420,345,far)
    circle(1440,420,337,bg)
    circle(1440,420,320,far)
    circle(1480,333,155,sun)
    for j,c in enumerate([mid,ink,bg]):
        points=[(x,590+95*j+72*sin(x/126+j*3)+rng.randint(-20,20)) for x in range(0,2001,80)]
        poly(points+[(2000,1080),(0,1080)],c)
    if key in ['fortress','tape']:
        for x,h in [(1110,370),(1650,120)]:
            for z in range(8):
                y=h+z*76
                r=12+z*7
                for s in (-1,1):
                    line([(x+s*r,y),(x+s*(r+7),y+76),(x-s*r,y)],ink,5)
                line([(x-r,y),(x+r,y)],ink)
            for j in range(3):
                y=h+52+j*60
                line([(x-96,y),(x,y-38),(x+96,y),(x-96,y)],ink,6)
                for s in [-1,1]:
                    line([(x+93*s,y),(x+93*s,y+14)],ink,7)
                    start=x+93*s
                    line([(u,y+14-.46*(u-start)+.00027*(u-start)*(u-start+540)) for u in range(start-540,start+1 if x==1110 else 2001,5)],ink,2)
        for i in range(49):
            x=1200+i*10
            line([(x,930),(x,930-(23 if i%6==0 else 8))],sun,3)
    if key=='winter':
        for i in range(17):
            x,y=rng.randint(1040,1790),rng.randint(135,506)
            r=rng.randint(11,36)
            poly([(x-r,y-r*.45),(x,y),(x+r,y-r*.72),(x+3,y+9),(x-4,y+6)],ink)
        for x in [1230,1730]:
            line([(x,390),(x,830)],ink,9)
            poly([(x-38,390),(x,350),(x+38,390),(x+23,470),(x-23,470)],ink)
            poly([(x-26,398),(x+26,398),(x+16,461),(x-16,461)],bg)
            circle(x,345,6,ink)
    if key=='autumn':
        for i in range(24):
            x,y=rng.randint(950,1880),rng.randint(725,960)
            pen.ellipse((x-96,y-10,x+96,y+10),outline=mid,width=2)
        for i in range(74):
            x=rng.randint(1050,1990)
            y=rng.randint(40,265) if i<60 else rng.randint(310,895)
            r=rng.randint(15,56)
            poly([(x+r*(1 if j%2 else .43)*cos(j*pi/7+i),y+r*(1 if j%2 else .43)*sin(j*pi/7+i)) for j in range(14)],rng.choice([sun,'#A83225','#EE8F45']))
    if key=='school':
        for x in range(1000,1920,176):
            line([(x,0),(x,705)],ink,14)
        for y in [125,668,704]:
            line([(1000,y),(1920,y)],ink,14)
        for j in range(8):
            y=722+44*j
            pen.rectangle((1000-58*j,y,1920,y+42),fill=far if j%2 else mid)
            line([(1000-58*j,y),(1920,y)],sun,5)
    # Fade the drawing into the workspace on the left.
    mask=Image.new('L',(1920,1))
    mask.putdata([round(255*max(0,min(1,(x-450)/720))**2) for x in range(1920)])
    canvas=Image.composite(canvas,Image.new('RGB',canvas.size,bg),mask.resize(canvas.size))
    canvas.save(root/'themes'/key/'background.png')
    canvas.thumbnail((480,270))
    canvas.save(root/(key+'.png'))

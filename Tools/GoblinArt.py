from pathlib import Path
from math import sin, cos, pi
from PIL import Image, ImageDraw, ImageFilter

out = Path(__file__).resolve().parents[1] / 'SourceArt/Goblin/T_Goblin.png'
out.parent.mkdir(exist_ok=True)
sheet = Image.new('RGBA', (384, 384))
ink, shade, skin, light = '#251c2c', '#406341', '#83a948', '#c4d869'
leather, rust, gold = '#553233', '#aa5331', '#ffc25e'


def pose(d, f):
    im = Image.new('RGBA', (48, 48))
    pen = ImageDraw.Draw(im)
    s, c = sin(d*pi/4), cos(d*pi/4)
    back = c < -0.1
    step = (0, 0, 1, 0, -1, 0, 0, 0)[f]
    x = 23 + round(s * (5 if f == 7 else -2 if f == 6 else 0))
    y = 16 + (f in (1, 3, 5, 6)) + 2*(f == 7)
    def oval(a, b, w, h, color):
        pen.ellipse((a-w,b-h,a+w,b+h),color,ink)
    def poly(points, color):
        pen.polygon(points,color,ink)
    def line(points, color, width=1):
        pen.line(points,color,width)
    sides = sorted((-1,1), key=lambda k: k*s)
    for k in sides:
        a = 23 + round(k*(5*c+5*s*step))
        b = 42 + round(2*k*(c*step-s)) - 2*(f == (3 if k == 1 else 5))
        line([(23+round(k*4*c),32),(a,b)],ink,7)
        line([(23+round(k*4*c),32),(a,b)],leather,5)
        oval(a+round(s),b,4,2,leather)
        line([(a-2,b-1),(a+1,b-1)],rust)
    def arm(k):
        a = x + round(k*9*c - k*step*s*3)
        b = y+16
        if k == -1:
            if f == 6:
                a, b = x-round(s*9+c*8), y-1
            if f == 7:
                a, b = x+round(s*9-c*4), y+12
            dx, dy = ((round(7*s),4) if f == 7 else (round(-3*s),-9))
            tip = (a+dx,b+dy)
            line([(a,b),tip],ink,5)
            line([(a,b),tip],rust,3)
            oval(*tip,4,5 if f != 7 else 4,leather)
            line([(tip[0]-3,tip[1]),(tip[0]+3,tip[1]-1)],'#a4a4b0',2)
            line([(tip[0]-2,tip[1]-3),(tip[0],tip[1]-3)],gold)
        start = (x+round(k*6*c),y+9)
        line([start,(a,b)],ink,6)
        line([start,(a,b)],shade,4)
        oval(a,b,3,3,skin)
        line([(a-1,b-2),(a+1,b-2)],light)
    arm(sides[0])
    poly([(x-6,y+7),(x+6,y+7),(30,35),(24,38),(16,35)],leather)
    line([(x-4,y+9),(28,34)],rust,3)
    line([(17,32),(29,32)],ink,3)
    oval(23+round(4*s),32,2,1,gold if not back else rust)
    oval(x,y+8,8,3,'#b2332e')
    line([(x-5,y+7),(x+5,y+8)],'#f57737',2)
    for k in sides:
        a=x+round(15*k*c-6*s)
        poly([(x-3,y),(a,y-7),(a-k*3,y+1),(x,y+5)],skin)
        line([(a,y-7),(a-k*3,y-4)],light)
    oval(x,y,9,8,shade)
    oval(x,y-1,8,7,skin)
    line([(x-5,y-6),(x+1,y-7)],light,2)
    for i in range(3):
        a=x-4+i*3
        poly([(a,y-7),(a-2,y-11-i%2*2),(a+4,y-8)],rust)
    if not back:
        n=x+round(s*7)
        oval(n,y+4,5,3,skin)
        line([(n-3,y+4),(n+3,y+4)],ink,2)
        for k in sides:
            if c < 0.1 and k == -1:
                continue
            a=x+round(k*4*c+5*s)
            oval(a,y,2,2,gold)
            line([(a,y),(a,y+1)],ink)
            line([(a-k*2,y),(a+k*2,y-2)],ink,2)
            line([(n+3*k,y+5),(n+3*k,y+3)],'#fff0c8',2)
        line([(n-1,y+2),(n+1,y+2)],light,2)
    arm(sides[1])
    border = Image.new('RGBA', im.size, ink)
    border.putalpha(im.getchannel('A').filter(ImageFilter.MaxFilter(3)))
    border.alpha_composite(im)
    return border


for column in range(8):
    for row in range(8):
        sheet.paste(pose(column,row),(48*column,48*row))
sheet.save(out)

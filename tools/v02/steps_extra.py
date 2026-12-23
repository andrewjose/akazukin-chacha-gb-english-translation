"""The Holy Cup ending picture, "shake shake" x2 and "Rascaaal" -> English, in place."""
from common import *

def vtext(img,s,x0,y0,h,bold=True):
    """text turned 90 degrees clockwise (reads top to bottom) in the 8 px column x0; h = expected length"""
    px,W=ptext.render(s,bold=bold); assert W==h,(s,W)
    for y,row in enumerate(sfx_art.rot_cw(px)):
        for x,v in enumerate(row):
            if v: img[y0+y][x0+x]=3

def shake(p):
    P=Picture(p,0x7E4C)                    # tiles 0D:6920 (record 0B:7E4C), tilemap 0D:6D9E
    old=[r[:] for r in P.img]
    def clear(x0,y0,x1,y1):
        for y in range(y0,y1):
            for x in range(x0,x1): P.img[y][x]=0
    # RASCAAL: tiles D9 (0,17) and DB (1,17) are freed, the stroke tail's B5 moves from (5,15) to (5,16)
    # so column 16 has five tiles, rows 1-5 = 40 px, exactly the width of the bold text
    P.set_cell(0,17,0xFF); P.set_cell(1,17,0xFF); P.set_cell(5,15,0xFF); P.set_cell(5,16,0xB5)
    clear(128,8,136,48)
    vtext(P.img,'Rascaal!',128,8,40)
    # SHAKE: first word was in B3/C0 (3,2)(4,2); the freed tiles extend that column to rows 2-5
    P.set_cell(2,2,0xD9); P.set_cell(5,2,0xDB)
    clear(16,16,24,48)
    vtext(P.img,'Shake!',16,16,32)
    # second word sat over the hair tips: x 24-27, y 36-47 is lettering only (x 29+ is hair)
    clear(24,36,28,48)
    # by hand: the outer strand (x 27, y 29-34) stopped where the lettering began; let it run out in a point
    for y,v in ((35,3),(36,3),(37,3),(38,1)): P.img[y][27]=v
    # nothing but those areas changed
    ok=lambda x,y: 128<=x<136 and y>=8 or 136<=x<144 and y<16 or 120<=x<128 and y>=40 or 16<=x<24 and y>=16 \
        or 24<=x<28 and y>=35
    assert all(P.img[y][x]==old[y][x] or ok(x,y) for y in range(48) for x in range(160))
    P.save('shaking scene')
STEPS=[shake]

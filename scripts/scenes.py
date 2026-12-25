"""Pixel landscapes for project cards, headers and the terminal."""
import random
import math
from generate_assets import box,txt,path,svg,head,R,P,D,W

def trail(x,y,n):
    return ''.join(box(x+11*j,y,7,7,[D,'#980622',R,P][j%4],
        f'class="breathe" style="animation-delay:-{j*126}ms"') for j in range(n))

def emblem(i):
    # Tiny status glyphs, independent of the reported numbers.
    patterns=[
        [8,8,62,65,62,8,8], [38,73,9,9,9,9,9],
        [65,65,34,20,8,8,8], [62,65,73,73,65,73,62],
        [8,8,127,62,28,54,34], [112,127,65,65,65,65,127],
        [4,12,45,63,119,99,62], [127,107,62,28,8,8,62],
        [85,0,117,0,87,0,93]]
    x=227 if i<6 else 143
    return '<g class="breathe">'+''.join(box(x+6*c,43+6*r,5,5,'#a00b28' if r>3 else R)
        for r,mask in enumerate(patterns[i]) for c in range(7) if mask & (64>>c))+'</g>'

def cover(name):
    rng=random.Random(name)
    b=box(0,0,490,108,'#0e0107')+box(0,-32,490,180,'url(#halo)')
    for j in range(52):
        b+=box(rng.randrange(490),rng.randrange(100),2,2,rng.choice([P,R,D]))
    if name=='touchgrass-ai':
        for y in range(-35,36,3):
            w=int(math.sqrt(36**2-y*y))
            b+=box(319-w,51+y,2*w,3 if y<5 else 2,P if y<0 else R)
        for layer,color in enumerate(['#89061e','#450416','#12020b']):
            for x in range(0,490,5):
                h=round(8+layer*4+3*math.sin(x/38+layer)+1.6*math.sin(x/17+layer))
                b+=box(x,h*5,5,110-h*5,color)
        for x in [15,44,63,110,132,383,419,462,481]:
            y=rng.randrange(27,67)
            for k in range(8): b+=box(x-3*k,y+6*k,5+6*k,8,'#060209')
            b+=box(x,y,5,108-y,'#060209')
    elif name=='CP_HUD':
        for side in [-1,1]:
            for j in range(-6,7):
                b+=box(241+side*(76-6*abs(j)),51+j*6,9,6,P)
        for j in range(15):b+=box(263-j*3,10+j*6,10,6,R,'class="breathe"')
        b+=trail(18,51,10)+trail(362,51,10)
    elif name=='AI-model':
        for i in range(81):
            h=round(1+14*math.exp(-((40-i)/21)**2)*abs(math.sin(i*.41)))*3
            b+=box(i*6,54-h,4,2*h,P if i%5==0 else R,f'class="breathe" style="animation-delay:-{i*90}ms"')
    else:
        for i in range(8):b+=box(240-i*15,6+i*4,10+30*i,4,P if i<5 else R)
        b+=box(129,40,232,5,R)+box(121,95,248,6,R)
        for i in range(6):
            x=140+i*39
            b+=box(x,49,16,43,'#a30c28')+box(x,49,5,43,P)
        for x in (53,391):b+=txt(x,75,'$',40,P,'class="breathe"')
    return b+txt(453,30,'↗',22,W)

def grid():
    b= head('projects','gh repo list --pinned',5)
    for i in range(-16,17): b+=path(f'M{500+i*13} 76L{500+i*72} 141','#840525',1)
    for y in [76,79,85,94,106,122,141]:b+=box(0,y,1000,1,'#b8102b')
    return svg(142,'Projects • browse repositories',b+trail(621,32,19))

def orbit():
    b=box(550,-24,440,148,'url(#halo)')
    for i in range(36):b+=box(560+(i*109)%407,10+(i*49)%99,2,2,P,'class="breathe"')
    for y in range(-40,41,4):
        w=int(math.sqrt(42**2-y*y))
        b+=box(786-w,62+y,2*w,4,[R,P,'#ac0928','#5f051c'][int((y+40)/12)%4])
    return b+path('M740 60Q640 113 786 75T835 53',W,2)+box(859,47,6,6,P,'class="cursor"')

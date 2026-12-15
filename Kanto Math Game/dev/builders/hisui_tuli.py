"""Tuli (Hisui, the Ginkgo Guild cart in Jubilife; 12-14): no fan-made sheet found (DeviantArt + our catalog), so hi_woman
(the Apotheosis pack's NPC 04, a Gen 4 townsfolk sheet) recoloured to her Legends: Arceus model: yellow fur hat with blue
earflaps, blonde bob, blue eyes, blue Ginkgo coat with yellow collar and cuffs, white apron with a yellow hem, blue
trousers, grey boots. (Her backpack is left off: she stands at the cart.)

    python -I dev/builders/hisui_tuli.py assets/graphics/dungeon/characters/hisui/hi_woman.png \
        assets/graphics/dungeon/characters/hisui/hi_tuli.png <preview.png>
"""
import sys
from PIL import Image
src,out,prev=sys.argv[1:4]
im=Image.open(src).convert("RGBA"); px=im.load()
A,B,F=(128,96,32),(80,64,48),(48,40,32)
D,E=(248,208,184),(216,152,112)
G,H,I,J,K,L,M=(120,64,64),(232,232,248),(136,64,64),(176,176,208),(216,88,80),(88,48,48),(104,104,144)
HAT={A:(240,192,56),B:(192,136,32),F:(128,88,24)}
HAIR={A:(216,200,136),B:(160,144,88),F:(104,96,56)}
BLUE={K:(72,144,200),I:(48,104,160),L:(32,64,112),G:(32,64,112)}
YEL={K:(248,208,72),I:(216,160,40),L:(160,112,24),G:(160,112,24)}
EYE=(48,88,168)
o=im.copy(); po=o.load()
for cy in range(4):
  for cx in range(4):
    x0,y0=cx*64,cy*64
    ys=[y for y in range(y0,y0+64) for x in range(x0,x0+64) if px[x,y][3]]
    top=min(ys); bot=max(ys)
    for y in range(y0,y0+64):
      for x in range(x0,x0+64):
        p=px[x,y]
        if not p[3]: continue
        c=p[:3]; r=y-top; lx=x-x0
        def nb(col):
            return any(0<=x+dx<x0+64 and y0<=y+dy<y0+64 and px[x+dx,y+dy][:3]==col and px[x+dx,y+dy][3] for dx,dy in ((2,0),(-2,0),(0,2),(0,-2)))
        if c in (A,B,F):
            if c==B and nb(H) and r>14: po[x,y]=EYE+(255,); continue
            if r>=36: po[x,y]=({A:(72,144,200),B:(48,104,160),F:(32,64,112)}[c] if y<bot-4 else (96,96,104))+(255,); continue  # legs: pants
            if r<12: po[x,y]=(HAT[B] if r>=10 else HAT[c])+(255,); continue
            row=[xx for xx in range(x0,x0+64) if px[xx,y][3] and px[xx,y][:3] in (A,B,F)]
            edge=min(abs(x-row[0]),abs(x-row[-1])) if row else 99
            flap=12<=r<=19 and edge<4 and (cy in (0,3) or (cy==1 and x-row[0]>20) or (cy==2 and row[-1]-x>20))
            po[x,y]=({A:(72,144,200),B:(48,104,160),F:(32,64,112)}[c] if flap else HAIR[c])+(255,)
        elif c in (K,I,L,G):
            if r>=44: po[x,y]=(112,104,104,255) if c!=L else (64,60,60,255); continue  # boots
            if (30<=r<=33 and 24<=lx<40 and cy in (0,3)) or (30<=r<=31 and cy in (1,2)): po[x,y]=YEL[c]+(255,)      # fur collar
            elif c==G and r>=36: po[x,y]=YEL[c]+(255,)         # cuffs
            else: po[x,y]=BLUE[c]+(255,)
        elif c==J: po[x,y]=(200,200,212,255)
        elif c==M: po[x,y]=(140,140,156,255)
    # scalloped hem: lowest apron (H/J/M) row of each column -> yellow
    for x in range(x0,x0+64):
        col=[y for y in range(y0,y0+64) if px[x,y][3] and px[x,y][:3] in (H,J,M) and y-top>30]
        if col:
            yb=max(col)
            for yy in (yb,yb-1):
                if px[x,yy][:3] in (H,J,M): po[x,yy]=(232,176,40,255)
o.save(out)
bg=Image.new("RGBA",(1024,1024),(150,190,150,255)); z=o.resize((1024,1024),0); bg.paste(z,(0,0),z); bg.save(prev)

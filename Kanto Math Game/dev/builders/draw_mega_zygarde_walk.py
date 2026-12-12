"""Mega Zygarde's walking sheets, normal and shiny, from its Legends: Z-A model (Jordan 12-12).

  python dev/builders/draw_mega_zygarde_walk.py [out folder]

Blender (model_walks/zygarde_shoot.py) poses the model and shoots each view and step: flat colours, light, parts, depth.
Here each 8 x 8 block becomes one pixel: its colour in 3-4 flat shades, a thin dark line where one part stands in front
of another, one black pixel all round (as the fan-made sheets do). touch(): the cannon's mouth and the eyes, by hand."""
import os, subprocess, sys, tempfile, zipfile
from collections import Counter
import numpy as np
from PIL import Image

HOME = "C:/Users/Dad/Games/Python Games/pokemon-games/"
MODEL = HOME + "sources/shared/za_models/Nintendo Switch - Pokemon Legends_ Z-A - Pokemon (6th Generation) - #718 Mega Zygarde.zip"
BLENDER = HOME + "kanto_handoff/tools/blender/blender.exe"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "../../assets/graphics/dungeon/followers")
C, K = 64, 8                                    # (cell in pixels, the pictures' pixels to one of ours)
S = ""                                          # (the pictures' folder, set in main)
# class: (reference colour in the model's pictures), ramp dark->light normal, shiny
R={"k":((72,64,64),["241f22","3a3438","524a4f","766d71"],["8e8e9e","bcbcca","e2e2ea","ffffff"]),
   "r":((146,18,8),["7a1218","bc1c1c","ea4038","ea4038"],["7a1218","bc1c1c","ea4038","ea4038"]),
   "b":((18,88,164),["143a80","1c62bc","3a92ea","3a92ea"],["143a80","1c62bc","3a92ea","3a92ea"]),
   "g":((132,204,40),["3c7014","66a81e","8ed42c","baf05c"],["3c7014","66a81e","8ed42c","baf05c"]),
   "G":((104,168,32),["3c7014","58981a","78bc26","8ed42c"],["084a3c","0c7058","149878","149878"]),
   "y":((252,244,140),["a89a3c","d8cc60","f4ec90","f4ec90"],["a89a3c","d8cc60","f4ec90","f4ec90"]),
   "w":((244,244,244),["98949c","c8c4cc","f6f6f6","f6f6f6"],["b8a848","e0d070","f4ec90","f4ec90"]),
   "p":((240,205,255),["c078e8","e8bcff","f4dcff","f4dcff"],["a050d8","c078f8","c884ff","c884ff"]),
   "s":((238,110,100),["f07868"]*4,["f07868"]*4),"c":((60,220,255),["4cdcf8"]*4,["4cdcf8"]*4)}
KEY=list(R); REF=np.array([R[k][0] for k in KEY],float)
W8=dict(k=1,r=1.15,b=1.15,g=1.1,G=1,y=1,w=1.1,p=2.2,s=2,c=2)
hx=lambda h:tuple(int(h[i:i+2],16) for i in (0,2,4))
LINE=dict(k=("101010","101010"),g=("24480c","24480c"),G=("24480c","063428"),y=("6c5c1c","6c5c1c"),r=("480a10","480a10"),b=("0c2450","0c2450"))
def load(v,k,m="RGB"): return np.array(Image.open(f"{S}{v}_{k}.png").convert(m) if m!="D" else Image.open(f"{S}{v}_{k}.png"))
def cell(v):
    a=load(v,"alb","RGBA").astype(float); al=a[...,3]>127; cl=((a[...,None,:3]-REF)**2).sum(-1).argmin(-1)
    li=load(v,"light")[...,0].astype(float); pt=load(v,"part"); pt=(pt[...,0]>180)*1+(pt[...,1]>180)*2+(pt[...,2]>180)*4
    d=np.array(Image.open(f"{S}{v}_depth.png")); d=(d[...,0] if d.ndim==3 else d).astype(float)
    if d.max()<300: d*=257
    d=d/65535*20
    g={}; 
    for y in range(C):
        for x in range(C):
            sl=np.s_[y*K:y*K+K,x*K:x*K+K]; m=al[sl]
            if m.mean()<.42: continue
            dd=d[sl][m]; near=dd<dd.min()+.9           # the nearest part wins the pixel
            if near.mean()<.35: near=~near
            cc=Counter()
            for k,n in Counter(cl[sl][m][near]).items(): cc[KEY[k]]+=n*W8[KEY[k]]
            g[x,y]=[cc.most_common(1)[0][0],li[sl][m][near].mean(),dd[near].mean(),Counter(pt[sl][m][near]).most_common(1)[0][0]]
    # no single stray pixels
    for p in [p for p in g if sum((p[0]+i,p[1]+j) in g for i,j in ((1,0),(-1,0),(0,1),(0,-1)))<=1 and g[p][3]!=2]: del g[p]
    out={}
    for (x,y),(k,l,z,q) in g.items():
        lv=0 if l<96 else 1 if l<158 else 2 if l<216 else 3
        if k=="k" and q not in (1,5): lv=min(2,max(0,lv))
        line=False
        for i,j in ((1,0),(-1,0),(0,1),(0,-1)) if not (q==2 and (x<24 or x>40)) else ():
            o=g.get((x+i,y+j)); b=g.get((x-i,y-j))
            if o and z-o[2]-(abs(b[2]-z) if b else 0)>(.2 if q in (1,5) and q==o[3] else .04 if {q,o[3]}=={1,5} else .34) and k not in "psc": line=True
        rim=any((x+i,y+j) not in g for i,j in ((1,0),(-1,0),(0,1),(0,-1)))      # (the outline is there already: one pixel, as in the fan sheets)
        out[x,y]=(k,"L") if line and not rim else (k,max(0,lv-1) if line else lv)
    return out
MUZZLE="""
.......#p
.....##pp
...##ppp3
..#b33333
.#bp33333
.#b3p3333
#bb3pp333
#3333pp33
#33333pp3
#222222pp
#222222pp
#22222pp2
#b222pp22
.#b2pp222
.#b2p2222
..#b22222
...##2222
.....##pp
.......#p""".strip("\n").split("\n")
MY=7
def touch(o,v):
    """By hand: the cannon's mouth and the eyes (front)."""
    o=dict(o)
    if v in ("left","right"):
        m=(lambda x:x) if v=="left" else (lambda x:C-1-x)
        y,x=max((y,-m(x)) for (x,y),(k,l) in o.items() if k=="y" and 28<y<39 and m(x)<30 and l!="L"); x=-x
        o[m(x),y+1]=("w",2); o[m(x+1),y+1]=("k","L"); o[m(x-1),y+1]=("k","L")
        for (a,b),(k,l) in list(o.items()):
            if m(a)>41 and b>38 and k in "kG" and l!="L": o[a,b]=(k,max(1,l)+(k=="G" and l<2))
    if v!="front": return o
    for p in ((22,21),(22,22),(41,21),(41,22),(22,20),(41,20)):
        if o.get(p,("k",0))[0] in "rb": o[p]=("k",0)
    for y,r in enumerate(MUZZLE):
        for x,ch in enumerate(r+r[::-1]):
            if ch!=".": o[23+x,MY+y]=("k","L") if ch=="#" else ("k",int(ch)-1) if ch in "23" else ("r" if ch=="b" and x>8 else ch,2)
    for x,c in zip(range(29,35),(("k","L"),("w",2),("k","L"),("k","L"),("w",2),("k","L"))): o[x,MY+27]=c
    return o
def paint(o,sh):
    im=Image.new("RGBA",(C,C)); px=im.load()
    for (x,y),(k,l) in o.items():
        c=LINE.get(k,("101010","101010"))[sh] if l=="L" else R[k][1+sh][l]
        px[x,y]=(*hx(c),255)
    for (x,y) in o:
        for i,j in ((1,0),(-1,0),(0,1),(0,-1)):
            if (x+i,y+j) not in o and 0<=x+i<C and 0<=y+j<C: px[x+i,y+j]=(16,16,16,255)
    return im
def sheets():
    r=[]
    cells={(v,s):cell(f"{v}{s}") for v in ("front","left","right","back") for s in range(3)}
    for sh in (0,1):
        w=Image.new("RGBA",(C*4,C*4))
        for j,v in enumerate(("front","left","right","back")):
            for i,s in enumerate((0,1,0,2)):
                im=paint(touch(cells[v,s],v),sh); w.paste(im,(i*C,j*C-(1 if i%2 else 0)),im)
        r.append(w.resize((C*8,C*8),0))
    return r
if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else OUT
    with tempfile.TemporaryDirectory() as tmp:
        zipfile.ZipFile(MODEL).extractall(tmp + "/model")
        os.mkdir(tmp + "/shots")
        subprocess.run([BLENDER, "-b", "--factory-startup", "-P", HERE + "/model_walks/zygarde_shoot.py", "--",
                        tmp + "/model", tmp + "/shots"], check=True, stdout=subprocess.DEVNULL)
        S = tmp + "/shots/"
        normal, shiny = sheets()
    os.makedirs(out + "/shiny", exist_ok=True)
    normal.save(out + "/718_mega.png")
    shiny.save(out + "/shiny/718_mega.png")
    print("718: normal and shiny")

"""Test a painted Town Map before it goes in the game: names and points at the size the game shows them.
    python dev/builders/painted_look.py <folder for the pictures> <art 1024 wide> <picture with names .png> <region>
Prints name overlaps, towns whose name sits nearer another town, points too close to tell apart (under 13 pixels), points in open
sea, and landmarks hanging off the shore: every one of them should be 0 or []. look.png shows the names left, the points right."""
import os,sys,json,types,math
os.environ.update(SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy'); sys.path[:0]=['.','dev/builders']
import pygame; pygame.init(); pygame.display.set_mode((1280,720))
from src.states import map_names as mn; import painted_map as pm; from PIL import Image
S=sys.argv[1]; art=Image.open(sys.argv[2]); pm.use(sys.argv[4]); im=pm.paint(art,names=False); im.save(S+'/bare.png'); R=pm.R
class F(dict):
    def get(self,k,d=None): return True
g=types.SimpleNamespace(assets=types.SimpleNamespace(assets_dir='assets',fonts={}),story_manager=types.SimpleNamespace(story_flags=F(),current_area_key=""))
e={"file":sys.argv[4],"labels":pm.labels(),"points":{k:pm.P(*v) for k,v in R.POINTS.items()}}
if getattr(R,"NAME_SIZE",None): e["name_size"]=R.NAME_SIZE
if getattr(R,"CLEAR",False): e["pictures"]=pm.pictures()
k=min(1240/pm.W,516/pm.H); rect=pygame.Rect(4,4,int(pm.W*k),int(pm.H*k))
out=pygame.Surface((1600,530)); pic=pygame.transform.smoothscale(pygame.image.load(S+'/bare.png'),rect.size)
for i in (0,1):
    r=rect.move(800*i,0); out.blit(pic,r); 
    if i==0: mn.draw(g,out,e,r,k)
    else:
        for x,y in e['points'].values(): pygame.draw.rect(out,(255,255,255),pygame.Rect(r.x+x*k-7,r.y+y*k-7,14,14),3,border_radius=3)
said=mn.place(g,e,rect,k); b=[r.inflate(-8,-10) for _,r in said]
print('name overlaps',sum(b[i].colliderect(b[j]) for i in range(len(b)) for j in range(i)))
tn=[l for l in e['labels'] if l[3] in ('city','town')]; at={l[0]:mn.home(l,rect,k) for l in tn}
print('lost towns',[n for n in at if min(at,key=lambda o: mn.far(mn.NAMED[n],at[o]))!=n])
pts=list(e['points'].items()); print('close points',[(a,c,round(math.dist(p,q)*k,1)) for i,(a,p) in enumerate(pts) for c,q in pts[:i] if math.dist(p,q)*k<13])
land,_,_=pm.masks(art); lanes=[pm.P(x0+(x1-x0)*t/300,y0+(y1-y0)*t/300) for rt in R.SEA_ROUTES for (x0,y0),(x1,y1) in zip(rt,rt[1:]) for t in range(301)]
print('points in open sea',[a for a,(x,y) in pts if not land[int(y),int(x)] and (min(math.dist((x,y),q) for q in lanes) if lanes else 99)>10])
f=[(kd,x,y) for kd,x,y in R.LANDMARKS if kd not in ("whirl", "mt_battle") for dx in (-20,20) if not land[int(pm.P(x,y)[1])-3,int(pm.P(x,y)[0])+dx]]; print('landmark foot off land',f)
print('land share',round(float(land.mean()),3)); pygame.image.save(out,S+'/look.png')
r=pygame.Rect(0,0,1440,int(pm.H*1440/pm.W)); big=pygame.transform.smoothscale(pygame.image.load(S+'/bare.png'),r.size)
mn.draw(g,big,e,r,1440/pm.W,1.45); pygame.image.save(big,sys.argv[3])

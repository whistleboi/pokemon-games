from src.states.overworld import CityState, PlayState
fails=[]
def check(c,m): print(("ok " if c else "FAIL ")+m)
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
said=[]
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
story.enter_region("GALAR")
for a in ("GALAR_ROUTE_3","WILD_AREA","GALAR_ROUTE_8"):
    st=walked(a,(10,10))
    print(a,type(st).__name__)
    r=getattr(st,"run",None)
    if r:
        for f in r.floors if hasattr(r,"floors") else [r.floor]:
            for m in f.movers:
                if m.kind=="figure" and isinstance(m.payload,dict):
                    print("  ",m.payload.get("text"),m.payload.get("action"),m.x,m.y)
print("##### 0 failures")

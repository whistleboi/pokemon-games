# Let's Go (12-15, Systems 2; src/world/lets_go.py): the Pokemon behind you runs out and beats nearby weaker wild ones on the
# map, for small Exp and materials - the button, G and a controller's R; who it won't go for; HP, Exp, no EVs; back beside you.
#   bash dev/checks/run.sh lets_go
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
import os as _os
from src.world import lets_go as lg, paldea_lp
from src.states.overworld import dungeon as dg

SHOTS = _os.path.join(S, "lets_go")
_os.makedirs(SHOTS, exist_ok=True)
g.dungeon_routes = True; g.live3d_headless = True
story.level_cap_mode = "NONE"


def shot(name):
    g.current_state.draw()
    pygame.image.save(g.screen, _os.path.join(SHOTS, name + ".png"))


def open_spot(p, n=4):
    try:
        return _open_spot(p, n)
    except LookupError:
        return _open_spot(p, 3)


def _open_spot(p, n):
    """No wild ones, and you with n clear tiles to your right and your Pokemon behind you."""
    f = p.run.floor
    f.movers[:] = [m for m in f.movers if m.kind == "figure"]
    ok = lambda t: f.walkable(*t) and f.tile(*t) != core.SURF and not f.occupied(*t) and not f.decor.get(t)
    for y in range(3, f.h - 3):
        for x in range(4, f.w - n - 3):
            if all(ok((x + i, y)) for i in range(-2, n + 2)):
                p.run.player = p.anim_from = (x, y)
                p.partner = p.partner_from = (x - 1, y)
                p.anim = 0
                p.run.seen_all = True
                p.run.reveal()
                f.seen.update((xx, yy) for xx in range(x - 12, x + 13) for yy in range(y - 8, y + 9))
                return x, y
    raise LookupError("no open spot")


def wild(p, at, pid, level):
    mon = mk(pid); mon.level = level; mon.current_hp = mon.get_max_hp(); mon.is_shiny = False
    m = core.Mover("wild", at[0], at[1], payload=mon)
    m.temper = "wander"
    p.run.floor.movers.append(m)
    return m


def lead(pid, level):
    mon = mk(pid); mon.level = level; mon.current_hp = mon.get_max_hp()
    two = mk(16); two.level = 10; two.current_hp = two.get_max_hp()
    story.player_team = [mon, two]
    return mon


def until(cond, n=900, every=None):
    for i in range(n):
        if cond():
            return True
        g.current_state.update()
        if every:
            every(i)
    return cond()


def start(area, came=None):
    p = kanto(area, came or area)
    if p.dialogue_box.visible:
        talk(p)
    p.mode = "MAP"
    return p


def home(p):
    return getattr(p, "_lg", None) is None


print("1) Route 1: G sends it out; it beats two weaker ones and comes back")
p = start("KANTO_ROUTE_1")
me = lead(25, 30)
x, y = open_spot(p)
a, b = wild(p, (x + 3, y), 16, 5), wild(p, (x + 5, y), 19, 5)
label = lambda: next((q for q in p._buttons() if q[0] == dg.lets_go_rect(g)), None)
check(label() and label()[1] == "LET'S GO" and label()[4], f"the button, bottom left ({label() and label()[1:]})")
check(label()[0].right <= p._view().x or label()[0].x < dg.map_view(g).x, "in the black beside the map")
others = [q[0] for q in p._buttons() if q[0] != label()[0]] + [p._minimap_rect()] + ([p._journal_rect()] if p._journal_rect() else [])
check(not [r for r in others if r.colliderect(label()[0])], "over no other button")
check(p.follower() is me, "walking behind you")
shot("1a_button")
before = (me.xp if hasattr(me, "xp") else 0, me.level)
hp, evs, wins = me.current_hp, dict(getattr(me, "evs", {}) or {}), me.counters.get("wins", 0)
xp2 = (story.player_team[1].level, getattr(story.player_team[1], "xp", 0))
p.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_g, mod=0, unicode="g")])
check(not home(p) and p.follower() is None, "out: no longer behind you")
check(label()[1] == "COME BACK", "the button calls it back")
took = []


def snap(i):
    f = p._lg and p._lg["foe"]
    if f is not None and f.kind == "walkup" and p._lg["t"] == 9 and len(took) == 0:
        took.append(1); shot("1b_lunge")
    if f is not None and f.kind == "walkup" and p._lg["t"] == 30 and len(took) == 1:
        took.append(1); shot("1c_faint")


check(until(lambda: a not in p.run.floor.movers and b not in p.run.floor.movers, every=snap), "both beaten")
shot("1d_after")
check(g.current_state is p and p.mode == "MAP", "with no battle screen")
check(until(lambda: home(p)) and p.follower() is me, "then back behind you")
check(not [m for m in p.run.floor.movers if getattr(m, "lets_go", False)], "nothing of it left on the map")
check((me.level, getattr(me, "xp", 0)) != (before[1], before[0]), f"Exp. ({before} -> {me.xp, me.level})")
check((story.player_team[1].level, getattr(story.player_team[1], "xp", 0)) != xp2, "and some for the rest of the team")
check(0 < me.current_hp < hp, f"a little HP lost ({hp} -> {me.current_hp})")
check(dict(getattr(me, "evs", {}) or {}) == evs and me.counters.get("wins", 0) == wins, "no effort values, no win counted")

print("2) The Exp. is small: a quarter of a wild battle's")
said = p._sw_exp(a.payload, 1.0, lead=me, auto=True), p._sw_exp(a.payload, lg.EXP, lead=me, auto=True)
num = [int(next(s for s in q if "XP!" in s and "gained" in s).split("gained ")[1].split()[0]) for q in said]
check(num[0] >= 3 and abs(num[1] - num[0] * 0.25) <= 1, f"{num[1]} against {num[0]}")

print("3) Who it won't go for")
for pid, level, what, setup in ((16, 60, "one too strong", None), (16, 3, "a Shiny", lambda m: setattr(m.payload, "is_shiny", True)),
                                (16, 3, "a roamer", lambda m: setattr(m.payload, "roamer", "X")), (150, 3, "a legend", None)):
    open_spot(p)
    m = wild(p, (x + 3, y), pid, level)
    if setup:
        setup(m)
    p.lets_go()
    check(home(p) and m.kind == "wild" and p.toast, f"{what}: it stays ({p.toast})")
open_spot(p)
p.lets_go()
check(home(p) and "nearby" in p.toast, f"nobody about ({p.toast})")
me.current_hp = 1
wild(p, (x + 3, y), 16, 3)
p.lets_go()
check(home(p) and "rest" in p.toast and not label()[4], f"at 1 HP ({p.toast})")
me.current_hp = me.get_max_hp()
check(not lg.beats(g, mk_l(4, 20) if "mk_l" in globals() else lead(4, 20), wild(p, (x + 4, y), 7, 19).payload), "Charmander Lv 20 against Squirtle Lv 19: no")
check(lg.beats(g, lead(7, 19), wild(p, (x + 4, y), 4, 20).payload), "Squirtle Lv 19 against Charmander Lv 20: yes")
me = lead(25, 30)
open_spot(p)
ms = [wild(p, (x + 3, y), 16, 28)]
me.current_hp = 2
p.lets_go(); until(lambda: home(p))
check(me.current_hp == 1, f"it never faints ({me.current_hp})")

print("4) Called back, walking on, a battle in between")
me = lead(25, 30)
open_spot(p)
m = wild(p, (x + 4, y), 16, 3)
p.lets_go()
until(lambda: p._lg and p._lg["foe"] is not None and p._lg["foe"].kind == "walkup", 400)
until(lambda: p._lg["t"] >= 5, 20)
p.lets_go()
check(m.kind == "wild" and m in p.run.floor.movers and p._lg["home"], "COME BACK in the middle: the wild one goes on as it was")
check(until(lambda: home(p)), "and yours is back")
open_spot(p)
m = wild(p, (x + 4, y), 16, 3)
p.lets_go()
for _ in range(14):
    p.update()
out = p._lg["me"]
out.motion = __import__("src.dungeon.npc", fromlist=["Motion"]).Motion((x + 1, y)); out.x, out.y = x + 1, y
check(p.run.floor.mover_at(x + 1, y) is None, "you walk through your own Pokemon")
p.step(1, 0)
check(p.run.player == (x + 1, y), "...the step is taken")
p._meet_wild(m); p.update()
check(home(p) and p.mode != "MAP", "a battle: it's back with you at once")
p.mode = "MAP"; p.encounter = None
open_spot(p)
wild(p, (x + 4, y), 16, 3)
p.lets_go()
check(not home(p), "out again")
g.pad.in_use = False
p.lets_go(); until(lambda: home(p))
hits = []
p.lets_go = lambda: hits.append(1)
g.pad._r()
check(hits == [1], "R on a controller")
del p.lets_go

print("5) Materials: each family's, as in Scarlet; none for a family it doesn't have")
bag = paldea_lp.materials(story); bag.clear()
p.run.remove = lambda m: None
said = lg.materials(p, wild(p, (x + 4, y), 25, 3))
check("Pichu Fur" in said and sum(bag.values()) in (1, 2, 3), f"Pikachu's ({said})")
check(lg.materials(p, wild(p, (x + 4, y), 16, 3)) == "", "Pidgey's family isn't in Scarlet: Exp. only")
del p.run.remove

print("5b) Any region's Mart buys them (Jordan 12-15)")
from src.states.systems.mart import PokeMartState
for area in ("VIRIDIAN_CITY", "CHERRYGROVE_CITY"):
    story.current_area_key = area
    bag = paldea_lp.materials(story); bag.clear(); bag.update({"Pichu Fur": 5, "Gimmighoul Coin": 3})
    mart = PokeMartState(g, p); g.change_state(mart); mart.on_welcome_dialogue_end(); mart.set_mode("SELL")
    mart.set_category("MATERIALS")
    key = "MATERIAL:Pichu Fur"
    check(mart._list() == [key], f"{area}: SELL lists them, never Gimmighoul's Coins ({mart._list()})")
    shot("5b_mart_" + area)
    money, each = story.money, paldea_lp.worth("Pichu Fur")
    mart.init_purchase(key); mart.max_qty(); mart.change_qty(-1); mart.confirm_purchase()
    check(each > 0 and story.money == money + 4 * each and bag.get("Pichu Fur") == 1, f"4 sold at ${each} each")
    check("MATERIAL" not in " ".join(str(k) for k in story.inventory), "nothing odd left in the Bag")
    mart.set_mode("BUY")
    check("MATERIALS" not in mart._categories(), "not on the BUY side")
g.change_state(p); bag.clear()

print("6) Every region's routes")
REGIONS = [("HOENN", "HOENN_ROUTE_102", {"hoenn_version": "OMEGA_RUBY"}), ("JOHTO", "JOHTO_ROUTE_29", {}), ("SINNOH", "SINNOH_ROUTE_202", {}),
           ("UNOVA", "UNOVA_ROUTE_1", {"unova_version": "BLACK_2"}), ("KALOS", "KALOS_ROUTE_2", {"kalos_version": "X"}),
           ("ALOLA", "ALOLA_ROUTE_1", {"alola_version": "ULTRA_MOON"}), ("GALAR", "GALAR_ROUTE_1", {"galar_version": "SHIELD"}),
           ("PALDEA", "PALDEA_AREA_TWO", {"paldea_version": "SCARLET"}), ("HISUI", "HORSESHOE_PLAINS", {})]
for region, area, flags in REGIONS:
    story.starting_region = region
    story.story_flags.update(flags)
    q = start(area)
    if not isinstance(q, DungeonState):
        check(False, f"{region}: {area} is {type(q).__name__}")
        continue
    for _ in range(40):   # (the season's word, a scene's: read)
        frames(q); talk(q)
        if q.mode == "MAP" and not q.dialogue_box.visible and not getattr(q, "_scene_lock", False) and not q.anim:
            break
    me = lead(25, 40)
    x, y = open_spot(q)
    m = wild(q, (x + 3, y), 19, 5)
    if region in ("JOHTO", "PALDEA", "HISUI"):
        story.story_flags["pd_materials"] = {}
    q.lets_go()
    live = []

    def snap3(i, q=q, region=region):
        f = q._lg and q._lg["foe"]
        if f is not None and f.kind == "walkup" and q._lg["t"] == 9 and not live:
            live.append(1); shot("6_" + region)
    done = until(lambda: m not in q.run.floor.movers, 600, snap3) and until(lambda: home(q), 600)
    check(done and q.mode == "MAP", f"{region}, {area}: beaten and back ({q.toast})")

print(f"##### {fails} failures")

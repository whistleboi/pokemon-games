# Hisui canon gaps (12-14, kanto_handoff/ROADMAP_HISUI.md "Canon gaps: batch plan"): Tip A - G1 (lost satchels, Vessa's
# prizes, Adaman's Sticky Glob materials), G3 (Grit: EVs, drops, Zisu's exchange and tutor) and the morning / late-night
# field music. Tip B part 1 - G2 (mass outbreaks, timed distortions). Tip C - G4 (crafting: recipes, materials, drops,
# benches, Anvin, Tuli) and G6 (Braviary's glide). Tip B part 2 - G7 (the Noble dodge and stun). Tip D - G5 (ancient balls, sneaking up). Tip E - G8 (battle styles, mastery). Tip F - G9 (Tenacity chained, Reverie wishes). Tip G - G10a (spawners). Tip H - G10b (temperaments, blacking out). Tip I - G11 (research tasks). Tip J - G11b (field actions).
# Glue after harness_head.py:  bash dev/checks/run.sh hisui_gaps
import json
import os
import random

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
said = []
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
flags = story.story_flags
from src.pokemon import items as IL
from src.world import hisui_collect as HC, hisui_grit as HG, hisui_village as HV


def opts(m):
    return [c for o in m.get("people", []) for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


def every(pred):
    out = []
    for k, m in _tm.items():
        if isinstance(m, dict):
            for mm in [m] + list((m.get("rooms") or {}).values()):
                out += [(k, c) for c in opts(mm) if isinstance(c.get("event"), dict) and pred(c["event"])]
    return out


class _St:
    game = g


for _f in ("received_starter_hisui", "beat_hisui_champion"):
    flags[_f] = True
story.badges["HISUI"] = ["STAR_%d" % i for i in range(1, 11)]

print("1) Grit raises effort levels")
mon = next(p for p in story.player_team if p)
_evs0 = dict(getattr(mon, "evs", {}) or {})   # (put back at the end of the section)
mon.evs = {k: 0 for k in IL.STAT_ORDER}
ok, line = IL.use_grit(mon, "GRIT_DUST", "ATTACK")
check(ok and mon.evs["ATTACK"] == 25 and IL.effort_level(mon, "ATTACK") == 1, f"Grit Dust: Attack's effort level 0 -> 1 ({line})")
check(not IL.use_grit(mon, "GRIT_PEBBLE", "SPEED")[0], "Grit Pebble needs effort level 6-8 (Speed is 0)")
mon.evs["SPEED"] = 225
ok, _l = IL.use_grit(mon, "GRIT_ROCK", "SPEED")
check(ok and mon.evs["SPEED"] == 252 and IL.effort_level(mon, "SPEED") == 10, "Grit Rock: level 9 -> 10 (252 EVs)")
mon.evs = {"HP": 252, "ATTACK": 252, "DEFENSE": 6, "SPATK": 0, "SPDEF": 0, "SPEED": 0}
check(not IL.use_grit(mon, "GRIT_DUST", "SPDEF")[0], "never past 510 EVs in all")
mon.evs = _evs0
check(all(os.path.exists("assets/graphics/sprites/items/%s.png" % k.lower().replace("_", "-"))
          for k in list(IL.GRIT) + ["LOST_SATCHEL", "SEED_OF_MASTERY", "SPOILED_APRICORN", "BALL_OF_MUD", "CASTER_FERN"]),
      "the new items' pictures: PLA's own icons")

print("2) Grit from wild battles, by the file's drop tiers")
check(len(HG.TIERS) == 7 and HG.TIERS[0] == (("GRIT_DUST", 15),) and dict(HG.TIERS[6])["GRIT_ROCK"] == 30,
      "poke_drop_item_battle.bin's seven tiers as the file has them")


class _P:
    def __init__(self, level, alpha=False):
        self.level, self.alpha, self.current_hp = level, alpha, 0


check(HG.tier(_P(5)) == 0 and HG.tier(_P(35)) == 3 and HG.tier(_P(35, True)) == 5 and HG.tier(_P(90)) == 6,
      "a tier every 10 levels, an alpha two up")
rng = random.Random(1)
got = [HG.roll(_P(70), rng) for _ in range(400)]
check(all(g_.get("GRIT_DUST") for g_ in got) and 80 < sum(1 for g_ in got if g_.get("GRIT_ROCK")) < 160,
      "the top tier: Dust every time, a Rock about 30% of the time")
wild = [k for k, a in g.loader.area_data.get("STORY_PROGRESSION", {}).items()
        if a.get("region") == "HISUI" and a.get("area_type") == "wild_route"]
check(wild and all(g.loader.area_data["STORY_PROGRESSION"][k].get("wild_world") == "hisui_grit" for k in wild),
      f"every Hisui wild area hooks the drops ({len(wild)})")
d0 = story.inventory.get("GRIT_DUST", 0)


class _B:
    game = g
    trainer_class = None
    catch_phase = None
    opponent_team = [_P(80)]
    opponent_pokemon = None


_got = HG.battle_over(_B())
check(story.inventory.get("GRIT_DUST", 0) == d0 + 1 and _got.startswith("Found Grit Dust"), f"a beaten wild Pokemon's Grit, into the Bag ({_got})")
b2 = _B()
b2.catch_phase = "CAUGHT"
check(HG.battle_over(b2) == "", "a caught one leaves none")

print("3) Zisu: the exchange and her tutor")
zisu = [c for k, c in every(lambda e: e.get("world") == "hisui_grit" and e.get("zisu"))]
check(len(zisu) == 1 and "hi_zisu_lesson" in zisu[0]["condition"], "Zisu's services at the Training Grounds, after her lesson")
check(len(HG.TUTOR) == 61 and HG.TUTOR[0] == ("FALSE-SWIPE", 200) and HG.TUTOR[-1] == ("VOLT-TACKLE", 3000),
      "wazashop_table.bin's 61 moves and prices")
from src.world import hisui_story
_r = hisui_story.rank
hisui_story.rank = lambda s: 1
n1 = len(HG.tutor_moves(story))
hisui_story.rank = lambda s: 6
n6 = len(HG.tutor_moves(story))
hisui_story.rank = _r
check((n1, n6) == (20, 61), f"rank gates: 20 moves at the 1st star, all 61 at the 6th ({n1}, {n6})")
known = set(json.load(open("assets/data/moves.json", encoding="utf-8")) if os.path.exists("assets/data/moves.json") else [])
check(not known or all(m in known for m, _p in HG.TUTOR), f"every tutor move is a move the game knows {[m for m, _p in HG.TUTOR if known and m not in known][:5]}")

print("4) Vessa's prizes, Adaman's materials, the requests' Grit")
check(HC.PRIZES[0] == (5, {"OVAL_STONE": 1}) and HC.PRIZES[-1] == (100, {"GRIT_ROCK": 3}) and len(HC.PRIZES) == 11,
      "Vessa's eleven thank-yous, PLA's")
for k in [k for k in flags if k.startswith(("hi_wisp", "hi_vessa"))]:
    del flags[k]
flags["hi_odd_keystone"] = True
for n in range(1, 101):
    flags["hi_wisp_%d" % n] = True
r0 = story.inventory.get("GRIT_ROCK", 0)
heard = []
HC.event(_St(), {"world": "hisui_collect", "vessa": True}, [], heard.append)
check(flags.get("hi_vessa_prizes") == 11 and story.inventory.get("GRIT_ROCK", 0) == r0 + 3, "100 wisps: every prize, 3 Grit Rocks last")
mat = every(lambda e: (e.get("gift_item") or {}).get("SPOILED_APRICORN"))
check(len(mat) == 1 and mat[0][1]["event"]["gift_item"] == {"SPOILED_APRICORN": 3, "BALL_OF_MUD": 3, "CASTER_FERN": 3},
      "Adaman's Sticky Glob materials are real items")
rock = every(lambda e: (e.get("gift_item") or {}).get("GRIT_ROCK"))
check(len(rock) >= 1, f"Medi's Grit Rock (request 92) ({len(rock)})")

print("5) Lost satchels and the Trading Post")
sat = every(lambda e: e.get("satchel"))
check(len(sat) == 130 and len({k for k, _c in sat}) == 65, f"two lost satchels on each field map ({len(sat)})")
fig = json.load(open("assets/data/dungeon_sprites.json", encoding="utf-8"))["figures"]
check(all(fig.get(k + ":Lost Satchel") == {"item": "LOST_SATCHEL"} for k, _c in sat), "drawn as PLA's Lost Satchel")
sid = sat[0][1]["event"]["satchel"]
flags.pop("hi_satchel_" + sid, None)
m0 = HV.points(story)
HV.event(_St(), {"world": "hisui_village", "satchel": sid}, [], heard.append)
check(HV.points(story) == m0 + HV.SATCHEL_MP and not HV.condition(story, "satchel:" + sid), "taken back: Merit Points, gone for the day")
check(dict(HV.SHELF)["RARE_CANDY"] == 1000 and dict(HV.SHELF)["LINKING_CORD"] == 1000 and len(HV.SHELF) == 23,
      "the Trading Post's shelf: PLA's items and prices")

print("6) Morning and late-night field music")
mu = json.load(open("assets/audio/music/hisui/music.json", encoding="utf-8"))["areas"]
fl = [v for v in mu.values() if isinstance(v, dict)]
check(fl and all(v.get("MORNING") == "ha_fi_cmn_morning" and v.get("LATE_NIGHT") == "ha_fi_cmn_night_late" for v in fl)
      and all(os.path.exists("assets/audio/music/hisui/%s.ogg" % t) for t in ("ha_fi_cmn_morning", "ha_fi_cmn_night_late")),
      f"every field area: PLA's morning and late-night pieces ({len(fl)})")
from src.world import game_clock
check(game_clock.music_pick(fl[0], t=5) == "ha_fi_cmn_morning" and game_clock.music_pick(fl[0], t=2) == "ha_fi_cmn_night_late"
      and game_clock.music_pick(fl[0], t=13) == fl[0]["DAY"] and game_clock.music_pick(fl[0], t=21) == "ha_fi_cmn_night",
      "the clock picks them: 5:00 morning, 2:00 late night, 13:00 day, 21:00 night")

print("7) Mass outbreaks: ordinary ones, PLA's sizes, second waves (Tip B, G2)")
from src.world import hisui_outbreaks as MO, hisui_field as HF, hisui_distortions as HD
import datetime as _dt, time as _tm9
flags.pop(MO.MO_STATE, None)
d0 = _dt.date(2027, 3, 1)
days = [MO.mo_today(g, d0 + _dt.timedelta(days=i)) for i in range(40)]
on_days = [d for d in days if d]
check(on_days and all(set(d) <= set(MO.AREAS) for d in on_days), f"ordinary outbreaks come and go by the day ({len(on_days)} of 40 days)")
_mo_day = d0 + _dt.timedelta(days=39)   # (the rest of this section on one simulated day, whatever the real date and hour -
while not MO.mo_today(g, _mo_day):        #  the hub saw it fail after midnight, 12-15)
    _mo_day += _dt.timedelta(days=1)
_mo_today0, MO._today = MO._today, (lambda: _mo_day)
o_area, o = next(iter(MO.mo_today(g).items()))
check(o["species"] and o["map"] and MO.MO_TOTAL[0] <= o["left"] <= MO.MO_TOTAL[1]
      and str(o["species"]) in g.loader.area_data.get(o["map"] + "_PERCENTAGES", {}),
      f"one of the map's own Pokemon, 10-15 of them ({o['species']} on {o['map']}, {o['left']})")
check((o["species"], o["map"]) in MO.markers(story), "markers(): where they are, for a Town Map")
p_ = MO.mo_spawn(g, o_area, 30, random.Random(2))
check(p_ is not None and p_._hisui_mo == o_area and int(p_.id) == int(o["species"]), "its Pokemon, tagged")
left0 = o["left"]
p_.current_hp = 0


class _B2:
    game = g
    trainer_class = None
    catch_phase = None
    opponent_team = [p_]
    opponent_pokemon = None


MO.battle_over(_B2())
check(MO.mo_today(g)[o_area]["left"] == left0 - 1, "beaten: one fewer")
check(abs(MO.shiny_odds(g, MO.MO_SHINY) / MO.shiny_odds(g) - 4.6) < 0.01 and MO.MMO_SHINY == 2.7,
      "shiny odds up as PLA's (x4.6 ordinary, x2.7 massive)")
_ok_ds = None
try:
    _ok_ds = walked(o["map"], tuple(o["at"]))
    _ok_ds.area_data = dict(_ok_ds.area_data, hisui_area=o_area)
    HF.tick(_ok_ds)
    _n = [m for m in _ok_ds.run.floor.movers if m.kind == "wild" and getattr(m.payload, "_hisui_mo", None) == o_area]
    check(len(_n) == min(MO.MO_AT_ONCE, MO.mo_today(g)[o_area]["left"]), f"on its map: {MO.MO_AT_ONCE} at a time stand round the spot ({len(_n)})")
except Exception as e:
    check(False, f"on its map ({e})")
fl = [k for k in flags if k.startswith(("hi_db_mmo", "hi_mmo_"))]
for k in fl:
    del flags[k]
flags["hi_db_mmo1_brief"] = True
sp = MO.today(g, "ha_area01")
f0 = next(iter(sp))
sp[f0].update(star=True, berry=False, left=1, wave=1)
heard = []
MO.event(_St(), {"world": "hisui_outbreaks", "spot": f0}, [], heard.append)
check(sp[f0]["wave"] == 2 and MO.WAVE2[0] <= sp[f0]["left"] <= MO.WAVE2[1] and sp[f0]["second"] in ("evolve", "alpha", "both")
      and "second wave" in " ".join(heard[-1]), "a starred spot: a second wave of 6-7 (evolved, alphas, or both)")
f1 = list(sp)[1]
sp[f1].update(star=False, berry=True, left=5)
a0 = story.inventory.get("AGUAV_BERRY", 0)
MO.event(_St(), {"world": "hisui_outbreaks", "spot": f1}, [], heard.append)
check(story.inventory.get("AGUAV_BERRY", 0) == a0 + 1, "a Berry spot: an Aguav Berry with each one")
check(MO._evolved(g, 399) == 400, "the second wave's evolutions from the game's own pairs (Bidoof -> Bibarel)")

MO._today = _mo_today0
print("8) Space-time distortions, timed as PLA's (Tip B, G2)")
check([HD.chance_by(t) for t in (0, 300, 600, 900, 1500, 2400)] == [0.0, 0.1, 0.3, 0.5, 0.75, 1.0],
      "PLA's chances by time walked: 10% at 5 min ... sure at 40")
DD = g.loader.area_data.get("HISUI_DISTORTIONS", {})
dkey, dx, dy = DD["ha_area01"]["spots"][0][:3]
flags.pop(HD.STATE, None)
ds = walked(dkey, (dx, dy + 2))
ds.area_data = dict(ds.area_data, hisui_area="ha_area01")
t0 = _tm9.time()   # (real time: the figures check the clock themselves)
HD.tick(ds, "ha_area01", now=t0, dt=0)
for i in range(1, 2500):   # (40 minutes of walking, a second at a time)
    HD.tick(ds, "ha_area01", now=t0 + i, dt=1.0)
    if HD.current(g, t0 + i):
        break
d = HD.current(g, t0 + i)
check(d is not None and 0 < i <= 2400 and d["opens"] > t0 + i, f"one forms within 40 minutes, opening a little later ({i} s)")
check(not HD.is_open(g, "ha_area01", now=t0 + i) and HD.is_open(g, "ha_area01", now=d["opens"] + 1),
      "the warning first; open once its wait is up")
d.update(map=dkey, at=[dx, dy], spot=0)
ds.run.player = [dx, dy + 1]
it0 = len(ds.run.floor.items)
HD.tick(ds, "ha_area01", now=d["opens"] + 1, dt=0)
wild = [m for m in ds.run.floor.movers if m.kind == "wild" and getattr(m.payload, "_hisui_distortion", False)]
check(HD.ITEMS[0] <= len(ds.run.floor.items) - it0 <= HD.ITEMS[1], f"inside: items lying about ({len(ds.run.floor.items) - it0})")
check(HD.WAVE[0] <= len(wild) <= HD.WAVE[1] and all(str(int(m.payload.id)) in DD["ha_area01"]["mons"] for m in wild),
      f"a wave of 2-3 of its Pokemon comes through ({len(wild)})")
HD.tick(ds, "ha_area01", now=d["closes"] + 1, dt=0)
check(HD.current(g, d["closes"] + 1) is None and len(ds.run.floor.items) == it0
      and not [m for m in ds.run.floor.movers if getattr(m.payload, "_hisui_distortion", False)],
      "it closes: its items and Pokemon go with it")
HD.tick(ds, "ha_area02", now=d["closes"] + 2, dt=0)
check(_st9 := (flags[HD.STATE]["walked"] == 0.0), "another area: the clock starts again")

print("9) Crafting: PLA's recipes, materials, drops, benches (Tip C, G4)")
from src.world import hisui_craft as CR
check(len(CR.RECIPES) == 43 and all(CR.exists(r[0]) for r in CR.RECIPES)
      and all(g.assets.get_item_image(CR.icon_key(r[0])) is not None for r in CR.RECIPES),
      "the Crafting page's 43 recipes, every one an item with its picture (the ancient balls: Systems' S11)")
check(all(CR.exists(k) or k in IL.MATERIALS for r in CR.RECIPES for k in r[1]), "every material is an item")
_dd = CR.data()["drops"]
check(_dd["25"][0] == ["ORAN_BERRY", 35, "SPOILED_APRICORN", 15] and _dd["25"][1][:2] == ["EXP_CANDY_M", 100],
      "the file's drop table: Pikachu - Oran Berry 35%, Spoiled Apricorn 15%; its alpha an Exp. Candy M")


class _M:
    id, form, alpha, current_hp = 25, "", True, 0


check(all(CR.roll_drop(_M(), random.Random(i)).get("EXP_CANDY_M") == 1 for i in range(20)), "an alpha drops from its own table")
b3 = _B()
b3.opponent_team = [_M()]
_s3 = HG.battle_over(b3)
check("Candy M" in _s3, "knocked out, its materials come with the Grit (" + _s3 + ")")
flags.pop(CR.BASICS, None)
check(CR.known_recipes(story) == [], "no recipes before Anvin's lesson")
heard = []
CR.event(_St(), {"world": "hisui_craft", "anvin": True}, [], heard.append)
check(flags.get(CR.BASICS) and story.inventory.get(CR.KIT) and story.inventory.get("APRICORN", 0) >= 20
      and {"POKE_BALLS", "POTION"} <= set(CR.known_recipes(story)), "Mission 3: the kit, 20 Apricorns and Tumblestones, the first recipes")
b0, ap = story.balls_left, story.inventory["APRICORN"]
check(CR.make(story, "POKE_BALLS", 3) == 3 and story.balls_left == b0 + 3 and story.inventory["APRICORN"] == ap - 3,
      "crafting 3 Poke Balls: 3 Apricorns and Tumblestones used")
check({"GIGATON_BALL", "ULTRA_BALL", "FULL_RESTORE"} <= set(CR.known_recipes(story)),
      "rank recipes at ten stars")
check(dict(CR.for_sale(story)).get("STICKY_GLOB") == 20000 and dict(CR.for_sale(story)).get("MAX_REVIVE") == 25000,
      "Anvin's recipes at PLA's prices")
story.inventory.pop("SOOTFOOT_ROOT", None)
check(CR.can_make(story, "SMOKE_BOMB") == 0, "short of a material: none made")
_sp = CR.data()["spots"]
check(len(_sp) >= 60 and sum(map(len, _sp.values())) > 1500, f"the file's materials on {len(_sp)} maps")
_mk = "HORSESHOE_PLAINS"
_x0, _y0 = (int(v) for v in next(iter(_sp[_mk])).split(","))
flags.pop(CR.TAKEN, None)
ds = walked(_mk, (_x0, _y0 + 1))
CR.field(ds)
_mine = dict(ds.run.floor._hisui_mats)
check(len(_mine) >= len(_sp[_mk]) - 1, f"lying on the map ({len(_mine)} of {len(_sp[_mk])})")
_at, (_spot, _item) = next(iter(_mine.items()))
ds.run.floor.items.pop(_at)
CR.field(ds)
check(_spot in flags[CR.TAKEN]["spots"], "picked up: marked for today")
ds = walked(_mk, (_x0, _y0 + 1))
CR.field(ds)
check(_at not in ds.run.floor._hisui_mats and len(ds.run.floor._hisui_mats) == len(_mine) - 1, "gone till tomorrow")
flags[CR.TAKEN]["day"] -= 1
ds = walked(_mk, (_x0, _y0 + 1))
CR.field(ds)
check(len(ds.run.floor._hisui_mats) == len(_mine), "back the next day")
_benches = every(lambda e: e.get("world") == "hisui_craft" and e.get("craft"))
_sm = json.load(open("assets/data/dungeon_sprites.json", encoding="utf-8"))["figures"]
check(len({k for k, _ in _benches}) == 11 and all(_sm.get(k + ":Crafting bench") for k, _ in _benches)
      and every(lambda e: e.get("anvin")), f"a bench at every one of PLA's 11 camps, drawn; Anvin's CRAFT at the Craftworks")
check(every(lambda e: e.get("tuli")), "Tuli's cart in Jubilife")
flags["hi_m8"] = flags["hi_m10"] = True
check("ORAN_BERRY$80" in CR._stock(story) and "CANDY_TRUFFLE" in CR._stock(story) and "KINGS_LEAF" not in CR._stock(story),
      "Tuli's goods grow by mission, at PLA's prices")
from src.states.systems.hisui_craft_screen import CraftState
cs = CraftState(g, ds)
cs.draw()
cs._move(1); cs._more(1); cs.craft()
check(cs.item() in CR.known_recipes(story), "the crafting screen draws and crafts")
from src.pokemon import cases as _cases
check(_cases.case_of("IRON_CHUNK") == "MATERIAL_CASE",
      "materials sit in their own case in the Bag")

print("10) Braviary's glide off high edges (Tip C, G6)")
from src.world import hisui_rides as HR
flags.pop(HR.GLIDE_FLAG, None)
ds = walked("DEERTRACK_HEIGHTS", (21, 116))
f = ds.run.floor
check(ds._dl_live() is not None, "the Heights in the live 3D view")
spots = [((x, y), d) for y in range(f.h) for x in range(f.w) if f.walkable(x, y)
         for d in ((1, 0), (-1, 0), (0, 1), (0, -1))]
check(not any(HR.glide(ds, a, *d) for a, d in spots[::7]), "no Braviary yet: no glide")
flags[HR.GLIDE_FLAG] = True
found = []
for a, d in spots:
    t = HR.glide(ds, a, *d)
    if t:
        found.append((a, d, t))
check(len(found) > 20, f"with Braviary: high edges to glide from ({len(found)} on the Heights)")
_long = max(found, key=lambda e: abs(e[2][0] - e[0][0]) + abs(e[2][1] - e[0][1]))
_far = abs(_long[2][0] - _long[0][0]) + abs(_long[2][1] - _long[0][1])
check(all(ds._dl_height(*t) < ds._dl_height(*a) - 0.5 for a, d, t in found) and _far <= HR.GLIDE_MAX,
      f"always down, never further than {HR.GLIDE_MAX} tiles (the longest: {_far})")
(a, d, t) = _long
ds.run.player = a
ds.anim = 0
ds.step(*d)
check(tuple(ds.run.player) == tuple(t) and getattr(ds, "_air", None) and ds._air["kind"] == "glide", "off the edge: gliding to its landing")
HF = __import__("src.world.hisui_field", fromlist=["tick"])
HF.tick(ds)
check(ds._air["n"] == HR.glide_frames(a, t) and flags.get(HR.GLIDING) and HR.current(story) == "braviary",
      f"in the air: Braviary carries you, {ds._air['n']} frames for {_far} tiles")
for _ in range(200):
    ds.anim = max(0, ds.anim - 1)
    HF.tick(ds)
check(not flags.get(HR.GLIDING) and HR.current(story) != "braviary", "landed: on foot (or your ride) again")

print("11) Noble battles: the dodge and the stun (Tip B part 2, G7)")
import pygame as _pg
from src.world import noble as NB, noble_dodge as ND
_d = ND.Dodge(900, now=0)
check(_d.way in ND.WAYS and _d.limit == ND.TIME[900] and _d.left(now=ND.WINDUP + _d.limit // 2) == 0.5 and _d.left(now=0) == 1.0, f"a dodge round: a way to press, {_d.limit} ms for Kleavor")
_d.handle([_pg.event.Event(_pg.KEYDOWN, key=next(k for k, w in ND.KEYS.items() if w == _d.way))])
check(_d.result is True, f"pressing that way ({_d.way}): dodged")
_d2 = ND.Dodge(900, now=0); _d2.press(next(w for w in ND.WAYS if w != _d2.way), now=10)
_d3 = ND.Dodge(900, now=0); _d3.tick(now=ND.WINDUP + _d3.limit + 1)
check(_d2.result is False and _d3.result is False, "the wrong way, or too late: caught")
_d4 = ND.Dodge(900, now=0)
_dx, _dy = ND.WAYS[_d4.way]
_d4.handle([_pg.event.Event(_pg.MOUSEBUTTONDOWN, button=1, pos=(400 + 80 * _dx, 300 + 80 * _dy))], centre=(400, 300))
check(_d4.result is True, "a tap on that side of the arrow dodges too (phones)")
check(all(os.path.isfile(f"assets/graphics/hisui_dodge/{n}.png") for n in ("pokeget_lock_arrow_frame", "pokeget_lock_arrow_middle",
      "pokeget_lock_arrow_top", "pokeget_lock_curve", "pokeget_arrow_ng", "pokeget_center_battle_00")), "the arrow: PLA's own lock-on pieces")
for _k in ("hi_irida_battled",):
    flags[_k] = True
flags.pop("hi_kleavor_calmed", None)
_bx, _by = _tm["GRANDTREE_ARENA"]["boss_spot"]
_art = _tm["GRANDTREE_ARENA"]["art"]
_nx, _ny = next((_bx + dx, _by + dy) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)) if _art[_by + dy][_bx + dx] in '.",s')
walked("GRANDTREE_ARENA", (_nx, _ny))
_lead = story.player_team[0]
_lead.current_hp = _lead.get_max_hp()
g.current_state.step(_bx - _nx, _by - _ny)
settle(3)
_ow = g.current_state
check(type(_ow).__name__ == "DodgeState" and type(_ow.back).__name__ == "DungeonState", f"walking up to Kleavor: a dodge round over its arena ({type(_ow).__name__})")
_ow.draw(); _pg.image.save(_pg.display.get_surface(), f"{S}/g7_arena.png") if "S" in globals() else None
_ow.dodge.result, _ow.dodge.ended = False, -10 ** 6
_ow.update()
cur = g.current_state
cur = getattr(cur, "next_state", None) or cur
check(type(cur).__name__ == "WildBattleState" and _lead.current_hp == _lead.get_max_hp() - _lead.get_max_hp() // NB.OPENING_CUT,
      f"caught: the battle, your lead a quarter down ({_lead.current_hp}/{_lead.get_max_hp()})")
nb = cur.noble
story.inventory["FOREST_BALM"] = 10
cur.setup_action_menu()
check(callable(cur.opponent_pokemon.__dict__.get("on_faint")), "the Noble carries the stun (Systems 2's on_faint)")
NB.throw(cur)
_dd = cur.__dict__.get("_noble_dodge")
check(_dd is not None and cur.phase != "BATTLE", "BALM: Kleavor lunges first - a dodge round")
cur.handle_events([_pg.event.Event(_pg.KEYDOWN, key=next(k for k, w in ND.KEYS.items() if w == _dd.way))])
_dd.ended -= 10 ** 4
NB.draw(cur, g.screen)
check(cur.__dict__.get("_noble_dodge") is None and cur.phase == "BATTLE", "dodged: then the balm's problem")
cur.resolve_turn(True)
cur.turn_actions.pop(0)()
_hp = cur.player_hp
cur.turn_actions.pop(0)()
check(nb["gauge"] == 3 and cur.player_hp == _hp and "dodged" in " ".join(map(str, cur.dialogue_box.text_lines)),
      "the balm hits; Kleavor's attack misses you")
cur.turn_actions.clear()
cur.opponent_hp = 0
_msgs = []
check(cur._phase_next(_msgs) and nb["stunned"] == NB.STUN_TURNS and cur.opponent_hp == cur.opp_max_hp and cur.opponent_pokemon.stunned,
      f"knocked out: STUNNED, not calmed - back at full HP ({_msgs})")
NB.throw(cur)
check(cur.__dict__.get("_noble_dodge") is None and cur.phase == "BATTLE", "stunned: no dodge, straight to the throw")
cur.resolve_turn(True)
cur.turn_actions.pop(0)()
check(nb["gauge"] == 0, f"a stunned Noble: a direct hit drains {NB.STUN_HIT} bars ({nb['gauge']})")
nb["gauge"], nb["stunned"] = 3, 1
cur._noble_calmed = False
cur.turn_actions.clear()
cur.opponent_hp = cur.opp_max_hp
cur.opponent_attack()
check(nb["stunned"] == 0 and not cur.opponent_pokemon.stunned, "its turn while stunned: it can't move, then shakes it off")
story.inventory["FOREST_BALM"] = 0
cur.opponent_hp = 0
check(not cur._phase_next([]), "no balms left: knocked out, it faints (calmed) as before")

print("12) Ancient balls and sneaking up (Tip D, G5)")
from src.pokemon import catching as CT
from src.world import hisui_grit as HGR
from src.dungeon.core import Mover
_sp2 = g.loader.area_data["STORY_PROGRESSION"]
_xs = {(e["item"], e.get("condition")) for e in _sp2["HISUI_JUBILIFE"].get("extra_stock", [])} if "HISUI_JUBILIFE" in _sp2 else set()
check({("HISUI_HEAVY_BALL", "hi_store_wares_1"), ("FEATHER_BALL", "hi_store_wares_1"), ("LEADEN_BALL", "hi_store_wares_3"),
       ("WING_BALL", "hi_store_wares_3")} <= _xs and IL.price("FEATHER_BALL") == 140 and IL.price("LEADEN_BALL") == 320,
      "Choy's store: Heavy + Feather Balls after request 23, Leaden + Wing after 61, PLA's prices")
ds = walked("HORSESHOE_PLAINS", (51, 67))
f = ds.run.floor
px, py = ds.run.player
spot = next((px + dx, py + dy) for dx, dy in ((0, -1), (1, 0), (-1, 0), (0, 1)) if f.walkable(px + dx, py + dy) and not f.mover_at(px + dx, py + dy))
_mon = ds._make_wild(random.Random(3), spot)
_mv = Mover("wild", spot[0], spot[1], _mon, facing=(spot[0] - px, spot[1] - py))
_mv.temper = "wander"
f.movers.append(_mv)
ds.facing = (spot[0] - px, spot[1] - py)
ds.mode, ds.encounter = "MAP", None
HGR.watch(ds)
check(HGR.throw_hooks(ds, _mv) == {"flying": HGR.flies(_mon), "noticed": False, "sneak": "behind"},
      f"walking up behind a Pokemon that hasn't noticed you: a sneak from behind ({HGR.throw_hooks(ds, _mv)})")
_mv.facing = (px - spot[0], py - spot[1]); HGR.watch(ds)
check(HGR.throw_hooks(ds, _mv)["sneak"] == "unseen", "face to face, still unaware: unseen")
_mv.alert = True; HGR.watch(ds)
check(HGR.throw_hooks(ds, _mv)["sneak"] is None and HGR.throw_hooks(ds, _mv)["noticed"], "once it has noticed you (it chases): no sneak")
_mv.alert = False; _mv.facing = tuple(ds.facing); HGR.watch(ds)
_mv.alert = True   # (the meeting wakes it: watch() kept the frame before)
ds._meet_wild(_mv)
HGR.watch(ds)
check(ds.mode == "CHOICE" and HGR.throw_hooks(ds, _mv)["sneak"] == "behind", "met: the sneak is what it knew the frame before")
story.inventory["HISUI_HEAVY_BALL"] = 3
_got = {}
_wt = CT.window_throw
CT.window_throw = lambda game, target, ball, **kw: (_got.update(kw, ball=ball), (False, 0, False))[1]
story.selected_ball = "HISUI_HEAVY_BALL"
ds._start_math()
ds._answer(ds.options.index(ds.correct_ans))
CT.window_throw = _wt
check(_got.get("ball") == "HISUI_HEAVY_BALL" and _got.get("sneak") == "behind" and _got.get("noticed") is False,
      f"the map's throw carries the sneak to the odds ({_got.get('ball')}, {_got.get('sneak')})")
_pid = lambda i: g.loader.create_pokemon(i, 20) if hasattr(g.loader, "create_pokemon") else None
from src.world import hisui_outbreaks as _HO   # (one species, one level, nothing random: the same odds but the ball's)
_bird = _HO.make_mon(g, 396, 60, random.Random(1), 0)
_bird.types = ["NORMAL", "FLYING"]; _rock = _HO.make_mon(g, 396, 60, random.Random(1), 0); _rock.types = ["ROCK"]
c = lambda mon, ball, **kw: CT.chance(g, mon, ball, hp=mon.get_max_hp(), max_hp=mon.get_max_hp(), **kw)
check(c(_bird, "FEATHER_BALL", flying=HGR.flies(_bird)) > c(_rock, "FEATHER_BALL", flying=HGR.flies(_rock)) and HGR.flies(_bird),
      "a Feather Ball: better on a flying Pokemon")
check(c(_rock, "HISUI_HEAVY_BALL", noticed=False) > c(_rock, "HISUI_HEAVY_BALL", noticed=True) and
      c(_rock, "POKE_BALLS", sneak="behind") > c(_rock, "POKE_BALLS", sneak="unseen") > c(_rock, "POKE_BALLS"),
      "a Heavy Ball on one that hasn't seen you; any ball from behind > unseen > seen")
from src.states.battle import WildBattleState
ds.pending = ("wild", _mv)
_b = WildBattleState(g, _mon, ds.area_key)
HGR.wild_battle(ds, _b)
check(CT.battle_hooks(_b).get("sneak") == "behind", "a battle begun from behind: the sneak carries into its throws")
ds.mode, ds.encounter = "CHOICE", _mv
story.inventory.update({"FEATHER_BALL": 2, "GREAT_BALL": 2})
_seen = set()
for _ in range(6):
    ds._next_ball(); _seen.add(CT.selected(story))
check({"HISUI_HEAVY_BALL", "FEATHER_BALL", "GREAT_BALL"} <= _seen, f"tap the ball on the bar (or B): the next ball you own ({sorted(_seen)})")
f.movers.remove(_mv); ds.mode, ds.encounter = "MAP", None

print("13) Battle styles in Hisui: mastered moves, Agile / Strong, Zisu's seeds (Tip E, G8)")
from src.world import hisui_styles as HSY
from src.states import battle_styles as BS
from src.states.battle_double import battle_options as _bopts
check(HSY.level_of(type("M", (), {"id": 25})(), "Thunder Shock") == 9 and HSY.level_of(type("M", (), {"id": 900})(), "stone-axe") == 40,
      "the game's own mastery levels (Pikachu's Thunder Shock at 9, Kleavor's Stone Axe at 40)")
_pk = ds._make_wild(random.Random(5), spot)
_pk.id, _pk.level = 25, 10
_pk.moves = ["thunder-shock", "quick-attack", "tail-whip", "thunderbolt"]
_pk.counters = {}
check(HSY.mastered_list(_pk) == ["thunder-shock"], f"Lv 10: Thunder Shock mastered, the others not yet ({HSY.mastered_list(_pk)})")
_pk.level = 40
check(HSY.mastered_list(_pk) == ["thunder-shock", "quick-attack", "thunderbolt"], "Lv 40: Quick Attack and Thunderbolt too (Tail Whip never by level)")
check(HSY.level_of(type("M", (), {"id": 258})(), "surf") == HSY.OUTSIDER_LEVEL, f"a species from outside Hisui (Mudkip): any move at Lv {HSY.OUTSIDER_LEVEL}")
flags.pop(HSY.LESSON, None)
story.current_area_key = "HORSESHOE_PLAINS"
_o = _bopts({})
check(_o.get("styles") == {"choose": False, "foe": False, "order": True, "statuses": True, "mastered": "all"},
      "a trainer in Hisui: the action order and Frostbite / Drowsy - no styles before Zisu's lesson")
flags[HSY.LESSON] = True
check(_bopts({}).get("styles", {}).get("choose") is True, "after Zisu's lesson: Agile / Strong too")
_was = story.current_area_key
story.current_area_key = "PALLET_TOWN"
check("styles" not in _bopts({}), "outside Hisui: no styles")
story.current_area_key = _was
story.player_team[0] = _pk
_wb = WildBattleState(g, ds._make_wild(random.Random(6), spot), ds.area_key)
HGR.wild_battle(ds, _wb)
check(BS.on(_wb, "choose") and BS.on(_wb, "order") and BS.mastered(_wb, _pk, "THUNDERBOLT") and not BS.mastered(_wb, _pk, "TAIL-WHIP")
      and BS.mastered(_wb, _wb.opponent_pokemon, "TACKLE"), "a wild battle: styles on mastered moves only (yours); the foe's all")
_said = []
story.inventory["SEED_OF_MASTERY"] = 1
_orig = g.change_state
_stack = []
g.change_state = lambda st: _stack.append(st)
HSY.seed_menu(ds, g, story, _said.extend)
_stack[-1].done(0)
_stack[-1].done("tail-whip")
g.change_state = _orig
check(HSY.is_mastered(_pk, "tail-whip") and "hi_mastered" in _pk.counters and not story.inventory.get("SEED_OF_MASTERY")
      and any("mastered TAIL WHIP" in l for l in _said), f"Zisu: a Seed of Mastery masters Tail Whip ({_said[-1:]})")
_zisu = [c for o in _tm["HISUI_JUBILIFE"]["people"] for c in (o if isinstance(o, list) else [o]) if c.get("text") == "Zisu"]
check(any("Agile Style" in " ".join((c.get("event") or {}).get("lines") or []) for c in _zisu),
      "Zisu's first lesson: Agile and Strong Style")

print("14) The Path of Tenacity chained, all out at once; the Reverie's wishes (G9)")
import src.states.overworld.common as _CM
_say_was = _CM._say_then
_CM._say_then = lambda st, ls, then: then()
from src.world import hisui_training as HTR, hisui_reverie as HRV
from src.states.battle_many import ManyTrainerBattleState
_info = HTR.tenacity_info(g, "galaxy", 1)
check(_info["battle_options"] == {"many": {"out": "all"}}, "a Tenacity foe sends all its Pokemon out at once")
flags.pop(HTR.RUN, None); flags.pop(HTR.WON, None)
_said = []
_orig = g.change_state
_stack = []
g.change_state = lambda st: _stack.append(st)
HTR.tenacity(ds, "galaxy", _said.extend)
_intro = _stack[-1] if _stack else None
_b1 = getattr(_intro, "next_state", None)
check(isinstance(_b1, ManyTrainerBattleState) and flags[HTR.RUN]["step"] == 1, f"battle 1: the many-foe battle ({type(_b1).__name__})")
flags[HTR.WON] = True
_b1.player_won = True
_n = _b1._back_to_map()
_b2 = getattr(_n, "next_state", None)
check(isinstance(_b2, ManyTrainerBattleState) and flags[HTR.RUN]["step"] == 2 and not flags.get(HTR.WON),
      "won: battle 2 steps up at once, no talking to Ingo in between")
flags[HTR.WON] = True
_b2.player_won = True
_b3 = getattr(_b2._back_to_map(), "next_state", None)
flags[HTR.WON] = True
_b3.player_won = True
_end = _b3._back_to_map()
check(flags[HTR.RUN]["step"] == 3 and not isinstance(getattr(_end, "next_state", None), ManyTrainerBattleState),
      "after the third: back on the map to see Ingo")
g.change_state = _orig
_said.clear()
_t = HTR.tier(g, "galaxy")
HTR.tenacity(ds, "galaxy", _said.extend)
check(HTR.tier(g, "galaxy") == _t + 1 and any("Bravo" in l for l in _said), "Ingo: the tier goes up and the prize")
flags.pop(HRV.RUN, None)
flags["hi_daybreak"] = True
_said = []
HRV.event(ds, {"enter": True}, [], _said.extend)
_run = HRV._run(g)
_w = dict(HRV.wishes_now(_run))
check(set(_w) >= {"heal", "pp", "reroll", "lead", "double"} and _run["status"] in _w and len(_w) == 6,
      f"PLA's wishes: HP, PP, new challenges, lead, double points and this round's status ({sorted(_w)})")
_run["points"] = 100
_said = []
_orig = g.change_state
_stack = []
g.change_state = lambda st: _stack.append(st)
HRV.wish_menu(ds, g, _run, _said.extend)
_stack[-1].done("reroll")
check(_run["points"] == 90 and HRV.cost(_run, "reroll") == 15, "new challenges: 10 points, then 15 (PLA's +5)")
_a, _b = story.player_team[0], story.player_team[1] if len(story.player_team) > 1 else None
if _b is not None:
    HRV.wish_menu(ds, g, _run, _said.extend, "lead")
    _stack[-1].done(1)
    check(story.player_team[0] is _b, "change your lead")
    story.player_team.insert(1, story.player_team.pop(0))
_hp = _a.current_hp = _a.get_max_hp()
HRV.wish_menu(ds, g, _run, _said.extend, "double")
_stack[-1].done(0)
check(_run.get("double") and _a.current_hp == _hp - _hp // 5, "double points for 20% of its HP")
HRV.wish_menu(ds, g, _run, _said.extend, _run["status"])
check(_run.get("inflict") == _run["status"], f"a status wish waits for the next foe ({_run['status']})")
_pend = _run["offers"][0]
_said = []
HRV.event(ds, {"pick": 0}, [], _said.extend)
_bt = getattr(_stack[-1], "next_state", None)
_foe = getattr(_bt, "opponent_pokemon", None) or (getattr(_bt, "opponent_team", None) or [None])[0]
check(_foe is not None and getattr(_foe, "status", None) == HRV.STATUSES[HRV.STATUSES.index(_run.get("status"))] and not _run.get("inflict"),
      f"the foe starts with it, whatever its type ({getattr(_foe, 'status', None)})")
g.change_state = _orig
_pts = _run["points"]
flags[HRV.WON] = True
HRV._resolve(g)
check(_run["points"] == _pts + 2 * int(_pend[2]) and not _run.get("double"), "a win with the wish: double points")
flags.pop(HRV.RUN, None)
_CM._say_then = _say_was

print("15) Wild Pokemon where the game puts them: spawners, times, weathers, alphas (G10a)")
from src.world import hisui_spawns as HSP
_all = HSP.data()
_hp = HSP.of("HORSESHOE_PLAINS")
check(len(_all) >= 70 and sum(len(v) for v in _all.values()) > 1500, f"the file's spawners on {len(_all)} maps")
_fix = next((s for s in _hp if s["at"] == [84, 40]), None)
check(_fix and _fix["slots"][0][0] == 78 and _fix["slots"][0][4] == 1 and _fix["slots"][0][2] == 25,
      "Horseshoe Plains' fixed alpha: Rapidash, Lv. 25, at its own spot")
_night = next((sl for v in _all.values() for s in v for sl in s["slots"] if sl[5] and sl[5][1] == 0 and sl[5][3] > 0), None)
check(_night and HSP.weight(_night, 1, 0) == 0 and HSP.weight(_night, 3, 0) > 0, f"a night-only slot is never out by day (#{_night[0]})")
_rain = next((sl for v in _all.values() for s in v for sl in s["slots"] if sl[6] and sl[6][2] == 0 and sl[6][0] > 0), None)
check(_rain is None or (HSP.weight(_rain, 1, 2) == 0 and HSP.weight(_rain, 1, 0) > 0), "the weather's own multipliers (none in the rain)")
_tw = HSP.time_index, HSP.weather_index
HSP.time_index, HSP.weather_index = (lambda t=None: 1), (lambda game, key: 0)   # (a clear day: the test doesn't hang on the clock)
ds = walked("HORSESHOE_PLAINS", (84, 46))
HSP.tick(ds, now=1e9)
f = ds.run.floor
_w = [m for m in f.movers if m.kind == "wild"]
check(ds.run.recipe.get("respawn") is False and _w and all(getattr(m, "_hi_spawn", None) is not None or getattr(m.payload, "_hisui_mo", None)
      or getattr(m.payload, "_hisui_distortion", None) for m in _w), f"the random scatter off: every wild one from a spawner ({len(_w)})")
_near = [i for i, s in enumerate(_hp) if max(abs(s["at"][0] - 84), abs(s["at"][1] - 46)) <= HSP.ACTIVE]
check(all(int(_hp[i]["n"][0]) <= len(HSP._live(f, i)) or not any(HSP.weight(sl, HSP.time_index(), 0) for sl in _hp[i]["slots"])
          for i in _near if HSP._state(ds)["want"].get(i)), f"each near spawner has its group ({len(_near)} near)")
_ra = [m for m in HSP._live(f, _hp.index(_fix))]
check(_ra and sum(bool(getattr(m.payload, "alpha", False)) for m in _ra) == 1 and all(int(m.payload.id) == 78 for m in _ra)
      and all(abs(m.x - 84) <= _fix["r"] + 2 and abs(m.y - 40) <= _fix["r"] + 2 for m in _ra), "the alpha Rapidash leads its group (one alpha), by its spot")
_far = [i for i, s in enumerate(_hp) if max(abs(s["at"][0] - 84), abs(s["at"][1] - 46)) > HSP.FAR]
check(_far and not any(HSP._live(f, i) for i in _far), "far spawners: nobody out")
_i = _hp.index(_fix)
_m0 = _ra[0]
f.movers.remove(_m0)
HSP.gone(ds, _m0)
HSP.tick(ds, now=__import__("time").time() + 1)
check(len(HSP._live(f, _i)) == len(_ra) - 1, "beaten: its place stays empty a while")
HSP.tick(ds, now=__import__("time").time() + HSP.RESPAWN + 1)
check(len(HSP._live(f, _i)) == len(_ra), "then it's back")
HSP.time_index, HSP.weather_index = _tw

print("16) Temperaments: skittish ones flee, aggressive ones hit you, blacking out and your satchel (G10b)")
from src.world import hisui_temper as HTM
from src.dungeon.core import Mover as _Mv
check(len(HTM.data()) > 200 and HTM.data().get("403") == "aggressive" and HTM.data().get("396") == "skittish"
      and HTM.data().get("399") == "calm", "the game's own: Shinx aggressive, Starly skittish, Bidoof calm")
_tw = HSP.time_index, HSP.weather_index
HSP.time_index, HSP.weather_index = (lambda t=None: 1), (lambda game, key: 0)
ds = walked("HORSESHOE_PLAINS", (51, 67))
HSP.time_index, HSP.weather_index = _tw
f = ds.run.floor
_sp = [m for m in f.movers if getattr(m, "_hi_spawn", None) is not None]
check(_sp and all(m.temper == HTM.TEMPERS[m._hi_temper] for m in _sp), f"spawned ones move by their temperament ({len(_sp)})")
px, py = ds.run.player
_mk = lambda sid, at, alpha=False: (lambda p: (p.make_alpha() if alpha else None, _Mv("wild", at[0], at[1], p))[1])(
    _HO.make_mon(g, sid, 10, random.Random(3), 0))
_st = _mk(396, (px + 2, py))
HTM.dress(_st)
f.movers.append(_st)
HTM.tick(ds, now=100.0)
HTM.tick(ds, now=100.0 + HTM.FLEE_S / 2)
_mid = _st in f.movers
for _k in range(12):
    HTM.tick(ds, now=100.0 + HTM.FLEE_S / 2 + 0.5 * (_k + 1))
check(_mid and _st not in f.movers, "a skittish Starly that has seen you: gone after a moment")
_sx = _mk(403, (px + 1, py))
HTM.dress(_sx)
_sx.alert = True
f.movers.append(_sx)
ds._hi_hp = HTM.MAX_HP
ds.encounter = _sx
HTM.tick(ds, now=200.0)
check(HTM.hp(ds) == HTM.MAX_HP - HTM.HIT and "charged" in str(getattr(ds, "_choice_note", "")), f"an aggressive Shinx reaches you: it hits first ({ds._choice_note})")
ds.encounter = None
HTM.tick(ds, now=200.5)
_al = _mk(403, (px + 1, py), alpha=True)
HTM.dress(_al)
_al.alert = True
f.movers.append(_al)
check(_al._hi_temper == "aggressive", "an alpha is always aggressive")
ds._hi_hp = HTM.MAX_HP
ds.encounter = _al
HTM.tick(ds, now=201.0)
check(HTM.hp(ds) == HTM.MAX_HP - 2 * HTM.HIT, "an alpha hits twice as hard")
ds.encounter = None
HTM.tick(ds, now=201.5)
for _k in range(8):
    HTM.tick(ds, now=201.5 + HTM.REST_S + _k)
check(HTM.hp(ds) == HTM.MAX_HP, "rest a while: your HP back")
for _k in HTM._droppable(story):   # (only these three: the satchel takes up to five stacks, picked at random)
    story.inventory.pop(_k, None)
story.balls_left = 0
for _k, _n in (("APRICORN", 6), ("TUMBLESTONE", 3), ("IRON_CHUNK", 1)):
    story.inventory[_k] = _n
story.story_flags.pop(HTM.DROPPED, None)
ds._hi_hp, ds._hi_hit_at = 10, 299.0   # (just hit: no rest yet)
_bo = _mk(403, (px + 1, py))
HTM.dress(_bo)
_bo.alert = True
f.movers.append(_bo)
_orig = g.change_state
_went = []
g.change_state = lambda st: _went.append(st)
ds.encounter = _bo
HTM.tick(ds, now=300.0)
g.change_state = _orig
_d = story.story_flags.get(HTM.DROPPED) or {}
check(_went and type(_went[-1]).__name__ == "AreaTransitionState" and ds.encounter is None,
      f"at 0 HP you black out and wake at camp ({type(_went[-1]).__name__ if _went else None})")
check(_d.get("map") == "HORSESHOE_PLAINS" and _d.get("at") == [px, py] and _d["items"].get("APRICORN") == 3
      and story.inventory.get("APRICORN") == 3 and _d["items"].get("IRON_CHUNK") == 1 and not story.inventory.get("IRON_CHUNK"),
      f"half of each crafting thing dropped in a satchel where you fell ({_d.get('items')})")
ds = walked("HORSESHOE_PLAINS", (51, 67))
HTM.tick(ds, now=400.0)
check(ds.run.floor.items.get(tuple(_d["at"])) == HTM.ICON, "back on the map: your satchel lies there (PLA's Lost Satchel)")
ds.run.player = tuple(_d["at"])
ds.run.floor.items.pop(tuple(_d["at"]), None)
ds._pick_up(HTM.ICON)
HTM.tick(ds, now=401.0)
check(story.inventory.get("APRICORN") == 6 and story.inventory.get("IRON_CHUNK") == 1 and not story.story_flags.get(HTM.DROPPED)
      and not story.inventory.get(HTM.ICON), "walk over it: everything back")
print("17) Research tasks: the game's own tasks counted, Laventon's reports, ranks past the sixth star (G11)")
from src.world import hisui_research as HR, game_clock as _GC
from src.states.battle import WildBattleState as _WBS
_d = HR.data()
check(len(_d["tasks"]) == 242 and _d["ranks"] == [0, 500, 1800, 3500, 6000, 8500, 11000, 15000, 20000, 30000, 60000],
      "the game's own task table (242 species) and its star thresholds")
_z = HR.tasks(41)
check(["catch_at_time", "daylight", [1, 2, 5, 10, 20], 20] in _z and HR.label(_z[1], g, 41) == "Number caught during daylight hours"
      and HR.label(_z[-1], g, 41) == "Investigated Zubat's knack for navigating in the dark",
      "Zubat: caught in daylight (a double-arrow task) and its request - in the game's own words")
story.current_area_key = "HORSESHOE_PLAINS"
flags.pop(HR.KEY, None)
ds = walked("HORSESHOE_PLAINS", (51, 67))
px, py = ds.run.player
_pi = _HO.make_mon(g, 25, 10, random.Random(4), 0)
_mv = _Mv("wild", px + 1, py, _pi)
_pt = _GC.part
_GC.part = lambda t=None: "night"
ds.encounter, ds.mode = _mv, "CHOICE"
HR.tick(ds)
_GC.part = _pt
_pi.caught_ball, _pi.size = "POKE_BALL", 20
ds.encounter, ds.mode = None, "MAP"
HR.tick(ds)
_c = {HR.tasks(25)[i][0]: HR.count(story, 25, i) for i in range(len(HR.tasks(25)))}
check(_c.get("catch") == 1 and _c.get("catch_unseen") == 1 and _c.get("forms") == 1,
      f"a Pikachu caught before it saw you: caught, caught unseen, a form ({_c})")
HR.tick(ds)
check(HR.count(story, 25, 0) == 1, "counted once")
_z0 = HR.count(story, 41, 1)
_zb = _HO.make_mon(g, 41, 10, random.Random(4), 0)
_GC.part = lambda t=None: "day"
ds.encounter, ds.mode = _Mv("wild", px + 1, py, _zb), "CHOICE"
HR.tick(ds)
_GC.part = _pt
_zb.caught_ball = "POKE_BALL"
ds.encounter, ds.mode = None, "MAP"
HR.tick(ds)
check(HR.count(story, 41, 1) == _z0 + 1, "a Zubat caught at midday: its daylight task")
_foe = _HO.make_mon(g, 399, 5, random.Random(8), 0)
_wb = _WBS(g, _foe, ds.area_key)
HR.attach(_wb)
_me = story.player_team[0]
_d_i = [i for i, t in enumerate(HR.tasks(399)) if t[0] == "defeat"][0]
_d0 = HR.count(story, 399, _d_i)
try:
    _foe.current_hp = _wb.opponent_hp = 1
    _dm = _wb._use_move(_me, _foe, "TACKLE", "Yours", "Foe", _foe.get_max_hp(), _foe.current_hp)[0]
    _wb.opponent_hp = _foe.current_hp = 0
    _wb._foe_on_faint([])   # (the battle's own knock-out step)
    _ok = True
except Exception as _e:
    _ok = repr(_e)
check(_ok is True and HR.count(story, 399, _d_i) == _d0 + 1, f"a Bidoof knocked out in a Hisui battle: defeated ({_ok})")
_um = [i for i, t in enumerate(HR.tasks(399)) if t[0] == "use_move"]
_bf = _HO.make_mon(g, 399, 30, random.Random(8), 0)
_wb2 = _WBS(g, _bf, ds.area_key)
HR.attach(_wb2)
_mvn = HR.tasks(399)[_um[0]][1] if _um else "tackle"
_u0 = HR.count(story, 399, _um[0]) if _um else 0
for _k in range(4):
    try:
        _wb2._use_move(_bf, _me, _mvn.upper(), "Foe", "Yours", _me.get_max_hp(), _me.current_hp)
    except Exception:
        pass
check(not _um or HR.count(story, 399, _um[0]) > _u0, f"its moves seen: Bidoof's {_mvn} counts")
_was_area = story.current_area_key
story.current_area_key = "PALLET_TOWN"
check(HR.note(story, 399, "catch") == 0, "outside Hisui: nothing counts")
story.current_area_key = _was_area
# evolution: the region's "evolved" Feat rises and a party slot changes species
HR._PARTY.pop(id(story), None)
_pk0 = story.player_team[0]
_sh = _HO.make_mon(g, 403, 15, random.Random(2), 0)
story.player_team[0] = _sh
HR._evolutions(story)
_lx = _HO.make_mon(g, 404, 15, random.Random(2), 0)
story.player_team[0] = _lx
story.__dict__.setdefault("feat_counts", {}).setdefault("HISUI", {})["evolved"] = \
    story.feat_counts.get("HISUI", {}).get("evolved", 0) + 1
HR._evolutions(story)
_ev_i = [i for i, t in enumerate(HR.tasks(403)) if t[0] == "evolve"]
_ev_j = [i for i, t in enumerate(HR.tasks(404)) if t[0] == "evolve"]
check(_ev_i and HR.count(story, 403, _ev_i[0]) == 1 and (not _ev_j or HR.count(story, 404, _ev_j[0]) == 1),
      "Shinx evolves into Luxio: both species' evolve tasks")
story.player_team[0] = _pk0
# Laventon's report: only caught species, points once
_dex = g.data.data.setdefault("pokedex", {})
_dex["hr_25"] = {"id": 25, "caught": True}
_p0 = HR.points(story)
_rows, _tot = HR.report(story)
check(_tot > 0 and any(r[0] == 25 for r in _rows) and not any(r[0] == 399 for r in _rows) and HR.points(story) == _p0 + _tot,
      f"a report: the caught Pikachu's goals credited (+{_tot}); Bidoof, never caught, not yet")
check(HR.report(story)[1] == 0, "a second report: nothing new, nothing more")
check(HR.level_of(story, 25, paid=True) >= 1, f"Pikachu's research level rises ({HR.level_of(story, 25, paid=True)})")
_dex["hr_399"] = {"id": 399, "caught": True}
flags["hi_rq8_done"] = True
for _i, _t in enumerate(HR.tasks(399)):
    HR._store(story)["n"].setdefault("399", {})[str(_i)] = max(_t[2])
_rows, _tot = HR.report(story)
check(HR.complete(story, 399) and HR.perfect(story, 399) and any(r[0] == 399 and r[2] == 10 for r in _rows),
      "every Bidoof goal met (its request too): Complete and Perfect, with the bonus")
check(HR.mark(story, 399) == "perfect" and HR.mark(story, 41) is None, "the Pokedex marks: Bidoof Perfect, Zubat not yet")
# the ranks: the story's to six; then Cyllene, on points
story.badges["HISUI"] = ["STAR_%d" % i for i in range(1, 6)]
HR._store(story)["points"] = 16000
check(not HR.can_promote(story), "five stars: the sixth is the story's, not points'")
story.badges["HISUI"].append("STAR_6")
check(HR.can_promote(story), "six stars and 16,000 points: Cyllene can promote you")
said.clear()
HR.event(ds, {"world": "hisui_research", "promote": True}, [], lambda ls: said.extend(ls))
check("STAR_7" in story.badges["HISUI"] and not HR.can_promote(story), "the seventh star, on points alone")
HR._store(story)["points"] = 30000
story.inventory.pop("RARE_CANDY", None)
HR.event(ds, {"world": "hisui_research", "promote": True}, [], lambda ls: said.extend(ls))
HR.event(ds, {"world": "hisui_research", "promote": True}, [], lambda ls: said.extend(ls))
check("STAR_9" in story.badges["HISUI"] and story.inventory.get("RARE_CANDY") == 10 and story.inventory.get("GRIT_PEBBLE", 0) >= 20,
      "the ninth star: the game's 10 Rare Candies and 20 Grit Pebbles")
_rep = every(lambda e: e.get("world") == "hisui_research" and e.get("report"))
_pro = every(lambda e: e.get("world") == "hisui_research" and e.get("promote"))
check(len(_rep) == 1 and len(_pro) == 1, f"Galaxy Hall: Laventon takes reports, Cyllene promotes ({len(_rep)}, {len(_pro)})")
# the Pokedex: Hisui's view - the TASKS page, the marks
from src.states.systems.pokedex import PokedexState as _PS, DexEntryState as _DES
from src.states.systems.hisui_research_screen import HisuiResearchState as _HRS
_px = _PS(g, ds)
_px.set_dex_view("HISUI")
_ix = next((i for i, e in enumerate(_px.full_dex) if e.get("id") == 399), None)
_en = _DES(g, _px, _ix) if _ix is not None else None
check(_en is not None and _en.btn_tasks is not None and _en.btn_tasks.text == "TASKS", "a Hisui entry: its TASKS button")
try:
    _px.draw(); _en.draw()
    _rs = _HRS(g, _en, 399, "Bidoof"); _rs.draw()
    _ok = len(_rs.rows()) == len(HR.tasks(399))
except Exception as _e:
    _ok = repr(_e)
check(_ok is True, f"the list, the entry and the task page draw ({_ok})")
print("18) Field actions: throwing food, stun items, Scatter Bangs; sleeping ones; leaping out; research shiny odds (G11b)")
from src.world import hisui_field_acts as FA
story.current_area_key = "HORSESHOE_PLAINS"
ds = walked("HORSESHOE_PLAINS", (51, 67))
f = ds.run.floor
px, py = ds.run.player
f.movers[:] = [m for m in f.movers if m.kind != "wild"]
def _wild(sid, at):
    m = _Mv("wild", at[0], at[1], _HO.make_mon(g, sid, 10, random.Random(5), 0))
    f.movers.append(m)
    return m
def _cnt(sid, kind):
    return sum(HR.count(story, sid, i) for i, t in enumerate(HR.tasks(sid)) if t[0] == kind)
for _k in ("ORAN_BERRY", "BALL_OF_MUD", "SCATTER_BANG"):
    story.inventory[_k] = 2
_cl = _wild(35, (px + 2, py))
ds.mode, ds.encounter = "MAP", None
_a = ds._act_here()
check(_a is not None and _a[0] == "THROW", f"a wild Clefairy close by, a Berry in the bag: the THROW button ({_a and _a[0]})")
_f0 = _cnt(35, "give_food")
FA.throw(ds, _cl, "ORAN_BERRY", "food", now=1000.0)
_cl.x += 1
FA.tick(ds, now=1001.0)
check(_cnt(35, "give_food") == _f0 + 1 and story.inventory.get("ORAN_BERRY") == 1 and (_cl.x, _cl.y) == (px + 2, py)
      and not _cl.alert, "food thrown: it stays put eating, unaware - given food counts, one Berry used")
FA.tick(ds, now=1000.0 + FA.FOOD_S + 1)
check(not getattr(_cl, "_hi_pin", None), "its meal over: it moves again")
_ma = _wild(66, (px + 1, py + 1))
HTM.dress(_ma)
_s0 = _cnt(66, "stun_with_items")
FA.throw(ds, _ma, "BALL_OF_MUD", "stun")
check(_cnt(66, "stun_with_items") == _s0 + 1 and FA.pinned(_ma) and not _ma.alert, "a Ball of Mud: Machop stunned (counted)")
_ab = _wild(63, (px - 2, py))
_c0 = _cnt(63, "scare_with_scatter_bang")
FA.throw(ds, _ab, "SCATTER_BANG", "scare")
check(_ab not in f.movers and _cnt(63, "scare_with_scatter_bang") == _c0 + 1, "a Scatter Bang: Abra runs off (counted)")
_pt = _GC.part
_GC.part = lambda t=None: "night"
_vx = _wild(37, (px + 3, py))
HTM.dress(_vx)
_vx._hi_temper = "skittish"
class _R0(random.Random):
    def random(self): return 0.0
check(FA.maybe_sleep(_vx, _R0()) and FA.asleep(_vx), "night: a Vulpix asleep where it spawned")
_al = _wild(37, (px + 4, py)); _al.payload.make_alpha()
check(not FA.maybe_sleep(_al, _R0()), "an alpha never sleeps")
f.movers.remove(_al)
HTM.tick(ds, now=500.0); HTM.tick(ds, now=500.0 + HTM.FLEE_S * 3)
check(_vx in f.movers, "asleep, a skittish one doesn't run")
_GC.part = _pt
_z0 = _cnt(37, "catch_sleeping")
ds.encounter, ds.mode = _vx, "CHOICE"
HR.tick(ds)
_vx.payload.caught_ball = "POKE_BALL"
ds.encounter, ds.mode = None, "MAP"
HR.tick(ds)
check(_cnt(37, "catch_sleeping") == _z0 + 1, "caught while it slept: counted")
_n0 = len(f.movers)
_lp = FA.picked(ds, (px, py), "WOOD", _R0())
check(_lp is not None and _lp in f.movers and HR.species(_lp.payload) in FA._pool("tree") and _lp.alert,
      f"Wood picked from a tree: a {getattr(_lp and _lp.payload, 'display_name', None)} leaps out, having seen you")
_lo = FA.picked(ds, (px, py), "IRON_CHUNK", _R0())
check(_lo is not None and HR.species(_lo.payload) in FA._pool("ore") and _cnt(HR.species(_lo.payload), "leap_from_ore") >= 1,
      "an ore deposit's Iron Chunk: one leaps out of the ore (counted)")
check(FA.picked(ds, (px, py), "MEDICINAL_LEEK", _R0()) is None, "a plant: nothing leaps out")
check(FA.shiny_rolls(g, 399) == 3 and FA.shiny_rolls(g, 41) in (1, 2), "shiny odds: Bidoof's research Perfect - three rolls")
print("19) The encyclopedia's oddities: materials by the lakes, the Heartwood's Bibarel, hiding, the Reverie's points (12-15)")
from src.world import hisui_craft as _HC19, hisui_spawns as _HS19, hisui_reverie as _HR19
_sp19 = _HC19.data()["spots"]
_five = ("LAKE_ACUITY", "LAKE_VALOR", "LAKE_VERITY", "SOLACEON_RUINS", "WAYWARD_CAVE")
check(not any(k in _sp19 for k in _five) and sum(len(_sp19.get("HISUI_" + k, {})) for k in _five) == 103,
      "materials lie on Hisui's lakes, ruins and cave, none under Sinnoh's names")
check(all(_tm[k] for k in _sp19) and not [k for k in _sp19 if "HISUI_" + k in _tm], "every material map is Hisui's own")
check(all(x[3] > 1 for k in _HS19.data() for sp in _HS19.of(k) for x in sp["slots"]), "no wild Pokemon at Lv 1 (the Heartwood's alpha Bibarel)")
story.current_area_key = "HORSESHOE_PLAINS"
ds = walked("HORSESHOE_PLAINS", (51, 67))
f = ds.run.floor
px, py = ds.run.player
f.movers[:] = [m for m in f.movers if m.kind != "wild"]
for _k in [t[1] for t in FA.throwables(story)]:
    story.inventory.pop(_k, None)
story.inventory.update({"SMOKE_BOMB": 1, "STEALTH_SPRAY": 1})
ds.mode, ds.encounter = "MAP", None
check(FA.act(ds) is None, "nothing wild about: no HIDE button")
_w = _wild(35, (px + 4, py))
_w.alert = True
_a = FA.act(ds)
check(_a is not None and _a[0] == "HIDE", "one about, a Smoke Bomb carried: HIDE")
_s = ds.run.SIGHT
FA.hide(ds, "SMOKE_BOMB", now=1000.0)
check(ds.run.SIGHT == 0 and not _w.alert and "SMOKE_BOMB" not in story.inventory, "smoke: it loses sight of you, the bomb used up")
FA.tick(ds, now=1000.0 + FA.SMOKE_S - 1)
_still = ds.run.SIGHT
FA.tick(ds, now=1000.0 + FA.SMOKE_S + 1)
check(_still == 0 and ds.run.SIGHT == _s, "the smoke clears: they see as before")
FA.hide(ds, "STEALTH_SPRAY", now=2000.0)
check(ds.run.SIGHT == FA.SPRAY_SIGHT < _s, "Stealth Spray: noticed only close by")
FA.tick(ds, now=2000.0 + FA.SPRAY_S + 1)
check(ds.run.SIGHT == _s, "it wears off")
_fl19 = _HR19._flags(g)
_keep = {k: _fl19.get(k) for k in (_HR19.RUN, _HR19.WON, _HR19.BEST)}
_fl19[_HR19.RUN] = {"wins": 0, "points": 0, "pending": [0, 0, 3], "double": True}
_fl19[_HR19.WON] = True
_ln = _HR19._resolve(g)
check(_fl19[_HR19.RUN]["points"] == 6 and "thee 6 points" in _ln[0], f"double points: the line says what you got ({_ln[0]})")
for _k, _v in _keep.items():
    _fl19.pop(_k, None)
    if _v is not None:
        _fl19[_k] = _v
print(f"##### {len(fails)} failures")

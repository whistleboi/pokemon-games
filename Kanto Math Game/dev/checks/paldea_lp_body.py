# Paldea's League Points, materials and TM Machine, daily hidden items and mass outbreaks (F9, 12-12): src/world/paldea_lp.py,
# daily_hidden.py, paldea_outbreaks.py. By the player's way: a wild battle won leaves materials, the machine beside each Center
# trades them and makes a TM; a hidden item is back the next day; an outbreak fills its area, raises the Shiny chance and ends.
#   bash dev/checks/run.sh paldea_lp
fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m, flush=True)
    if not c:
        fails.append(m)


def settle(n):
    for _ in range(n):
        g.current_state.update()


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
story.current_area_key = "PALDEA_AREA_TWO"
story.story_flags["received_starter_paldea"] = True
import json, random
from src.world import paldea_lp as LP, daily_hidden as DH, paldea_outbreaks as OB
from src.pokemon import tms as TM
T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
F = story.story_flags

print("1) the data")
D = LP.data()
check(len(D["tm"]) == 229 and all(k in TM.table(g) for k in D["tm"]), f"{len(D['tm'])} recipes, each a TM we have")
check(all(m in D["materials"] for r in D["tm"].values() for m, _n in r["mats"]), "every recipe's material is one")
check(all(m in set(D["drops"].values()) for r in D["tm"].values() for m, _n in r["mats"]), "every recipe's material is dropped by someone")
AD = g.loader.area_data
wild = {int(s) for a in AD["STORY_PROGRESSION"].values() if isinstance(a, dict) and str(a.get("region", "")).upper() == "PALDEA"
        for s in (AD.get(a.get("wild_pool_percentages") or "") or {}) if str(s).isdigit() and int(s) <= 1025}
from src.pokemon import balance as _bal
none = sorted(s for s in wild if str(s) not in D["drops"] and not _bal.is_legendary(s))
PARADOX = set(range(984, 996)) | set(range(1005, 1011)) | set(range(1020, 1024))
check(not [s for s in none if s not in PARADOX and s not in (582, 583, 584, 626, 999, 1000)], f"every ordinary wild Pokemon of Paldea ({len(wild)}) drops a material (none from {none}; Vanillite's line and Bouffalant aren't in Scarlet)")

print("2) a wild battle won")
from src.states.overworld.route import PlayState as _PS
story.current_area_key, story.last_area_key = "PALDEA_AREA_TWO", "PALDEA_MESAGOZA"
story.player_team = [mk(6)]
g.change_state(_PS(g)); settle(5); g.states["play"] = g.current_state
F.pop(LP.MATS_FLAG, None); F[LP.LP_FLAG] = 0
story.player_team = [mk(6)]; story.player_team[0].level = 60
b = WildBattleState(g, mk(915), "PALDEA_AREA_TWO")
g.change_state(b)
b.opponent_hp = b.opponent_pokemon.current_hp = 0
b.trigger_outro(True)
st = b._back_to_map()
check(sum(LP.materials(story).values()) in (1, 2, 3) and "Lechonk Hair" in LP.materials(story), f"a Lechonk knocked out: {LP.materials(story)}")
check("Lechonk Hair" in getattr(st, "toast", ""), f"said on the map: {getattr(st, 'toast', None)!r}")
b2 = WildBattleState(g, mk(915), "PALDEA_AREA_TWO"); n0 = dict(LP.materials(story)); b2._back_to_map()
check(LP.materials(story) == n0, "run from: nothing")

print("2b) the dex: chests, armor, Clavell's other two")
from src.world import paldea_others as DX
from src.pokemon import evolution as EVO
story.enter_region("PALDEA"); story.current_area_key = "PALDEA_AREA_TWO"
gm = mk(999); gm.evo_due = True
story.story_flags[LP.MATS_FLAG] = {}
check("GHOLDENGO" not in str(EVO.ready_evolutions(g, gm)).upper(), "Gimmighoul without its coins stays")
for _ in range(16):
    LP.won_over(g, [gm])
check(LP.materials(story)[DX.COIN] >= 999 and EVO.ready_evolutions(g, gm), f"16 chests: {LP.materials(story)[DX.COIN]} coins, and it can evolve")
from src.states.systems.evolution_scene import EvolutionState as _EV
sc = _EV.__new__(_EV); sc.game, sc.pokemon, sc.evolution_id = g, gm, 1000
try:
    sc.evolve_yes()
except AttributeError:
    pass   # (the scene's buttons aren't made here)
check(LP.materials(story).get(DX.COIN, 0) == 0, "the coins are spent")
check("Bring me ten" in DX.swap(g)[0], "the collector asks for ten")
LP.add_material(story, "Bronzor Fragment", 11); LP.add_material(story, "Sinistea Chip", 10)
DX.swap(g)
check(story.inventory.get("AUSPICIOUS_ARMOR") and story.inventory.get("MALICIOUS_ARMOR") and LP.materials(story).get("Bronzor Fragment") == 1, "both armors swapped for")
check([x[2].get("item") for x in EVO.evolution_options(g, mk(935))] == ["AUSPICIOUS_ARMOR", "MALICIOUS_ARMOR"], "Charcadet's two armors")
story.story_flags["starter_paldea"] = 909
n0 = {p.id for p in story.player_team + [q for q in story.pc_pokemon if q]}
ln = DX.starters(g)
check({p.id for p in story.player_team + [q for q in story.pc_pokemon if q]} - n0 == {906, 912} and len(DX.starters(g)) == 1, f"{ln[2:]}, once")
story.player_team = story.player_team[:1]
print("3) the TM Machine")
machines = [(k, p) for k, m in T.items() for q in m.get("people") or [] for p in (q if isinstance(q, list) else [q])
            if isinstance(p, dict) and (p.get("event") or {}).get("world") == "paldea_lp"]
check(len(machines) >= 45, f"{len(machines)} TM Machines on the maps")
from src.states.tm_machine import TMMachineState
from src.states.overworld import common as _C
for k in list(story.inventory):
    if TM.is_tm(k):
        story.inventory[k] = 0
home = g.current_state
LP.event(home if hasattr(home, "game") else st, {"machine": True}, [], lambda l: None)
ms = g.current_state
check(isinstance(ms, TMMachineState) and len(ms.list) > 20, f"its screen: {len(getattr(ms, 'list', []))} recipes open with {LP.bosses(story)} Team Star bosses beaten")
check(all(r["lp"] <= LP.OPEN_LP[LP.bosses(story)] for _a, _b, r in ms.list), "none dearer than your story allows")
kind, key, rec = next(c for c in ms.list if c[2]["mats"])
ms.buy((kind, key, rec))
check(not story.inventory.get(key) and "need" in ms.message, f"short of it all: {ms.message}")
for m, n in rec["mats"]:
    LP.add_material(story, m, n)
LP.add_lp(story, rec["lp"] + 5)
ms.buy((kind, key, rec))
check(story.inventory.get(key) == 1 and LP.lp(story) == 5, f"made: {ms.message}")
check(key not in [c[1] for c in ms.list], "and off the list")
LP.add_material(story, "Lechonk Hair", 5); n = LP.materials(story)["Lechonk Hair"]
ms._swap(); ms.draw(); ms.buy(next(c for c in ms.list if c[1] == "Lechonk Hair"))
check(LP.lp(story) == 5 + n * LP.worth("Lechonk Hair") and "Lechonk Hair" not in LP.materials(story), f"traded: {ms.message}")
pygame.image.save(g.screen, "dev/checks/out/paldea_tm_materials.png")
ms._swap(); ms.draw(); pygame.image.save(g.screen, "dev/checks/out/paldea_tm_machine.png")
feat = LP._feat_tms(g)
check(feat and not feat & {c[1] for c in ms.list}, f"the Feats' TMs stay theirs ({len(feat)})")
L = []
_C._give_items(g, story, {"gift_item": {"lp": 5000}}, L)
check(any("5,000 League Points" in x for x in L), f"a gift of LP: {L}")

print("4) hidden items, new each day")
hid = {"5,5": "POTION", "7,7": "REVIVE"}; fl = "hidden_PALDEA_AREA_TWO_0_5_5"
F.pop(fl, None)
check(not DH.found(story, fl) and DH.today(story, hid, fl, "POTION") == "POTION", "its own item the first time")
DH.mark(story, fl); check(DH.found(story, fl), "found: gone for today")
F[fl] -= 1; check(not DH.found(story, fl) and DH.today(story, hid, fl, "POTION") in hid.values(), "back the next day")
F[fl] = True; check(not DH.found(story, fl), "an older save's find comes back too")
_r = story.get_current_region; story.get_current_region = lambda: "HOENN"
check(DH.found(story, fl), "another region's stay found"); del story.get_current_region; F.pop(fl)

print("5) mass outbreaks")
F.pop(OB.FLAG, None)
t = OB.today(g)
check(len([a for a in t if a.startswith("PALDEA_")]) == 4, f"today: {t}")
F["pd_kt_arrived"] = F["pd_bb_flown"] = True
days = {}
import datetime as _dt
for d in range(60):
    day = (_dt.date(2026, 1, 1) + _dt.timedelta(d)).isoformat()
    for a, s in OB.today(g, day).items(): days.setdefault(a, set()).add(s)
check(len(days) >= 35 and all(OB._fit(g, s) for v in days.values() for s in v), f"over 60 days: {len(days)} areas, {len(set().union(*days.values()))} species")
t = OB.today(g); area, sp = next((a, s) for a, s in t.items() if a.startswith("PALDEA_"))
story.current_area_key = area
from src.world import swarms as _sw
pool = {"915": 50, "921": 50}
got = _sw.adjust(g, pool, area)
check(abs(got[str(sp)] / sum(got.values()) - OB.SHARE) < 0.05 and _sw.adjust(g, pool, area, "surf") == pool, f"{area}: {OB.name(g, sp)} is {got[str(sp)] / sum(got.values()):.0%} of its wild Pokemon")
bi = [a for a in t if a in OB.TERARIUM]; check(len(bi) == 2, f"and the Terarium's: {bi}")
check(OB.banner(g, area).startswith("Mass outbreak") and OB.rolls(g, area) == 1, OB.banner(g, area))
said = []
for i in range(OB.END):
    s = LP.won_over(g, [mk(sp)])
    if "outbreak" in s: said.append((i + 1, s.split("!")[-2].strip()))
    if i + 1 in OB.STEPS: check(OB.shiny_times(g, sp) == OB.STEPS.index(i + 1) + 2, f"after {i + 1}: {OB.shiny_times(g, sp)} Shiny rolls")
check([n for n, _s in said] == [*OB.STEPS, OB.END] and OB.here(g, area) is None and _sw.adjust(g, pool, area) == pool, f"{said}")
check(not any(OB.name(g, sp) in x and "at" in x and x.startswith(OB.name(g, sp) + " at " + AD["STORY_PROGRESSION"][area]["route_name"]) for x in OB.news(g)), f"the news: {OB.news(g)}")
print(f"##### {len(fails)} failures")

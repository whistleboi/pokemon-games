# Galar canon gaps, G9 (12-15, ROADMAP_GALAR "Canon gaps"): the Gym uniforms (each Leader's, the Champion's) worn from a
# boutique's fitting room and walked on Sprites' sheets; Ballonlea's TM Acrobatics for Fire colours; the Rotomi's Card
# Maker with Shield's own League Card art (unlocks, coatings' prices, printing). Lean: a fresh Shield game, no save.
#   bash dev/checks/run.sh galar_g9
import json
import os
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() uses them)
from src.world import galar_card as gc

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
story.enter_region("GALAR")
F = story.story_flags
F.update({"starter_galar": 810, "galar_version": "SHIELD"})
story.current_area_key = "WEDGEHURST"
g.player_character = "red"
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


def people(m):
    for o in m.get("people", []):
        for c in (o if isinstance(o, list) else [o]):
            if isinstance(c, dict):
                yield c


print("1) the art and the tables")
_d = "assets/graphics/galar_card"
_need = (["bg_%02d.jpg" % i for i in range(len(gc.BACKGROUNDS))] + ["fx_%02d.png" % i for i in range(len(gc.EFFECTS))]
         + ["fr_%02d.png" % i for i in range(len(gc.FRAMES))] + ["co_%02d.png" % i for i in range(len(gc.COATINGS))])
_miss = [n for n in _need if not os.path.exists(os.path.join(_d, n))]
check(not _miss and len(gc.BACKGROUNDS) == 82 and len(gc.EFFECTS) == 26 and len(gc.FRAMES) == 28,
      f"Shield's card art: 82 backgrounds, 26 effects, 28 frames, 9 coatings ({_miss[:4]})")
check([n for n, p, _ in gc.COATINGS if p] and gc.COATINGS[-1][1] == 5500, "the foils' prices (Brilliant Foil $5,500)")

print("2) uniforms")
check(gc.owned(story) == [] and gc.worn(story) is None, "none before a badge")
story.badges["GALAR"] = ["GRASS", "WATER", "FIRE"]
check(gc.owned(story) == ["grass", "water", "fire"], f"each beaten Leader's ({gc.owned(story)})")
check(not gc.wear(story, "dragon") and gc.wear(story, "fire") and gc.worn(story) == "fire", "wear only what you've earned")
from src.states.overworld.dungeon import sprite_map
_sm = sprite_map(g)
_u = gc.uniform_sheet(g, _sm["players"]["male"])
check(_u == _sm["players_uniform"]["male"]["fire"], f"Red walks in the Fire uniform's sheet ({_u}, {story.get_current_region()}, {F.get('gl_uniform')})")
check(gc.uniform_sheet(g, "hg_hero.png") == "hg_hero.png", "a look with no uniform sheet keeps its own")
story.current_area_key = "PALLET_TOWN"
check(gc.uniform_sheet(g, _sm["players"]["male"]) == _sm["players"]["male"], "outside Galar: your own clothes")
story.current_area_key = "WEDGEHURST"
F["beat_galar_champion"] = True
check("champion" in gc.owned(story), "the Champion's uniform once you're Champion")
F.pop("beat_galar_champion")
_clerks = [(t, c) for t, m in _tm.items() if isinstance(m, dict) for r in [m] + list((m.get("rooms") or {}).values()) + [_tm.get(v) for v in (m.get("rooms") or {}).values() if isinstance(v, str)]
           if isinstance(r, dict) for c in people(r) if isinstance(c.get("event"), dict) and c["event"].get("fitting")]
check(len(_clerks) == 5, f"five boutique clerks run the fitting room ({sorted({t for t, _ in _clerks})})")
gc.wear(story, None)
st = town("WEDGEHURST", (20, 20))
from src.world import galar_jobs
said.clear()
gc.event(st, {"fitting": True}, ["Clerk: Hi!"], lambda l: said.extend(l))
cur = until(["PickListState"])
check(cur is not None and cur.title == "FITTING ROOM" and len(cur.choices) == 4, "the fitting room lists your clothes + uniforms")
cur.pick("water"); settle(10)
check(gc.worn(story) == "water", "changed into the Water uniform")

print("3) Ballonlea's TM Acrobatics")
_art = [c for c in people(_tm["BALLONLEA"]) if isinstance(c.get("event"), dict) and c["event"].get("acrobatics")]
check(len(_art) == 1, "the artist by the southern house")
out = []
gc.event(st, {"acrobatics": True}, ["Artist: hi"], lambda l: out.extend(l))
check(not story.inventory.get("TM014") and out == ["Artist: hi"], "not in Water colours")
gc.wear(story, "fire"); out = []
gc.event(st, {"acrobatics": True}, [], lambda l: out.extend(l))
check(story.inventory.get("TM014") == 1 and any("Acrobatics" in x for x in out), "in the Fire uniform: TM014 Acrobatics")
gc.event(st, {"acrobatics": True}, [], lambda l: out.extend(l))
check(story.inventory.get("TM014") == 1, "only once")

print("4) the League Card")
story.badges["GALAR"] = []
_bg0 = [i for i, _ in gc.choices(story, "bg")]
check(0 in _bg0 and 6 not in _bg0 and 14 not in _bg0, "a new Trainer: the starting backgrounds only")
story.badges["GALAR"] = ["GRASS", "WATER", "FIRE", "GHOST"]
_bg = [i for i, _ in gc.choices(story, "bg")]
check(14 in _bg and 19 in _bg and 34 not in _bg, "Hulbury and Hammerlocke backgrounds by your badges, not Wyndon")
_fx = [i for i, _ in gc.choices(story, "fx")]
check(0 in _fx and 4 in _fx and 3 not in _fx and gc.NO_FX in _fx, "effects: Ghost's action lines, Fire's fire; not the Dragon's")
check(gc.stars(story) == 3, f"stars: registered, 3 and 4 badges ({gc.stars(story)})")
story.money = 3000
c0 = dict(gc.card(story))
ok, line = gc.make(g, dict(c0, bg=14, fx=4, fr=5, co=2, num=123))
check(ok and story.money == 2500 and gc.card(story)["bg"] == 14 and gc.card(story)["num"] == 123
      and gc.card(story)["made"] == c0["made"] + 1, f"printed: Checkered Foil for $500 ({story.money})")
ok, _ = gc.make(g, dict(gc.card(story), bg=0))
check(ok and story.money == 2500, "the same coating again: free")
story.money = 100
ok, _ = gc.make(g, dict(gc.card(story), co=3))
check(not ok and gc.card(story)["co"] == 2, "a foil you can't pay for isn't printed")
surf = gc.render(g)
check(surf.get_size() == (gc.CARD_W, gc.CARD_H), "the card draws")
cur_state = g.current_state
galar_jobs.event(st, {}, [], lambda l: None)
cur = until(["PickListState"])
check(cur is not None and any(v == "card_make" for _, v in cur.choices), "the Rotomi offers the Card Maker")
cur.pick("card_make"); settle(3)
check(type(g.current_state).__name__ == "LeagueCardState", f"the Card Maker opens ({type(g.current_state).__name__})")

print(f"##### {len(fails)} failures")

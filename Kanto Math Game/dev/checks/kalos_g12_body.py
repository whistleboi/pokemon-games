# Kalos canon gap G12 (12-14/15, ROADMAP_KALOS "Canon gaps", the hub's go with Jordan away): Legends: Z-A's Mega Dimension
# on our Lumiose - Ansha and Hoopa at Hotel Z, the Rust Syndicate's Hyperspace survey (Survey Points from the rift cores),
# the Rogue Mega arenas through distortions into Hyperspace Lumiose, the tag battles, Darkrai / Groudon / Kyogre / Rayquaza
# through Ansha's special donuts in two phases, EX3's Mega Zeraora through the Plasma-Glazed Donut.
# src/world/kalos_mega_dimension.py; builder dev/builders/town_maps/kalos.py "G12". Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_g12
import json

from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)
from src.world import kalos_mega_dimension as zmd, donuts

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def shot(name):
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_g12_{name}.png")


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
g.data.save = lambda *a, **k: None
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState", "WildBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "LUMIOSE"
flags.update({"lumiose_active": True, "za_started": True, "received_starter_lumiose": True, "za_starter": 152,
              "move_offer_lumiose": True})   # (Mom's call after the title is another suite's)
flags.update({"za_mm%02d" % n: True for n in range(1, 43)})
story.current_area_key = "LUMIOSE_CITY"
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
for _k, _m in _tm.items():   # (the Z-A story's own scenes all seen: a save after Main Mission 42)
    if _k.startswith("LUMIOSE") or _k.startswith("HYPERSPACE"):
        for _part in [_m] + list((_m.get("rooms") or {}).values()):
            for _sc in _part.get("scenes") or []:
                if _sc.get("flag") and not str(_sc["flag"]).startswith("zmd_"):
                    flags[_sc["flag"]] = True


def opts(o):
    return o.get("any") if isinstance(o, dict) and "any" in o else o if isinstance(o, list) else [o]


def where(area, text, room=None, need=None):
    """(the person's tile, an open tile beside them, the option) - the first option called text (holding need)."""
    m = _tm[area]["rooms"][room] if room else _tm[area]
    ns = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    for (x, y), o in zip(ns, m["people"]):
        for c in opts(o):
            if isinstance(c, dict) and str(c.get("text", "")).rstrip() == text and (need is None or need in json.dumps(c)):
                side = next(((a, b) for a, b in ((x, y + 1), (x - 1, y), (x + 1, y), (x, y - 1)) if m["art"][b][a] == "."), None)
                return (x, y), side, c
    return None, None, None


def meet(area, text, room=None, need=None):
    _p, side, _c = where(area, text, room, need)
    if side is None:
        check(False, f"{text} stands in {area} {room or ''}")
        return None
    st = town(area, side, room=room)
    said.clear(); talk(st, text); settle(80)
    return st


def fight():
    cur = until(BATTLES, 1500)
    t = team_of(cur)
    b = getattr(cur, "next_state", None) or cur
    if type(cur).__name__ in BATTLES:
        win(cur)
    return t, b


def figure(text):
    """Talk to someone on the walked map you're on (Hyperspace)."""
    st = g.current_state
    mv = next((m for m in st.run.floor.movers if isinstance(m.payload, dict) and str(m.payload.get("text", "")).rstrip() == text
               and st._shown(m.payload)), None) if hasattr(st, "_shown") else \
        next((m for m in st.run.floor.movers if isinstance(m.payload, dict) and str(m.payload.get("text", "")).rstrip() == text), None)
    if mv is None:
        return False
    said.clear(); st._use_figure(mv); settle(80)
    return True


def through(area, text="Distortion", need=None):
    """Step through a distortion on a Lumiose street: -> the Hyperspace state (or whatever came up)."""
    meet(area, text, need=need)
    return until(("HyperspaceState",), 900)


print("1) the data: every arena, the battles")
for k in ("LUMIOSE_CITY", "LUMIOSE_SOUTH_WEST", "LUMIOSE_NORTH", "LUMIOSE_NORTH_EAST", "LUMIOSE_PLAZAS", "LUMIOSE_PLAZAS_SOUTH",
          "LUMIOSE_CENTRICO"):
    check(_tm["HYPERSPACE_" + k].get("people") is not None, f"Hyperspace's copy of {k} is there")
rogues = {}
for k, m in _tm.items():
    if k.startswith("HYPERSPACE_LUMIOSE"):
        for o in m.get("people") or []:
            for c in opts(o):
                b = (c.get("event") or {}).get("battle") if isinstance(c, dict) else None
                if b:
                    rogues[c["text"]] = (k, b)
want = {"Rogue Mega Absol Z": 86, "Rogue Mega Staraptor": 88, "Rogue Mega Tatsugiri": 91, "Rogue Mega Meowstic": 92,
        "Rogue Mega Heatran": 96, "Rogue Mega Crabominable": 87, "Darkrai": 100, "Groudon": 100, "Kyogre": 100, "Rayquaza": 100,
        "Mankey": 86}
for name, lv in want.items():
    k, b = rogues.get(name, (None, {}))
    check(b and set(b.get("levels") or []) == {lv}, f"{name} in {k}, Lv. {lv} (Z-A's level on our scale; {b.get('levels') if b else None})")
for name in ("Darkrai", "Rayquaza", "Groudon", "Kyogre"):
    hf = ((rogues.get(name, (0, {}))[1].get("battle_options") or {}).get("hp_forms") or [{}])[0]
    check(hf.get("below") == 0.5 and hf.get("form"), f"{name}: two phases, Mega / Primal at half HP ({(hf.get('form') or {}).get('form')})")
check(rogues["Rogue Mega Absol Z"][1].get("mega_form") == {"359": "mega_z"}, "Absol: Mega Absol Z")
tags = 0
for k in ("LUMIOSE_PLAZAS", "LUMIOSE_NORTH_EAST"):
    for o in _tm[k]["people"]:
        for c in opts(o):
            bo = (((c.get("event") or {}).get("battle") or {}).get("battle_options") or {}) if isinstance(c, dict) else {}
            if bo.get("partner") and bo.get("second_trainer") and "zmd_" in json.dumps(c):
                tags += 1
for o in _tm["LUMIOSE_CITY"]["rooms"]["rust"]["people"]:
    for c in opts(o):
        if isinstance(c, dict) and ((c.get("event") or {}).get("battle") or {}).get("battle_options", {}).get("second_trainer"):
            tags += 1
check(tags == 6 + 2 + 1, f"the tag battles: Grisham + Tarragon (by partner and starter), Lebanne + Gwynn, Jacinthe + Griselle, Canari + Ivor ({tags})")
check(zmd.za_level(105) == 86 and zmd.za_level(200) == 100 and zmd.za_level(50) == 50, "Z-A's 105-200 on our 85-100")

print("2) Side Mission 122: Ansha, the butter, Ansha's shop")
st = town("LUMIOSE_PLAZAS", (3, 10), room="hotel_z"); settle(200)
check(flags.get("zmd_ansha") and "Ansha" in heard(), f"Hotel Z: Ansha and Hoopa ({heard()[:60]})")
meet("LUMIOSE_PLAZAS", "Baker's stall", need="za_starter:152")
t, b = fight()
check(flags.get("zmd_butter") and 6 in [s for s, _ in t], f"the butter: a tag battle beside Taunie, Grisham's Charizard ({t})")
st = town("LUMIOSE_PLAZAS", (3, 10), room="hotel_z"); settle(200)
check(flags.get("zmd_shop"), "Ansha sets up shop in the lobby")
check(st._shown(next(c for o in st.people.values() for c in opts(o) if isinstance(c, dict) and c.get("text") == "Ansha")),
      "Ansha bakes there (DONUT)")
shot("01_ansha")

print("3) the first distortion: Hoopa's ring by the Dojo")
cur = through("LUMIOSE_NORTH_EAST", "Hoopa's ring")
check(type(cur).__name__ != "HyperspaceState" and "donut" in heard(), f"no donut: Hoopa won't open it ({heard()[:70]})")
flags[donuts.FLAG] = {"name": "Plain Donut", "taste": "sweet", "stars": 0}
cur = through("LUMIOSE_NORTH_EAST", "Hoopa's ring")
check(type(cur).__name__ == "HyperspaceState" and cur.area_key == "HYPERSPACE_LUMIOSE_NORTH_EAST" and not flags.get(donuts.FLAG),
      f"a donut: into Hyperspace Lumiose, the same spot ({type(cur).__name__}, {getattr(cur, 'area_key', None)})")
shot("02_hyperspace")
check(figure("Mankey"), "the angry Mankey, beside you")
t, b = fight()
check(flags.get("zmd_mankey") and t and t[0][0] == 56, f"the Mankey troop ({t})")
settle(300); cur = until(("CityState",), 900); settle(100)
check(flags.get("zmd_hm0") and story.current_area_key == "LUMIOSE_NORTH_EAST" and type(cur).__name__ in ("CityState", "WalkTownState"),
      f"Ansha: not here. Back on the street ({story.current_area_key}, {type(cur).__name__})")
check(not flags.get(donuts.RUN), "the run's over")

print("4) the survey: Corbeau, the points, Korrina")
balls = getattr(story, "balls", 0)
town("LUMIOSE_CITY", (8, 9), room="rust"); settle(200)
check(flags.get("zmd_hm1"), "the Rust Syndicate: the survey begins (Ultra Balls)")
check(zmd.add_core(story, 1) == 8000 and zmd.points(story) == 8000, f"a 1-star core: 8,000 Survey Points ({zmd.points(story)})")
meet("LUMIOSE_CITY", "Corbeau", room="rust", need="survey:7000\", \"not:zmd_hm1_call")
check(flags.get("zmd_hm1_call") and "Korrina" in heard(), f"7,000: Corbeau sends you to Korrina ({heard()[:60]})")
meet("LUMIOSE_CENTRICO", "Korrina")
t, b = fight()
lu = next((p for p in (getattr(b, "opponent_team", None) or []) if int(p.id) == 448), None)
check(flags.get("zmd_korrina") and lu is not None and getattr(lu, "mega_form", None) == "mega_z" and {l for _, l in t} == {85},
      f"Korrina, Lv. 85, her Lucario Mega Lucario Z ({t}, {getattr(lu, 'mega_form', None)})")

print("5) Rogue Mega Absol Z")
flags[donuts.FLAG] = {"name": "Plain Donut", "taste": "sour", "stars": 0}
n0 = len(story.player_team) + len(getattr(story, "pc_box", []) or [])
cur = through("LUMIOSE_CENTRICO", "Distortion", need="zmd_korrina")
check(type(cur).__name__ == "HyperspaceState" and cur.area_key == "HYPERSPACE_LUMIOSE_CENTRICO", f"into Hyperspace Centrico ({getattr(cur, 'area_key', None)})")
check(figure("Rogue Mega Absol Z"), "the Rogue, beside you")
shot("03_absol")
t, b = fight()
check(flags.get("zmd_absol") and t == [(359, 86)], f"Rogue Mega Absol Z ({t})")
settle(300); until(("CityState",), 900); settle(100)
caught = [p for p in list(story.player_team) + list(getattr(story, "pc_box", []) or []) if int(p.id) == 359]
check(flags.get("zmd_hm1_done") and caught and story.current_area_key == "LUMIOSE_CENTRICO",
      f"calm: caught, back in Centrico ({len(caught)}, {story.current_area_key})")
check(story.get_bag().get("ABSOLITE_Z", 0) >= 1 if hasattr(story, "get_bag") else True, "the Absolite Z")

print("6) the special donuts and Darkrai")
check(zmd.special(story, ["WATMEL_BERRY", "PINAP_BERRY", "BELUE_BERRY"]) is None, "no recipe yet: no Bad Dreams Cruller")
flags.update({k: True for k in ("zmd_lebanne", "zmd_hm3", "zmd_hm3_done", "zmd_musee", "zmd_boom", "zmd_hm6", "zmd_hm6_done",
                                "zmd_naveen", "zmd_hm8", "zmd_unstoppable", "zmd_hm8_done", "zmd_hm9", "zmd_hm9_done",
                                "zmd_midnight", "zmd_hm9_balls", "zmd_crabs_done", "zmd_ring_gift", "zmd_letter_out")})
town("LUMIOSE_CITY", (8, 9), room="rust"); settle(200)
check(flags.get("zmd_hm11") and "one Pokemon" in heard(), f"Hyperspace is kept alive by one Pokemon ({heard()[-80:]})")
flags[zmd.SURVEY] = 50000
meet("LUMIOSE_CITY", "Corbeau", room="rust", need="survey:50000\", \"not:zmd_epice")
check(flags.get("zmd_epice"), "50,000: the Epice Noire")
d = zmd.special(story, ["WATMEL_BERRY", "PINAP_BERRY", "BELUE_BERRY"])
check(d and d["special"] == "cruller", f"three star berries: the Bad Dreams Cruller ({d and d['name']})")
flags[donuts.FLAG] = {"name": "Plain Donut", "taste": "sweet", "stars": 0}
cur = through("LUMIOSE_CENTRICO", "Distortion", need="zmd_epice")
check(type(cur).__name__ != "HyperspaceState" and "Bad Dreams Cruller" in heard(), "a plain donut won't do")
flags[donuts.FLAG] = d
cur = through("LUMIOSE_CENTRICO", "Distortion", need="zmd_epice")
check(type(cur).__name__ == "HyperspaceState" and figure("Darkrai"), "the Cruller: Darkrai, over Prism Tower")
shot("04_darkrai")
t, b = fight()
check(flags.get("zmd_darkrai_b") and t == [(491, 100)], f"Darkrai, Lv. 100 ({t})")
settle(300); until(("CityState",), 900); settle(100)
check(flags.get("zmd_darkrai") and any(int(p.id) == 491 for p in list(story.player_team) + list(getattr(story, "pc_box", []) or [])),
      "Darkrai caught, Darkranite")
check(zmd.special(story, ["WATMEL_BERRY", "PINAP_BERRY", "BELUE_BERRY"]) is None, "the Cruller's done its job")

print("7) EX3: the Plasma-Glazed Donut, Mega Zeraora")
flags.update({"za_ex1": True, "za_ex2": True, "zmd_rayquaza": True, "za_ex3_candy": True})
town("LUMIOSE_PLAZAS", (3, 10), room="hotel_z"); settle(200)
check(flags.get("zmd_candy"), "the Popping Candy to Ansha: the Plasma recipe")
p, side, c = where("LUMIOSE_NORTH_EAST", "Portal", need="za_ex3_rogue")
st = town("LUMIOSE_NORTH_EAST", side)
check(not st._shown(c), "no Plasma donut: no portal battle")
flags[donuts.FLAG] = zmd.special(story, ["BELUE_BERRY", "DURIN_BERRY", "PINAP_BERRY"])
meet("LUMIOSE_NORTH_EAST", "Portal", need="za_ex3_rogue")
t, b = fight()
check(flags.get("za_ex3_rogue") and t == [(807, 100)], f"Rogue Mega Zeraora ({t}; {heard()[:90]})")
settle(200)

print("8) Ansha says each legend's recipe while it's needed")
_old = {k: flags.pop(k, None) for k in ("zmd_salt", "zmd_oil", "zmd_groudon", "zmd_kyogre", "zmd_rayquaza", donuts.FLAG)}
check(not zmd.recipe_lines(story), "before Grisham's salt: nothing")
flags["zmd_salt"] = True
check(zmd.recipe_lines(story) == zmd.RECIPE_LINES["omega"] + zmd.RECIPE_LINES["alpha"], "the salt: the Omega and the Alpha")
flags["zmd_groudon"] = True
check(zmd.recipe_lines(story) == zmd.RECIPE_LINES["alpha"], "Groudon caught: only the Alpha")
flags.update({"zmd_kyogre": True, "zmd_oil": True})
check(zmd.recipe_lines(story) == zmd.RECIPE_LINES["delta"], "the oil: the Delta")
check(all({b.split("_")[0].title() for b in zmd.SPECIALS[k][0]} == set(ln[2].replace(",", "").replace(" and", "").split()[:3])
          for k, ln in zmd.RECIPE_LINES.items()), "each line names its donut's own three star berries")
from src.states.donut import DonutShopState
_shop = DonutShopState(g, g.current_state)
check(any("Delta Old-Fashioned" in ln for ln in _shop.pending or []), "she says it as the shop opens")
_shop = DonutShopState(g, _shop.town)   # (a second visit: just her lines)
g.change_state(_shop)
for _i in range(400):   # (typed out, not skipped)
    _shop.update()
_db = _shop.dialogue_box
check(all(len(_db._pages(_i)) == 1 for _i in range(len(_db.text_lines))), "each of her lines fits the box")
shot("08_recipe")
flags[donuts.FLAG] = {"special": "delta"}
check(not zmd.recipe_lines(story), "the donut baked: no more")
flags.update({k: v for k, v in _old.items() if v is not None})

print(f"##### {len(fails)} failures")

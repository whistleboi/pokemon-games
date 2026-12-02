# Alola after closing (12-01, ROADMAP_ALOLA "Still open after closing", Dev Map alola-open-*). Glue after harness_head.py:
#   bash dev/checks/run.sh alola_open
import json
import pygame

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


T = json.load(open("assets/town_maps.json", encoding="utf-8"))
FIG = json.load(open("assets/dungeon_sprites.json", encoding="utf-8"))["figures"]


def opts(m):
    for o in m.get("people") or []:
        for c in (o if isinstance(o, list) else [o]):
            if isinstance(c, dict):
                yield c


def gifts(m):
    return [k for o in opts(m) for k in ((o.get("event") or {}).get("gift_item") or {})]


print("A3) Aether Paradise")
ap = T["AETHER_PARADISE"]
check(sorted(set(gifts(ap)) & {"RARE_CANDY", "X_SP_ATK", "TM175"}) == ["RARE_CANDY", "TM175", "X_SP_ATK"],
      "the docks' Rare Candy, X Sp. Atk and TM06 Toxic (ours TM175)")
check(any("al_darkinium" in (o.get("condition") or []) for o in opts(ap) if "TM175" in json.dumps(o)),
      "the TM waits for Nanu's grand trial")
check("MAX_REVIVE" in gifts(ap["rooms"]["b2_lift"]), "Hau's Max Revive on B2F")
check("STICK" in gifts(ap["rooms"]["entrance"]), "the Employee's Stick on 1F")
check(any(s.get("flag") == "al_a2_morning" for s in ap.get("scenes") or []), "the morning after, Lillie on the docks")

print("A2) Rainbow Rocket's castle")
rc = T["ROCKET_CASTLE"]["rooms"]
side = [k for k in rc if k.startswith("bs")]
check(len(side) == 14, f"the West Wing's 14 side rooms ({len(side)})")
got = sorted(k for r in side for k in gifts(rc[r]))
check(all(i in got for i in ("IRON_BALL", "GUARD_SPEC", "MAX_POTION", "RARE_CANDY", "REVIVE")), f"their items: {got}")
elec = [r for r in rc if any("al_rr_electrode" in json.dumps(o.get("event") or {}) for o in opts(rc[r]))]
check(sorted(elec) == ["a4", "bs353", "bs363"], f"three Electrode posing as items ({elec})")


def linked(frm, to):
    return any(v[0] == to for v in (rc[frm].get("links") or {}).values())


check(all(linked(k, v[0]) for k in side for v in rc[k]["links"].values()), "every side room's panels lead somewhere real")
check(all(any(v[0] == "b1" or v[0].startswith("bs") or v[0] in ("b2", "b3") for v in rc[k]["links"].values()) for k in side),
      "every side room has a panel back")
for rk in ("a1", "a2", "a3"):
    b = [x for x in rc[rk].get("barred") or [] if x["tiles"] == [[9, 3]]]
    check(len(b) == 1 and sum(1 for o in opts(rc[rk]) if "memory_panel" in json.dumps(o)) == 4,
          f"{rk}: four panels, the way on shut till the run is done")
check(all(sum(r.count(c) for r in rc[k]["art"] for c in "3456") >= 9 for k in ("c1", "c2", "c3", "c4")),
      "the Northwest Wing's spin tiles")
check(all(len(rc[k].get("scenes") or []) == 2 and len(rc[k].get("moves") or {}) == 2 for k in ("d1", "d2", "d3", "d4")),
      "the Northeast Wing's Meowth statues: two a room, each with its gaze")
check(FIG.get("ROCKET_CASTLE:Team Plasma Ghetsis", {}).get("sheet") == "b2_c301.png", "Ghetsis wears Black 2's own sheet")

ent = T["AETHER_PARADISE"]["rooms"]["entrance"]
jan = next((o for o in opts(ent) if o.get("text") == "Janitor" and (o.get("event") or {}).get("janitor_items")), None)
check(jan is not None and len(jan["event"]["janitor_items"]["items"]) >= 17, "the Janitor outside the mansion keeps the castle's missed items")
lus = [o for o in opts(T["AETHER_PARADISE"]["rooms"]["mansion_room"]) if (o.get("event") or {}).get("flag") == "al_rr_lusamine"]
check(lus and lus[0]["event"]["battle"]["levels"] == [68] * 5, "Lusamine battles you after the castle (Lv. 68)")
print("A2) the memory panels and statues, played")
from src.world import alola_side


class _S:
    pass


st = _S(); st.game = g
said = []
show = lambda ls: said.append(list(ls))   # noqa: E731
f = story.story_flags
alola_side.event(st, {"memory": {"key": "t_mem", "n": 4, "flag": "t_mem_done"}}, [], show)
run = list(f["t_mem"])
check(len(run) == 4, f"the button lights a run of four ({run})")
wrong = next(c for c in alola_side.MEMORY_COLOURS if c != run[0])
alola_side.event(st, {"memory_panel": {"key": "t_mem", "colour": wrong, "flag": "t_mem_done"}}, [], show)
check(not f.get("t_mem") and not f.get("t_mem_done"), "a wrong panel starts it over")
alola_side.event(st, {"memory": {"key": "t_mem", "n": 4, "flag": "t_mem_done"}}, [], show)
for c in list(f["t_mem"]):
    alola_side.event(st, {"memory_panel": {"key": "t_mem", "colour": c, "flag": "t_mem_done"}}, [], show)
check(f.get("t_mem_done") is True, "the right order opens the way")
_its = jan["event"]["janitor_items"]["items"]
f[_its[0][0]] = True
_bag0 = dict(story.inventory)
alola_side.event(st, {"janitor_items": {"items": _its[:3]}}, [], show)
check(all(f.get(x[0]) for x in _its[:3]) and sum(story.inventory.values()) == sum(_bag0.values()) + 2,
      "he gives only the ones you missed")
for x in _its[:3]:
    f.pop(x[0], None)
for _k, _v in list(story.inventory.items()):
    if _bag0.get(_k, 0) != _v:
        story.inventory[_k] = _bag0.get(_k, 0)

from src.dungeon import npc


class _H:
    def npc_flagged(self, n):
        return bool(f.get(n))

    def npc_open(self, t):
        return 0 <= t[0] < 10 and 0 <= t[1] < 10

    def npc_player(self):
        return (2, 5)


mo = npc.Motion((5, 5), {"m": "face", "d": "l", "s": 8, "turn": {"t_st_1": "u", "t_st_2": "r", "t_st_3": "d"}})
h = _H()
check(npc.sees(mo, (2, 5), h.npc_open, reach=8), "a statue looking your way sees you")
alola_side.event(st, {"statue_turn": {"key": "t_st"}}, [], show)
sc = npc.Scenes([{"who": "x", "trigger": "sight", "every": True}], h)
h.npc_person = lambda w: mo
h.npc_shown = lambda s: True
sc.pending = lambda s: True
sc.start = lambda s, m: None
sc.check()
check(mo.facing == (0, -1) and not npc.sees(mo, (2, 5), h.npc_open, reach=8), "its button turns it: now it looks up")
for k in ("t_mem", "t_mem_at", "t_mem_done", "t_st", "t_st_1", "t_st_2", "t_st_3"):
    f.pop(k, None)

print("A6) Zygarde as Ultra Sun / Ultra Moon have it")
_abr = T["ALOLA_ROUTE_16"]["rooms"]["aether_base"]
check(any((o.get("event") or {}).get("zygarde_split") for o in opts(_abr)), "the Aether Base's Reassembly Unit")
from src.pokemon.data import Pokemon
_team0 = list(story.player_team)
_cells0 = story.inventory.get("ZYGARDE_CELL", 0)
story.player_team[:] = [_team0[0], Pokemon(g.loader.fetch_specific(6001), g.assets)] if _team0 else [Pokemon(g.loader.fetch_specific(25), g.assets), Pokemon(g.loader.fetch_specific(6001), g.assets)]
alola_side.event(st, {"zygarde_split": True}, [], show)
check(story.inventory.get("ZYGARDE_CELL", 0) == _cells0 + 10 and len(story.player_team) == 1, "a 10% Zygarde splits into 10 Cells")
story.player_team[:] = _team0
story.inventory["ZYGARDE_CELL"] = _cells0
print("A5) the Poke Finder")
_spots = [(k, o) for k, m in T.items() for o in opts(m) if (o.get("event") or {}).get("minigame") == "poke_finder"]
check(len(_spots) == 20, f"USUM's photo spots on the walked maps ({len(_spots)} of 21: the Megamart's is Acerola's trial)")
from src.minigames import poke_finder as pf
_fr = pygame.Rect(100, 100, 360, 240)
check(pf.photo_score([{"x": 280, "y": 220}], _fr, 1.0) > pf.photo_score([{"x": 120, "y": 110}], _fr, 1.0) > 0
      and pf.photo_score([{"x": 900, "y": 900}], _fr, 1.0) == 0, "a photo scores by how near the middle (none outside the frame)")
check(pf.version(0) == 1 and pf.version(1500) == 2 and pf.version(10000) == 3 and pf.version(100000) == 4,
      "Ver. 2 / 3 / 4 at 1,500 / 10,000 / 100,000 Thumbs-ups")
_game_pf = pf.PokeFinder(g, lambda w: None, spot="t_spot", mons=[25, 54])
_game_pf._play()
for _ in range(pf.SHOTS):
    _game_pf.flash = 0
    _game_pf.aim = [_game_pf.mons[0]["x"], _game_pf.mons[0]["y"]]
    _game_pf.snap()
check(_game_pf.phase == "WON" and story.story_flags.get(pf.TOTAL_FLAG, 0) >= _game_pf.likes > 0, f"six photos, Thumbs-ups added ({_game_pf.likes})")
_game_pf.phase = "PLAY"; _game_pf.flash = 0; _game_pf.popups = []; _game_pf.aim = [500, 330]; _game_pf.draw(); pygame.image.save(pygame.display.get_surface(), "dev/checks/out/alola_open_finder.png")
_game_pf.phase = "WON"; _game_pf.draw()
story.story_flags.pop(pf.TOTAL_FLAG, None); story.story_flags.pop(pf.BEST_FLAG % "t_spot", None)
check(any(o.get("text") == "Trailer" for o in opts(T["PIKACHU_VALLEY"])), "Pikachu Valley's trailer")
print("A4) the Lakes, as Ultra Sun / Ultra Moon have them")
_um = {tuple(b["tiles"][0]): b["until"]["condition"] for b in T["ULAULA_MEADOW"].get("barred") or [] if "beat_alola_champion" in b["until"]["condition"]}
_ex = T["ULAULA_MEADOW"]["exits"]
_tile_of = lambda ch: next((x, y) for y, r in enumerate(T["ULAULA_MEADOW"]["art"]) for x, c in enumerate(r) if c == ch)   # noqa: E731
check("not:world:alola_story:version_sun" in _um[_tile_of("g")] and "world:alola_story:version_sun" in _um[_tile_of("h")],
      "the meadow's path leads to the other side's lake (Moon side: the Sunne's; Sun side: the Moone's)")
_wh = [o for o in opts(T["ALTAR_SUNNE_MOONE"]["rooms"]["top"]) if o.get("text") == "Ultra Wormhole"]
check(sorted(o["event"]["travel"] for o in _wh) == ["LAKE_OF_THE_MOONE", "LAKE_OF_THE_SUNNE_MOONE"], "the altar's wormhole to your own side's lake")
_cz = [o for k in ("LAKE_OF_THE_SUNNE_MOONE", "LAKE_OF_THE_MOONE") for o in opts(T[k]["rooms"]["lake4"]) if (o.get("event") or {}).get("flag") == "got_lake_cosmog"]
check(len(_cz) == 2 and all(any(c.startswith("world:alola_side:has_mon:79") for c in o["condition"]) for o in _cz),
      "Cosmog only with your own legend in the party")
print("pictures of the new rooms (dev/checks/out/.../alola_open_*.png)")
import os
import pygame
from src.states.overworld import CityState, PlayState   # noqa: F401,E402 (unova_lib uses them)
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
story.starting_region = "ALOLA"
story.story_flags.update({"beat_alola_champion": True, "al_rr_start": True})
C = T["ROCKET_CASTLE"]
_d = next((x, y) for y, r in enumerate(C["art"]) for x, c in enumerate(r) if c == "e")
st = walked("ROCKET_CASTLE", _d)
_rf = (st.run.recipe.get("art") or {}).get("room_floors") or {}
S = os.environ.get("CHECK_OUT", "dev/checks/out")
os.makedirs(S, exist_ok=True)
for rk, at in (("a1", (9, 10)), ("bs355", (7, 10)), ("c3", (9, 10)), ("d1", (9, 10))):
    st = walked("ROCKET_CASTLE", at, floor=_rf[rk])
    st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_open_{rk}.png")
    check(True, f"{rk} drawn")
print("A4) Ultra Megalopolis's plaza")
um = T["ULTRA_MEGALOPOLIS"]
check(um["exits"].get("e") == "MEGALO_TOWER" and um.get("landings"), "the plaza, walked: the Warp Ride lands you there, the lift up the tower")
st = walked("ULTRA_MEGALOPOLIS", tuple(um["landings"][0]))
st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_open_plaza.png")
_rc_art = T["ROYAL_AVENUE"]["rooms"]["center"]["art"]
_cx = min(((x, y) for y, r in enumerate(_rc_art) for x, c in enumerate(r) if c == "."), key=lambda t: abs(t[0] - len(_rc_art[0]) // 2) + abs(t[1] - len(_rc_art) * 2 // 3))
story.story_flags.pop("beat_alola_champion", None); story.current_area_key = "ROYAL_AVENUE"; g.walk_town_pos = ("ROYAL_AVENUE", _cx, (0, -1)); g.walk_town_room = ("ROYAL_AVENUE", "center")
g.change_state(CityState(g)); settle(30)
g.current_state.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_open_center.png")
_af = T["ALOLA_POKEMON_LEAGUE"]["rooms"]["after"]
check(sum(1 for o in opts(_af) if o.get("text")) == 6 and any((sc.get("event") or {}).get("scene") == "hall_of_fame" for sc in _af.get("scenes") or []),
      "the gathering after the title: Hau, Kukui and the Elite Four, then the Hall of Fame")
_afx = next((x, y) for y, r in enumerate(_af["art"]) for x, c in enumerate(r) if c == "." and y > 20)
story.story_flags.pop("beat_alola_champion", None); story.story_flags["al_hall_of_fame"] = True
story.current_area_key = "ALOLA_POKEMON_LEAGUE"; g.walk_town_pos = ("ALOLA_POKEMON_LEAGUE", (10, 16), (0, -1)); g.walk_town_room = ("ALOLA_POKEMON_LEAGUE", "after")
g.change_state(CityState(g)); settle(30)
g.current_state.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_open_gathering.png")
print(f"##### {len(fails)} failures")

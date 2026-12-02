# Alola batch 13 (alola-ahead, 12-01): Mount Lanakila and the Pokemon League (USUM parts 27-28) - the mountain from Ultra
# Moon's own zones (the Crater walked, its parts as rooms: the base, the Upper Reaches, the Icy Caves, the Peak and its
# Center), Gladion's battle, the mountain's trainers, Necrozma (the area's boss) and Colress; the League's main chamber,
# the Elite Four (Molayne, Olivia, Acerola, Kahili), Hau for the title, the Hall of Fame.
# Screenshots: dev/checks/out/alola_b13_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_b13
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)
from src.states.overworld import common as _cm

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
story.starting_region = "ALOLA"
_tm = json.load(open("assets/town_maps.json", encoding="utf-8"))
_ad = json.load(open("assets/alola_area_data.json", encoding="utf-8"))
_sp = _ad["STORY_PROGRESSION"]
M, L = _tm["MOUNT_LANAKILA"], _tm["ALOLA_POKEMON_LEAGUE"]
R, LR = M["rooms"], L["rooms"]


def _opts_of(people):
    return [c for o in people for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


def _ev(people, flag):
    return next((c for c in _opts_of(people) if (c.get("event") or {}).get("flag") == flag), None)


def _team(battle, flag, area="MOUNT_LANAKILA"):
    try:
        st = _cm._start_event_battle(g, area, dict(battle), flag)
        nxt = getattr(st, "next_state", None) or st
        return [(p.id, p.level) for p in (getattr(nxt, "opponent_team", None) or [])]
    except Exception as e:
        return repr(e)


print("1) the maps from the file")
check(set(R) == {"base", "reaches", "cave206", "r204", "r205", "middle", "peak", "center"},
      f"Mount Lanakila: the Crater walked, its parts as rooms ({sorted(R)})")
check(R["base"]["exits"].get("e") == "TAPU_VILLAGE" and R["base"]["exits"].get("k") == "ROOM:reaches"
      and R["reaches"]["exits"].get("j") == "ROOM:peak" and R["peak"]["exits"].get("f") == "ALOLA_POKEMON_LEAGUE",
      "Tapu Village -> the base -> the lift -> ... -> the Peak -> the League's gate")
check(all((R[r].get("wild_tables") or {}).get("ALL", {}).get("grass") for r in ("base", "reaches", "cave206", "r204", "r205", "middle")),
      "each part's own wild table (Ultra Sun + Ultra Moon)")
check({"molayne", "olivia", "acerola", "kahili", "champion"} <= set(LR) and L["exits"].get("v") == "MOUNT_LANAKILA",
      "the League: the main chamber, four Elite Four chambers, the Champion's")
_tb = [b for b in _tm["TAPU_VILLAGE"].get("barred", []) if (b.get("until") or {}).get("condition") == ["al_necrozma_done"]]
check(len(_tb) == 1, "Tapu Village's stairway north opens once Ultra Necrozma is beaten (batch 12's flag)")
check(_sp["MOUNT_LANAKILA"]["area_boss"]["id"] == 800 and _sp["MOUNT_LANAKILA"]["area_boss"]["level"] == 65 and M.get("boss_spot")
      and not _sp["MOUNT_LANAKILA"]["trainer_pool"] and "on_enter_event" not in _sp["MOUNT_LANAKILA"],
      "the Crater: Necrozma Lv. 65 (the area's boss, to catch); the old menu pool and entry battle gone")

print("2) the battles (Ultra Moon's teams)")
gl = _ev(R["base"]["people"], "al_lanakila_gladion")["event"]["battle"]
t = _team(gl, "al_lanakila_gladion")
check(t == [(169, 53), (571, 53), (773, 55), (448, 53)], f"Gladion at the base: Crobat, Zoroark, Silvally, Lucario ({t})")
check(any(b.get("until", {}).get("condition") == ["al_lanakila_gladion"] for b in R["base"].get("barred", [])),
      "the lift up waits for Gladion's battle")
_tr = [c for r in ("reaches", "cave206", "r204", "r205") for c in _opts_of(R[r]["people"])
       if str((c.get("event") or {}).get("flag", "")).startswith("al_lk_")]
check(len(_tr) == 15, f"the mountain's fifteen trainers, as people ({len(_tr)})")
for nm, want in (("molayne", [707, 625, 462, 376, 2009]), ("olivia", [348, 346, 526, 476, 7044]),
                 ("acerola", [354, 426, 781, 478, 770]), ("kahili", [628, 701, 741, 630, 733])):
    b = _ev(LR[nm]["people"], "al_e4_" + nm)["event"]["battle"]
    t = _team(b, "al_e4_" + nm, "ALOLA_POKEMON_LEAGUE")
    check([x[0] for x in t] == want and max(x[1] for x in t) == 57, f"Elite Four {nm.title()} ({t})")
check(any(set(b.get("until", {}).get("condition") or []) == {"al_e4_molayne", "al_e4_olivia", "al_e4_acerola", "al_e4_kahili"}
          for b in L.get("barred", [])), "the Champion's platform lights once all four have fallen")
hb = _ev(LR["champion"]["people"], "beat_alola_champion")["event"]["battle"]
t = _team(hb, "beat_alola_champion", "ALOLA_POKEMON_LEAGUE")
check(len(t) == 6 and t[0] == (2003, 59) and t[-1][1] == 60, f"Hau for the title: six, his starter Lv. 60 ({t})")
_hof = [sc for _r in ("champion", "after") for sc in LR.get(_r, {}).get("scenes") or [] if (sc.get("event") or {}).get("scene") == "hall_of_fame"]   # (12-02: the gathering room after the title, alola_open)
check(len(_hof) == 1 and _hof[0]["condition"][0] == "beat_alola_champion" and _hof[0]["event"]["travel"] == "IKI_TOWN",
      "the Hall of Fame, then the festival in Iki Town")

print("3) walking it")
story.story_flags.update({"al_necrozma_done": True})
T = _tm["TAPU_VILLAGE"]
_j = next((x, y) for y, r in enumerate(T["art"]) for x, c in enumerate(r) if c == "j")
_nb = next(((_j[0] + dx, _j[1] + dy, -dx, -dy) for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1))
            if T["art"][_j[1] + dy][_j[0] + dx] in '.",s'), None)
town("TAPU_VILLAGE", _nb[:2], face=_nb[2:])
for _ in range(2):
    if getattr(g.current_state, "area_key", None) != "TAPU_VILLAGE":
        break
    go(*_nb[2:])
settle(80)
st = g.current_state
_rf = ((getattr(st, "run", None) and st.run.recipe.get("art", {}).get("room_floors")) or {})
check(getattr(st, "area_key", None) == "MOUNT_LANAKILA" and getattr(st.run, "index", None) == _rf.get("base"),
      f"up Tapu Village's stairway: Mount Lanakila's base ({getattr(st, 'area_key', None)}, floor {getattr(getattr(st, 'run', None), 'index', None)})")
if hasattr(st, "draw"):
    st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b13_01_base.png")
_lx, _ly = next((x, y) for y, r in enumerate(L["art"]) for x, c in enumerate(r) if c == "D")
t = town("ALOLA_POKEMON_LEAGUE", (_lx, _ly + 1), face=(0, -1))
go(0, -1)
settle(60)
check(getattr(g.current_state, "room", None) in ("molayne", "olivia", "acerola", "kahili"),
      f"a pad in the main chamber: into an Elite Four's chamber ({getattr(g.current_state, 'room', None)})")
if hasattr(g.current_state, "draw"):
    g.current_state.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b13_02_e4.png")

print("4) every place draws live: no walked tile over a gap in its 3D scene")
from src.dungeon import live3d as _l3
for _k, _m in [("MOUNT_LANAKILA", M)] + [("MOUNT_LANAKILA/" + r, v) for r, v in R.items()] + \
        [("ALOLA_POKEMON_LEAGUE", L)] + [("ALOLA_POKEMON_LEAGUE/" + r, v) for r, v in LR.items()]:
    _p = (_m.get("roofs") or {}).get("_picture") or {}
    _sc = _l3.scene_of(g, _p.get("f"), _p.get("at"))
    _h = _sc.holes([(x, y) for y, r in enumerate(_m["art"]) for x, c in enumerate(r) if c in '.",s']) if _sc else ["no scene"]
    check(not _h, f"{_k}: its scene covers every walked tile ({_h[:4]})")

print(f"\n##### {len(fails)} failures")

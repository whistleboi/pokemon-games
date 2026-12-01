# Alola batch 14a (alola-ahead, 12-01): the post-game's places (USUM parts 29, 32) - the Tapus at their ruins (Conflict,
# Life, Abundance; Hope's with main's batch 11), Haina Desert's sandstorm maze from Ultra Moon's own warps, the Lakes of
# the Sunne / Moone (Cosmog, the other side's Z-Crystal).
# Screenshots: dev/checks/out/alola_b14_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_b14
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)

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
_sp = json.load(open("assets/alola_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]
CHAMP = "beat_alola_champion"


def _opts_of(people):
    return [c for o in people for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


def _at(m, ch):
    return [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == ch]


print("1) the Tapus' ruins")
for key, tapu, sid in (("RUINS_OF_CONFLICT", "Tapu Koko", 785), ("RUINS_OF_LIFE", "Tapu Lele", 786),
                       ("RUINS_OF_ABUNDANCE", "Tapu Bulu", 787)):
    m = _tm[key]
    R = m.get("rooms") or {}
    b = _sp[key]["area_boss"]
    check({"hall", "shrine"} <= set(R) and "hall" in (m.get("inside") or {}).values(),
          f"{key}: the front walked, its hall and shrine as rooms ({sorted(R)})")
    check(R.get("shrine", {}).get("boss_spot") and b["id"] == sid and b["level"] == 60 and "NATURES-MADNESS" in b.get("moves", []),
          f"{key}: {tapu} Lv. 60 on the altar's step (the area's boss, to catch; USUM's moves)")
    check(any(bb["until"]["condition"] == [CHAMP] for bb in R.get("hall", {}).get("barred", [])),
          f"{key}: the shrine opens for the Champion")
    alt = [c for c in _opts_of(R.get("shrine", {}).get("people", [])) if (c.get("event") or {}).get("gift_item") == {"TAPUNIUM_Z": 1}]
    check(len(alt) == 1 and alt[0]["condition"] == [b["victory_flag"], "not:al_tapunium"], f"{key}: the first Tapu leaves the Tapunium Z")
_mb = _tm["MAHALO_BRIDGE"]
check(_mb["exits"].get("^") == "RUINS_OF_CONFLICT" and any(bb["until"]["condition"] == [CHAMP] for bb in _mb.get("barred", [])),
      "Mahalo Trail's Plank Bridge: on north to the Ruins of Conflict, for the Champion")

print("2) Haina Desert: the maze from the file's warps")
H = _tm["HAINA_DESERT"]
HR = H["rooms"]
check(set(HR) == {str(z) for z in range(178, 185)} and H["exits"].get("e") == "ALOLA_ROUTE_13",
      f"eight rooms of sand (the first walked, from Route 13; {sorted(HR)})")
_links = dict(H.get("links") or {})
_n = len(_links) + sum(len(r.get("links") or {}) for r in HR.values())
check(_n == 20, f"twenty warps between them ({_n})")
_ok = True
for src_m in [H] + list(HR.values()):
    for k, (to, x, y) in (src_m.get("links") or {}).items():
        tm = H if to == 0 else HR[to]
        if tm["art"][y][x] not in '."s':
            _ok = False
check(_ok, "each warp lands on open sand in its room (the far warp's arrive point)")
check(HR["182"]["exits"].get("f") == "RUINS_OF_ABUNDANCE", "the maze's end: north to the Ruins of Abundance")
check(_sp["HAINA_DESERT"].get("weather") == "SAND" and all(r.get("wild_tables") for r in HR.values()),
      "a sandstorm, and each room's own wild Pokemon (Krokorok, Alolan Dugtrio, Trapinch)")

print("3) the Lakes")
_mw = _tm["ULAULA_MEADOW"]
check(_mw["exits"].get("g") == "LAKE_OF_THE_SUNNE_MOONE" and _mw["exits"].get("h") == "LAKE_OF_THE_MOONE",
      "Ula'ula Meadow's east path: the Lake of the Sunne (Sun side), the Lake of the Moone (Moon side)")
_conds = sorted(tuple(bb["until"]["condition"]) for bb in _mw.get("barred", []) if CHAMP in bb["until"]["condition"])
check(len(_conds) == 2 and {c[1] for c in _conds} == {"world:alola_story:version_sun", "not:world:alola_story:version_sun"},
      f"each side its own lake, once you're Champion ({_conds})")
for key, z in (("LAKE_OF_THE_SUNNE_MOONE", "LUNALIUM_Z"), ("LAKE_OF_THE_MOONE", "SOLGANIUM_Z")):
    L = _tm[key]
    ev = [c for c in _opts_of(L["rooms"]["lake4"]["people"]) if (c.get("event") or {}).get("flag") == "got_lake_cosmog"]
    check(set(L["rooms"]) == {"lake2", "lake3", "lake4"} and ev and ev[0]["event"]["gift_pokemon"] == 789
          and ev[0]["event"]["gift_item"] == {z: 1}, f"{key}: the tunnel, the lakeside, the altar - Cosmog and the {z}")

print("4) walking it")
story.story_flags.update({CHAMP: True})
st = walked("HAINA_DESERT", (19, 6))
_rf = st.run.recipe.get("art", {}).get("room_floors") or {}
_pad = next(k for k, v in H["links"].items() if v[0] == "178")
_px, _py = (int(v) for v in _pad.split(","))
st = walked("HAINA_DESERT", (_px, _py + 1))
go(0, -1)
settle(40)
st = g.current_state
check(getattr(st.run, "index", None) == _rf.get("178"), f"north out of the first room: into zone 178's room (floor {getattr(st.run, 'index', None)} of {_rf.get('178')})")
if hasattr(st, "draw"):
    st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b14_01_haina.png")
st = walked("RUINS_OF_CONFLICT", (13, 29))
_rf2 = st.run.recipe.get("art", {}).get("room_floors") or {}
_fl = st.run.recipe["art"]["floors"][_rf2["shrine"]]
check(_fl.get("boss_spot") == _tm["RUINS_OF_CONFLICT"]["rooms"]["shrine"]["boss_spot"], "the shrine's floor keeps its Tapu's spot (dungeon.with_rooms)")
st = walked("RUINS_OF_CONFLICT", (_fl["boss_spot"][0], _fl["boss_spot"][1] + 1), floor=_rf2["shrine"])
check(st._boss_spot() == tuple(_fl["boss_spot"]), f"Tapu Koko waits on the altar's step ({st._boss_spot()})")
if hasattr(st, "draw"):
    st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b14_02_conflict.png")

print("5) every place draws live: no walked tile over a gap in its 3D scene")
from src.dungeon import live3d as _l3
for _key in ("RUINS_OF_CONFLICT", "RUINS_OF_LIFE", "RUINS_OF_ABUNDANCE", "HAINA_DESERT", "LAKE_OF_THE_SUNNE_MOONE", "LAKE_OF_THE_MOONE"):
    for _k, _m in [(_key, _tm[_key])] + [(_key + "/" + r, v) for r, v in (_tm[_key].get("rooms") or {}).items()]:
        _p = (_m.get("roofs") or {}).get("_picture") or {}
        _sc = _l3.scene_of(g, _p.get("f"), _p.get("at"))
        _h = _sc.holes([(x, y) for y, r in enumerate(_m["art"]) for x, c in enumerate(r) if c in '.",s1']) if _sc else ["no scene"]
        check(not _h, f"{_k}: its scene covers every walked tile ({_h[:4]})")

print(f"\n##### {len(fails)} failures")

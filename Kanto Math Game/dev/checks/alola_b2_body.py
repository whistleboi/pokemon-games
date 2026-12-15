# Alola batch 2 (alola-ahead, 11-30): Route 2, Route 3, Kala'e Bay, Hau'oli Cemetery, the Berry Fields, Melemele Meadow,
# Seaward Cave, Verdant Cavern (+ the Totem's den) walkable from Ultra Moon's own floor, walls and 3D scenes; the ways
# between them by the file's warps and shared lines. Screenshots: dev/checks/out/alola_b2_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_b2
import json
import os as _os
from src.states.overworld.walk_town import WalkTownState as _WTS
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
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_geo = json.load(open("dev/builders/town_maps/alola_geo.json", encoding="utf-8"))
PLACES = ("ALOLA_ROUTE_2", "ALOLA_ROUTE_3", "KALAE_BAY", "HAUOLI_CEMETERY", "MELEMELE_MEADOW", "SEAWARD_CAVE", "VERDANT_CAVERN")

print("1) the maps and their scenes")
for key in PLACES:
    m = _tm.get(key) or {}
    pic = (m.get("roofs") or {}).get("_picture", {}).get("f", "")
    check(len(m.get("art", [])) == _geo[key]["h"] and pic == "sm_ground/A_%s.png" % key
          and _os.path.exists("assets/3d/alola/A_%s.npz" % key),
          f"{key}: field set {_geo[key]['world']}, {_geo[key]['w']} x {_geo[key]['h']}, its scene")
R2 = _tm["ALOLA_ROUTE_2"]
check({"berry_fields", "berry_house", "motel", "motel_2f", "house_72", "house_73", "center"} <= set(R2.get("rooms", {})),
      f"Route 2's rooms ({sorted(R2.get('rooms', {}))})")
_c = R2["rooms"]["center"]["people"]
check(sum(1 for p in _c if isinstance(p, dict) and p.get("action") == "HEAL") == 1
      and sum(1 for p in _c if isinstance(p, dict) and p.get("action") == "SHOP") == 2, "Route 2's Pokemon Center: nurse + 2 clerks")
check("den" in _tm["VERDANT_CAVERN"].get("rooms", {}), "Verdant Cavern's Totem den behind its warp")

print("2) the ways between them")
want = {"ALOLA_ROUTE_2": {"HAUOLI_CITY", "ALOLA_ROUTE_3", "VERDANT_CAVERN", "HAUOLI_CEMETERY", "BIG_WAVE_BEACH"},
        "ALOLA_ROUTE_3": {"ALOLA_ROUTE_2", "IKI_TOWN", "KALAE_BAY", "MELEMELE_MEADOW"},
        "MELEMELE_MEADOW": {"ALOLA_ROUTE_3", "SEAWARD_CAVE"}, "SEAWARD_CAVE": {"MELEMELE_MEADOW", "KALAE_BAY"},
        "KALAE_BAY": {"SEAWARD_CAVE", "ALOLA_ROUTE_3"}, "HAUOLI_CEMETERY": {"ALOLA_ROUTE_2"},
        "VERDANT_CAVERN": {"ALOLA_ROUTE_2"}}
for key, ways in want.items():
    got = set(_tm[key]["exits"].values())
    check(ways <= got, f"{key} leads to {sorted(ways)} ({sorted(got)})")
check(_tm["IKI_TOWN"]["exits"].get("^") == "MAHALO_TRAIL" and _tm["IKI_TOWN"]["exits"].get("u") == "ALOLA_ROUTE_3",
      "Iki Town keeps its way to Mahalo Trail; its east trail climbs to Route 3")
check(_tm["HAUOLI_CITY"]["exits"].get("^") == "ALOLA_ROUTE_2", "Hau'oli's north exit leads to Route 2")

print("3) walking: Hau'oli north onto Route 2")
_h = _tm["HAUOLI_CITY"]
gate = next((x, y) for y, r in enumerate(_h["art"]) for x, c in enumerate(r) if c == "^")
t = town("HAUOLI_CITY", (gate[0], gate[1] + 1), face=(0, -1))
if isinstance(t, _WTS):
    for _ in range(3):   # (go(): waits out the arrival's season message first)
        if getattr(g.current_state, "area_key", None) != "HAUOLI_CITY" or not hasattr(g.current_state, "step"):
            break
        go(0, -1)
    settle(60)
    st = g.current_state
    check(getattr(st, "area_key", None) == "ALOLA_ROUTE_2", f"onto Route 2 ({type(st).__name__}, {getattr(st, 'area_key', None)})")
    st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b2_01_route2.png")

print("4) the route walker takes the places, rooms as floors")
from src.states.overworld import dungeon as _dg
_m = _dg.with_rooms(dict(R2, floors=None))
check(len(_m.get("floors") or []) >= 8, f"Route 2 + its rooms as floors ({len(_m.get('floors') or [])})")
for key in ("VERDANT_CAVERN", "MELEMELE_MEADOW", "SEAWARD_CAVE"):
    open_ = sum(r.count(".") + r.count('"') for r in _tm[key]["art"])
    check(open_ > 200, f"{key}: {open_} open tiles from the game's floor and walls")

print("5) trainers: Ultra Moon's teams, stood on the maps")
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_ad = json.load(open("assets/data/alola_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]
_want = {"ALOLA_ROUTE_2": {"Beauty Krystal": ([742], [9]), "Lass Isabella": ([669], [9])},
         "HAUOLI_CEMETERY": {"Office Worker Jeremy": ([731], [9]), "Preschooler Malia": ([440], [8])},
         "ALOLA_ROUTE_3": {"Rising Star Ian": ([54], [12]), "Ace Trainer Makana": ([79, 12], [14, 14])}}
for area, ts in _want.items():
    pool = {e["name"]: e for e in _ad[area]["trainer_pool"]}
    for n, (team, lv) in ts.items():
        e = pool.get(n) or {}
        check(e.get("team") == team and e.get("levels") == lv and n in (_tm[area].get("trainer_spots") or []),
              f"{area}: {n} {e.get('team')} Lv. {e.get('levels')}, on the map")

print("6) the story")
R2, R3 = _tm["ALOLA_ROUTE_2"], _tm["ALOLA_ROUTE_3"]
_bar = (R2.get("barred") or [{}])[0]
check(_bar.get("until", {}).get("condition") == ["al_ilima_trial"] and len(_bar.get("tiles", [])) >= 3,
      f"Route 2's barricade to Route 3 until Ilima's trial ({len(_bar.get('tiles', []))} tiles)")


def _opts_of(people):
    return [c for o in people for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


_rc = [c for c in _opts_of(_tm["SEAWARD_CAVE"]["people"]) if (c.get("event") or {}).get("battle")]
check(sorted(c["event"]["battle"]["name"] for c in _rc) == ["Ultra Recon Squad Dulse", "Ultra Recon Squad Soliera"]
      and all(c["event"]["battle"]["team"] == [676] and c["event"]["battle"]["levels"] == [13] for c in _rc)
      and all(c["event"]["flag"] == "al_nebby_found" for c in _rc), "Seaward Cave: Nebby found, the Ultra Recon Squad's Furfrou by side")
_hau = [c for c in _opts_of(R3["people"]) if (c.get("event") or {}).get("battle", {}).get("name") == "Pokemon Trainer Hau"]
check(len(_hau) == 1 and _hau[0]["event"]["battle"]["team_choice"]["722"] == [728, 714, 25]
      and _hau[0]["condition"] == ["al_nebby_found", "not:al_r3_hau"], "Route 3: Hau's battle once Nebby is found")
story.story_flags["alola_version"] = "SUN"
from src.world import alola_story as _as
check(_as.condition(story, "version_sun") and not _as.condition(story, "version_moon"), "the side condition (world:alola_story:version_sun)")

print("6b) Ilima's trial (Jordan 13-14: the dens walked, the full Totem battle)")
_V = _tm["VERDANT_CAVERN"]
_vo = _opts_of(_V["people"])
_flags = [c["event"].get("flag") for c in _vo if c.get("text") == "Den" and c.get("event")]
check(all(f in _flags for f in ("al_den1", "al_den2", "al_den3")),
      f"the dens in USUM's order: two battles, the hopper up and west, the cornered third ({sorted(set(f for f in _flags if f))})")
_db = [c["event"]["battle"] for c in _vo if c.get("text") == "Den" and (c.get("event") or {}).get("battle")]
check(sorted({tuple(b["team"]) for b in _db}) == [(734,), (735,), (2001,), (2002,)] and all(b["levels"] == [11] for b in _db),
      "the den Pokemon by side: Yungoos / Gumshoos (Sun), Alolan Rattata / Raticate (Moon), Lv. 11")
_gr = [c for c in _vo if (c.get("event") or {}).get("flag") == "al_trial_grunt"]
check(len(_gr) == 1 and _gr[0]["event"]["battle"]["team"] == [96] and _gr[0]["event"]["battle"]["levels"] == [11],
      "the Skull grunt's Drowzee Lv. 11 before the last den")
_to = [c["event"]["battle"] for c in _opts_of(_V["rooms"]["den"]["people"]) if (c.get("event") or {}).get("flag") == "al_ilima_trial"]
check(len(_to) == 2 and all(b.get("totem", {}).get("aura") == {"DEF": 1} and b.get("is_boss_battle") and b["levels"] == [12]
                            for b in _to)
      and sorted((b["team"][0], b["totem"]["ally"]["id"]) for b in _to) == [(735, 734), (2002, 2001)],
      "the Totem: Gumshoos (ally Yungoos) / Raticate (ally Alolan Rattata), Lv. 12, aura +1 Defense, a boss battle")
from src.states.overworld import common as _cm
story.current_area_key = "VERDANT_CAVERN"
_sun = next(b for b in _to if b["team"] == [735])
try:
    st = _cm._start_event_battle(g, "VERDANT_CAVERN", dict(_sun), "al_ilima_trial")   # (the intro, handed back)
    _ot = getattr(getattr(st, "next_state", None), "opponent_team", None) or getattr(st, "opponent_team", None) or []
    check([(p.id, p.level) for p in _ot][:1] == [(735, 12)], f"the Totem battle starts: {[(p.id, p.level) for p in _ot]} ({type(st).__name__})")
except Exception as e:
    check(False, f"the Totem battle starts ({e!r})")
_gift = [c for c in _opts_of(_V["rooms"]["den"]["people"]) if (c.get("event") or {}).get("flag") == "al_normalium"]
check(len(_gift) == 1 and _gift[0]["event"]["gift_item"] == {"NORMALIUM_Z": 1, "GREAT_BALL": 10}, "Ilima's Normalium Z and ten Great Balls")
_ad2 = json.load(open("assets/data/alola_area_data.json", encoding="utf-8"))
check(_ad2["STORY_PROGRESSION"]["VERDANT_CAVERN"]["wild_pool_percentages"] == "VERDANT_CAVERN_PERCENTAGES"
      and "2008" in _ad2["VERDANT_CAVERN_PERCENTAGES"] and "92" in _ad2["HAUOLI_CEMETERY_PERCENTAGES"],
      "wild Pokemon from Ultra Sun + Ultra Moon's own tables (Verdant Cavern's Alolan Diglett, the cemetery's Gastly)")

check(all(b.get("held") == ["PECHA_BERRY"] for b in _to), "the Totem holds its Pecha Berry")
_sc = _V.get("scenes") or []
check(sum(1 for c in _sc if c.get("flag") == "al_den_hop") == 2 and all(c["cast"][0].get("fly") and len(c["cast"][0]["path"]) >= 4 for c in _sc),
      "the hopper is seen: two flying scenes between the dens, by side")
for f in ("al_den1", "al_den2"):
    story.story_flags[f] = True
story.story_flags["alola_version"] = "SUN"
st = walked("VERDANT_CAVERN", (16, 6))
for _ in range(6):   # (into the upper level's zone a step at a time: a zone scene starts as you step in)
    if story.story_flags.get("al_den_hop"):
        break
    go(1, 0)
settle(240)
check(story.story_flags.get("al_den_hop"), f"walking up to the upper den plays the hopper's scene ({type(g.current_state).__name__})")
st = walked("ALOLA_ROUTE_2", (6, 111))
for _ in range(10):
    if type(g.current_state).__name__ in ("TrainerIntroState", "TrainerBattleState"):
        break
    settle(60)
_ek = getattr(getattr(g.current_state, "next_state", None), "opponent_team", None) or getattr(g.current_state, "opponent_team", None) or []
check([(p.id, p.level) for p in _ek] == [(23, 10)], f"Route 2's first tall grass: the Ekans lunges out ({[(p.id, p.level) for p in _ek]}, {type(g.current_state).__name__})")

print("7) items and music from the file")
_vb = [p["event"]["gift_item"] for p in _tm["VERDANT_CAVERN"]["people"] if isinstance(p, dict) and p.get("text") == "Poke Ball"]
check({"TM058": 1} in _vb, f"Verdant Cavern's TM31 Brick Break (our TM058) and its balls ({_vb})")
check(_tm["HAUOLI_CEMETERY"].get("hidden", {}).get("10,28") == "GREAT_BALL", "the cemetery's hidden Great Ball")
_mu = json.load(open("assets/audio/music/alola/music.json", encoding="utf-8"))
check(_mu["areas"].get("SEAWARD_CAVE") == "nj_cave" and _mu["areas"].get("ALOLA_ROUTE_2") == "nj_r_02"
      and all(_os.path.exists("assets/audio/music/alola/%s.ogg" % n) for n in ("nj_r_02", "nj_cave", "nj_islandfes")),
      "Route 2's, Seaward Cave's and the trial's own tracks")

print(f"\n##### {len(fails)} failures")

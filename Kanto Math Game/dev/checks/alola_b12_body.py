# Alola batch 12 (main, 12-01) - USUM parts 25-26: the altar (Ultra Moon's own, its top a room), the flutes and Nebby's
# evolution, Necrozma's fusion battle, the Ultra Recon Squad's ride to Megalo Tower, Ultra Necrozma, Poipole, the Beast
# Balls; Mina's houseboat, the captains' petals, Totem Ribombee, Hapu's grand trial (the Poni stamp, al_necrozma_done for
# the League). Glue after harness_head.py:
#   bash dev/checks/run.sh alola_b12
import json
import os as _os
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
_ad = json.load(open("assets/data/alola_area_data.json", encoding="utf-8"))
_sp = _ad["STORY_PROGRESSION"]


def _opts_of(people):
    return [c for o in people for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


def _ev(people, flag):
    return [c for c in _opts_of(people) if (c.get("event") or {}).get("flag") == flag]


print("1) the altar and Megalo Tower")
A, M = _tm["ALTAR_SUNNE_MOONE"], _tm["MEGALO_TOWER"]
for key, gk in (("ALTAR_SUNNE_MOONE", "ALTAR_STAIRS"), ("MEGALO_TOWER", "MEGALO_TOP")):
    pic = (_tm[key].get("roofs") or {}).get("_picture", {}).get("f", "")
    check(pic == "sm_ground/A_%s.png" % gk and _os.path.exists("assets/3d/alola/A_%s.npz" % gk), f"{key}: walkable, its scene")
check("top" in A.get("rooms", {}) and "lift" in M.get("rooms", {}), "the altar's top, the tower's lift hall")
_tr = _tm["VAST_PONI_CANYON"]["rooms"]["trial"]
check(_tr["exits"].get("k") == "ALTAR_SUNNE_MOONE" and any(b["until"]["condition"] == ["al_dragonium"] for b in _tr.get("barred", [])),
      "the trial site's stairs up to the altar, after the Dragonium Z")
check(A["exits"].get("e") == "VAST_PONI_CANYON", "and back down")
T = A["rooms"]["top"]["people"]
_rt = _ev(T, "al_altar_rite")
check(len(_rt) == 2 and sorted(c["event"]["battle"]["team"][0] for c in _rt) == [7001, 7002]
      and all(c["event"]["battle"]["levels"] == [50] for c in _rt), "the flutes, Nebby evolves, Necrozma fuses (Dusk Mane / Dawn Wings Lv. 50)")
_ride = [c for c in _opts_of(T) if (c.get("event") or {}).get("travel") in ("MEGALO_TOWER", "ULTRA_MEGALOPOLIS")]   # (12-01 after closing: to the plaza, walked)
check(len(_ride) == 1, "the Ultra Recon Squad's ride to Megalo Tower")
_un = [c["event"]["battle"] for c in _ev(M["people"], "al_ultra_necrozma")]
check(len(_un) == 1 and _un[0]["team"] == [7003] and _un[0]["levels"] == [60] and len(_un[0]["totem"]["aura"]) == 5,
      "Ultra Necrozma Lv. 60, +1 to every stat")
_pp = _ev(M["people"], "al_poipole")
check(len(_pp) == 1 and _pp[0]["event"]["gift_pokemon"] == 803, "the squad's Poipole")
check(len(_ev(T, "al_beast_balls")) == 1 and _ev(T, "al_beast_balls")[0]["event"]["gift_item"] == {"BEAST_BALL": 3},
      "Lusamine's three Beast Balls")
check(not _sp["ALTAR_SUNNE_MOONE"].get("area_boss") and not _sp["MEGALO_TOWER"].get("area_boss"), "the menu-era bosses gone")

print("2) Mina's trial and Hapu's grand trial")
S_ = _tm["SEAFOLK_VILLAGE"]
HB = S_["rooms"]["houseboat"]
check(sum(1 for t in HB["exits"].values() if str(t).startswith("OUT:")) == 2
      and any(b["until"]["condition"] == ["al_beast_balls"] for b in S_.get("barred", [])), "Mina's houseboat: two doors, open after Necrozma")
_mb = _ev(HB["people"], "al_mina_battle")
check(len(_mb) == 1 and _mb[0]["event"]["battle"]["team"] == [303, 210, 743], "Mina's battle (Mawile, Granbull, Ribombee)")
_petals = {}
for key in ("HAUOLI_CEMETERY", "LUSH_JUNGLE", "WELA_VOLCANO_PARK", "MOUNT_HOKULANI"):
    for c in _opts_of(_tm[key]["people"]):
        f = (c.get("event") or {}).get("flag", "")
        if f.startswith("al_petal_"):
            _petals.setdefault(f, []).append(key)
for c in _opts_of(_tm["ALOLA_ROUTE_15"]["rooms"]["aether_house"]["people"]):
    f = (c.get("event") or {}).get("flag", "")
    if f.startswith("al_petal_"):
        _petals.setdefault(f, []).append("AETHER_HOUSE")
check(set(_petals) == {"al_petal_orange", "al_petal_green", "al_petal_red", "al_petal_yellow", "al_petal_purple"},
      f"the captains' petals ({sorted(_petals)})")
_rb = [c["event"]["battle"] for c in _ev(HB["people"], "al_mina_trial")]
check(len(_rb) == 1 and _rb[0]["team"] == [743] and _rb[0]["levels"] == [55] and _rb[0]["totem"]["aura"]["SPE"] == 2
      and _rb[0]["totem"]["ally"]["id"] == 279 and _rb[0]["totem"]["ally2"]["id"] == 242, "Totem Ribombee Lv. 55 (+2 all; Pelipper, Blissey)")
_E = _tm["EXEGGUTOR_ISLAND"]["people"]
_hg = _ev(_E, "al_hapu_grand")
check(len(_hg) == 1 and _hg[0]["event"]["battle"]["team"] == [623, 423, 330, 750], "Hapu's grand trial")
_gz = _ev(_E, "al_groundium")
check(len(_gz) == 1 and _gz[0]["event"]["give_badge"] == "PONI_STAMP" and _gz[0]["event"]["also_flags"] == ["al_necrozma_done"],
      "the Groundium Z, the Poni stamp, the League open (al_necrozma_done)")
_mu = json.load(open("assets/audio/music/alola/music.json", encoding="utf-8"))
check(_mu["areas"].get("ALTAR_SUNNE_MOONE") == "nj_lake01" and _mu["areas"].get("MEGALO_TOWER") == "mj_m01", "the altar's and the tower's tracks")

print("3) walking the altar")
st = walked("ALTAR_SUNNE_MOONE", (24, 140))
check(getattr(st, "area_key", None) == "ALTAR_SUNNE_MOONE", f"the altar's stairs walk ({type(st).__name__})")
if hasattr(st, "draw"):
    st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b12_01_altar.png")
print(f"\n##### {len(fails)} failures")

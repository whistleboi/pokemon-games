# Paldea's final pass, batch 1 (paldea-2, 12-10; the triage's bucket A): from part 27's save, a side part (no save).
# The content reader's misses placed (Tera Shards, the teacup / sweet / pot / Oval Stone / Reaper Cloth evolution items,
# the Gold Bottle Cap and its effect); the Ace Tournament's Tera Shard prize; the forms (Larry's Pom-Pom Oricorio,
# Kitakami's Sensu Oricorio and Midnight Lycanroc, Paldean Tauros ids, the Navi barrage's Paldean Wooper); Kitakami's Jacq;
# the towns' own music (Cascarrafa, Levincia, Artazon); Scarlet's League Reps by every area's Center.
#   bash dev/checks/run.sh paldea_final_1
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(27)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
import json
import collections
from src.pokemon import items as itemlib
from src.world import paldea_ace
from src.world.story_events import EVENTS as _SE

_PAL = {k: v for k, v in _tm.items() if k.startswith(("PALDEA", "KITAKAMI", "MOSSUI", "APPLE", "BLUEBERRY", "UNDERDEPTHS",
                                                       "CABO", "LOS_PLATOS", "INLET", "ONI", "WISTFUL", "MOSSFELL", "FELLHORN",
                                                       "CHILLING", "INFERNAL", "DREADED", "CRYSTAL", "TIMELESS", "COASTAL",
                                                       "SAVANNA", "CANYON", "POLAR", "TERARIUM"))}


def gifts(m):
    out = collections.Counter()

    def walk(o):
        if isinstance(o, dict):
            for k, v in (o.get("gift_item") or {}).items() if isinstance(o.get("gift_item"), dict) else ():
                out[k] += 1
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(m)
    return out


_all = collections.Counter()
for _m in _tm.values():
    _all.update(gifts(_m))

print("1) the reader's misses: Tera Shard and evolution-item balls, the Gold Bottle Cap")
_sh = sum(n for k, n in _all.items() if k.endswith("_TERA_SHARD"))
check(_sh >= 220, f"Tera Shard balls placed ({_sh})")
for _it in ("OVAL_STONE", "CRACKED_POT", "CHIPPED_POT", "REAPER_CLOTH", "UNREMARKABLE_TEACUP", "STRAWBERRY_SWEET", "GOLD_BOTTLE_CAP"):
    check(_all.get(_it), f"{_it} in a ball ({_all.get(_it, 0)})")
check(itemlib.known("GOLD_BOTTLE_CAP"), "the Gold Bottle Cap is an item")
_p = story.player_team[0]
_p.ivs = {k: 3 for k in ("HP", "ATTACK", "DEFENSE", "SPATK", "SPDEF", "SPEED")}
_ok, _line = itemlib.use_more(g, _p, "GOLD_BOTTLE_CAP")
check(_ok and set(_p.ivs.values()) == {31}, f"every gene to 31 ({_line})")
check(("TERA_SHARD", 5) in paldea_ace.PRIZES, "the Ace Tournament's prizes draw Tera Shards")

print("2) the forms")
check(7041 in _SE["paldea_larry_e4"]["battle"]["team"], "Larry's Oricorio is Pom-Pom (7041)")
_ad = g.loader.area_data
check(all("7043" in _ad[k] and "741" not in _ad[k] and "7044" in _ad[k] for k in ("WISTFUL_FIELDS_SCARLET_PERCENTAGES", "WISTFUL_FIELDS_VIOLET_PERCENTAGES")),
      "Wistful Fields: Sensu Oricorio, Midnight Lycanroc")
check(all("2057" in _ad[k] and "2055" not in _ad[k] for k in ("PALDEA_EAST_ONE_PERCENTAGES", "PALDEA_WEST_TWO_PERCENTAGES")),
      "Paldean Tauros: Combat (2057) and Blaze (2056) in Scarlet's fields")
check("2058" in json.dumps(_tm.get("PALDEA_NAVI_BASE", {})),
      "the Navi base's barrage: Paldean Wooper (2058)")

print("3) Kitakami's Jacq has his own look")
def _persons(m):
    ps = m.get("people") or {}
    for o in (ps.values() if isinstance(ps, dict) else ps):
        for c in ((o.get("any") or [o]) if isinstance(o, dict) else o if isinstance(o, list) else []):
            if isinstance(c, dict):
                yield c


_jq = [c for c in _persons(_tm["KITAKAMI_REVELERS_ROAD"]) if c.get("text") == "Jacq"]
check(_jq and all("g5_jacq" in json.dumps(c) and "kx_scientist_m" not in json.dumps(c) for c in _jq), f"Jacq on Reveler's Road: g5_jacq ({len(_jq)})")

print("4) the towns' own music")
_mj = json.load(open("assets/audio/music/paldea/music.json", encoding="utf-8"))
for _a, _t in (("PALDEA_CASCARRAFA", "west_c02"), ("PALDEA_LEVINCIA", "east_c03"), ("PALDEA_ARTAZON", "east_town")):
    check(_mj["areas"].get(_a) == _t and os.path.exists("assets/audio/music/paldea/%s.ogg" % _t), f"{_a}: {_t}")

print("5) the League Reps")
_reps = [(a, (c.get("event") or {})) for a, m in _PAL.items() for c in _persons(m) if c.get("text") == "League Rep"]
_fl = sorted(e.get("flag") for _, e in _reps)
check(len(set(_fl)) == 19 and all(e.get("requires") for _, e in _reps), f"19 reps, each needing its trainers ({len(_fl)})")
_rq = next(e for _, e in _reps if e.get("flag") == "pd_rep_south2")
for _f in _rq["requires"]:
    flags.pop(_f, None)
flags.pop("pd_rep_south2", None)
_had = story.inventory.get("TM027", 0)
st = town("PALDEA_AREA_TWO", open_tile("PALDEA_AREA_TWO")); settle(10)
_k = next(k for k, o in st.people.items() for c in (o.get("any") or [o]) if isinstance(c, dict) and c.get("text") == "League Rep")
st = town("PALDEA_AREA_TWO", beside(st, _k)); settle(10)
said.clear(); st._talk(_k); settle(120)
check(not flags.get("pd_rep_south2") and "Trainers out in" in heard(), f"before: the rep names the job {said[-2:]}")
for _f in _rq["requires"]:
    flags[_f] = True
st = town("PALDEA_AREA_TWO", beside(st, _k)); settle(10)
said.clear(); st._talk(_k); settle(120)
check(flags.get("pd_rep_south2") and story.inventory.get("TM027", 0) == _had + 1, f"after: TM027 Aerial Ace {said[-2:]}")
if not GS_MAKING:
    print(f"##### {len(fails)} failures")

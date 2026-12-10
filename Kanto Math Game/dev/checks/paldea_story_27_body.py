# Paldea's walked story, part 27 (12-09): D2's second half, from part 26's save. Perrin the photographer (Mossui Town) and the
# Bloodmoon Beast: her battle, the Timeless Woods' Ariados, the photos in the fog, catching Ursaluna, her Choice Scarf and
# Hisuian Growlithe; the Glitterati's seven meetings (Billy and O'Nare), Kitakami to the Great Crater.
# Maps: dev/builders/town_maps/paldea.py ("D2"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_27
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(26)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
from collections import deque
import os
MT, KW = "MOSSUI_TOWN", "KITAKAMI_TIMELESS_WOODS"


def talk_to(area, label):
    st = town(area, open_tile(area))
    k = spot_of(st, label)
    if k is None:
        return None
    st = town(area, beside(st, k)); settle(30)
    said.clear(); st._talk(k); settle(150)
    return k


print("94) Perrin and the Bloodmoon Beast")
from src.world import paldea_dex as _pdx   # (12-09: Perrin waits for 150 in the Kitakami Pokedex, as in Scarlet)
_kd = _pdx.kitakami_dex(story)
check(len(_kd) == len(set(_kd)) == 200, f"the Kitakami Pokedex: 200 ({len(_kd)})")
_dl = story.get_region_start("PALDEA").get("dex_list") or []
check(len(_dl) > 400 and set(_kd) <= set(_dl), f"the Paldea Pokedex: Paldea's 400, then Kitakami's own ({len(_dl)})")
if len(_pdx.registered(story, _kd)) < 150:
    talk_to(MT, "Perrin")
    check(any("150" in str(s) for s in said) and not flags.get("pd_kt_perrin"),
          f"under 150 Kitakami entries ({len(_pdx.registered(story, _kd))}), Perrin waits {said[-1:]}")
_seen = g.data.data.setdefault("seen_pokemon", [])
_seen += [p for p in _kd if p not in _seen]   # (the Kitakami Pokedex filled in)
check(_pdx.condition(story, "kitakami:150"), "150 Kitakami entries: Perrin will talk")
check(talk_event(MT, "kitakami_perrin"), "Perrin, the photographer from Sinnoh, in Mossui")
fight([(164, 68), (470, 70)], "Perrin (Noctowl Lv 68, Leafeon Lv 70)")
check(flags.get("pd_kt_perrin"), "Perrin: meet her in the Timeless Woods")
check(talk_event(KW, "kitakami_ariados"), "Perrin in the Timeless Woods")
cur = until(BATTLES, 900)
b = getattr(cur, "next_state", None) or cur
_o = (getattr(b, "opponent_team", None) or [None])[0]
check(_o is not None and int(_o.id) == 168 and int(_o.level) == 65, f"an Ariados ambush, Lv 65 ({type(b).__name__} {_o and (_o.id, _o.level)})")
win(cur); no_evolve(); settle(300)
check(flags.get("pd_kt_ariados"), "the Ariados driven off")
check(talk_to(KW, "Perrin") and flags.get("pd_kt_photos"), f"photos in the fog: the Beast comes {said[-1:]}")
st = town(KW, open_tile(KW)); settle(20)
k = next((k for k, o in st.people.items() for c in _opts(o) if isinstance(c, dict)
          and ((c.get("event") or {}).get("legend") or {}).get("id") == 901 and st._shown(c)), None)
check(k is not None, "the Bloodmoon Beast, out of the fog")
from src.states.overworld.dungeon import mon_look, follower_names
_lk = next((c.get("_look") for o in [st.people.get(k)] if o for c in _opts(o) if isinstance(c, dict) and (c.get("event") or {}).get("legend")), "")
class _UM: pass
_um = _UM(); (_um.id, _um.form), _um.is_shiny, _um.gender = mon_look(_lk or "mon:0"), False, None
check(_lk == "mon:901:bloodmoon" and follower_names(g, _um)[0] == "901_bloodmoon"
      and os.path.isfile(os.path.join("assets", "graphics", "dungeon", "followers", "901_bloodmoon.png")), f"drawn with its Bloodmoon sheet ({_lk})")
if k is not None:
    st = town(KW, beside(st, k)); said.clear(); st._talk(k)
    cur = until(BATTLES + ("WildBattleState",), 600)
    b = getattr(cur, "next_state", None) or cur
    _o = getattr(b, "opponent_pokemon", None)
    check(type(b).__name__ == "WildBattleState" and _o is not None and int(_o.id) == 901 and int(_o.level) == 70,
          f"a wild battle with Ursaluna Lv 70 ({type(b).__name__} {_o and (_o.id, _o.level)})")
    if type(b).__name__ == "WildBattleState":
        b._record_boss_win(); b.player_won = True; b.exit_battle(); settle(300)   # (beaten, not caught)
    check(flags.get("pd_kt_ursaluna") and flags.get("legend_rematch_pd_kt_ursaluna"), "beaten, not caught: it's back another day")
    _ur = lambda st: any(st._shown(c) for o in st.people.values() for c in _opts(o) if isinstance(c, dict)
                         and ((c.get("event") or {}).get("legend") or {}).get("id") == 901)
    check(not _ur(town(KW, open_tile(KW))), "today the woods are quiet")
    flags["legend_rematch_pd_kt_ursaluna"] -= 1   # (the next day)
    check(_ur(town(KW, open_tile(KW))), "the next day, the Bloodmoon Beast is back")
    flags.pop("legend_rematch_pd_kt_ursaluna", None)   # (caught: the battle's catch takes its rematch away - battle.py)
check(flags.get("pd_kt_ursaluna"), "the Bloodmoon Beast caught")
_had = story.inventory.get("CHOICE_SCARF", 0)
_n58 = sum(1 for p in list(story.player_team) + list(story.pc_pokemon) if p and int(p.id) in (58, 2039))
check(talk_to(MT, "Perrin") and flags.get("pd_kt_perrin_done"), f"back to Perrin {said[-2:]}")
_g = [p for p in list(story.player_team) + list(story.pc_pokemon) if p and int(p.id) in (58, 2039)]
check(story.inventory.get("CHOICE_SCARF", 0) > _had and len(_g) > _n58 and int(_g[-1].id) == 2039
      and int(_g[-1].level) == 15, f"a Choice Scarf and a Hisuian Growlithe Lv 15 ({_g and (_g[-1].id, _g[-1].level)})")

print("95) The Glitterati: Billy and O'Nare's seven meetings, Kitakami to the Great Crater")
GL = ((1, "KITAKAMI", "battle", [(53, 65)]), (2, "PALDEA_NORTH_TWO", "BIG_PEARL", 15), (3, "PALDEA_AREA_ONE_EAST", "NUGGET", 15),
      (4, "APPLE_HILLS", "battle", [(53, 65)]), (5, "PALDEA_CASSEROYA", "PEARL_STRING", 10), (6, "PALDEA_GLASEADO_NORTH", "BIG_NUGGET", 10),
      (7, "PALDEA_AREA_THREE", "battle", [(930, 65), (53, 69)]))
st = town("APPLE_HILLS", open_tile("APPLE_HILLS")); settle(20)
check(not any(st._shown(c) for o in st.people.values() for c in _opts(o) if isinstance(c, dict) and c.get("text") == "O'Nare"),
      "O'Nare isn't in Apple Hills before the first meeting")
for n, area, what, x in GL:
    if what == "battle":
        check(talk_event(area, "glitterati_%d" % n), f"meeting {n}: O'Nare challenges you ({area})")
        fight(x, f"O'Nare, meeting {n} ({x})")
    else:
        _had = story.inventory.get(what, 0)
        check(talk_to(area, "O'Nare") is not None and story.inventory.get(what, 0) == _had + x, f"meeting {n}: {x} x {what} ({area}) {said[-1:]}")
    check(flags.get("pd_gl_%d" % n), f"meeting {n} done")
_had = story.inventory.get("BIG_NUGGET", 0)
check(talk_to("PALDEA_AREA_THREE", "O'Nare") is not None and flags.get("pd_gl_prize") and story.inventory.get("BIG_NUGGET", 0) == _had + 25,
      f"the last meeting's prize: 25 Big Nuggets {said[-1:]}")
gs_write_save(27)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")

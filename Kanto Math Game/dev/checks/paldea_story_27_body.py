# Paldea's walked story, part 27 (12-09): D2's second half, from part 26's save. Perrin the photographer (Mossui Town) and the
# Bloodmoon Beast: her battle, the Timeless Woods' Ariados, the photos in the fog, catching Ursaluna, her Choice Scarf and
# Hisuian Growlithe; O'Nare of the Glitterati in Apple Hills.
# Maps: dev/builders/town_maps/paldea.py ("D2"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_27
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(26)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
from collections import deque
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
if k is not None:
    st = town(KW, beside(st, k)); said.clear(); st._talk(k)
    cur = until(BATTLES + ("WildBattleState",), 600)
    b = getattr(cur, "next_state", None) or cur
    _o = getattr(b, "opponent_pokemon", None)
    check(type(b).__name__ == "WildBattleState" and _o is not None and int(_o.id) == 901 and int(_o.level) == 70,
          f"a wild battle with Ursaluna Lv 70 ({type(b).__name__} {_o and (_o.id, _o.level)})")
    if type(b).__name__ == "WildBattleState":
        b._record_boss_win(); b.player_won = True; b.exit_battle(); settle(300)
    flags.pop("legend_rematch_pd_kt_ursaluna", None)   # (caught)
check(flags.get("pd_kt_ursaluna"), "the Bloodmoon Beast caught")
_had = story.inventory.get("CHOICE_SCARF", 0)
_n58 = sum(1 for p in list(story.player_team) + list(story.pc_pokemon) if p and int(p.id) in (58, 2039))
check(talk_to(MT, "Perrin") and flags.get("pd_kt_perrin_done"), f"back to Perrin {said[-2:]}")
_g = [p for p in list(story.player_team) + list(story.pc_pokemon) if p and int(p.id) in (58, 2039)]
check(story.inventory.get("CHOICE_SCARF", 0) > _had and len(_g) > _n58 and int(_g[-1].id) == 2039
      and int(_g[-1].level) == 15, f"a Choice Scarf and a Hisuian Growlithe Lv 15 ({_g and (_g[-1].id, _g[-1].level)})")

print("95) O'Nare of the Glitterati, on holiday in Apple Hills")
check(talk_event("APPLE_HILLS", "kitakami_onare"), "O'Nare in Apple Hills")
fight([(53, 65)], "O'Nare (Persian Lv 65)")
check(flags.get("pd_kt_onare"), "O'Nare beaten")
gs_write_save(27)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")

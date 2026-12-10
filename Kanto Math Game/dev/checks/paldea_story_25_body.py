# Paldea's walked story, part 25 (12-09): D1 part D (its second half), from part 24's save (after The Way Home: the _strong teams). IGN's
# "Fighting the Loyal Three" and "Fighting and Capturing Ogerpon": Ogerpon in Mossui and the three villagers' hints, the
# Loyal Three as Titans (Okidogi, Munkidori, Fezandipiti), the village hails Ogerpon, Kieran's last battle at the den,
# Ogerpon's three masked phases and the catch, Grandpa's masks, Carmine at Loyalty Plaza with Ogerpon along, the end.
# Maps: dev/builders/town_maps/paldea.py ("D1 part D"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_25
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(24)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
from collections import deque
import time as _time
_T = [_time.time()]


def lap(name):
    if not GS_MAKING:
        print(f"   ({name}: {_time.time() - _T[0]:.0f} s)", flush=True)
    _T[0] = _time.time()
import os
PB, WF, CW, AH, OM, DD, MT = ("KITAKAMI_PARADISE_BARRENS", "WISTFUL_FIELDS", "CHILLING_WATERHEAD", "APPLE_HILLS", "ONI_MOUNTAIN",
                              "DREADED_DEN", "MOSSUI_TOWN")


def talk_to(area, label, room=None):
    st = town(area, open_tile(area) if not room else tiles_of(area, ".", room)[0], room=room)
    k = spot_of(st, label)
    if k is None:
        return None
    st = town(area, beside(st, k), room=room); settle(30)
    said.clear(); st._talk(k); settle(120)
    return k


def boss(area, key, pid, lv, label):
    check(talk_event(area, key), f"{label}: found")
    cur = until(BATTLES, 900)
    b = getattr(cur, "next_state", None) or cur
    _o = (getattr(b, "opponent_team", None) or [None])[0]
    check(_o is not None and int(_o.id) == pid and int(_o.level) == lv, f"{label}, Lv {lv} ({type(b).__name__} {_o and (_o.id, _o.level)})")
    win(cur); no_evolve(); settle(300)


print("88) Ogerpon in Mossui; the three villagers who saw where the Loyal Three went")
st = town(MT, open_tile(MT)); settle(150)
check(flags.get("pd_kt_og_town"), f"Ogerpon follows you into town {said[-2:]}")
for nm, f in (("Boy", "pd_kt_hint_oki"), ("Old man", "pd_kt_hint_munki"), ("Woman", "pd_kt_hint_fez")):
    talk_to(MT, nm)
    check(flags.get(f), f"the {nm.lower()}: {said[-1:]}")

lap("hints")
print("89) The Loyal Three, grown huge like Titans: their masks back")
boss(PB, "kitakami_okidogi_strong", 1014, 85, "Okidogi in the north of Paradise Barrens")
check(flags.get("pd_kt_okidogi"), "Okidogi flees, dropping the Cornerstone Mask (its after-battle lines)")
boss(WF, "kitakami_munkidori_2_strong", 1015, 85, "Munkidori at Wisteria Pond")
check(flags.get("pd_kt_munki2"), "the Wellspring Mask (its after-battle lines)")
boss(CW, "kitakami_fezandipiti_strong", 1016, 85, "Fezandipiti at Chilling Waterhead's far end")
check(flags.get("pd_kt_fezan"), "the Hearthflame Mask (its after-battle lines)")

lap("titans")
print("90) The village hails Ogerpon; Kieran's last battle; Ogerpon's four masks and the catch; Grandpa's masks")
st = town(MT, open_tile(MT)); settle(200)
check(flags.get("pd_kt_hailed"), f"the village: they were wrong about the ogre {said[-2:]}")
st = town(OM, zone_tile(OM, "pd_kt_kieran5_on")); settle(60)
fight([(275, 71), (469, 72), (1011, 72), (476, 71), (62, 72), (472, 76)], "Kieran at the Dreaded Den (Shiftry ... Gliscor, Lv 71-76)")
check(flags.get("pd_kt_kieran5"), "Kieran beaten: Ogerpon chose you")
_ogl = [c.get("_look") for o in town(DD, open_tile(DD)).people.values() for c in _opts(o) if isinstance(c, dict)
        and str(c.get("_from_event") or "").startswith("kitakami_ogerpon_")]
check({"mon:1017:fire_mask", "mon:1017:water_mask", "mon:1017:rock_mask"} <= set(_ogl)
      and all(os.path.isfile(os.path.join("assets", "dungeon", "followers", "1017_%s_mask.png" % m)) for m in ("fire", "water", "rock")),
      f"Ogerpon wears each mask's own sheet ({sorted(set(_ogl))})")
for mask, tera in (("hearthflame", "FIRE"), ("wellspring", "WATER"), ("cornerstone", "ROCK")):
    check(talk_event(DD, "kitakami_ogerpon_%s_strong" % mask), f"Ogerpon, the {mask.title()} Mask")
    cur = until(BATTLES, 900)
    check(type(cur).__name__ in BATTLES and team_of(cur) == [(1017, 70)] and tera_of(cur, 1017) in ([tera], []),
          f"Ogerpon Lv 70, Terastallized {tera} ({team_of(cur)} {tera_of(cur, 1017)})")
    win(cur); no_evolve()
    check(flags.get("pd_kt_og_" + mask), f"the {mask.title()} Mask phase won")
st = town(DD, open_tile(DD)); settle(20)
k = next((k for k, o in st.people.items() for c in _opts(o) if isinstance(c, dict) and ((c.get("event") or {}).get("legend") or {}).get("id") == 1017
          and st._shown(c)), None)
check(k is not None, "the last phase: Ogerpon in the Teal Mask, to catch")
if k is not None:
    st = town(DD, beside(st, k)); said.clear(); st._talk(k)
    cur = until(BATTLES + ("WildBattleState",), 600)
    b = getattr(cur, "next_state", None) or cur
    _o = getattr(b, "opponent_pokemon", None)
    check(type(b).__name__ == "WildBattleState" and _o is not None and int(_o.id) == 1017 and int(_o.level) == 70,
          f"a wild battle with Ogerpon Lv 70 ({type(b).__name__} {_o and (_o.id, _o.level)})")
    if type(b).__name__ == "WildBattleState":
        b._record_boss_win(); b.player_won = True; b.exit_battle(); settle(300)
    flags.pop("legend_rematch_pd_kt_ogerpon", None)   # (caught)
check(flags.get("pd_kt_ogerpon"), "Ogerpon caught")
from src.pokemon.data import Pokemon
while len([p for p in story.player_team if p]) > 5:
    story.player_team.pop()
_og = Pokemon(g.loader.fetch_specific(1017), g.assets); _og.level = 70
story.player_team.append(_og)   # (the catch's Ogerpon, with you)
_had = {m: story.inventory.get(m, 0) for m in ("HEARTHFLAME_MASK", "WELLSPRING_MASK", "CORNERSTONE_MASK")}
check(talk_to(MT, "Kieran's house") and flags.get("pd_kt_masks") and all(story.inventory.get(m, 0) > n for m, n in _had.items()),
      f"Grandpa: Ogerpon's three masks {said[-1:]}")

lap("den + Ogerpon + masks")
print("91) Carmine at Loyalty Plaza, with Ogerpon along; the end of the school trip")
check(talk_event(AH, "kitakami_carmine_4_strong"), "Carmine waits at Loyalty Plaza")
fight([(262, 70), (877, 71), (542, 72), (38, 72), (1013, 74)], "Carmine (Mightyena, Morpeko, Leavanny, Ninetales, Sinistcha - Lv 70-74)")
settle(300)
check(flags.get("pd_kt_carmine4"), "Carmine beaten")
st = town(MT, open_tile(MT)); settle(250)
check(flags.get("pd_kt_done"), f"the crowd at the Community Center: The Teal Mask's end {said[-2:]}")
lap("Carmine + end")
gs_write_save(25)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")

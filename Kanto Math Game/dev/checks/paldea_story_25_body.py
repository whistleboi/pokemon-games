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
# (G13, 12-15: seen first off the high ledge, flying into the cave; then outside its low mouth, through the cave on foot)
st = town(OM, zone_tile(OM, "pd_kt_fez_seen")); _up = []
for _ in range(1500):
    settle(1)
    for _a in (st.scenes.actors if getattr(st, "scenes", None) else []):
        _up.append((_a["sheet"], tuple(_a["m"].pos), _a["spec"].get("big")))
    if flags.get("pd_kt_fez_seen") and not _busy(g.current_state):
        break
check(flags.get("pd_kt_fez_seen") and ("mon:1016", (422, 177), 3.75) in _up and any(p[1][0] <= 402 for p in _up),
      f"Fezandipiti hangs off the high ledge, then flies into the cave's mouth ({_up[:1]} .. {_up[-1:]})")
check("yip-ip-ippy" in heard().lower() and "into the cave" in heard().lower(), f"its call, and where it went {said[-2:]}")
_cw, _hi, _lo = _tm[CW], (35, 51), (112, 41)
_ok = {(x, y) for y, r in enumerate(_cw["art"]) for x, c in enumerate(r) if c in "./N,"} | {_hi, _lo}
_seen, _q = {_hi}, deque([_hi])
while _q:
    _x, _y = _q.popleft()
    for _n in ((_x + 1, _y), (_x - 1, _y), (_x, _y + 1), (_x, _y - 1)):
        if _n in _ok and _n not in _seen:
            _seen.add(_n); _q.append(_n)
check(_lo in _seen and _cw["edge_to"].get("35,51") == [398, 177] and _cw["edge_to"].get("112,41") == [478, 170],
      "the cave's high mouth leads down to its low one")
st = town(OM, zone_tile(OM, "pd_kt_fez_on"))
cur = until(BATTLES, 900)
b = getattr(cur, "next_state", None) or cur
_o = (getattr(b, "opponent_team", None) or [None])[0]
check(_o is not None and (int(_o.id), int(_o.level)) == (1016, 85), f"out of the low mouth: Carmine, and Fezandipiti Lv 85 ({type(b).__name__}) {said[-2:]}")
win(cur); no_evolve(); settle(300)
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
      and all(os.path.isfile(os.path.join("assets", "graphics", "dungeon", "followers", "1017_%s_mask.png" % m)) for m in ("fire", "water", "rock")),
      f"Ogerpon wears each mask's own sheet ({sorted(set(_ogl))})")
# (12-09, Jordan: "Ogerpon as one continuous fight" - one battle, its four masks; src/world/ogerpon_fight.py, battle.phases)
check(talk_event(DD, "kitakami_ogerpon_hearthflame_strong"), "Ogerpon steps out in the Hearthflame Mask")
cur = until(BATTLES + ("WildBattleState",), 900)
b = getattr(cur, "next_state", None) or cur
_o = getattr(b, "opponent_pokemon", None)
check(type(b).__name__ == "WildBattleState" and _o is not None and (int(_o.id), int(_o.level)) == (1017, 70) and len(b.__dict__.get("phases") or []) == 4,
      f"one wild battle with Ogerpon Lv 70, four masks ({type(b).__name__} {_o and (_o.id, _o.level)})")
if type(b).__name__ == "WildBattleState" and _o is not None:
    check(_o.types == ["FIRE"] and _o.held_item == "HEARTHFLAME_MASK", f"it opens in the Hearthflame Mask, Terastallized Fire ({_o.types})")
    for mask, tera in (("WELLSPRING_MASK", "WATER"), ("CORNERSTONE_MASK", "ROCK"), (None, "GRASS")):
        b.opponent_hp = _o.current_hp = 0
        _ms = []
        check(b._phase_next(_ms) and _o.types == [tera] and _o.held_item == mask and b.opponent_hp == _o.get_max_hp() > 0,
              f"knocked out, it's back - {mask or 'the Teal Mask'}, Terastallized {tera}, full HP ({_ms[-3:]})")
    b.opponent_hp = _o.current_hp = 0
    check(not b._phase_next([]) and all(flags.get("pd_kt_og_" + m) for m in ("hearthflame", "wellspring", "cornerstone")),
          "the Teal Mask knocked out: the battle's end, every mask beaten")
    b._record_boss_win(); b.player_won = True; b.exit_battle(); settle(300)
    flags.pop("legend_rematch_pd_kt_ogerpon", None)   # (caught)
st = town(DD, open_tile(DD)); settle(20)
check(not any(st._shown(c) for o in st.people.values() for c in _opts(o) if isinstance(c, dict) and str(c.get("text") or "").startswith("Ogerpon")),
      "caught: no Ogerpon left at the den")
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

print("91b) the \"We Love Loyalty Plaza\" drive (F12 12-14): the caretaker collects, the monument is rebuilt")
_keep = (story.money, story.inventory.get("PRETTY_WING", 0), {f: flags.get(f) for f in ("pd_kt_drive", "pd_kt_drive_met",
         "pd_kt_monument_fixed", "pd_kt_monument_seen")})
_rub = [b for b in _tm[AH].get("barred") or [] if str(b.get("look", "")).endswith("loyal_rubble")]
check(len(_rub) == 1 and _rub[0].get("when") == {"condition": ["pd_kt_monument_broken"]} and flags.get("pd_kt_monument_broken"),
      "the monument lies in rubble after the Loyal Three wake")
story.money = 1500000
check(talk_to("KITAKAMI_HALL", "Caretaker") and picks(100000) and flags.get("pd_kt_drive") == 100000
      and story.inventory.get("PRETTY_WING", 0) == _keep[1] + 10, f"the caretaker's drive: $100,000 given, 10 Pretty Feathers {said[-2:]}")
for _ in range(9):
    settle(100); talk_to("KITAKAMI_HALL", "Caretaker"); picks(100000)
settle(200)
check(flags.get("pd_kt_monument_fixed") and story.money == 500000 and "contractor" in heard().lower(),
      f"$1,000,000 reached: the monument rebuilt {said[-2:]}")
said.clear()
st = town(AH, zone_tile(AH, "pd_kt_monument_fixed")); settle(1)
for _ in range(8):
    settle(150)
    if flags.get("pd_kt_monument_seen") and not _busy(g.current_state):
        break
check(flags.get("pd_kt_monument_seen") and "hurray" in heard().lower(), f"the caretaker at the rebuilt monument {said[-2:]}")
story.money, story.inventory["PRETTY_WING"] = _keep[0], _keep[1]
for _f, _v in _keep[2].items():   # (the save goes on as it was: the drive is the player's own to give to)
    if _v is None:
        flags.pop(_f, None)
    else:
        flags[_f] = _v
lap("the drive")
gs_write_save(25)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")

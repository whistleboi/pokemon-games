# Kalos batch 14f (11-30): Legends Z-A's side missions with a content reason (Jordan: a Mega Stone, a legend or Mythical,
# a key item or a TM-style unlock) - ten that give a TM, and SM075's Galarica Cuff and Wreath. The list and what was
# skipped: kanto_handoff/kalos_check/ZA_SIDE_LIST.md. The main story's flags are set by hand.
# Screenshots: dev/checks/out/kalos_b14f_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_b14f
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def shot(name):
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_b14f_{name}.png")


def ZL(lv):
    return int(lv)   # (Z-A's own levels: Lumiose is its own region, 12-01)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "LUMIOSE"   # (Z-A is its own region from the start screen, 12-01: no Kalos game before it)
flags.update({"lumiose_active": True, "za_started": True, "received_starter_lumiose": True,
              "za_started": True, "za_starter": 152})
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
TMS = json.load(open("assets/data/tms.json", encoding="utf-8"))


def near(area, room, text):
    m = _tm[area]["rooms"][room] if room else _tm[area]
    ns = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    for (x, y), o in zip(ns, m["people"]):
        if any(isinstance(c, dict) and c.get("text", "").rstrip() == text.rstrip() for c in (o if isinstance(o, list) else [o])):
            return next((a, b) for a, b in ((x, y + 1), (x - 1, y), (x + 1, y), (x, y - 1)) if m["art"][b][a] == ".")
    return None


def fight():
    cur = until(BATTLES, 1500)
    t = team_of(cur)
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(300)
    return t


def meet(area, room, text):
    at = near(area, room, text)
    if at is None:
        check(False, f"{text} stands in {area} {room or ''}")
        return None
    st = town(area, at, room=room)
    talk(st, text)
    return st


def enter(area, room, at):
    town(area, at, room=room)
    settle(900)


print("1) the Journal and the list")
ms = {m["id"]: m for m in json.load(open("assets/data/kalos_area_data.json", encoding="utf-8"))["JOURNAL_MISSIONS"]}
za = ["kalos_za%d" % i for i in range(200, 211)]
check(all(ms.get(k, {}).get("type") == "SIDE" for k in za), f"side missions kalos_za200-210 ({sum(k in ms for k in za)} of 11)")
qb = json.load(open("assets/data/quest_book.json", encoding="utf-8"))["LUMIOSE"]   # (Z-A's own book since Lumiose City became a region, 12-01)
check(any(a["title"] == "Lumiose Side Missions" and len(a["chapters"]) == 11 for a in qb), "their own Quest Book arc")
check(not any("!" in c["title"] + c["say"] for a in qb for c in a["chapters"] if c["mission"] in za), "no '!' in any title or line")

print("2) the battles and their TMs")
SM = [(26, "za_mm10", "LUMIOSE_CITY", None, "Armie", (322, ZL(30)), "WILL-O-WISP"),
      (34, "za_mm10", "LUMIOSE_PLAZAS", None, "Psychic", (64, ZL(34)), "REFLECT"),
      (41, "za_mm14", "LUMIOSE_SOUTH_WEST", None, "Hiker", (569, ZL(37)), "SPIKES"),
      (46, "za_mm19", "LUMIOSE_NORTH", None, "Bird Keeper", (18, ZL(43)), "FLY"),
      (79, "za_mm24", "LUMIOSE_PLAZAS", None, "Fairy Fan", (36, ZL(52)), "METRONOME"),
      (88, "za_mm24", "LUMIOSE_CITY", None, "Novice Cabbie", (428, ZL(54)), "AGILITY"),
      (96, "za_mm26", "LUMIOSE_CENTRICO", None, "Artist", (711, ZL(57)), "SELF-DESTRUCT")]
by_move = {v.get("move"): k for k, v in TMS.items()}
for no, gate, area, room, who, want, move in SM:
    flags[gate] = True
    at = near(area, room, who)
    meet(area, room, who)
    t = fight()
    enter(area, room, at)
    tm = by_move[move]
    check(flags.get("za_sm%03d" % no) and want in t and story.inventory.get(tm, 0) >= 1,
          f"SM{no:03d} {who}: {want} in {t}; {tm} {move.title()}")
shot("01_side")

print("3) SM075: the Galarica Cuff and Wreath")
meet("LUMIOSE_PLAZAS_SOUTH", None, "Girl")
t = fight()
enter("LUMIOSE_PLAZAS_SOUTH", None, near("LUMIOSE_PLAZAS_SOUTH", None, "Girl"))
check(flags.get("za_sm075") and (2023, ZL(50)) in t and story.inventory.get("GALARICA_CUFF", 0) >= 1
      and story.inventory.get("GALARICA_WREATH", 0) >= 1, f"Galarian Slowbro and Slowking; the Cuff and the Wreath ({t})")

print("4) Rintaro's Full Course of Battles at Le Nah")
for no, label, n, gate, move, last in ((29, "Full Course *", 3, "za_mm10", "SUBSTITUTE", (667, ZL(30))),
                                       (60, "Full Course **", 5, "za_mm19", "WHIRLWIND", (475, ZL(45))),
                                       (94, "Full Course ***", 10, "za_mm26", "KNOCK-OFF", (248, ZL(55)))):
    flags[gate] = True
    t = []
    meet("LUMIOSE_CITY", "le_nah", label)   # (12-14 gap G1, as Z-A: one talk, the courses back to back, no healing between)
    chained, kept = True, True
    for i in range(n):
        cur = until(BATTLES, 1500)
        if i and type(cur).__name__ not in BATTLES:
            chained = False
        if i:
            kept = kept and story.player_team[0].current_hp == 1
        story.player_team[0].current_hp = 1
        t = fight()
    story.player_team[0].current_hp = story.player_team[0].max_hp
    check(chained, f"SM{no:03d}: each win goes straight on to the next course (no walking off between)")
    check(kept, f"SM{no:03d}: no healing between the courses")
    at = near("LUMIOSE_CITY", "le_nah", label)
    enter("LUMIOSE_CITY", "le_nah", at)
    tm = by_move[move]
    check(flags.get("za_sm%03d" % no) and last in t and story.inventory.get(tm, 0) >= 1,
          f"SM{no:03d}: {n} Gourmets back to back, the last {t}; {tm} {move.title()}")
shot("02_le_nah")
from src.world import kalos_story as _ks
_c = {"flag": "za_sm_test", "stages": [{}, {}], "lines": [["a"], ["b"]]}
_l = _ks.after_battle(g, {"course": _c, "i": 1}, False)
check(isinstance(_l, list) and not flags.get("za_sm_test") and "starts again" in " ".join(_l),
      f"a course lost: the meal ends, nothing cleared, the next try starts from the first plate ({_l})")

print("5) the encyclopedia card (12-01): promises kept, real classes and looks")
_ev = {}
for _area in ("LUMIOSE_CITY", "LUMIOSE_PLAZAS", "LUMIOSE_SOUTH_WEST", "LUMIOSE_NORTH", "LUMIOSE_PLAZAS_SOUTH", "LUMIOSE_CENTRICO"):
    for _o in _tm[_area]["people"]:
        for _c in (_o if isinstance(_o, list) else [_o]):
            if isinstance(_c, dict) and isinstance(_c.get("event"), dict):
                _e = _c["event"]
                _b = _e.get("battle") or (((_e.get("stages") or [{}])[0]).get("battle"))
                if _b and str(_e.get("flag", "")).startswith("za_sm"):
                    _ev[_e["flag"]] = (_c, _e, _b)
_ps = _ev.get("za_sm034", (None, None, {}))[2]
check(_ps.get("class") == "PSYCHIC" and "LIGHT-SCREEN" in _ps.get("movesets", {}).get("666", []) and "REFLECT" in _ps.get("movesets", {}).get("64", []),
      "SM034's Psychic hides behind Light Screen and Reflect, as promised")
_hk = _ev.get("za_sm041", (None, None, {}))[2]
check(_hk.get("class") == "HIKER" and "STEALTH-ROCK" in _hk.get("movesets", {}).get("95", []) and "TOXIC-SPIKES" in _hk.get("movesets", {}).get("569", []),
      "SM041's Hiker sets his traps: Stealth Rock, Toxic Spikes")
_bad = {f: b.get("class") for f, (_c, _e, b) in _ev.items() if f in ("za_sm034", "za_sm041", "za_sm046", "za_sm075", "za_sm079", "za_sm096")
        and (b.get("class") == "PKMN_TRAINER" or str(b.get("sprite", "")).startswith("b2_"))}
check(len(_ev) >= 8 and not _bad, f"the side missions' trainers have their own classes and Kalos portraits ({len(_ev)} met; wrong: {_bad})")
check(not any("backpacker" in str(c.get("_look")) for f, (c, _e, _b) in _ev.items() if f == "za_sm046"), "the Bird Keeper doesn't walk as a Backpacker")
_cab = _ev.get("za_sm088", (None, {}, None))[1]
check((_cab.get("then") or {}).get("travel") == "LUMIOSE_PLAZAS", "the Novice Cabbie's ride is a real one, after her battle")
at = near("LUMIOSE_CITY", None, "Novice Cabbie")
st = town("LUMIOSE_CITY", at)
talk(st, "Novice Cabbie")
settle(900)
check(story.current_area_key == "LUMIOSE_PLAZAS", f"talk to her after the battle: off to Magenta Plaza ({story.current_area_key})")
shot("03_cab_ride")
_looks = json.dumps([_tm["LOST_HOTEL"], _tm["KALOS_ROUTE_6"], _tm["GLITTERING_CAVE"]])
check("obj_trash_can.png" in _looks and "obj_bush.png" in _looks and "obj_cracked_rock.png" in _looks,
      "the Lost Hotel's trash cans, Route 6's bush and the cracked rock look like what they are, not item balls")
_lg = json.dumps(_tm["KALOS_POKEMON_LEAGUE"])
check("xy_e4r_" in _lg and "Hennessy" in json.dumps(_tm["BATTLE_CHATEAU"]) and "battle_chateau_cleared" in json.dumps(_tm["BATTLE_CHATEAU"]),
      "town_maps.json carries the League rematch and the Chateau's ladder (a merge once dropped them)")

print(f"##### {len(fails)} failures")

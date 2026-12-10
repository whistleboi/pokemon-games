# Alola batch 10 (alola-ahead, 12-01): Aether Paradise again (USUM part 21) - Gladion's ship from Malie, the Employees on
# the docks, Faba twice, B2F (the lift hall, the hallway, Secret Labs A and B), the multi battles beside Hau and Gladion,
# the courtyard's grunts and Guzma, the mansion (Dulse / Soliera, Lusamine), the wormhole, Cosmoem, the Master Ball.
# Screenshots: dev/checks/out/alola_b10_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_b10
import json
from types import SimpleNamespace as _NS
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
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
A = _tm["AETHER_PARADISE"]
R = A["rooms"]


def _opts_of(people):
    return [c for o in people for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


def _ev(people, flag):
    return next((c for c in _opts_of(people) if (c.get("event") or {}).get("flag") == flag), None)


def _team(battle, flag):
    try:
        st = _cm._start_event_battle(g, "AETHER_PARADISE", dict(battle), flag)
        nxt = getattr(st, "next_state", None) or st
        return [(p.id, p.level) for p in (getattr(nxt, "opponent_team", None) or [])], nxt
    except Exception as e:
        return repr(e), None


print("1) the maps: B2F and the mansion as rooms of Aether Paradise, from Ultra Moon's own zones")
check({"b2_lift", "b2_hall", "lab_a", "lab_b", "mansion_hall", "mansion_room"} <= set(R), f"the new rooms ({sorted(R)})")
check(R["entrance"]["exits"].get("j") == "ROOM:b2_lift" and R["entrance"]["exits"].get("h") == "ROOM:mansion_hall",
      "the entrance: the lift down to B2F, the courtyard's door into the mansion")
check(set(R["b2_hall"]["exits"].values()) >= {"ROOM:b2_lift", "ROOM:lab_a", "ROOM:lab_b"}, "B2F's hallway: the lift hall, Labs A and B")
check(R["mansion_hall"]["exits"].get("v") == "ROOM:entrance" and "ROOM:mansion_room" in R["mansion_hall"]["exits"].values(),
      "the mansion's hall: out to the courtyard, in to Lusamine's room")
_fy = _opts_of(_tm["MALIE_CITY"]["rooms"]["ferry"]["people"])
_sh = [c for c in _fy if (c.get("event") or {}).get("travel") == "AETHER_PARADISE"]
check(len(_sh) == 1 and _sh[0]["condition"] == ["al_darkinium", "not:al_aether2"], "Malie's terminal: Gladion's ship after Nanu's grand trial")

print("2) the gates: the docks' six, Faba's lift, Faba's key, Guzma's door, the Squad's door")
_bars = {tuple(b["until"]["condition"]): b for b in A.get("barred", []) if b.get("until")}
check(any(len(k) == 6 and all(f.startswith("al_a2_dock") for f in k) and (b.get("when") or {}).get("condition") == ["al_aether2"]
          for k, b in _bars.items()), "the lift from the docks: shut till all six Employees are beaten (this visit only)")
_eb = {tuple(b["until"]["condition"]) for b in R["entrance"].get("barred", []) if b.get("until")}
check({("al_faba1",), ("al_faba2",), ("al_a2_guzma",)} <= _eb, f"1F: B2F's lift after Faba, the north doors after his key, the mansion after Guzma ({_eb})")
check(any(tuple(b["until"]["condition"]) == ("al_a2_squad",) for b in R["mansion_hall"].get("barred", [])),
      "the mansion's inner door: after the Ultra Recon Squad")

print("3) the battles, Ultra Moon's own teams")
_docks = [c for c in _opts_of(A["people"]) if str((c.get("event") or {}).get("flag", "")).startswith("al_a2_dock")]
check(len(_docks) == 6 and sorted(len(c["event"]["battle"]["team"]) for c in _docks) == [1, 1, 2, 2, 2, 3], "the docks' six Employees")
f1 = _ev(R["entrance"]["people"], "al_faba1")["event"]["battle"]
t, _ = _team(f1, "al_faba1")
check(t == [(97, 43)], f"Faba on 1F: Hypno Lv. 43 ({t})")
lb = _ev(R["lab_b"]["people"], "al_a2_labb")["event"]["battle"]
t, b = _team(lb, "al_a2_labb")
check(type(b).__name__ == "DoubleBattleState" and sorted(x[0] for x in t) == [367, 368], f"Lab B: Huntail and Gorebyss, a double battle ({type(b).__name__}, {t})")
story.story_flags["alola_starter"] = 722 if False else story.story_flags.get("alola_starter")
m1 = _ev(R["entrance"]["people"], "al_a2_multi1")["event"]["battle"]
t, b = _team(m1, "al_a2_multi1")
check(type(b).__name__ == "DoubleBattleState" and getattr(b, "partner_name", None) == "Hau" and sorted(x[0] for x in t) == [345, 347],
      f"beside Hau: Lileep and Anorith ({type(b).__name__}, partner {getattr(b, 'partner_name', None)}, {t})")
f2 = _ev(R["entrance"]["people"], "al_faba2")["event"]["battle"]
t, b = _team(f2, "al_faba2")
check(getattr(b, "partner_name", None) == "Gladion" and [x for x in t if x[0] in (344, 779, 97)] == [(344, 44), (779, 44), (97, 45)],
      f"beside Gladion: Faba's Claydol, Bruxish, Hypno and an Employee ({getattr(b, 'partner_name', None)}, {t})")
gz = _ev(R["entrance"]["people"], "al_a2_guzma")["event"]["battle"]
t, _ = _team(gz, "al_a2_guzma")
check(t == [(768, 45), (284, 45), (127, 45), (738, 45)], f"Guzma: Golisopod, Masquerain, Pinsir, Vikavolt Lv. 45 ({t})")
sq = [c for c in _opts_of(R["mansion_hall"]["people"]) if (c.get("event") or {}).get("flag") == "al_a2_squad"]
check(len(sq) == 2 and {c["condition"][0] for c in sq} == {"world:alola_story:version_sun", "not:world:alola_story:version_sun"}
      and all(c["event"]["battle"]["team"] == [803] for c in sq), "Dulse (Sun side) / Soliera (Moon side): Poipole Lv. 47")
lu = _ev(R["mansion_room"]["people"], "al_lusamine1")["event"]["battle"]
t, _ = _team(lu, "al_lusamine1")
check(t == [(36, 47), (549, 47), (428, 47), (350, 47), (760, 47)], f"Lusamine: Clefable, Lilligant, Lopunny, Milotic, Bewear ({t})")
mb = _ev(R["mansion_room"]["people"], "al_aether2_done")
check(mb and mb["event"]["gift_item"] == {"MASTER_BALL": 1} and mb["condition"][0] == "al_a2_wormhole",
      "after the wormhole: Gladion's Master Ball (al_aether2_done: the ship to Poni)")
check(any("Cosmoem" in l for sc in R["mansion_room"].get("scenes") or [] for l in sc.get("call") or []),
      "Lusamine goes through the Ultra Wormhole with Guzma; Nebby evolves into Cosmoem")

print("4) walking it")
story.story_flags.update({"al_darkinium": True})
st = town("MALIE_CITY", (0, 0), room="ferry")
_rf = g.current_state
_cm._run_story_event(_NS(game=g), dict(_sh[0]["event"], lines=[]), lambda c: True, lambda ls: None)
settle(200)
check(story.story_flags.get("al_aether2") and (getattr(g.current_state, "area_key", None) == "AETHER_PARADISE"
                                              or story.current_area_key == "AETHER_PARADISE"),
      f"Gladion's ship sails for Aether Paradise ({getattr(g.current_state, 'area_key', None)}, {story.current_area_key})")
g.current_state.draw() if hasattr(g.current_state, "draw") else None
pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b10_01_docks.png")
_d = next((x, y) for y, r in enumerate(A["art"]) for x, c in enumerate(r) if c == "D")
for _flags, _want in (((), "docks"), (("al_a2_dock1", "al_a2_dock2", "al_a2_dock3", "al_a2_dock4", "al_a2_dock5", "al_a2_dock6"), "Entrance")):
    for f in _flags:
        story.story_flags[f] = True
    walked("AETHER_PARADISE", (_d[0], _d[1] + 1))
    go(0, -1)
    settle(60)
    _names = (g.current_state.run.recipe.get("art") or {}).get("floor_names") or []
    _i = getattr(g.current_state.run, "index", 0)
    _now = (_names[_i] if _i < len(_names) else "") or "docks"
    check((_want == "docks") == (_i == 0), f"into the lift {'before' if not _flags else 'after'} the six: floor {_i} ({_now})")

# (12-06, Checks' review: the live-scene test is one loop over every Alola place in alola_pilot section 1)



# (12-06, Checks' review: folded in from alola_open, the after-close cards' suite, now gone - each place's checks
#  in the suite that owns it)
def _fold_a3_aether():
    import json
    import pygame
    T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
    FIG = json.load(open("assets/data/dungeon_sprites.json", encoding="utf-8"))["figures"]


    def opts(m):
        for o in m.get("people") or []:
            for c in (o if isinstance(o, list) else [o]):
                if isinstance(c, dict):
                    yield c


    def gifts(m):
        return [k for o in opts(m) for k in ((o.get("event") or {}).get("gift_item") or {})]
    print("A3) Aether Paradise")
    ap = T["AETHER_PARADISE"]
    check(sorted(set(gifts(ap)) & {"RARE_CANDY", "X_SP_ATK", "TM175"}) == ["RARE_CANDY", "TM175", "X_SP_ATK"],
          "the docks' Rare Candy, X Sp. Atk and TM06 Toxic (ours TM175)")
    check(any("al_darkinium" in (o.get("condition") or []) for o in opts(ap) if "TM175" in json.dumps(o)),
          "the TM waits for Nanu's grand trial")
    check("MAX_REVIVE" in gifts(ap["rooms"]["b2_lift"]), "Hau's Max Revive on B2F")
    check("STICK" in gifts(ap["rooms"]["entrance"]), "the Employee's Stick on 1F")
    check(any(s.get("flag") == "al_a2_morning" for s in ap.get("scenes") or []), "the morning after, Lillie on the docks")



_fold_a3_aether()

print(f"\n##### {len(fails)} failures")

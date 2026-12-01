# Kalos's League rematch (11-30): X and Y give the Elite Four and Diantha no new teams after you're Champion (Serebii's
# X / Y Elite Four page: rematched "without a team increase"), so the rematch is X's own five teams, raised by the canon
# League rematch jump (levels.canon_league_boost, Jordan 11-23, for a region whose games have no rematch teams) with every
# Pokemon at least Lv 70 (gym_lobby.LEAGUE_REMATCH_MIN) - fixed levels, never your party's (Jordan 11-21).
#   bash dev/checks/run.sh kalos_league_rematch
import json
from src.states.overworld.gym_lobby import GymLobbyState, LEAGUE_REMATCH_MIN
from src.world import levels

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.data.save = lambda *a, **k: None
story.starting_region = "KALOS"
story.enter_region("KALOS")
story.badges["KALOS"] = ["BUG", "CLIFF", "RUMBLE", "PLANT", "VOLTAGE", "FAIRY", "PSYCHIC", "ICEBERG"]
story.story_flags.update({"beat_kalos_champion": True, "beat_kalos_elite_four": True, "move_offer_kalos": True})
AREA = "KALOS_POKEMON_LEAGUE"
gym = g.loader.area_data["STORY_PROGRESSION"][AREA]["gym"]
X = {"Malva": [668, 663, 324, 609], "Siebold": [693, 121, 130, 689], "Wikstrom": [707, 476, 681, 212],
     "Drasna": [691, 334, 715, 621], "Diantha": [701, 699, 697, 706, 711, 282]}
members = gym["trainers"] + [gym["leader"]]

print("1) X's teams, no rematch team of their own")
for t in members:
    who = t["name"].split()[-1]
    check(sorted(t["team"]) == sorted(X[who]) and not t.get("rematch"), f"{t['name']}: X's team {t['team']} at {t['levels']}")


def fought(i, lv):
    """The rematch battle the League starts for member i, with a party of three at Lv lv: [(species, level)]."""
    story.current_area_key = AREA
    story.player_team = [mk(658), mk(6), mk(149)]
    for p in story.player_team:
        p.level = lv
        p.heal_full()
    story.story_flags[f"gym_progress_{AREA}"] = i
    g.transitioning = False   # (the last battle's start left it set: gym_lobby._battle_from_room clears it the same way)
    lobby = GymLobbyState(g)
    check_rematch = getattr(lobby, "rematch", False)
    lobby.challenge_gym()
    cur = g.current_state
    b = getattr(cur, "next_state", None) or cur
    return check_rematch, [(int(p.id), int(p.level)) for p in (getattr(b, "opponent_team", None) or [])]


print("2) the rematch run: fixed levels, never yours")
boost = levels.canon_league_boost(g)
for i, t in enumerate(members):
    r50, at50 = fought(i, 50)
    r100, at100 = fought(i, 100)
    want = [max(LEAGUE_REMATCH_MIN, min(100, int(x) + boost)) for x in t["levels"]]
    check(r50 and [lv for _s, lv in at50] == want and at50 == at100,
          f"{t['name']}: {at50} (X's levels + {boost}, at least Lv {LEAGUE_REMATCH_MIN}); the same with your team at Lv 50 and Lv 100")
dia = fought(len(members) - 1, 80)[1]
check(any(s == 282 for s, _l in dia), "Diantha's Gardevoir is there (she Mega Evolves it, as in X)")

print(f"##### {len(fails)} failures")

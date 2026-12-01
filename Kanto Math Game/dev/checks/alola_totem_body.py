# Totem battles (main card clean-main-alola-totem-battles; Jordan 11-30, questions/ALOLA.md 14): a story battle's "totem"
# {"aura", "ally", "ally2"} - the aura's stat stages as it opens, the ally called on its first turn, the second ally at two
# thirds of its HP, each waiting to step in after the Totem; story battles can't be caught. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_totem
fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


from src.states.overworld import common as _cm
story.starting_region = "ALOLA"
story.current_area_key = "BROOKLET_HILL"
_TOTEM = {"name": "Totem Araquanid", "class": "POKEMON", "sprite": "lana.png", "team": [752], "levels": [20],
          "movesets": {"752": ["LEECH-LIFE", "BUBBLE", "BITE", "AURORA-BEAM"]}, "rewards": {"balls": 0}, "is_boss_battle": True,
          "totem": {"aura": {"SPE": 1, "DEF": 2},
                    "ally": {"id": 751, "level": 18, "moves": ["STICKY-WEB", "RAIN-DANCE", "BUG-BITE", "BUBBLE"]},
                    "ally2": {"id": 284, "level": 18}}}
intro = _cm._start_event_battle(g, "BROOKLET_HILL", dict(_TOTEM), "zz_totem_check")
b = getattr(intro, "next_state", None) or intro
check(getattr(b, "totem", None) == _TOTEM["totem"], f"the story battle carries its totem ({type(b).__name__})")
check(type(b).__name__ == "TrainerBattleState" and not hasattr(b, "catch_yes"), "fought like a trainer's Pokemon: no catching")
b.setup_battle_matchup()
lines = b._totem_open()
st = b.stages(b.opponent_team[0])
check(bool(lines) and "mysterious power" in lines[0] and st["SPEED"] == 1 and st["DEFENSE"] == 2,
      f"the aura as it opens: Speed +1, Defense +2 ({lines})")
check(b._totem_open() is None, "the aura only once")
l1 = b._totem_call()
check(bool(l1) and len(b.opponent_team) == 2 and b.opponent_team[1].id == 751 and b.opponent_team[1].level == 18,
      f"turn 1: it calls its ally Dewpider Lv. 18 ({l1}), waiting after it")
check(b._totem_call() is None, "no second call while it's above two thirds of its HP")
b.opponent_hp = int(b.opp_max_hp * 0.6)
l2 = b._totem_call()
check(bool(l2) and len(b.opponent_team) == 3 and b.opponent_team[2].id == 284, "at two thirds or less: the second ally, Masquerain")
check(b._totem_call() is None, "and no more")
plain = _cm._start_event_battle(g, "BROOKLET_HILL", {k: v for k, v in _TOTEM.items() if k != "totem"}, "zz_plain")
pb = getattr(plain, "next_state", None) or plain
pb.setup_battle_matchup()
check(pb._totem_open() is None and pb._totem_call() is None and len(pb.opponent_team) == 1, "a battle without a totem is untouched")
from src.world import story_events as _se
check(_se.get("al_aether_ub")["battle"]["totem"]["aura"] == {"DEF": 2}, "the Aether Ultra Beast's aura reaches the engine's keys")

print(f"\n##### {len(fails)} failures")

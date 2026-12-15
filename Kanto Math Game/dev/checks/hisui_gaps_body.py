# Hisui canon gaps (12-14, kanto_handoff/ROADMAP_HISUI.md "Canon gaps: batch plan"): Tip A - G1 (lost satchels, Vessa's
# prizes, Adaman's Sticky Glob materials), G3 (Grit: EVs, drops, Zisu's exchange and tutor) and the morning / late-night
# field music.
# Glue after harness_head.py:  bash dev/checks/run.sh hisui_gaps
import json
import os
import random

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
flags = story.story_flags
from src.pokemon import items as IL
from src.world import hisui_collect as HC, hisui_grit as HG, hisui_village as HV


def opts(m):
    return [c for o in m.get("people", []) for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


def every(pred):
    out = []
    for k, m in _tm.items():
        if isinstance(m, dict):
            for mm in [m] + list((m.get("rooms") or {}).values()):
                out += [(k, c) for c in opts(mm) if isinstance(c.get("event"), dict) and pred(c["event"])]
    return out


class _St:
    game = g


for _f in ("received_starter_hisui", "beat_hisui_champion"):
    flags[_f] = True
story.badges["HISUI"] = ["STAR_%d" % i for i in range(1, 11)]

print("1) Grit raises effort levels")
mon = next(p for p in story.player_team if p)
_evs0 = dict(getattr(mon, "evs", {}) or {})   # (put back at the end of the section)
mon.evs = {k: 0 for k in IL.STAT_ORDER}
ok, line = IL.use_grit(mon, "GRIT_DUST", "ATTACK")
check(ok and mon.evs["ATTACK"] == 25 and IL.effort_level(mon, "ATTACK") == 1, f"Grit Dust: Attack's effort level 0 -> 1 ({line})")
check(not IL.use_grit(mon, "GRIT_PEBBLE", "SPEED")[0], "Grit Pebble needs effort level 6-8 (Speed is 0)")
mon.evs["SPEED"] = 225
ok, _l = IL.use_grit(mon, "GRIT_ROCK", "SPEED")
check(ok and mon.evs["SPEED"] == 252 and IL.effort_level(mon, "SPEED") == 10, "Grit Rock: level 9 -> 10 (252 EVs)")
mon.evs = {"HP": 252, "ATTACK": 252, "DEFENSE": 6, "SPATK": 0, "SPDEF": 0, "SPEED": 0}
check(not IL.use_grit(mon, "GRIT_DUST", "SPDEF")[0], "never past 510 EVs in all")
mon.evs = _evs0
check(all(os.path.exists("assets/graphics/sprites/items/%s.png" % k.lower().replace("_", "-"))
          for k in list(IL.GRIT) + ["LOST_SATCHEL", "SEED_OF_MASTERY", "SPOILED_APRICORN", "BALL_OF_MUD", "CASTER_FERN"]),
      "the new items' pictures: PLA's own icons")

print("2) Grit from wild battles, by the file's drop tiers")
check(len(HG.TIERS) == 7 and HG.TIERS[0] == (("GRIT_DUST", 15),) and dict(HG.TIERS[6])["GRIT_ROCK"] == 30,
      "poke_drop_item_battle.bin's seven tiers as the file has them")


class _P:
    def __init__(self, level, alpha=False):
        self.level, self.alpha, self.current_hp = level, alpha, 0


check(HG.tier(_P(5)) == 0 and HG.tier(_P(35)) == 3 and HG.tier(_P(35, True)) == 5 and HG.tier(_P(90)) == 6,
      "a tier every 10 levels, an alpha two up")
rng = random.Random(1)
got = [HG.roll(_P(70), rng) for _ in range(400)]
check(all(g_.get("GRIT_DUST") for g_ in got) and 80 < sum(1 for g_ in got if g_.get("GRIT_ROCK")) < 160,
      "the top tier: Dust every time, a Rock about 30% of the time")
wild = [k for k, a in g.loader.area_data.get("STORY_PROGRESSION", {}).items()
        if a.get("region") == "HISUI" and a.get("area_type") == "wild_route"]
check(wild and all(g.loader.area_data["STORY_PROGRESSION"][k].get("wild_world") == "hisui_grit" for k in wild),
      f"every Hisui wild area hooks the drops ({len(wild)})")
d0 = story.inventory.get("GRIT_DUST", 0)


class _B:
    game = g
    trainer_class = None
    catch_phase = None
    opponent_team = [_P(80)]
    opponent_pokemon = None


said = HG.battle_over(_B())
check(story.inventory.get("GRIT_DUST", 0) == d0 + 1 and said.startswith("Found Grit Dust"), f"a beaten wild Pokemon's Grit, into the Bag ({said})")
b2 = _B()
b2.catch_phase = "CAUGHT"
check(HG.battle_over(b2) == "", "a caught one leaves none")

print("3) Zisu: the exchange and her tutor")
zisu = [c for k, c in every(lambda e: e.get("world") == "hisui_grit" and e.get("zisu"))]
check(len(zisu) == 1 and "hi_zisu_lesson" in zisu[0]["condition"], "Zisu's services at the Training Grounds, after her lesson")
check(len(HG.TUTOR) == 61 and HG.TUTOR[0] == ("FALSE-SWIPE", 200) and HG.TUTOR[-1] == ("VOLT-TACKLE", 3000),
      "wazashop_table.bin's 61 moves and prices")
from src.world import hisui_story
_r = hisui_story.rank
hisui_story.rank = lambda s: 1
n1 = len(HG.tutor_moves(story))
hisui_story.rank = lambda s: 6
n6 = len(HG.tutor_moves(story))
hisui_story.rank = _r
check((n1, n6) == (20, 61), f"rank gates: 20 moves at the 1st star, all 61 at the 6th ({n1}, {n6})")
known = set(json.load(open("assets/data/moves.json", encoding="utf-8")) if os.path.exists("assets/data/moves.json") else [])
check(not known or all(m in known for m, _p in HG.TUTOR), f"every tutor move is a move the game knows {[m for m, _p in HG.TUTOR if known and m not in known][:5]}")

print("4) Vessa's prizes, Adaman's materials, the requests' Grit")
check(HC.PRIZES[0] == (5, {"OVAL_STONE": 1}) and HC.PRIZES[-1] == (100, {"GRIT_ROCK": 3}) and len(HC.PRIZES) == 11,
      "Vessa's eleven thank-yous, PLA's")
for k in [k for k in flags if k.startswith(("hi_wisp", "hi_vessa"))]:
    del flags[k]
flags["hi_odd_keystone"] = True
for n in range(1, 101):
    flags["hi_wisp_%d" % n] = True
r0 = story.inventory.get("GRIT_ROCK", 0)
heard = []
HC.event(_St(), {"world": "hisui_collect", "vessa": True}, [], heard.append)
check(flags.get("hi_vessa_prizes") == 11 and story.inventory.get("GRIT_ROCK", 0) == r0 + 3, "100 wisps: every prize, 3 Grit Rocks last")
mat = every(lambda e: (e.get("gift_item") or {}).get("SPOILED_APRICORN"))
check(len(mat) == 1 and mat[0][1]["event"]["gift_item"] == {"SPOILED_APRICORN": 3, "BALL_OF_MUD": 3, "CASTER_FERN": 3},
      "Adaman's Sticky Glob materials are real items")
rock = every(lambda e: (e.get("gift_item") or {}).get("GRIT_ROCK"))
check(len(rock) >= 1, f"Medi's Grit Rock (request 92) ({len(rock)})")

print("5) Lost satchels and the Trading Post")
sat = every(lambda e: e.get("satchel"))
check(len(sat) == 30 and len({k for k, _c in sat}) == 15, f"two lost satchels on each field map ({len(sat)})")
fig = json.load(open("assets/data/dungeon_sprites.json", encoding="utf-8"))["figures"]
check(all(fig.get(k + ":Lost Satchel") == {"item": "LOST_SATCHEL"} for k, _c in sat), "drawn as PLA's Lost Satchel")
sid = sat[0][1]["event"]["satchel"]
flags.pop("hi_satchel_" + sid, None)
m0 = HV.points(story)
HV.event(_St(), {"world": "hisui_village", "satchel": sid}, [], heard.append)
check(HV.points(story) == m0 + HV.SATCHEL_MP and not HV.condition(story, "satchel:" + sid), "taken back: Merit Points, gone for the day")
check(dict(HV.SHELF)["RARE_CANDY"] == 1000 and dict(HV.SHELF)["LINKING_CORD"] == 1000 and len(HV.SHELF) == 23,
      "the Trading Post's shelf: PLA's items and prices")

print("6) Morning and late-night field music")
mu = json.load(open("assets/audio/music/hisui/music.json", encoding="utf-8"))["areas"]
fl = [v for v in mu.values() if isinstance(v, dict)]
check(fl and all(v.get("MORNING") == "ha_fi_cmn_morning" and v.get("LATE_NIGHT") == "ha_fi_cmn_night_late" for v in fl)
      and all(os.path.exists("assets/audio/music/hisui/%s.ogg" % t) for t in ("ha_fi_cmn_morning", "ha_fi_cmn_night_late")),
      f"every field area: PLA's morning and late-night pieces ({len(fl)})")
from src.world import game_clock
check(game_clock.music_pick(fl[0], t=5) == "ha_fi_cmn_morning" and game_clock.music_pick(fl[0], t=2) == "ha_fi_cmn_night_late"
      and game_clock.music_pick(fl[0], t=13) == fl[0]["DAY"] and game_clock.music_pick(fl[0], t=21) == "ha_fi_cmn_night",
      "the clock picks them: 5:00 morning, 2:00 late night, 13:00 day, 21:00 night")
print(f"##### {len(fails)} failures")

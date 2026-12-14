# Hoenn G13 (12-14): ORAS's side pieces (kanto_handoff/hoenn_rom_tools/h_g13_side.py). a) Deoxys's forms: the Meteorite
# on display in Professor Cozmo's house changes a Deoxys, Normal -> Attack -> Defense -> Speed (src/world/meteorite.py).
#   cat dev/checks/harness_head.py dev/checks/hoenn_side_body.py > dev/checks/out/check_hoenn_side.py
import json
import os
from src.states.overworld import PlayState, CityState as _CS
from src.states.overworld.walk_town import WalkTownState as _WTS
from src.dungeon import core
from src.world import meteorite as _met

fails = 0
g.dungeon_routes = True
g.walk_towns = True
said = []
story.story_flags["hoenn_version"] = "OMEGA_RUBY"
SHOTS = os.environ.get("SIDE_SHOTS")   # (a folder: screenshots saved there, to look at)
MAPS = json.load(open("assets/data/town_maps.json", encoding="utf-8"))

exec(open("dev/checks/events_lib.py", encoding="utf-8").read())


def shot(name):
    if SHOTS:
        g.current_state.draw()
        pygame.image.save(g.screen, os.path.join(SHOTS, name + ".png"))


print("a) Deoxys's forms: the Meteorite in Professor Cozmo's house")
room = MAPS["FALLARBOR_TOWN"]["rooms"]["cozmo_house"]
check(room["art"][1][1] == "N" and room["people"][0] == {"text": "Meteorite", "action": "EVENT", "event": {"world": "meteorite"}},
      f"...on display on the glass case at the back of the house (1,1: {room['people'][0]})")
_stats = {f: Pokemon(g.loader.fetch_specific(386, form=f), g.assets).base_stats for f in _met.ORDER}
check(_stats["attack"]["ATTACK"] == 180 and _stats["attack"]["DEFENSE"] == 20 and _stats["defense"]["DEFENSE"] == 160
      and _stats["speed"]["SPEED"] == 180 and _stats["normal"]["ATTACK"] == 150,
      f"...each form its own base stats (Attack {_stats['attack']['ATTACK']}/{_stats['attack']['DEFENSE']}, Defense {_stats['defense']['DEFENSE']}, Speed {_stats['speed']['SPEED']})")
t = town("FALLARBOR_TOWN", "HOENN_ROUTE_113", "cozmo_house")
story.player_team = [mk(25)]
w = meet(t, "Meteorite")
check(w is not None and any("strange glow" in s for s in w), f"...with no Deoxys: just a Meteorite on display ({w and w[-1:]})")
d = mk(386); d.level = 50; d.moves = ["PSYCHO-BOOST", "SUPERPOWER", "RECOVER", "ZAP-CANNON"]; d.heal_full()
story.player_team = [mk(25), d]
_ivs, _nat = dict(d.ivs), d.nature
seen = []
for _ in range(4):
    t = town("FALLARBOR_TOWN", "HOENN_ROUTE_113", "cozmo_house")
    w = meet(t, "Meteorite")
    p = story.player_team[1]
    seen.append((p.form, p.base_stats["SPEED"], p.moves == d.moves, dict(p.ivs) == _ivs and p.nature == _nat))
    if len(seen) == 1:
        check(w is not None and any("Attack Forme" in s for s in w), f"...walk up to it with a Deoxys: it reacts ({w and w[-2:]})")
        shot("side_a_meteorite")
check([s[0] for s in seen] == ["attack", "defense", "speed", "normal"], f"...Normal -> Attack -> Defense -> Speed -> Normal ({[s[0] for s in seen]})")
check([s[1] for s in seen] == [150, 90, 180, 150] and all(s[2] and s[3] for s in seen),
      f"...its Speed by form, its moves, IVs and nature kept ({seen})")
_img = g.assets.get_pokemon_image(386, "attack", False)
check(_img is not None and pygame.image.tostring(_img, "RGBA") != pygame.image.tostring(g.assets.get_pokemon_image(386, "normal", False), "RGBA"),
      "...and its own picture")

print("b) Mauville Game Corner as Emerald has it: slots, roulette, prizes")
import random as _rnd
from src.states import game_corner as _gc, game_corner_emerald as E
check(E.REELS[0][:6] == [E.R7, E.CH, E.AZ, E.RP, E.BO, E.LO] and all(len(r) == 21 for r in E.REELS)
      and E.REELS[2][-1] == E.CH and E.REELS[1].count(E.CH) == 5,
      "...Emerald's three reels of 21, in its order")
check([E.line_pay(*t) for t in ((E.R7,) * 3, (E.B7,) * 3, (E.R7, E.R7, E.B7), (E.B7, E.B7, E.R7), (E.AZ,) * 3, (E.LO,) * 3,
                                 (E.CH, E.CH, E.LO), (E.CH, E.LO, E.LO), (E.RP,) * 3, (E.BO,) * 3, (E.B7, E.R7, E.R7))]
      == [300, 300, 90, 90, 12, 6, 4, 2, "REPLAY", ("BOLT", 3), 0], "...its payout table (order matters: Blue-Red-Red pays nothing)")
check(len(E.LINES[3]) == 5 and len(E.LINES[1]) == 1 and len(E.LINES[2]) == 3, "...1 coin: the middle row; 2: three rows; 3: and the diagonals")
_slips, _wins, _rounds = [], 0, 400
rr = E.EmReels(_rnd.Random(11))
for _ in range(_rounds):
    rr.start(3)
    for i in range(3):
        rr.at[i] = rr.rng.randrange(21)
        before = rr.at[i]
        rr.stop(i)
        _slips.append((before - rr.at[i]) % 21)
    out = rr.settle()
    _wins += 1 if out["lines"] else 0
check(max(_slips) <= 4 and 0 < _wins < _rounds, f"...a reel slides at most four more after STOP ({max(_slips)}); some rounds win ({_wins}/{_rounds})")
rr = E.EmReels(_rnd.Random(3))
_lost = 0
for k in range(60):
    rr.bias = None; rr.bet = 1; rr.stopped = [False] * 3; rr.rt_round = False
    for i in range(3):
        rr.at[i] = (k * 5 + i * 7) % 21
        rr.stop(i)
    _lost += 0 if E.line_pay(*[rr.sym(j, 0) for j in range(3)]) else 1
check(_lost >= 55, f"...no bias: the machine slides away from a match ({_lost}/60 lost)")
rr = E.EmReels(_rnd.Random(4))
_hit = {E.AZ: 0, None: 0}
for bias in (E.AZ, None):
    for k in range(40):
        rr.bias = bias; rr.bet = 1; rr.stopped = [False] * 3; rr.rt_round = False
        for i in range(3):
            rr.at[i] = (k * 3 + i) % 21
            rr.stop(i)
        _hit[bias] += 1 if [rr.sym(j, 0) for j in range(3)] == [E.AZ] * 3 else 0
check(_hit[E.AZ] >= 12 and _hit[None] == 0, f"...an Azurill bias: three Azurill often (as Emerald's reels allow: {_hit[E.AZ]}/40); never without it")
rr = E.EmReels(_rnd.Random(9)); rr.lucky = False
rr.at = [6, 10, 2]; rr.bet = 1; rr.stopped = [True] * 3
out = rr.settle()
check(out["pay"] == 300 and rr.lucky and "lucky" in out["events"], f"...three Blue 7s: 300 coins and a lucky game ({out})")
rr.at = [0, 0, 0]; out = rr.settle()
check(not rr.lucky, "...three Red 7s: a normal game again")
ev = []
for seed in range(40):
    rr.rng = _rnd.Random(seed); rr.power = 16; rr.reel_time = 0
    ev.append(tuple(rr.charge()))
check(any("boom" in e for e in ev) and any(e == ("reel_time",) for e in ev), f"...Reel Time: Pikachu charges the machine, sometimes it blows up ({ev.count(('reel_time', 'boom'))}/40)")
rr.rng = _rnd.Random(1); rr.power = 16
while tuple(rr.charge()) != ("reel_time",):
    rr.power = 16
rr.bet = 1; rr.stopped = [False] * 3; rr.bias = None
rr.at = [3, 3, 3]
for i in range(3):
    rr.stop(i)
check(rr.at == [3, 3, 3], f"...and in Reel Time the reels stop right where you press ({rr.at})")
w = E.Wheel(1, _rnd.Random(1))
check((w.odds(("slot", 0)), w.odds(("mon", "wynaut")), w.odds(("colour", "green"))) == (12, 4, 3),
      "...roulette: a slot x12, a Pokemon x4, a colour x3")
w.taken.add(E.WHEEL.index(("wynaut", "yellow")))
check(w.odds(("mon", "wynaut")) == 6 and w.odds(("colour", "yellow")) == 4 and w.odds(("slot", E.WHEEL.index(("wynaut", "yellow")))) == 0,
      "...a ball on Yellow Wynaut: Wynaut x6, yellow x4, that slot gone")
w = E.Wheel(3, _rnd.Random(2)); outs = [w.spin(("colour", "purple")) for _ in range(6)]
check(outs[-1]["cleared"] and not w.taken and all(o["pay"] % 3 == 0 for o in outs) and any(o["pay"] for o in outs),
      f"...six balls, then the wheel is cleared; the 3-coin table pays 3 a coin of the multiplier ({[o['pay'] for o in outs]})")
check(_gc.prizes_here(type("S", (), {"current_area_key": "MAUVILLE_CITY"})()) == [("ITEM", "TM275", 1500), ("ITEM", "TM120", 3500), ("ITEM", "TM125", 4000), ("ITEM", "TM126", 4000), ("ITEM", "TM135", 4000)],
      "...the prize windows: Double Team 1,500, Psychic 3,500, Flamethrower, Thunderbolt and Ice Beam 4,000")
story.inventory["COIN_CASE"] = 1
_gc.add_coins(story, 500)
_seen = {}
for tile, frm in (((2, 6), (2, 5)), ((14, 7), (13, 7)), ((18, 7), (17, 7))):
    t = town("MAUVILLE_CITY", "HOENN_ROUTE_110", "game_corner")
    t.player = t.anim_from = frm; t.anim = 0; t.walk_goal = None
    t.step(tile[0] - frm[0], tile[1] - frm[1])
    for _ in range(5):
        frames(1)
    st = g.current_state
    _seen[tile] = (type(st).__name__, getattr(getattr(st, "wheel", None), "wager", None))
    if type(st).__name__ == "EmeraldSlotsState":
        st.place_bet(3); st.spin()
        for _ in range(20):
            frames(1)
        for i in range(3):
            st.stop_reel(i)
        frames(2); shot("side_b_slots")
    if tile == (14, 7) and type(st).__name__ == "RouletteState":
        st.choose(("mon", "skitty")); st.spin()
        for _ in range(140):
            frames(1)
        st.choose(("slot", 1)); frames(2); shot("side_b_roulette")
    g.change_state(t)
check(_seen.get((2, 6), ("",))[0] == "EmeraldSlotsState" and _seen.get((14, 7)) == ("RouletteState", 1) and _seen.get((18, 7)) == ("RouletteState", 3),
      f"...walk up: a slot machine, the 1-coin table, the 3-coin table ({_seen})")

print("c) Mauville's Emerald townsfolk: the man in the Pokemon Center")
from src.world import mauville_man as _mm
import datetime as _dt
_c = MAPS["MAUVILLE_CITY"]["rooms"]["center"]
_spot = [(x, y) for y, row in enumerate(_c["art"]) for x, ch in enumerate(row) if ch == "N"].index((2, 3))
_men = _c["people"][_spot]
check(_c["art"][3][2] == "N" and isinstance(_men, list) and [m["text"] for m in _men] == ["Bard", "Hipster", "Trader", "Storyteller", "Giddy"],
      f"...at Emerald's spot (2,3): the Bard, Hipster, Trader, Storyteller and Giddy ({[m.get('text') for m in _men] if isinstance(_men, list) else _men})")
_days = {_mm.WHO[d % 5] for d in range(_dt.date.today().toordinal(), _dt.date.today().toordinal() + 5)}
check(_days == set(_mm.WHO) and story.special_condition(f"world:mauville_man:{_mm.today()}") and
      not story.special_condition(f"world:mauville_man:{[w for w in _mm.WHO if w != _mm.today()][0]}"),
      f"...one a day, all five in turn (today: {_mm.today()})")
t = town("MAUVILLE_CITY", "HOENN_ROUTE_110", "center")
_here = [o.get("text") for o in t._people().values() if isinstance(o, dict)]
check(_mm.today().title() in _here and sum(n in _here for n in ("Bard", "Hipster", "Trader", "Storyteller", "Giddy")) == 1,
      f"...walk in: today's one stands there ({[n for n in _here if n in ('Bard', 'Hipster', 'Trader', 'Storyteller', 'Giddy')]})")
w = meet(t, _mm.today().title(), picks=[True] * 8)
shot("side_c_mauville_man")
check(w is not None and any(_mm.today().title() + ":" in s for s in w), f"...and talks ({w and w[:2]})")
_got = []
class _S:
    game = g
_mm.event(_S(), {"who": "bard"}, [], _got.extend)
check(any("Bard:" in s and "\u266a" in s for s in _got), f"...the Bard sings his song ({_got[1:2]})")
story.story_flags[_mm.DRAFT_FLAG] = []
for i, wd in enumerate(["OCEAN", "SKY", "BIKE", "RAIN", "WIN", "SMILE"]):
    _got = []
    _mm.event(_S(), {"bard_word": wd}, [], _got.extend)
check(story.story_flags.get(_mm.SONG_FLAG) == ["OCEAN", "SKY", "BIKE", "RAIN", "WIN", "SMILE"] and any("Ocean Sky" in s for s in _got),
      f"...write him six new words: he sings them from now on ({_got[1:2]})")
story.story_flags.pop(_mm.WORDS_FLAG, None)
_got = []; _mm.event(_S(), {"who": "hipster"}, [], _got.extend)
check(len(story.story_flags.get(_mm.WORDS_FLAG) or []) == 1 and any("learned the word" in s for s in _got), f"...the Hipster teaches a word ({_got[-1:]})")
story.story_flags.pop(_mm.TALE_FLAG, None)
_got = []; _mm.event(_S(), {"who": "storyteller"}, [], _got.extend)
check(any("Storyteller:" in s for s in _got) and story.story_flags.get(_mm.TALE_FLAG) is not None, f"...the Storyteller tells of your records ({_got[1:2]})")
_got = []; _mm.event(_S(), {"who": "trader"}, [], _got.extend)
check(any("decorations" in s for s in _got), "...the Trader: decorations for Secret Bases, none here")
_got = []; _mm.event(_S(), {"giddy_answer": True}, [], _got.extend)
check(any("Giddy:" in s for s in _got), "...the Giddy chatters")

print(f"\n##### {fails} failures")

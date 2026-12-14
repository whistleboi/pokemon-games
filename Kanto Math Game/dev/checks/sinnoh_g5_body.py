# Sinnoh G5 (12-14): Veilstone's Game Corner as Platinum has it - the Clefairy slots walked up to (src/states/game_corner.py
# PtReels / PlatinumSlotsState), the Prize Exchange next door (house_0401's clerk, Platinum's prize list), a 50,000-coin
# case in Sinnoh - and the Pokétch (src/world/poketch.py, src/states/poketch.py) with its five apps.
#   bash dev/checks/run.sh sinnoh_g5
from src.world import sinnoh_version as _svn_skip; _svn_skip.needs_choice = lambda story: False   # (past the version screen)
import random
from src.states.overworld import PlayState, CityState as _CS
from src.states import game_corner as gc
from src.world import poketch as pk

fails = 0
g.dungeon_routes = True
g.walk_towns = True


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


def frames(p, n=1):
    for _ in range(n):
        g.current_state.update()
        g.current_state.draw()


def _tap_through(st, n=400):
    for _ in range(n):
        if not getattr(st, "npc_active", False):
            return
        st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        frames(st)


def town(area, came):
    g.walk_town_pos = None
    story.current_area_key, story.last_area_key = area, came
    st = _CS(g); g.change_state(st); _tap_through(st)
    return st


def route(area, came, n=3):
    story.current_area_key, story.last_area_key = area, came
    story.player_team = [mk(387)]
    story.player_team[0].level = 12
    story.balls_left = 20
    p = PlayState(g)
    g.states["play"] = p
    g.change_state(p)
    frames(p, n)
    return p


def _drive(st, n=900, done=None):
    for _ in range(n):
        cur = g.current_state
        if done and done():
            return True
        if getattr(cur, "npc_active", False):
            cur.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        box = getattr(cur, "dialogue_box", None)
        if box is not None and getattr(box, "visible", False):
            box.advance()
        cur.update(); cur.draw()
    return bool(done and done())


story.story_flags["received_starter_sinnoh"] = True
_sv, _inv = dict(story.story_flags), dict(story.inventory)

# ---- the reels' rules (Platinum): no Ball, no win; a Ball's mark sticks; Clefairy, the 7s, the bonus round
R = gc.PtReels(random.Random(5))
_wins = 0
for _ in range(400):
    R.mode = "normal"; R.free = False
    R.spin()
    if R.ball or R.mode != "normal":
        continue
    for i in range(3):
        R.stop(i, random.randrange(21))
    o = R.settle()
    _wins += bool(o["pay"] or o["replay"])
check(_wins == 0, f"Platinum's slots: with no Ball on the lower screen nothing lines up ({_wins} wins in the plain spins)")
_hit = {}
for ball, mark in gc.PT_BALLS.items():
    if mark is None:
        continue
    got = 0
    for n in range(60):
        R = gc.PtReels(random.Random(n))
        R.spin(); R.mode, R.ball, R.target, R.clefairy = "normal", ball, mark, None
        for i in range(3):
            R.stop(i, random.randrange(21))
        o = R.settle()
        got += (o["replay"] if mark == "REPLAY" else o["pay"] >= gc.PT_PAY[mark])
    _hit[ball] = got
check(_hit["GREAT_BALL"] >= 55 and _hit["ULTRA_BALL"] >= 55 and 0 < _hit["SAFARI_BALL"] <= 60 and 0 < _hit["POKE_BALL"] <= 60,
      f"...a Ball's mark sticks: Great Ball Replays and Ultra Ball Pikachu line up by themselves, Moon Stones and the Galactic mark take aim ({_hit})")
R = gc.PtReels(random.Random(1))
R.spin(); R.mode, R.target, R.clefairy, R.ball = "chance", "SEVEN", "CLEFAIRY", None
_tries = 0
while R.mode == "chance" and _tries < 200:
    if _tries:
        R.spin()
    for i in range(3):
        R.stop(i, random.randrange(21))
    o = R.settle(); _tries += 1
check(R.mode == "bonus" and R.bonus_left == gc.PT_BONUS_SPINS and o["pay"] >= 100 and "bonus" in o["events"],
      f"...Clefairy out: line up the 7s (100 coins) and the bonus round starts, {gc.PT_BONUS_SPINS} spins ({R.mode}, {o['pay']}, {_tries} spins)")
R.spin(); _c = R.cost()
for i in R.order:
    R.stop(i, random.randrange(21))
o1 = R.settle()
R.spin()
_bad = [R.order[2], R.order[0], R.order[1]]
for i in _bad:
    R.stop(i, random.randrange(21))
o2 = R.settle()
check(_c == 1 and o1["pay"] == gc.PT_BONUS_PAY and o2["pay"] == 0,
      f"...the bonus round: 1 coin a spin; stop the reels as Clefairy points and three Replays pay 15, another order nothing ({_c}, {o1['pay']}, {o2['pay']})")
R.clefairy, R.sure, R.rounds, R.bonus_left = "DITTO", False, 9, 1
R.rng = random.Random(0); R.rng.random = lambda: 0.99   # (Clefairy doesn't stay)
R.spin()
for i in R.order:
    R.stop(i, 0)
o3 = R.settle()
check("over" in o3["events"] and "streak" in o3["events"] and R.mode == "normal",
      f"...ten bonus rounds in a row, then Clefairy goes back in: the streak counts ({o3['events']})")

# ---- the Coin Case: 50,000 in Sinnoh (Platinum), 9,999 in Kanto still
story.current_area_key = "VEILSTONE_CITY"
gc.add_coins(story, -gc.coins(story)); gc.add_coins(story, 60000)
_sin = gc.coins(story)
story.current_area_key = "CELADON_CITY"
gc.add_coins(story, 5); _kan = gc.coins(story)
gc.add_coins(story, -_kan); gc.add_coins(story, 60000); _kan2 = gc.coins(story)
check(_sin == 50000 and _kan == 50000 and _kan2 == 9999,
      f"Platinum's Coin Case holds 50,000 in Sinnoh; Kanto's still 9,999, and a fuller case keeps its coins there ({_sin}, {_kan}, {_kan2})")

# ---- Platinum's prize list
from src.pokemon import tms as _tms
_pl = gc.PRIZES["VEILSTONE_CITY"]
_moves = [_tms.move_of(g, w) for k, w, c in _pl if _tms.is_tm(w)]
_want = ["SUBSTITUTE", "ENDURE", "SWORDS-DANCE", "DOUBLE-TEAM", "REST", "U-TURN", "HIDDEN-POWER", "RETURN", "FRUSTRATION",
         "FLAMETHROWER", "THUNDERBOLT", "ICE-BEAM", "PSYCHIC", "GYRO-BALL", "GIGA-IMPACT"]
_items = [w for k, w, c in _pl if not _tms.is_tm(w)]
check(len(_pl) == 19 and [str(m).upper() for m in _moves] == _want and _items == ["SILK_SCARF", "WIDE_LENS", "ZOOM_LENS", "METRONOME"]
      and [c for k, w, c in _pl][-1] == 20000,
      f"Veilstone's Prize Exchange: Platinum's 4 held items and 15 TMs, 1,000 to 20,000 coins ({len(_pl)}, {_moves})")

# ---- walking in: the machines are Platinum's slots; the counter's SLOTS too
story.inventory["COIN_CASE"] = 1
t = town("VEILSTONE_CITY", None); frames(t, 3)
t._go("game_corner", "OUT:34,47"); frames(t, 5); _drive(t, 200, lambda: not t._busy())
t.player = t.anim_from = (6, 6); t.anim = 0; t.walk_goal = None; t.step(1, 0)
frames(t, 3)
s = g.current_state
_is = type(s).__name__ == "PlatinumSlotsState"
gc.add_coins(story, -gc.coins(story)); gc.add_coins(story, 10)
s.reels.rng.random = lambda: 0.99   # (no Ball this spin)
s.spin(); _after = gc.coins(story)
for _ in range(3):
    s.next_reel()
for _ in range(30):
    s.update(); s.draw()
check(_is and _after == 7 and not any(s.spinning) and s.last is not None,
      f"Veilstone's Game Corner: walk up to a machine and Platinum's slots open; 3 coins a spin, stopped from the left ({type(s).__name__}, {_after})")
# drawn with a Clefairy, the bonus round's order, each moon
s.reels.mode, s.reels.clefairy, s.reels.bonus_left = "bonus", "SHINY", 15
s.reels.rng = random.Random(3)
s.spin(); s.reels.moon = "RED"
for _ in range(3):
    s.update(); s.draw()
s.next_reel(); s.next_reel(); s.next_reel()
for _ in range(20):
    s.update(); s.draw()
check(s.last and s.last["pay"] == gc.PT_BONUS_PAY and s.reels.tired,
      f"...the bonus round on screen: Space stops the reels in Clefairy's order (15 coins); a Replay under a red moon tires it ({s.last})")
story.story_flags[gc.PT_STREAK_FLAG] = True; story.story_flags.pop(gc.PT_TM_FLAG, None); story.inventory.pop(gc.PT_TM, None)
s.leave(); frames(g.current_state, 2)
_got = story.inventory.get(gc.PT_TM, 0)
_drive(g.current_state, 100, lambda: not g.current_state._busy())
story.inventory.pop(gc.PT_TM, None)
g.change_state(gc.machine_state(g, t)); g.current_state.leave()
check(_got == 1 and _tms.move_of(g, gc.PT_TM).upper() == "EXPLOSION" and not story.inventory.get(gc.PT_TM),
      f"...after ten bonus rounds in a row, the attendant's TM64 (Explosion) - once ({_got})")
from src.states.systems import GameCornerState as _GCS
_gs = _GCS(g, t); g.change_state(_gs); _gs.show_main_menu(); _gs.start_slot_machine()
check(type(g.current_state).__name__ == "PlatinumSlotsState", f"...and the counter's SLOTS is the same machine ({type(g.current_state).__name__})")
story.current_area_key = "GOLDENROD_CITY"
check(type(gc.machine_state(g, t)).__name__ == "VoltorbFlipState" and type(gc.slots_state(g, t)).__name__ == "SlotsState",
      "...elsewhere the machines are as they were (Goldenrod's Voltorb Flip, the counter's slots)")

# the Prize Exchange: the clerk behind the counter in the house right of the Game Corner
t = town("VEILSTONE_CITY", None); frames(t, 3)
t._go("house_0401", "OUT:44,47"); frames(t, 5); _drive(t, 200, lambda: not t._busy())
_clerk = next((sp for sp, o in t.people.items() if str(o.get("text")) == "Prize clerk"), None)
t.player = t.anim_from = (4, 5); t.anim = 0; t.walk_goal = None; t.step(0, -1)
_drive(t, 60, lambda: type(g.current_state).__name__ == "PrizeCounterState")
pc = g.current_state
_ok = type(pc).__name__ == "PrizeCounterState" and len(pc.cards) == 19
if _ok:
    for _ in range(3):
        pc.draw()
    _r = (story.inventory.get("TM152", 0), gc.coins(story))
    gc.add_coins(story, 20000 - gc.coins(story)); story.inventory.pop("TM152", None)
    pc.buy(pc.list[-1])
    _r = (story.inventory.get("TM152", 0), gc.coins(story))
check(_clerk == (4, 3) and _ok and _r == (1, 0),
      f"...the Prize Exchange next door: talk across the counter, the nineteen prizes; Giga Impact for 20,000 coins ({_clerk}, {type(pc).__name__}, {_ok and _r})")

# ---- the Pokétch
story.story_flags.clear(); story.story_flags.update(_sv); story.story_flags["received_starter_sinnoh"] = True
story.story_flags.pop("got_poketch", None)
story.current_area_key = "VEILSTONE_CITY"
from src.states.systems.home_menu import entries_for
t = town("VEILSTONE_CITY", None); frames(t, 3)
_before = [e[0] for e in entries_for(t)]
story.story_flags["got_poketch"] = True
_menu = dict((e[0], e[1]) for e in entries_for(t))
check("POKETCH" not in _before and "POKETCH" in _menu, "the Pokétch: on the MENU once the president's given you one (got_poketch)")
for k in ("visited_SINNOH_ROUTE_207", "visited_ETERNA_CITY", "visited_SINNOH_ROUTE_208", "visited_SOLACEON_TOWN", "poketch_seen", "poketch_app"):
    story.story_flags.pop(k, None)
_b = {r: list(v) for r, v in story.badges.items()}
story.badges["SINNOH"] = []
_first = pk.unlocked(story)
story.story_flags.update({"visited_SINNOH_ROUTE_207": True, "visited_ETERNA_CITY": True, "visited_SINNOH_ROUTE_208": True,
                          "visited_SOLACEON_TOWN": True})
_mid = pk.unlocked(story)
story.badges["SINNOH"] = ["COAL", "FOREST", "RELIC"]
_all = pk.unlocked(story)
check(_first == ["WATCH"] and "MARKING" not in _mid and _all == [k for k, _ in pk.APPS],
      f"...its apps where Platinum gives them: the watch first; Dowsing (Route 207), Friendship (Eterna), Berries (Route 208), Day-Care (Solaceon); the Marking Map with the Relic Badge ({_first}, {_all})")
# open it from the menu, on the town: every app drawn; the new apps announced once
t.player = t.anim_from = (16, 15); t.anim = 0; t.walk_goal = None
from src.states.systems.home_menu import HomeMenuState
hm = HomeMenuState(g, t, entries_for(t)); g.change_state(hm)
_menu = dict((e[0], e[1]) for e in entries_for(t))
_menu["POKETCH"]()
ps = g.current_state
_notes = len(ps.notes)
_drawn = []
for _ in range(len(ps.apps)):
    ps.notes = []
    for _ in range(3):
        ps.update(); ps.draw()
    _drawn.append(ps.app)
    ps.switch(1)
check(type(ps).__name__ == "PoketchState" and ps.world is t and _notes == 5 and len(set(_drawn)) == 6 and not pk.new_apps(story),
      f"...opened from the MENU over the town: the five new apps announced once, all six screens drawn ({type(ps).__name__}, {_notes}, {_drawn})")
# Dowsing: Veilstone's hidden Calcium at (16,16) shows near a tap there
ps.app = "DOWSING"
(ox, oy), ts = ps._view()
_items = pk.hidden_items(story, t)
ps.tap((16 - ox) * ts + ts // 2, (16 - oy) * ts + ts // 2)
_found = ps.ripple and (16, 16) in ps.ripple[2]
ps.tap(1, 1)
_far = ps.ripple and ps.ripple[2]
for _ in range(5):
    ps.update(); ps.draw()
check((16, 16) in _items and _found and not _far, f"...Dowsing Machine: tap near a buried item and it shows; far off, nothing ({_items}, {_found}, {_far})")
# Friendship: hearts by how close it is
story.player_team = [mk(387), mk(25)]
story.player_team[0].friendship = 99; story.player_team[1].friendship = 0; story.player_team[1].affection = 0
ps.app = "FRIENDSHIP"
spots = ps._party_spots()
ps.tap(*spots[0][1].center); _l0 = ps.line
ps.tap(*spots[1][1].center); _l1 = ps.line
for _ in range(3):
    ps.update(); ps.draw()
check(pk.friendship(story.player_team[0]) == 3 and pk.friendship(story.player_team[1]) == 0 and _l0 != _l1,
      f"...Friendship Checker: tap a Pokemon, its hearts ({_l0} / {_l1})")
# Day-Care
from src.pokemon import breeding as _br
_dc = _br.daycare(story); _keep = (list(_dc["mons"]), _dc.get("egg"))
_dc["mons"][:] = [mk(25), mk(26)]; _dc["egg"] = True
ps.app = "DAYCARE"; ps.draw()
_seen = pk.daycare(story)
_dc["mons"][:] = _keep[0]; _dc["egg"] = _keep[1]
check(len(_seen[0]) == 2 and _seen[1], "...Day-Care Checker: who's at the Day Care, and the Egg")
# Marking Map: marks on and off; drawn
ps.app = "MARKING"
mp = ps._map()
story.story_flags.pop("poketch_marks", None)
ps.mark = "star"; ps.tap(mp[1].centerx, mp[1].centery); _on = dict(pk.marks(story))
ps.tap(mp[1].centerx, mp[1].centery); _off = dict(pk.marks(story))
ps.draw()
check(mp is not None and "star" in _on and not _off, f"...Marking Map: Sinnoh's map, a mark put down and taken off again ({_on}, {_off})")
ps.go_back()
# Berry Searcher on a route: Route 211's four patches
r = route("SINNOH_ROUTE_211", "ETERNA_CITY")
story.story_flags["got_poketch"] = True
from src.states.poketch import PoketchState
ps = PoketchState(g, r); g.change_state(ps)
ps.app = "BERRY"
_soil = pk.soil(story, ps.world)
for _ in range(3):
    ps.update(); ps.draw()
check(ps.world is r and len(_soil) == 4 and all(st == 4 for x, y, st in _soil),
      f"...Berry Searcher on a route: Route 211's four patches, ripe ({_soil})")
ps.go_back()

story.badges.clear(); story.badges.update(_b)
story.story_flags.clear(); story.story_flags.update(_sv)
story.inventory.clear(); story.inventory.update(_inv)
print(f"##### {fails} failures")

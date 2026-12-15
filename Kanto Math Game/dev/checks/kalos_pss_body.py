# Kalos's PSS played alone (12-15, Systems 2; src/world/kalos_pss.py, src/states/kalos_pss.py): friends' battles, beaten Trainers'
# rematches, a trade offer, the Wonder Trade, the calls, and the screen on the Kalos device.
#   bash dev/checks/run.sh kalos_pss
import datetime
import os
import random
fails = 0


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


from src.states import kalos_pss as scr
from src.states.overworld.walk_town import WalkTownState
from src.states.systems import device_menu as dm
from src.states.systems.home_menu import entries_for
from src.world import kalos_pss as pss
from src.world import levels, phone, vs_seeker
SHOTS = os.path.join(S, "kalos_pss")
os.makedirs(SHOTS, exist_ok=True)
g.dungeon_routes = True; g.walk_towns = True; g.live3d_headless = True
prog = g.loader.area_data["STORY_PROGRESSION"]
DAY = ["2026-12-15"]
pss.today = lambda: DAY[0]


def name():
    return type(g.current_state).__name__


def frame(n=1):
    for _ in range(n):
        g._frame()


def pause():
    g.state_changed_at = -10**6; g.area_wipe = None


def ready(n=240):
    for _ in range(n):
        frame(); pause()
        if name() in ("WalkTownState", "DungeonState"):
            if g.pad.walking():
                return True
            if g.pad._text() is not None:
                g.keyboard._select()
    return False


def key(k):
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="")); frame()
    pygame.event.post(pygame.event.Event(pygame.KEYUP, key=k, mod=0)); frame()


def press(word, n=0):
    """The n-th button of that word on the PSS."""
    st = g.current_state
    b = [x for x in (st.box_buttons if st.ask else st.buttons) if x.text == word][n]
    pause()
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=b.rect.center)); frame()
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=b.rect.center)); frame(); pause()


def shot(n):
    g.current_state.draw(); pygame.image.save(g.screen, os.path.join(SHOTS, n + ".png"))


def party(*ids, lv=30):
    out = [mk(i) for i in ids]
    for p in out:
        p.level = lv; p.current_hp = p.get_max_hp()
    return out


BADGES = [prog[a]["gym"]["leader"]["badge_reward"] for a in ("SANTALUNE_CITY", "CYLLAGE_CITY", "SHALOUR_CITY", "COUMARINE_CITY",
                                                           "LUMIOSE_CENTRICO", "LAVERRE_CITY", "ANISTAR_CITY", "SNOWBELLE_CITY")]
story.starting_region = "KALOS"; g.area_wipe = None
story.current_area_key = "AQUACORDE_TOWN"
g.rival_name, g.rival_character = "Serena", "serena"
story.story_flags.update({"starter_kalos": 650, "kalos_version": "X"})
story.inventory["HOLO_CASTER"] = story.inventory["TOWN_MAP"] = 1
story.player_team = party(650, 661, 25)
story.pc_pokemon = [None] * 300
FLARE = [a for a in pss.VILLAIN_AREAS if prog.get(a)]


def badges(n, champ=False):
    story.badges["KALOS"] = BADGES[:n]
    story.story_flags[story.champion_flag("KALOS")] = champ
    story.story_flags.pop(pss.KEY, None)


print("1) Friends")
story.story_flags.pop("xy_shauna_battled", None); badges(0)
check(pss.friends(g) == [] and pss.feed(g) is not None, "nobody before you've met them")
story.story_flags["xy_shauna_battled"] = True
check(pss.friends(g) == list(pss.FRIENDS) and pss.friend_name(g, "RIVAL") == "Serena", "your rival, Shauna, Tierno, Trevor")
from src.pokemon import evolution
mins = evolution._data(g).get("min_level", {})
last = {w: 0 for w in pss.FRIENDS}
for r in range(10):
    badges(min(8, r), r == 9)
    top = pss.top_level(story)
    for w in pss.FRIENDS:
        i = pss.friend_info(g, w)
        ok = max(i["levels"]) <= top and max(i["levels"]) > last[w] and len(i["team"]) == len(i["levels"]) and len(set(i["team"])) == len(i["team"])
        young = [s for s, lv in zip(i["team"], i["levels"]) if int(mins.get(str(s), 0)) > lv]
        if not ok or young:
            check(False, "%s at %d badges: %s %s, top %d, too young %s" % (w, r, i["team"], i["levels"], top, young))
        last[w] = max(i["levels"])
check(True, "teams grow with every badge, inside the next Leader's ace, each Pokemon old enough for its stage")
check(last["RIVAL"] == 70 and top == 70, "X's Kiloude levels after the title")
story.player_team = party(650, lv=100)
check(pss.top_level(story) == 70 and max(pss.friend_info(g, "RIVAL")["levels"]) == 70, "never chasing your own level")
for mine, rival, shauna, ev in ((650, 655, 658, 135), (653, 658, 652, 136), (656, 652, 655, 134)):
    story.story_flags["starter_kalos"] = mine
    a, b = pss.friend_info(g, "RIVAL")["team"], pss.friend_info(g, "SHAUNA")["team"]
    check(rival in a and ev in a and shauna in b, "your %d: the rival's %d and %d, Shauna's %d" % (mine, rival, ev, shauna))
story.story_flags["starter_kalos"] = 650
badges(3)
check(pss.friend_info(g, "RIVAL")["movesets"]["678"][0] == "PSYBEAM", "X's own moves where it's X's own battle")

print("2) Passersby")
badges(4)
story.defeated_trainers = {a: set(range(len(prog[a].get("trainer_pool") or []))) for a in prog if str(prog[a].get("region")).upper() == "KALOS"}
story.story_flags["trainers_beaten_on"] = {}
for a in ("SANTALUNE_FOREST", "KALOS_ROUTE_3", "KALOS_ROUTE_4", "KALOS_ROUTE_5", "KALOS_ROUTE_10", "REFLECTION_CAVE", "LUMIOSE_CITY", "CYLLAGE_CITY"):
    story.story_flags["visited_" + a] = True
near = pss.passersby(g)
bad = [k for k in near if pss.trainer(g, k)[0] in pss.VILLAIN_AREAS or "FLARE" in (pss.trainer(g, k)[2]["name"] + pss.trainer(g, k)[2]["class"]).upper()]
check(len(near) > 100 and not bad, "%d beaten Trainers, no Team Flare %s" % (len(near), bad[:3]))
rec = pss.day(g)
check(len(rec["wants"]) == pss.WANTS and set(rec["wants"]) <= set(rec["near"][:pss.PAGE]), "three of the near ones want a rematch")
check(pss.day(g)["near"] == rec["near"] and pss.day(g)["wants"] == rec["wants"], "the same all day")
was = list(rec["near"][:12]); DAY[0] = "2026-12-16"
check(pss.day(g)["near"][:12] != was, "others the next day")
over = []
for n in (2, 4, 6, 8, 9):
    badges(min(8, n), n == 9)
    for k in near:
        i = pss.passer_info(g, k)
        own = [int(x) for x in pss.trainer(g, k)[2].get("levels") or [1]]
        if max(i["levels"]) > max([pss.top_level(story)] + own) or max(i["levels"]) < max(own) or len(i["team"]) < len(pss.trainer(g, k)[2]["team"]):
            over.append((n, k, i["levels"]))
check(not over, "stronger teams, never past the next Leader's ace %s" % over[:3])
badges(0)
check(pss.stage(story) == -1 and pss.day(g)["wants"] == [], "no rematches before they've had time to train")
badges(4)
story.defeated_trainers = {"KALOS_ROUTE_3": {0}}
story.story_flags["trainers_beaten_on"] = {"KALOS_ROUTE_3": {"0": DAY[0]}}
check(pss.day(g)["wants"] == [] and pss.day(g)["near"] == ["KALOS_ROUTE_3|0"], "beaten today: nearby, but resting")
story.story_flags["trainers_beaten_on"] = {}
story.defeated_trainers = {a: set(range(len(prog[a].get("trainer_pool") or []))) for a in ("KALOS_ROUTE_3", "KALOS_ROUTE_4", "KALOS_ROUTE_5", "REFLECTION_CAVE")}

print("3) Trades")
story.player_team = party(650, 661)
egg = mk(133); egg.is_egg = True
mew = mk(151)
story.pc_pokemon[0], story.pc_pokemon[1], story.pc_pokemon[2] = egg, mew, party(16)[0]
check([int(p.id) for _w, _i, p in pss.yours(g)] == [650, 661, 16], "an Egg and a Legendary stay with you")
story.player_team = [story.player_team[0], egg]
check([w for w, _i, _p in pss.yours(g)] == ["pc"], "so does the only Pokemon in your party")
check(pss.swap(g, "party", 0, 16) is None and pss.swap(g, "pc", 1, 16) is None, "and the trade itself refuses them")
story.player_team = party(650, 661, 25, lv=31)
check(not any(p.id in (650,) for _ in range(40) for p in [type("x", (), {"id": (pss.make_offer(g, random.Random(_)) or {}).get("want")})]),
      "nobody asks for your starter")
offers = [pss.make_offer(g, random.Random(s)) for s in range(60)]
check(all(o and o["want"] != o["give"] and not levels.is_legendary(o["give"]) for o in offers), "sixty offers, all sound")
days = 0
for d in range(1, 29):
    DAY[0] = "2027-02-%02d" % d
    days += pss.day(g)["offer"] is not None
check(6 <= days <= 22, "now and then: %d of 28 days" % days)
pss.day(g)["offer"] = {"who": "SHAUNA", "want": 661, "give": 659}
n_party, n_box = len(story.player_team), sum(p is not None for p in story.pc_pokemon)
old, new = pss.take_offer(g, "party", 1)
check(story.player_team[1] is new and new.id == 659 and new.level == 31 and new.traded and old.id == 661, "a Fletchling for a Bunnelby, at its level")
check(len(story.player_team) == n_party and pss.day(g)["offer"] is None and pss.take_offer(g, "party", 1) is None, "once")

print("4) Wonder Trade")
seen = [pss.wonder_species(g, lv, random.Random(s)) for s, lv in enumerate([5, 12, 25, 40, 60] * 60)]
start = story.get_region_start("KALOS")
dex = set(range(650, 722)) | {int(x) for x in start["dex_extra"]} | {1, 4, 7}
check(not any(levels.is_legendary(s) for s in seen) and len(set(seen)) > 60, "%d kinds in 300, nothing Legendary" % len(set(seen)))
young = [(s, lv) for s, lv in zip(seen, [5, 12, 25, 40, 60] * 60) if int(mins.get(str(s), 0)) > lv]
check(not young and not [s for s in seen if s > 721], "none grown past its level %s" % young[:4])
check(pss.wonder_ready(g), "ready")
got = pss.wonder(g, "pc", 2, random.Random(3))
check(got and story.pc_pokemon[2] is got[1] and got[0].id == 16 and " of " in got[2], "a Pidgey from the Box for %s, from %s" % (got[1].display_name, got[2]))
check(not pss.wonder_ready(g) and pss.wonder(g, "pc", 2) is None, "once a day")
DAY[0] = "2027-03-01"
check(pss.wonder_ready(g), "again tomorrow")

print("5) Calls")
story.story_flags.pop(pss.KEY, None); story.story_flags.pop(pss.KEY + "_on", None)
yes = type("R", (), {"random": staticmethod(lambda: 0.0), "choice": staticmethod(lambda x: x[1])})
check(pss.ring(g, yes) == [], "nobody calls before you've opened the PSS")
story.story_flags[pss.KEY + "_on"] = True
said = pss.ring(g, yes)
check(len(said) == 3 and said[1].startswith("Shauna: ") and pss.ring(g, yes) == [], "Shauna calls, once a day")
check(pss.feed(g)[0] == ("CHALLENGE", "Shauna challenges you to a battle!"), pss.feed(g)[0][1])
pss.day(g)["beat"] = list(pss.FRIENDS); pss.day(g)["call"] = None
check(phone.ring(g, "AQUACORDE_TOWN", town=True) == [], "no calls once you've battled them all")

print("6) The screen")
story.story_flags.pop(pss.KEY, None)
DAY[0] = "2027-03-02"
pss.day(g).update({"offer": {"who": "TREVOR", "want": 659, "give": 702}, "offered": True, "call": "SHAUNA"})
back = WalkTownState(g); g.change_state(back); ready(); pause()
spot = tuple(back.player)
menu = dm.menu_for(g, back, entries_for(back)); g.change_state(menu); pause(); frame(dm.RISE + 2); pause()
shot("1_device")
tile = next(t for t in menu.tiles if t.label == "PSS")
tile.callback(); pause(); frame(12); pause()
st = g.current_state
check(name() == "PssState", "the PSS card opens it: " + name())
shot("2_pss")
rects = [b.rect for b in st.buttons]
check(all(st.glass.contains(r) for r in rects) and not any(a.colliderect(b) for i, a in enumerate(rects) for b in rects[i + 1:]),
      "%d buttons, all on its screen, none over another" % len(rects))
cards = [st.friend_rect(i) for i in range(4)]
check(all(st.left.contains(r) for r in cards) and all(st.right.contains(st.near_rect(i)) for i in range(12)), "every card in its panel")
cap = g.assets.fonts["caption"]
check(all(b.font.size(b.text)[0] <= b.rect.w - 4 for b in st.buttons), "every word fits its button %s" % [b.text for b in st.buttons if b.font.size(b.text)[0] > b.rect.w - 4])
check([b.text for b in st.buttons].count("BATTLE") == 7 and [b.text for b in st.buttons].count("TRADE") == 1, "four friends and three Trainers to battle, one trade")
for word, want in (("HELP", None), ("O-POWERS", None), ("HOLO CASTER", None)):
    press(word); frame(2)
    check(st.ask is not None or g.current_state is not st or g.keyboard._dialogue() is not None, word)
    for _ in range(8):
        if g.current_state is st and not st.ask and g.keyboard._dialogue() is None:
            break
        g.keyboard._select() if g.keyboard._dialogue() is not None else key(pygame.K_ESCAPE); pause(); frame(2)
    check(g.current_state is st and not st.ask, "   and back")
p0 = list(st.shown())
if st.pages() > 1:
    key(pygame.K_PAGEDOWN); check(st.shown() != p0 and not set(st.shown()) & set(p0), "more Trainers on the next page")
    shot("3_more"); key(pygame.K_PAGEUP)
g.keyboard.active = True
for k in (pygame.K_RIGHT, pygame.K_DOWN, pygame.K_LEFT):
    key(k)
check(g.keyboard.focus is not None, "the arrows move between its buttons")
g.keyboard.active = False
press("TRADE"); frame(); shot("4_offer")
check(st.ask and st.ask.get("yes"), "the offer asks first")
press("NO"); check(any(p.id == 659 for p in story.player_team), "NO keeps it")
press("TRADE"); press("YES"); frame(40); shot("5_trade")
check(st.trade is not None and any(p.id == 702 for p in story.player_team), "YES trades it: a Dedenne")
frame(70); shot("6_traded"); check(st.ask and not st.trade, "and shows what came"); press("OK")
press("WONDER TRADE"); frame(2); check(name() == "PickListState", "the Wonder Trade asks which")
g.current_state.rows[-1].callback(); pause(); frame(2); pause(); shot("7_wonder")
check(g.current_state is st and st.ask and st.ask.get("yes"), "and asks first"); press("YES"); frame(110); shot("8_surprise"); press("OK")
check(not pss.wonder_ready(g), "the day's Wonder Trade is done")
press("WONDER TRADE"); check(st.ask and not st.ask.get("yes"), "come back tomorrow"); press("OK")
press("CO-OP"); check(name() == "CoopState", "Co-op opens"); g.change_state(st); pause(); frame()
key(pygame.K_ESCAPE); check(g.current_state is menu, "ESC: the device"); g.change_state(st); pause(); frame()
press("EXIT PSS"); check(g.current_state is back, "EXIT PSS: the map"); ready()

print("7) Battles")


def finish(won):
    """Through the intro, then the battle over."""
    for _ in range(12):
        b = getattr(g.current_state, "next_state", None)
        if type(g.current_state).__name__ == "TrainerBattleState":
            break
        if b is None:
            break
        g.change_state(b); pause()
    b = g.current_state
    b.player_won = won
    b.exit_battle() if won else b.continue_after_loss_ok()
    pause()
    return b


for who, word in (("TIERNO", "a friend"), (pss.day(g)["wants"][0], "a Trainer")):
    for won in (False, True):
        balls, wins = story.balls_left, {k: set(v) for k, v in story.defeated_trainers.items()}
        menu = dm.menu_for(g, g.current_state, entries_for(g.current_state)); here = g.current_state
        g.change_state(menu); g.change_state(scr.PssState(g, menu)); pause(); frame()
        st = g.current_state
        st.battle(who); check(st.ask and st.ask.get("yes"), "%s: %s" % (word, " ".join(st.ask["lines"])))
        press("YES"); pause()
        b = finish(won)
        check([int(p.id) for p in b.opponent_team] == pss.battle_info(g, who)["team"], "   their team")
        ready()
        check(name() == "WalkTownState" and story.current_area_key == "AQUACORDE_TOWN" and tuple(g.current_state.player) == spot,
              "   %s: back where you stood (%s)" % ("won" if won else "lost", name()))
        check((who in pss.day(g)["beat"]) is won and story.balls_left == balls + (pss.BALLS if won else 0), "   %s" % ("done for today, %d Poke Balls" % pss.BALLS if won else "try again"))
        check(story.defeated_trainers == wins, "   no story win counted")
check(not pss.can_battle(g, "TIERNO") and pss.can_battle(g, "SHAUNA"), "once a day each")
for p in story.player_team:
    p.current_hp = 0
menu = dm.menu_for(g, g.current_state, entries_for(g.current_state)); g.change_state(menu); g.change_state(scr.PssState(g, menu)); pause(); frame()
g.current_state.battle("SHAUNA"); check(not g.current_state.ask.get("yes"), "a fainted team can't battle")
for p in story.player_team:
    p.current_hp = p.get_max_hp()

print("8) On a route")
from src.states.overworld.dungeon import DungeonState
story.current_area_key = "KALOS_ROUTE_4"
from src.states.overworld import PlayState
g.change_state(PlayState(g)); ready(); pause()
if name() == "DungeonState":
    at = tuple(g.current_state.run.player)
    menu = dm.menu_for(g, g.current_state, entries_for(g.current_state)); g.change_state(menu); pss.start_battle(g, "SHAUNA", menu.previous_state); pause()
    finish(True); ready()
    check(name() == "DungeonState" and tuple(g.current_state.run.player) == at, "back on the same spot of Route 4")
else:
    check(False, "Route 4 is %s" % name())
import json
json.dumps(story.story_flags[pss.KEY]); check(True, "the day saves")

print(f"##### {fails} failures")

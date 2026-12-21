# UI polish batch 11 (Jordan 12-20, region/ui-polish): the Game Corner (its counter, machines, Blackjack, prizes) and the
# town services (Battle Points counters, Scratch-Off, TM Machine, Day Care, Unown Report, fossils, Hisui's crafting) in the
# Royal RPG look. From playthrough saves (read, never written); pictures in out/ui_services.
#   bash dev/checks/run.sh ui_services
import glob
import json
import os
import random as _r
from src.states import game_corner as gc
from src.states import game_corner_emerald as gce

fails = []
OUT = os.path.join(S, "ui_services")
os.makedirs(OUT, exist_ok=True)


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def saves_dir():
    d = os.path.abspath(os.getcwd())
    for _ in range(8):
        if os.path.isdir(os.path.join(d, "kanto_handoff")):
            return os.path.join(d, "kanto_handoff", "playthrough_saves")
        d = os.path.dirname(d)
    return ""


def load(region, at):
    """The furthest of a region's playthrough saves, standing at a place."""
    found = glob.glob(os.path.join(saves_dir(), region + "_playthrough", "*.json"))
    num = lambda p: int("".join(c for c in os.path.basename(p).split(".")[0].rsplit("_", 1)[-1] if c.isdigit()) or 0)
    sv = json.load(open(max(found, key=lambda p: (num(p), os.path.getmtime(p))), encoding="utf-8"))
    g.data.data = sv["data"]
    g.load_game_data()
    g.player_name, g.player_character = sv["player"]
    g.story_manager.current_area_key = at
    return g.story_manager


def page(name, st, n=4):
    """Opens a page as the game does, draws it, takes its picture; its buttons are on the screen and none over another."""
    g.area_wipe = None
    if g.current_state is not st:
        g.ui_manager.elements.clear()
        g.change_state(st)
    g._fade_left = 0
    pygame.mouse.set_pos((2, 2))
    for _ in range(n):
        st.update()
        st.draw()
    pygame.image.save(g.screen, os.path.join(OUT, name + ".png"))
    b = [pygame.Rect(e.rect) for e in g.ui_manager.elements if getattr(e, "visible", False) and getattr(e, "callback", None) is not None
         and hasattr(e, "font") and e.rect.w and type(e).__name__ != "ClassicDialogueBox"]
    clash = [(x, y) for i, x in enumerate(b) for y in b[i + 1:] if x.colliderect(y)]
    off = [r for r in b if not g.screen.get_rect().contains(r)]
    check(g.current_state is st and not clash and not off, f"{name}: drawn; no button over another or off the screen {clash[:1] or off[:1] or ''}")
    return st


from src.states.systems.town_services import GameCornerState, UnownReportState, FossilRevivalState
from src.states.daycare import DaycareState
from src.states.systems.hisui_craft_screen import CraftState
from src.pokemon import breeding
st = load("kanto", "CELADON_CITY"); back = g.current_state
st.money = 23456; st.story_flags[gc.COINS_FLAG] = 2750; st.inventory["COIN_CASE"] = 1
corner = GameCornerState(g, back); g.change_state(corner); corner.show_main_menu(); page("corner", corner)


def tap(pos):
    g.keyboard._tap(pos)


def labels():
    return [getattr(e, "text", "") for e in g.ui_manager.elements if getattr(e, "visible", False)]


check({"SLOTS", "VOLTORB FLIP", "BLACKJACK", "POKEMATH", "GYM GAMES", "PRIZES", "LEAVE", "1,000"} <= set(labels()), "the counter: every game, the coin packs, PRIZES, LEAVE")
_was = gc.coins(st), st.money
tap(next(e.rect.center for e in g.ui_manager.elements if getattr(e, "text", "") == "50"))
check((gc.coins(st), st.money) == (_was[0] + 50, _was[1] - 1000), "...tap 50: fifty coins for $1,000")
gc.add_coins(st, -50)
_cl = st.story_flags.pop("game_corner_cleared", None)
corner.cleared = False; corner.show_main_menu(); page("corner_stairs", corner); check("STAIRS" in labels(), "...STAIRS till the hideout's cleared")
corner.cleared = bool(_cl); st.story_flags.update({"game_corner_cleared": _cl} if _cl else {}); corner.show_main_menu()
bg = corner.bg
s = gc.SlotsState(g, back, bg, _r.Random(3)); s.place_bet(3); page("slots", s)
v = gc.VoltorbFlipState(g, back, bg, _r.Random(3)); v.shown[1][2] = v.shown[2][2] = True; v.round_coins = 4; page("voltorb", v)
v.toggle_memo(); v.flip(0, 0); page("voltorb_memo", v); check(v.memo[0][0] == 0, "Voltorb Flip: a memo mark"); v.toggle_memo()
_b = next((c, r) for r in range(5) for c in range(5) if v.board[r][c] == 0 and not v.shown[r][c])
v._revealed(*_b); v.over_time = 40; v.exploding = None; page("voltorb_over", v); check(v.over == "BOOM" and v.round_coins == 0, "...a Voltorb ends the board")
b = gc.BlackjackState(g, back, bg, _r.Random(5)); page("blackjack_bet", b)
b.add_bet(25); b.deal()
for _ in range(120): b.update()
page("blackjack", b)
b.stand()
for _ in range(120): b.update()
page("blackjack_done", b); check(b.phase == "DONE" and b.stake, f"Blackjack: a hand played out ({b.message})")
page("gym_games", gc.GymGamesState(g, corner))
z = page("prizes", gc.PrizeCounterState(g, back, bg))
check(len(z.nav_rects()) == len(z.list) and all(r.bottom < g.height - 86 for r in z.nav_rects()), "the prizes: each one a stop for the keyboard and a controller")
_c = gc.coins(st)
pygame.mouse.set_pos(z.cards[6][0].center); g.keyboard.active = False
g.keyboard.focus, g.keyboard.active = (("extra", 11), z.cards[11][0]), True
check(z._on()[1] == z.cards[11][1], f"...the side panel follows the highlight ({z._name(z._on()[1])})")
_h = st.inventory.get("SMOKE_BALL", 0); tap(z.cards[11][0].center); g.keyboard.active = False
check(st.inventory.get("SMOKE_BALL", 0) == _h + 1 and gc.coins(st) == _c - 800, f"...a tap buys it ({z.message})")
load("johto", "GOLDENROD_CITY").story_flags[gc.COINS_FLAG] = 2750
page("prizes_8", gc.PrizeCounterState(g, back, bg))
from src.world import battle_points as bpl
bpl.add_bp(g.story_manager, 60)
page("bp_shop", gc.BPShopState(g, back, "hgss_items"))
so = gc.ScratchOffState(g, back, rng=_r.Random(1)); so.scratch(0); so.scratch(4); pygame.time.wait(260); page("scratch", so)
check(len(so.nav_rects()) == 7, "Scratch-Off: the squares left to scratch are the keyboard's stops")
_sq = so.card["squares"]; so.card["open"] = {}; _tri = [i for i in range(9) if _sq[i] == max(_sq, key=_sq.count)][:3]
for i in _tri: so.scratch(i)
pygame.time.wait(260); page("scratch_won", so); check(so.won and "NEXT CARD" in labels(), f"...three of a kind ({so.message})")
u = UnownReportState(g, back); u.counts = {f: 1 for f in u.forms[:17]}; u.counts["c"] = 2; u.shiny = {"e"}; u.caught_forms = set(u.counts); page("unown", u)
u.caught_forms = set(u.forms); u.ready = True; u.ask_merge(); page("unown_ask", u)
team = g.story_manager.player_team
dc = breeding.daycare(g.story_manager); dc["mons"] = [team[0], team[1]]; page("daycare", DaycareState(g, back))
from src.pokemon.data import Pokemon
_two = [Pokemon(g.loader.fetch_specific(p), g.assets) for p in (25, 132)]
dc["mons"] = _two; dc["steps"] = 2; page("daycare_pair", DaycareState(g, back)); check(breeding.compatible(g, *_two)[0], "the Day Care: a pair that gets along")
dc["egg"] = True; page("daycare_egg", DaycareState(g, back)); dc["egg"] = False; dc["mons"] = []
page("daycare_empty", DaycareState(g, back))
fo = FossilRevivalState(g, "HELIX_FOSSIL", 138, back); page("fossil", fo); fo.phase, fo.alpha, fo.scale, fo.timer = "REVEAL", 255, 1.0, 30; page("fossil_2", fo)
load("sinnoh", "VEILSTONE_CITY").story_flags[gc.COINS_FLAG] = 12750
page("prizes_19", gc.PrizeCounterState(g, back, bg))
p = gc.PlatinumSlotsState(g, back, bg, _r.Random(4)); p.reels.ball = "ULTRA_BALL"; page("pt_slots", p)
p.reels.mode, p.reels.clefairy, p.reels.bonus_left = "bonus", "CLEFAIRY", 12; p.spin(); page("pt_slots_bonus", p, 2)
check(len(p.nav_rects()) == 3, "Veilstone's slots: the STOP buttons are the keyboard's stops")
_ev = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=p.stop_at[1]); p.handle_events([_ev]); check(not p.spinning[1] and p.spinning[0], "...a tap on STOP stops its reel")
load("hoenn", "MAUVILLE_CITY").story_flags[gc.COINS_FLAG] = 2750
e = gce.EmeraldSlotsState(g, back, bg, _r.Random(4)); e.place_bet(3); page("em_slots", e)
e.last = {"lines": [0], "pay": 300, "replay": False, "bolts": 0, "events": []}; e.r.power, e.message, e.led_time = 9, "You won 300 coins!", 0; page("em_slots_win", e, 1)
r = gce.RouletteState(g, back, bg, 1, _r.Random(4)); r.choose(("colour", "green")); page("roulette", r)
from src.states.tm_machine import TMMachineState
from src.world import paldea_lp
paldea_lp.add_lp(g.story_manager, 3000)
for _m in ("Lechonk Hair", "Yungoos Fur", "Wooper Slime"): paldea_lp.add_material(g.story_manager, _m, 4)
tm = page("tm_machine", TMMachineState(g, back)); check(tm.btn_mode.visible and tm._afford is not None and len(tm.cards) <= 8, "the TM Machine: a page of cards, its TRADE button")
tm._swap(); page("tm_trade", tm); check(all(c[1][0] == "MAT" for c in tm.cards), "...and the materials to trade")
load("hisui", "HISUI_JUBILIFE")
from src.world import hisui_craft
g.story_manager.inventory["CASTER_FERN"] = 4
page("craft", CraftState(g, back))
from src.states.systems.pokemath import PokeMathInfiniteState
page("pokemath", PokeMathInfiniteState(g, corner))
import re as _re
for _f in ("states/game_corner", "states/game_corner_emerald", "states/daycare", "states/tm_machine", "states/systems/pokemath", "states/systems/hisui_craft_screen"):
    _t = open(f"src/{_f}.py", encoding="utf-8").read()
    check(not _re.search(r"menu_background|theme\.card|CommandButton|draw_text_outline", _t), f"{_f}: nothing left of the old look")
print(f"##### {len(fails)} failures")

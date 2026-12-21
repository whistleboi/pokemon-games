# UI polish batch 13 (12-21, region/ui-polish): the last old screens in the Royal RPG look - the story / version choice pages with
# each legend's own place, the Hall of Fame in the region's own hall (3D), trading, Roto Loto, Refresh, Berry Crush, Purify
# Chamber, Ball Capsules, Pokewalker, the time card, Milcery's spin, the League Card, co-op's pages. Pictures in out/ui_last.
#   bash dev/checks/run.sh ui_last
import datetime
import os
import random
from src.states.base import GameState

fails = []
OUT = os.path.join(S, "ui_last")
os.makedirs(OUT, exist_ok=True)
g.live3d_headless = True


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def frame(n=1):
    for _ in range(n):
        g._frame()


def snap(name):
    pygame.image.save(g.screen, os.path.join(OUT, name + ".png"))


def tap(at):
    g.state_changed_at = -10 ** 6
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=at))
    frame(2)


def put(st, n=12):
    """On to a screen, its place loaded and the change of screens faded out."""
    g.change_state(st)
    if hasattr(st, "place"):
        ready(st)
    frame(max(n, 12) if n > 2 else n)
    return st


def ready(st, n=300):
    """Its 3D place(s) loaded."""
    for _ in range(n):
        if getattr(st, "loading", lambda: False)():
            frame()
        else:
            break
    frame(3)


class Back(GameState):
    is_resuming = False

    def handle_events(self, events):
        pass

    def update(self):
        pass

    def draw(self):
        self.game.screen.fill((60, 110, 80))

    def show_message(self, *a, **k):
        pass


story = g.story_manager


def mon(pid, lv=40):
    p = Pokemon(g.loader.fetch_specific(pid), g.assets, size_mult=2)
    p.level = lv
    return p


story.player_team[:] = [mon(i, 50 + n) for n, i in enumerate((6, 25, 130, 143, 131, 65))]
story.player_team[1].is_shiny = True
back = put(Back(g))
real_region = story.get_current_region

print("1) The story choice pages")
from src.states.hoenn import HoennVersionState, WallyCatchState
from src.states.sinnoh import SinnohVersionState
from src.states.orange_start import OrangeStartState
from src.states.version_pick import VersionState
done = []
pages = [("HOENN", lambda: HoennVersionState(g, lambda: back)), ("SINNOH", lambda: SinnohVersionState(g, lambda: back)),
         ("ORANGE", lambda: OrangeStartState(g, lambda: done.append(1) or back))] + \
        [(r, lambda r=r: VersionState(g, r, lambda: back)) for r in ("UNOVA", "KALOS", "ALOLA", "GALAR", "PALDEA")]
for reg, make in pages:
    st = put(make(), 8)
    ready(st)
    st.dialogue_box.current_line = 0
    (st.show_ok if reg == "SINNOH" else st.show_choices)()
    frame(3)
    snap("story_" + reg)
    area = pygame.Rect(0, st.box_rect.top - 4, 1280, 720)
    btns = [b for b in st.buttons if b.visible]
    check(len(btns) == (1 if reg == "SINNOH" else 2) and all(area.contains(b.rect) for b in btns), f"{reg}: its buttons in the bar")
    if getattr(g, "live3d", True) and hasattr(st, "page"):
        check(st.page.shown() == len(st.page.cards), f"{reg}: every card shows its place")
st = put(WallyCatchState(g, lambda: g.change_state(back)), 30)
ready(st)
frame(40)
snap("wally_1")
for _ in range(900):
    frame()
    if st.step == 3 and st.ball_t and 0.4 < st.ball_t < 0.6:
        snap("wally_2")
    if g.current_state is not st:
        break
check(g.current_state is back, "Wally's catch plays to its end")

print("2) The Hall of Fame, in each region's hall")
from src.states.hall_of_fame import HallOfFameState, MON_MS
g.quick_scenes = False
said = []
for reg in ("KANTO", "JOHTO", "HOENN", "SINNOH", "UNOVA", "KALOS", "ALOLA", "GALAR", "PALDEA", "ORANGE", "ORRE"):
    if reg not in ("KANTO", "HOENN") and os.environ.get("QUICK"):
        continue
    story.story_flags["al_champion_ribbon"] = True
    st = put(HallOfFameState(g, reg, lambda s: (said.append(s), g.change_state(back))))
    ready(st)
    st.t0 = pygame.time.get_ticks() - 1500
    frame(2)
    snap(f"hall_{reg}_1")
    if reg == "KANTO":
        st.t0 = pygame.time.get_ticks() - MON_MS - 1500
        frame(2)
        snap("hall_KANTO_2")
    st.t0 = pygame.time.get_ticks() - MON_MS * 6 - 2500
    frame(2)
    snap(f"hall_{reg}_team")
    if reg == "KANTO":
        tap((640, 300))
        t0 = pygame.time.get_ticks()
        while pygame.time.get_ticks() - t0 < 1300:
            frame()
        snap("hall_phone")
        tap((640, 300))
        t0 = pygame.time.get_ticks()
        while pygame.time.get_ticks() - t0 < 2400:
            frame()
        check(st.called, "Mom's on the line")
        snap("hall_mom")
        for _ in range(8):
            tap((640, 300))
        check(st.hung_up, "she says her piece and hangs up")
        t0 = pygame.time.get_ticks()
        while pygame.time.get_ticks() - t0 < 2200 and g.current_state is st:
            frame()
        check(g.current_state is back and said, "then on")
    else:
        put(back, 1)
check(len(story.story_flags["hall_of_fame_records"]) >= 3, "each win is written down")
g.quick_scenes = True

print("3) The rest")
from src.states.trading import TradeState
from src.states.roto_loto import RotoLotoState
from src.states.refresh import RefreshState
from src.states.berry_crush import BerryCrushState
from src.states.systems.purify_chamber import PurifyChamberState
from src.states.systems.ball_capsules import BallCapsuleState
from src.states.systems import pokewalker_screens as pws
from src.states.time_card import TimeCardState
from src.states.coop_lobby import CoopState
from src.states.coop_borrow import CoopBorrowState
from src.states.systems.game_over import GameOverState
from src.world import galar_card, galar_sweets, pokewalker, purify_chamber as pc, seals
for reg in ("KALOS", "HISUI"):
    story.get_current_region = lambda r=reg: r
    st = put(TradeState(g, back, back))
    snap("trade_" + reg)
    check(st.region == reg, f"{reg}: its trading screen")
    st.help()
    frame(2)
    snap(f"trade_{reg}_help")
    check(st.box_buttons and all(isinstance(b, st.Button) for b in st.box_buttons), "...and its question box")
story.get_current_region = real_region
st = put(RotoLotoState(g, back), 30)
snap("roto_1")
frame(200)
snap("roto_2")
check(st.result is not None, "the reel lands on a Roto Power")
m = story.player_team[1]
m.counters["attacks"] = 20
m.status = "poison"
story.story_flags["refresh_explained"] = True
st = put(RefreshState(g, back, m), 10)
snap("refresh")
check(all(b.rect.right < 1280 and b.rect.bottom <= 720 for b in st.buttons), "Refresh's buttons are on the screen")
m.cure_status()
st = put(BerryCrushState(g, back, "ORAN_BERRY", None, rng=random.Random(1)), 5)
snap("crush_1")
tap((640, 300))
for _ in range(3):
    p, c, o = st.problem
    tap(st._answer_rects()[0].center) if st._off() else tap(st._answer_rects()[o.index(c)].center)
snap("crush_2")
while st.mode == "SUM":
    p, c, o = st.problem
    st.answer(o.index(c))
frame(5)
snap("crush_3")
check(st.mode == "RESULT" and st.powder > 0, "Berry Crush: crushed to powder")
sets = pc.sets(story)
rec = lambda i: story._pokemon_record(mon(i))
sets[0]["shadow"] = dict(rec(197), shadow={"max": 100, "gauge": 60, "hidden": []})
sets[0]["ring"] = [rec(i) for i in (6, 3, 130, 26)]
sets[1]["ring"] = [rec(9)]
st = put(PurifyChamberState(g, back, lambda *a: None))
snap("purify_1")
st._open(0)
frame(5)
snap("purify_2")
check(len(st.buttons) >= 4, "a set opens: in, out")
check(g.screen.get_at(st.buttons[1].rect.midtop)[:3] != (0, 0, 0) and any(b.text == "SHADOW IN" for b in st.buttons), "its buttons are drawn (they weren't, before 12-21)")
seals.add(story, "HEART_A", 5)
for k in seals.KINDS[:14]:
    seals.add(story, k, 3)
for x, y, k in ((0, 0, 0), (0.5, 0.3, 2), (-0.5, 0.2, 4), (0.1, -0.6, 6)):
    seals.stick(story, story.player_team[0], seals.KINDS[k], x, y)
st = put(BallCapsuleState(g, back))
snap("capsules")
tap(st._seal_rects()[1][0].center)
check(st.kind is not None, "a tap picks a Seal")
pokewalker.state(story).update({"watts": 120, "today": 2300})
pokewalker.send(g, story.player_team[2], 0) if len(story.player_team) > 2 else None
st = put(pws.RadarState(g, back, rng=random.Random(1)), 3)
snap("walker_radar")
st.meet()
frame(3)
snap("walker_battle")
st = put(pws.DowseState(g, back, rng=random.Random(2)), 3)
snap("walker_dowse")
g.quick_scenes = False
st = put(TimeCardState(g, "FIVE YEARS LATER", lambda: g.change_state(back), years=5, subtitle="The Orre region"))
st.t0 = pygame.time.get_ticks() - 1650
frame(2)
snap("time_1")
st.t0 = pygame.time.get_ticks() - 9000
frame(2)
snap("time_2")
g.quick_scenes = True
st = put(galar_sweets.spin_state(g, mon(868), 0, "STRAWBERRY_SWEET", back), 3)
st._begin("cw")
frame(5)
snap("spin")
check(st.dir == "cw", "Milcery spins")
for edit in (True, False):
    st = put(galar_card.card_state(g, back, edit), 3)
    snap("league_card" + ("_maker" if edit else ""))
for mode in ("host", "join"):
    st = put(CoopState(g, back, mode), 3)
    snap("coop_" + mode)
    check(all(f["rect"].right < 1280 for f in st.fields), f"co-op {mode}: its boxes")


class Map(Back):
    def pump(self):
        pass


rows = [{"uid": i, "id": p.id, "name": p.name, "level": p.level, "hp": 90, "max": 120, "mine": True} for i, p in enumerate(story.player_team)]
st = put(CoopBorrowState(g, Map(g), rows), 3)
snap("coop_borrow")
st = put(GameOverState(g), 3)
snap("game_over")
no_pic = [k for k in ["METRONOME"] + [b + "_BERRY" for b in ("BABIRI", "CHARTI", "CHILAN", "CHOPLE", "COBA", "COLBUR", "HABAN", "KASIB",
          "KEBIA", "OCCA", "PASSHO", "PAYAPA", "RINDO", "SHUCA", "TANGA", "WACAN", "YACHE")] if g.assets.get_item_image(k) is None]
check(not no_pic, f"Platinum's 18 item pictures are in (12-21) {no_pic}")
print(f"##### {len(fails)} failures")
for f in fails:
    print("  -", f)

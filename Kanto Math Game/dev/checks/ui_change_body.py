# UI polish batch 12 (Jordan 12-20, region/ui-polish): evolving, hatching and a fossil coming back in 3D, where you stand or in a
# place that suits the Pokemon; the partner pick in the place each region's story hands it over (Oak's lab, Elm's, Route 101...).
# Through Game._frame as the game runs it; pictures in out/ui_change.
#   bash dev/checks/run.sh ui_change
import glob
import json
import os
from src.states.menus import StarterSelectionState as SSS
from src.states.systems import EvolutionState, FossilRevivalState
from src.ui import change_show, partner_pick, spot_stage

fails = []
OUT = os.path.join(S, "ui_change")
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
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=at))
    frame(2)


def loaded(show, n=400):
    for _ in range(n):
        if show.spot is None or show.spot.ready:
            break
        frame()


from src.states.base import GameState


class Back(GameState):   # (what an evolution goes back to, here)
    def handle_events(self, events):
        pass

    def update(self):
        pass

    def draw(self):
        self.game.screen.fill((60, 90, 70))

    def show_message(self, *a, **k):
        pass


print("1) The partner pick: every region's own place")
from src.core import math_off
story = g.story_manager
WANT = {"KANTO": "johto/T01R0301", "JOHTO": "johto/T20R0101", "HOENN": "hoenn_scenes/z23", "SINNOH": "sinnoh/D27R0102", "UNOVA": "unova/427",
        "KALOS": "kalos/K8", "ALOLA": "alola/A_HAUOLI_OUTSKIRTS", "GALAR": "galar/G_POSTWICK", "HISUI": "hisui/L_JUBILIFE_VILLAGE",
        "PALDEA": "paldea/P_CABO_POCO", "ORRE": None, "ORANGE": None}
real = SSS.complete_selection
for reg, place in WANT.items():
    ids = story.get_region_start(reg).get("starters") or [1, 4, 7]
    st = SSS(g, starter_ids=ids, region=reg)
    st.load_starters()
    g.change_state(st)
    for _ in range(400):
        frame()
        if st.look.spot is None or st.look.spot.ready:
            break
    frame(45)
    check((st.look.spot.spec["file"] if st.look.spot else None) == place, f"{reg}: {place or 'its own picture'}")
    snap(f"pick_{reg}")
    spots = st.ball_rects if st.room else st.look.rects
    field = pygame.Rect(0, 60, 1280, 500)
    check(len(spots) == len(ids) and all(field.contains(r.clip(field)) and r.clip(field).h > 0.9 * r.h for r in spots), f"{reg}: all {len(ids)} in view")
    g.state_changed_at = -10 ** 6   # (a tap right after a new screen is ignored: 150 ms)
    tap(spots[-1].center)
    check(st.preview_idx == len(ids) - 1 and st.selected_idx == -1, f"{reg}: a tap shows its card, nothing is taken yet")
    frame(40)
    snap(f"pick_{reg}_card")
    if reg == "KANTO":
        check(len(st.nav_rects()) == 4, "the arrows stop on the three and on CHOOSE")
        rs_ = st.look.rects
        tap(rs_[1].center)
        check(st.preview_idx == 1, "another tap looks at another one")
        frame(20)
        tap(st.look.choose.center)
        check(st.selected_idx == 1 and st.math_buttons_ready and all(r.w for r in st.answer_btn_rects), "CHOOSE: its two questions")
        snap("pick_KANTO_question")
        for _ in range(2):
            tap(st.answer_btn_rects[st.options.index(st.correct_ans)].center)
        check(st.selection_complete and story.player_team[0].id == 4, "both right: Charmander is yours")
        frame(20)
        snap("pick_KANTO_chosen")
    st.look.release()

from src.states.menus import RivalSelectionState
for reg in ("KANTO", "HOENN", "GALAR"):
    rv = RivalSelectionState(g, region=reg, on_done=lambda: None)
    g.change_state(rv)
    for _ in range(300):
        frame()
        if rv.place.pic is not None:
            break
    frame(12)
    check(rv.place.pic is not None, f"{reg}: the rival stands where its story starts")
    snap(f"rival_{reg}")
    rv.place.release()

print("2) Evolving: the glow, the two shapes, the reveal")
mon = lambda pid, lv=30: Pokemon(g.loader.fetch_specific(pid), g.assets, size_mult=2)


def evolve(pid, into, name, choices=None, egg=False, walk=True):
    p = mon(pid)
    p.level = 30
    story.player_team[0] = p
    if egg:
        p.is_egg = True
    back = Back(g)
    ev = EvolutionState(g, p, into, 0, return_state=back, choices=choices)
    g.change_state(ev)
    frame(25)
    loaded(ev.show)
    if not walk:
        snap(name)
        return ev
    if not egg:
        snap(name + "_1_ask")
        check(ev.btn_yes.visible and ev.btn_no.visible, f"{name}: YES and NO")
        tap(ev.btn_yes.rect.center)
    seen = []
    for _ in range(600):
        frame()
        if ev.phase not in seen:
            seen.append(ev.phase)
        half = ev.LONG[ev.phase] // 2
        if ev.timer == half and ev.phase in ("START", "GROW", "REVEAL", "END"):
            snap(f"{name}_{len(seen) + 1}_{ev.phase.lower()}")
        if ev.phase == "END" and ev.timer == half:
            tap((640, 300))
        if g.current_state is not ev:
            break
    check(seen[-4:] == ["GROW", "FLASH", "REVEAL", "END"], f"{name}: the whole scene plays ({seen})")
    check(story.player_team[0].id == into and story.player_team[0].level == p.level, f"{name}: #{into} joins at its level")
    check(g.current_state is back, f"{name}: a tap at the end goes back")
    return ev


ev = evolve(4, 5, "fire")
check(ev.show.flat is None, "a Fire type changes on the volcano")
evolve(7, 8, "water")
evolve(1, 1, "egg", egg=True)
many = [v for v in ("VAPOREON", "JOLTEON", "FLAREON", "ESPEON", "UMBREON", "LEAFEON", "GLACEON", "SYLVEON")]
ev = evolve(133, 134, "eevee", choices=many, walk=False)
rs_ = [b.rect for b in ev.choice_buttons]
scr = pygame.Rect(0, 0, 1280, 560)
check(len(rs_) == 8 and all(scr.contains(r) for r in rs_) and not any(a.colliderect(b) for i, a in enumerate(rs_) for b in rs_[i + 1:]),
      "eight ways to go: eight buttons, all on the screen, none over another")
tap(ev.choice_buttons[3].rect.center)
check(ev.phase == "START" and ev.evolution_id == 196, "ESPEON picked: it starts to change")
for k in spot_stage.EVOLVE:
    sp = spot_stage.EVOLVE[k]
    check(spot_stage.usable(g, sp), f"the {k} place is there")
types = {t for t in spot_stage.BY_TYPE}
check(len(types) == 18, "every type has a place")

print("3) Where you stand, on a 3D map")
from src.states.overworld import walk_town as wt
g.dungeon_routes = True; g.walk_towns = True
import json as _j
_maps = _j.load(open("assets/data/town_maps.json", encoding="utf-8"))
from src.states.overworld import AreaTransitionState
for key, at in (("NEW_BARK_TOWN", (14, 12)), ("ECRUTEAK_CITY", (20, 30)), ("HISUI_JUBILIFE", (60, 30))):
    if key not in _maps:
        continue
    g.walk_town_pos = (key, at, (0, 1)); g.walk_town_room = None
    g.change_state(AreaTransitionState(g, key))
    for _ in range(300):
        frame()
        if hasattr(g.current_state, "_live") and not getattr(g.current_state, "intro", None):
            break
    frame(30)
    host = g.current_state
    if not hasattr(host, "_live"):
        check(False, f"{key}: on the map ({type(host).__name__})")
        continue
    p = mon(25); story.player_team[0] = p
    ev = EvolutionState(g, p, 26, 0, return_state=host)
    here_ = ev.show.spot is not None and ev.show.spot.spec.get("here")
    check(here_, f"{key}: it evolves where you stand")
    g.change_state(ev); frame(45)
    snap("here_" + key)
    ev.evolve_no()

print("4) A fossil coming back")
fo = FossilRevivalState(g, "HELIX_FOSSIL", 138, Back(g))
g.change_state(fo)
loaded(fo.show)
frame(20)
snap("fossil_1")
seen = set()
for _ in range(600):
    frame()
    seen.add(fo.phase)
    if fo.phase == "END" and fo.timer == 45:
        snap("fossil_2")
    if g.current_state is not fo:
        break
check(seen >= {"GROW", "FLASH", "REVEAL", "END"} and g.current_state is not fo, "the fossil's scene plays and ends")

print(f"##### {len(fails)} failures")
for f in fails:
    print("  -", f)

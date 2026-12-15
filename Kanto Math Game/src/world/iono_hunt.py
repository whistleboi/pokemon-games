"""Iono's Gym Test as Scarlet plays it (Levincia; F10, 12-13): her stream's camera on the crowd, and a cursor to pick
Mr. Walksabout out with. Talking to Iono on the battle court ({"world": "iono_hunt"}) goes live with the round you're on.

The picture is the town itself, seen from its own camera over that round's crowd (walk_town's _cam_focus): the arrows or
the mouse move the cursor, the picture follows at its edges; ENTER / X / SPACE or a tap picks whoever is under it.
- The wrong one: Iono's buzzer, and the misses counted. Pick again as often as you like.
- Mr. Walksabout: his own event, as if you'd walked up to him (a fan's battle after rounds 1 and 2).
- GIVE UP (or ESC): the stream pauses; talk to Iono again for another go.
Walking into the crowd and talking to him there works too, as it has since batch 4."""
import pygame

from src.states.base import GameState
from src.ui import theme
from src.ui.panels import CommandButton
from src.utils import Utils

NOPE = ("Bzzt! That's not him. Look again!", "Nope, wrong one! Chat's laughing at you!", "Not him! He's still hiding somewhere close.")
SPEED = 9        # (pixels a frame the cursor moves)
EDGE = 60        # (pixels from the picture's edge where it starts to follow)
CAST = ("Passerby", "Pokemon")
HIM = ("sheet:pd_clavell_scarlet.png", "sheet:pd_clavell_violet.png", "sheet:kx_gentleman.png")   # (Clavell in disguise, F13 12-12; the old stand-in for old builds)


def condition(story, arg):
    return False


def event(state, ev, lines, show):
    from src.states.overworld.common import _say_then
    if not crowd(state):   # (no round on just now)
        show(["Iono: Give me a second, the stream's loading!"])
        return True
    _say_then(state, list(lines or []), lambda: state.game.change_state(IonoHuntState(state.game, state)))
    return True


def crowd(town):
    """This round's crowd: [(tile, is he the one)]."""
    out = []
    for spot, o in town.people.items():
        for c in (o.get("any") or [o]) if isinstance(o, dict) else o:
            if isinstance(c, dict) and c.get("text") in CAST and c.get("no_tag") and town._shown(c):
                out.append((tuple(spot), c.get("_look") in HIM))
                break
    return out if any(him for _s, him in out) else []


class IonoHuntState(GameState):
    def __init__(self, game, town):
        super().__init__(game)
        self.town = town
        self.folk = crowd(town)
        xs, ys = [s[0] for s, _h in self.folk], [s[1] for s, _h in self.folk]
        self.bounds = (min(xs) - 2, min(ys) - 1, max(xs) + 2, max(ys) + 4)
        others = [s for s, him in self.folk if not him] or [self.folk[0][0]]   # (it opens on the crowd, not on him)
        mid = [sum(s[0] for s in others) / len(others), sum(s[1] for s in others) / len(others)]
        self.focus = mid
        view = town._view()
        self.at = [view.centerx, view.centery]
        self.misses, self.said, self.said_t = 0, "Iono: We're live! Which one is Mr. Walksabout?", 160
        self.btn_quit = CommandButton((view.x + 12, view.bottom - 58, 150, 46), "GIVE UP", game.assets.fonts["label"],
                                      self.give_up, bg_color=theme.BACK, autosize=False)

    def start(self):
        self.game.ui_manager.add_element(self.btn_quit)

    # ---------------------------------------------------------------- picking
    def spot_at(self, pos):
        """Whoever is under pos on the picture: (tile, him), the nearest to the camera first, or None."""
        best = None
        for (x, y), him in self.folk:
            box = self._box((x, y))
            if box and box.collidepoint(pos) and (best is None or y > best[0][1]):
                best = ((x, y), him)
        return best

    def _box(self, t):
        """Someone's place on the picture, feet to head, or None (out of view)."""
        town, view = self.town, self.town._view()
        live = town._live()
        if live:
            sc, h = live[0], town._live_height(*t)
            cam = self._with_focus(town._live_cam)
            a = sc.project(view.size, cam, (t[0] + 0.5, h, sc.wz(*t) + 0.55))
            b = sc.project(view.size, cam, (t[0] + 0.5, h + 1.5, sc.wz(*t) + 0.55))
            if not a or not b:
                return None
            tall = max(16, a[1] - b[1])
            return pygame.Rect(int(view.x + a[0] - tall * 0.4), int(view.y + a[1] - tall), int(tall * 0.8), int(tall * 1.1))
        ox, oy = self._with_focus(town._origin)
        from src.states.overworld.dungeon import TILE
        return pygame.Rect(int(ox + t[0] * TILE), int(oy + (t[1] - 0.5) * TILE), TILE, int(TILE * 1.5))

    def _level(self):
        """The camera's height: the streets' where that round's crowd stands, the nearest counting most (over the basin's open
        water the map has no ground, and the view went down to the sea floor)."""
        if not self.town._live():
            return 0.0
        if not hasattr(self, "_heights"):
            self._heights = [(s, self.town._live_height(*s)) for s, _h in self.folk]
        w = [(1 / (1 + (s[0] - self.focus[0]) ** 2 + (s[1] - self.focus[1]) ** 2), h) for s, h in self._heights]
        return sum(a * h for a, h in w) / sum(a for a, _h in w)

    def _with_focus(self, fn):
        was = getattr(self.town, "_cam_focus", None)
        self.town._cam_focus = (*self.focus, self._level())
        try:
            return fn()
        finally:
            self.town._cam_focus = was

    def pick(self, pos=None):
        got = self.spot_at(pos or self.at)
        if got is None:
            return
        if not got[1]:
            self.said, self.said_t = "Iono: " + NOPE[self.misses % len(NOPE)], 110
            self.misses += 1
            return
        self._back()
        self.town._talk(got[0])

    def give_up(self):
        self._back()
        self.town.flash("Iono: Aww! Come talk to me when you're ready to go live again.", 160)

    def _back(self):
        if hasattr(self.town, "is_resuming"):
            self.town.is_resuming = True
        self.game.change_state(self.town)

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    return self.give_up()
                if e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_x, pygame.K_z):
                    return self.pick()
            elif e.type == pygame.MOUSEMOTION:
                self.at = list(e.pos)
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and not self.btn_quit.rect.collidepoint(e.pos):
                self.at = list(e.pos)
                return self.pick(e.pos)

    def move(self, dx, dy):
        """The cursor a step that way (-1, 0, 1); at the picture's edge the camera goes on."""
        view = self.town._view()
        self.at[0] = max(view.x + 8, min(view.right - 8, self.at[0] + dx * SPEED))
        self.at[1] = max(view.y + 8, min(view.bottom - 8, self.at[1] + dy * SPEED))

    def update(self):
        self.said_t = max(0, self.said_t - 1)
        els = self.game.ui_manager.elements
        if self.game.current_state is self and self.btn_quit not in els:
            els.append(self.btn_quit)
        try:
            k = pygame.key.get_pressed()
            dx = (k[pygame.K_RIGHT] or k[pygame.K_d]) - (k[pygame.K_LEFT] or k[pygame.K_a])
            dy = (k[pygame.K_DOWN] or k[pygame.K_s]) - (k[pygame.K_UP] or k[pygame.K_w])
        except pygame.error:
            dx = dy = 0
        if dx or dy:
            self.move(dx, dy)
        view = self.town._view()
        if view.collidepoint(self.at):
            px = (self.at[0] > view.right - EDGE) - (self.at[0] < view.x + EDGE)
            py = (self.at[1] > view.bottom - EDGE) - (self.at[1] < view.y + EDGE)
            if self.btn_quit.rect.collidepoint(self.at):
                px = py = 0
            x0, y0, x1, y1 = self.bounds
            self.focus[0] = max(x0, min(x1, self.focus[0] + px * 0.2))
            self.focus[1] = max(y0, min(y1, self.focus[1] + py * 0.2))

    # ---------------------------------------------------------------- drawing
    def draw(self):
        screen, f, town = self.game.screen, self.game.assets.fonts, self.town
        view = town._view()
        from src.states.overworld import dungeon as dn, stream_overlay as so
        screen.fill(dn.FRAME_BLACK)
        self._with_focus(lambda: town._draw_world(screen, view, f))
        dn.draw_frame(screen, view)
        spec = so.spec(town)
        top = pygame.Rect(view.x + 12, view.y + 12, view.w - 24, 40)
        theme.draw_panel(screen, top, radius=8, accent=so.LIVE_RED, tab=False)
        n = so.found(town, spec) + 1 if spec else 1
        Utils.draw_text_outline(screen, "LIVE   ROUND {}   MISSES {}".format(n, self.misses), f["caption"], (255, 255, 255), top.x + 16,
                                top.y + 12, align="left", outline_color=(14, 14, 18), thickness=1)
        under = self.spot_at(self.at)
        if self.said_t > 0:
            words = f["label"].render(self.said, True, theme.TEXT)
            box = pygame.Rect(0, 0, words.get_width() + 32, words.get_height() + 18)
            box.midbottom = (view.centerx + (60 if box.w < view.w - 200 else 0), view.bottom - 14)
            theme.draw_panel(screen, box, radius=8, tab=False)
            screen.blit(words, words.get_rect(center=box.center))
        x, y = int(self.at[0]), int(self.at[1])   # (the cursor: a camera's corner marks round a dot)
        col = (255, 214, 64) if under else (255, 255, 255)
        for c, w in (((20, 20, 30), 6), (col, 3)):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    pygame.draw.lines(screen, c, False, [(x + sx * 22, y + sy * 10), (x + sx * 22, y + sy * 22), (x + sx * 10, y + sy * 22)], w)
            pygame.draw.circle(screen, c, (x, y), w // 2 + 1)
        self.btn_quit.draw(screen)

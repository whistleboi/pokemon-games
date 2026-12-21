"""The Hall of Fame (11-19, Jordan): after any region's Champion, the team is shown "1 by 1 like the games do, through the
full team group shot. don't show credits. Have there be an abrupt cut to the music with the player's phone ringing, with
their mom telling them to come home and pack their bags for the move. a sort of comic relief. save a record of all teams
that beat the league for that player number."

  1. each Pokemon in turn, as the games' Hall of Fame machine shows them, in the region's own hall in 3D (12-21, UI polish 13:
     src/ui/spot_stage.py HALL; no 3D: the hall's map picture): it slides in under a spotlight, name, level, types and its
     trainer (the Hall of Fame theme playing);
  2. the whole team together with you: "Welcome to the Hall of Fame!";
  3. the music stops dead, your phone rings, and Mom is on the line: the phone comes up to fill the screen, Mom on it,
     her words typing out (a tap finishes a line, the next moves on); then she hangs up;
  4. then on to what the region does next (home, or Kanto's walk out of the Hall).
A title defense's entry (Alola's, src/world/alola_title.py: USUM adds one after every defense) is 1 and 2 only: call=False.
The team is saved first: story_flags["hall_of_fame_records"], a list kept in this save (the player's own slot), one entry
per League win: region, day, player name and look, each Pokemon's species, name, level and shininess.
A tap (or Enter) moves it on at every stage: the next Pokemon, the phone, answering it; the call is an ordinary message."""
import math
import os

import pygame

from src.states.base import GameState
from src.ui import rpg, spot_stage, theme
from src.ui.change_show import trimmed

MON_MS = 2600      # (each Pokemon's turn)
SLIDE_MS = 450     # (sliding in under the light)
GROUP_MS = 5200    # (the team together)
QUIET_MS = 700     # (the music cut: a beat of silence before the ring)
RING_MS = 2400     # (the phone ringing before Mom speaks)

MOM_LINES = [   # (the call, played in the scene: Mom on the phone's screen, her words typing out - Jordan 11-19: "all scenes
    "{player}! Oh, honey, I saw the whole thing on TV! You're the Champion! I'm SO proud of you!",   # should be animated")
    "Now, come straight home and pack your bags. The moving van comes first thing in the morning!",
    "Oh, and don't forget to change your underwear. Love you! Bye!",
]
HUNG_UP = "...The line went dead. Moving? Already?"
ANSWER_MS = 350    # (the phone comes up to your ear: it grows to fill the screen)
TYPE_MS = 22       # (each letter of Mom's words)
HANGUP_MS = 1600   # (the call over: the phone goes dark)


def record(game, region, team):
    """Save this League win's team in this save (a list in story_flags; the whole save is the player's own slot)."""
    story = game.story_manager
    rows = []
    for p in team:
        rows.append({"id": int(getattr(p, "id", 0) or 0), "name": str(getattr(p, "display_name", "") or getattr(p, "name", "")),
                     "species": str(getattr(p, "name", "")), "level": int(getattr(p, "level", 0) or 0),
                     "shiny": bool(getattr(p, "is_shiny", False))})
    entry = {"region": str(region).upper(), "day": story._today() if hasattr(story, "_today") else "",
             "player": str(getattr(game, "player_name", "") or ""), "look": str(getattr(game, "player_character", "") or ""),
             "team": rows}
    recs = story.story_flags.setdefault("hall_of_fame_records", [])
    recs.append(entry)
    return entry


def records(game):
    return list(game.story_manager.story_flags.get("hall_of_fame_records") or [])


class HallOfFameState(GameState):
    def __init__(self, game, region, then, call=True):
        super().__init__(game)
        self.region = str(region or "").upper()
        self.then = then
        self.call = call   # (False: no phone call - the team and the group shot, then on: a title defense's entry)
        story = game.story_manager
        self.team = [p for p in (story.player_team or []) if p is not None and not getattr(p, "is_egg", False)]
        if self.region == "ALOLA" and call and not story.story_flags.get("al_champion_ribbon"):
            # (Alola batch 19: the first time you become Alola's Champion, the team gets the Alola Champion Ribbon -
            #  Ultra Sun / Ultra Moon; a title defense's entry, call=False, never does)
            from src.world import alola_ribbons
            story.story_flags["al_champion_ribbon"] = True
            if alola_ribbons.give(self.team, "ALOLA_CHAMPION"):
                _then = then
                self.then = lambda said, t=_then: t(["Every Pokemon on your team received the Alola Champion Ribbon!"]
                                                    + list(said or []))
        if self.region == "PALDEA":   # (12-12, Scarlet / Violet: each Pokemon that beat Geeta with you; an entry in the crater has them already)
            from src.world import alola_ribbons
            if alola_ribbons.give(self.team, "PALDEA_CHAMPION"):
                _then = then
                self.then = lambda said, t=_then: t(["Every Pokemon on your team received the Paldea Champion Ribbon!"]
                                                    + list(said or []))
        record(game, self.region, self.team)
        self.t0 = pygame.time.get_ticks()
        self.skip = 0          # (time skipped ahead by taps)
        self.phase = "mon"
        self.rang = False
        self.called = False
        self.hung_up = False
        self.finished = False
        self.call_i, self.line_t, self.typed_all, self.hung_t = 0, 0, False, 0
        self._mom = None
        self.trainer = game.assets.get_player_image(str(getattr(game, "player_character", "") or "red"))
        self._big = {}
        self.spot = None
        spec = spot_stage.HALL.get(self.region)
        if self.team and spot_stage.usable(game, spec):
            try:
                self.spot = spot_stage.Spot(game, spec)
            except Exception as e:
                print(f"Hall of Fame: {e}")
        self.wait_from = pygame.time.get_ticks()
        if hasattr(game, "music"):
            try:
                game.music.hall_of_fame()
            except Exception:
                pass

    def loading(self):
        return self.spot is not None and not self.spot.ready

    def _load(self):
        """The hall on its way: the show holds until it's there (three seconds at most)."""
        if not self.loading():
            return
        try:
            self.spot.step(0.03)
        except Exception as e:
            print(f"Hall of Fame: {e}")
            self.spot = None
        now = pygame.time.get_ticks()
        if self.loading() and now - self.wait_from < 3000:
            self.t0 = now

    def _go(self, said):
        if self.spot is not None:
            self.spot.release()
            self.spot = None
        self.then(said)

    # ---- timing
    def _t(self):
        speed = 40 if getattr(self.game, "quick_scenes", False) else 1   # (the checks fast-forward it: harness_head)
        return (pygame.time.get_ticks() - self.t0) * speed + self.skip

    def _mons_end(self):
        return MON_MS * len(self.team)

    def handle_events(self, events):
        for e in events:
            tap = (e.type == pygame.MOUSEBUTTONDOWN and e.button == 1) or \
                  (e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER))
            if not tap:
                continue
            t = self._t()
            if t < self._mons_end():   # (on to the next Pokemon)
                self.skip += MON_MS - (t % MON_MS)
            elif t < self._mons_end() + GROUP_MS:   # (the group shot: on to the phone)
                self.skip += self._mons_end() + GROUP_MS - t
            elif self.rang and not self.called:   # (answer the phone)
                self.skip += max(0, getattr(self, "_ring_at", t) + RING_MS - t)
            elif self.called and not self.hung_up:   # (Mom talking: a tap finishes her line, the next moves on)
                if self._typed() < len(self._mom_line()):
                    self.typed_all = True
                else:
                    self._next_line()

    def update(self):
        self._load()
        t = self._t()
        end_group = self._mons_end() + GROUP_MS
        if t >= end_group and not self.call and not self.finished:   # (no call: on at once, the area's music back)
            self.finished = True
            music = getattr(self.game, "music", None)
            if music is not None:
                music.hof_until = 0
            self._go([])
            return
        if t >= end_group and not self.rang:   # (the music stops dead: the phone)
            self.rang = True
            try:
                if pygame.mixer.get_init():
                    pygame.mixer.music.stop()
                music = getattr(self.game, "music", None)
                if music is not None:
                    music.kind, music.path, music.pending = None, None, None
                    music.hof_until = 0
            except Exception:
                pass
            self._ring_at = t + QUIET_MS
        if self.rang and not getattr(self, "_ringing", False) and t >= getattr(self, "_ring_at", 0):
            self._ringing = True
            path = os.path.join(self.game.assets.sounds_dir, "phone_ring.wav")
            try:
                if pygame.mixer.get_init() and os.path.isfile(path):
                    pygame.mixer.Sound(path).play()
            except Exception:
                pass
        if self.rang and not self.called and t >= getattr(self, "_ring_at", 0) + RING_MS:
            self.called = True   # (answered: Mom on the line)
            self.call_i, self.line_t, self.typed_all = 0, t, False
        if self.hung_up and not self.finished and t - self.hung_t >= HANGUP_MS:
            self.finished = True
            self._go([])

    @property
    def call_lines(self):
        name = str(getattr(self.game, "player_name", "") or "honey")
        return [l.replace("{player}", name) for l in MOM_LINES]

    def _mom_line(self):
        return self.call_lines[min(self.call_i, len(MOM_LINES) - 1)]

    def _typed(self):
        if self.typed_all:
            return len(self._mom_line())
        return max(0, min(len(self._mom_line()), (self._t() - self.line_t - ANSWER_MS) // TYPE_MS))

    def _next_line(self):
        if self.call_i < len(MOM_LINES) - 1:
            self.call_i += 1
            self.line_t, self.typed_all = self._t() - ANSWER_MS, False
        else:
            self.hung_up, self.hung_t = True, self._t()

    # ---- drawing
    def _mom_img(self, h):
        if self._mom is None:
            img = None
            p = os.path.join(self.game.assets.assets_dir, "graphics", "sprites", "png", "mom.png")
            try:
                img = pygame.image.load(p).convert_alpha() if os.path.isfile(p) else None
            except Exception:
                img = None
            if img is not None:
                box = img.get_bounding_rect()
                img = img.subsurface(box) if box.w and box.h else img
                k = h / max(1, img.get_height())
                img = pygame.transform.scale(img, (max(1, int(img.get_width() * k)), int(h)))
            self._mom = img or False
        return self._mom or None

    def _phone(self, screen, ph, lit, k=1.0):
        """Your phone, its screen lit or dark: the screen's rect."""
        r = int(16 + 12 * k)
        theme._shadow(screen, ph, r)
        pygame.draw.rect(screen, (28, 26, 34), ph, border_radius=r)
        pygame.draw.rect(screen, (66, 62, 76), ph.inflate(-6, -6), border_radius=max(4, r - 3))
        pygame.draw.rect(screen, (40, 38, 48), ph.inflate(-10, -10), border_radius=max(4, r - 5))
        pygame.draw.rect(screen, rpg.GOLD, ph, 2, border_radius=r)
        scr = ph.inflate(-int(16 + 20 * k), -int(34 + 40 * k))
        top, bot = ((196, 228, 255), (112, 170, 236)) if lit else ((30, 34, 46), (18, 20, 28))
        screen.blit(pygame.transform.smoothscale(rpg._vgrad((4, 64), top, bot), scr.size), scr)
        pygame.draw.rect(screen, (16, 16, 22), scr, 3, border_radius=4)
        pygame.draw.rect(screen, (90, 86, 100), pygame.Rect(ph.centerx - 16, ph.y + int(6 + 8 * k), 32, 4), border_radius=2)   # (the speaker)
        pygame.draw.circle(screen, rpg.BRONZE, (ph.centerx, ph.bottom - int(9 + 9 * k)), int(5 + 5 * k))
        return scr

    def _draw_call(self, screen, t, f):
        """The call: the phone comes up and fills the screen, Mom on it, her words typing out; then it goes dark."""
        w, h = screen.get_size()
        screen.fill((8, 8, 14))
        k = min(1.0, (t - self.line_t) / ANSWER_MS) if self.call_i == 0 else 1.0
        ph = pygame.Rect(0, 0, int(90 + (w * 0.46 - 90) * k), int(150 + (h * 0.62 - 150) * k))
        ph.center = (w // 2, int(h // 2 - 40 - 50 * k))
        lit = not self.hung_up or (t - self.hung_t) < 500
        scr = self._phone(screen, ph, lit, k)
        if k >= 1 and lit:
            mom = self._mom_img(int(scr.h * 1.9))   # (head and shoulders, as on a video call)
            talking = not self.hung_up and self._typed() < len(self._mom_line())
            bob = int(3 * math.sin(t / 90)) if talking else int(2 * math.sin(t / 400))   # (she bobs as she talks)
            if mom is not None:
                screen.set_clip(scr)
                screen.blit(mom, mom.get_rect(midtop=(scr.centerx, scr.y + 34 + bob)))
                screen.set_clip(None)
            tag = pygame.Rect(0, 0, 150, 34)
            tag.midtop = (scr.centerx, scr.y + 6)
            rpg.enamel(screen, tag, (206, 96, 130))
            rpg.ink_text(screen, "MOM", f["label"], tag.centerx, tag.centery, align="center")
        box = pygame.Rect(16, h - 150, w - 32, 134)
        if k >= 1:
            rpg.text_box(screen, box, rpg.region_color(self.region))
            font = f["button"]
            if self.hung_up:
                text, shown = HUNG_UP, HUNG_UP[:max(0, (t - self.hung_t) // TYPE_MS)]
            else:
                text, shown = "Mom: " + self._mom_line(), "Mom: " + self._mom_line()[:self._typed()]
            words, lines, cur = text.split(), [], ""
            for wd in words:
                trial = (cur + " " + wd).strip()
                if font.size(trial)[0] > box.w - 56 and cur:
                    lines.append(cur)
                    cur = wd
                else:
                    cur = trial
            lines.append(cur)
            left = len(shown)
            for n, ln in enumerate(lines[:3]):
                part = ln[:max(0, left)]
                left -= len(ln) + 1
                if part:
                    rpg.ink_text(screen, part, font, box.x + 32, box.y + 36 + n * 36)
            if not self.hung_up and self._typed() >= len(self._mom_line()) and (t // 400) % 2 == 0:
                pygame.draw.polygon(screen, rpg.GOLD, [(box.right - 40, box.bottom - 30), (box.right - 24, box.bottom - 30),
                                                               (box.right - 32, box.bottom - 20)])

    def _mon_img(self, p, h):
        key = (id(p), h)
        if key not in self._big:
            img = getattr(p, "image", None)
            if img is None:
                self._big[key] = None
            else:
                part = trimmed(img)
                k = h / max(1, part.get_height())
                self._big[key] = pygame.transform.scale(part, (max(1, int(part.get_width() * k)), int(h)))
        return self._big[key]

    # The region's own hall where it has no 3D: its map's picture, and what to look at in it (Orre: Realgam Tower's rooftop
    # Colosseum, Jordan 11-20, Q5 "Realgam's look"; Hoenn: Emerald's Hall of Fame; Orange: Pummelo Stadium).
    HALL_PICTURES = {"ORRE": ("orre_ground/161", None), "HOENN": ("em_ground/16_11", (120, 62)), "ORANGE": ("oi_ground/3_58", (184, 262))}

    def _hall_picture(self, w, h):
        if getattr(self, "_hall", None) is None:
            name, at = self.HALL_PICTURES.get(self.region, (None, None))
            self._hall = (spot_stage.flat(name, at, (w, h), name.replace("_ground", "_top")) if name else None) or False
            if self._hall:
                self._hall.fill((184, 180, 196), special_flags=pygame.BLEND_RGB_MULT)   # (the house lights down)
        return self._hall or None

    def _stage(self, screen, t, spots, turn=0.0, near=1.0):
        """The hall in 3D with the light on spots (tiles to the right): where each lands on the screen, or None (no 3D)."""
        if self.spot is None or not self.spot.ready:
            return None
        w, h = screen.get_size()
        try:
            pts = [self.spot.point(r, a) for r, a in spots]
            dim = (0.72, 0.70, 0.78)   # (the house lights down)
            screen.blit(self.spot.draw((w, h), turn=turn, near=near, tint=dim, shadows=pts, aim=(0.0, -0.35)), (0, 0))
            out = [self.spot.on_screen(p) or (w // 2, int(h * 0.7)) for p in pts]
        except Exception as e:
            print(f"Hall of Fame: {e}")
            self.spot = None
            return None
        self._sparkles(screen, t)
        return out

    def _light(self, screen, x, y, wide=230):
        """A spotlight from above onto (x, y)."""
        w, h = screen.get_size()
        lay = pygame.Surface((wide * 2, max(1, y + 40)), pygame.SRCALPHA)
        for k in range(6):   # (soft at its edges)
            s = 1.0 - k * 0.13
            pygame.draw.polygon(lay, (255, 244, 206, 13 + 6 * k), [(wide - 34 * s, 0), (wide + 34 * s, 0), (wide + wide * s, y), (wide - wide * s, y)])
        pygame.draw.ellipse(lay, (255, 240, 190, 74), (12, y - 34, wide * 2 - 24, 68))
        screen.blit(lay, (x - wide, 0))

    def _sparkles(self, screen, t):
        w, h = screen.get_size()
        for k in range(18):   # (drifting up)
            sx, sy = (k * 137 + t // 9) % w, h - ((k * 89 + t // 5) % h)
            if math.sin(t / 300 + k) > -0.2:
                rpg.sparkle(screen, int(sx), int(sy), 3 + k % 3 * 2)

    def _backdrop(self, screen, t, light_x=None):
        w, h = screen.get_size()
        screen.fill((12, 14, 30))
        for i in range(0, h, 4):   # (the hall's dark gradient)
            c = 12 + int(26 * i / h)
            pygame.draw.rect(screen, (c, c + 2, c + 22), (0, i, w, 4))
        hall = self._hall_picture(w, h)
        if hall is not None:   # (Orre: Realgam Tower's rooftop Colosseum behind the team, dimmed - Jordan 11-20, Q5 "Realgam's look")
            screen.blit(hall, (0, 0))
        lx = light_x if light_x is not None else w // 2
        self._light(screen, lx, int(h * 0.68))
        self._sparkles(screen, t)

    def draw(self):
        screen = self.game.screen
        w, h = screen.get_size()
        t = self._t()
        f = self.game.assets.fonts
        if self.called:   # (on the phone with Mom)
            self._draw_call(screen, t, f)
            return
        if self.rang:   # (after the cut: the hall goes dark, the phone buzzes)
            screen.fill((8, 8, 14))
            if t >= getattr(self, "_ring_at", 0):
                shake = int(6 * math.sin(t / 25)) if (t // 300) % 2 == 0 else 0
                ph = pygame.Rect(0, 0, 90, 150)
                ph.center = (w // 2 + shake, h // 2 - 40)
                for n in range(3):   # (its ring spreading out)
                    a = ((t / 700) + n / 3) % 1
                    ring = pygame.Surface((420, 420), pygame.SRCALPHA)
                    pygame.draw.circle(ring, (*rpg.GOLD, int(110 * (1 - a))), (210, 210), int(70 + 130 * a), 3)
                    screen.blit(ring, ring.get_rect(center=(w // 2, ph.centery)))
                scr = self._phone(screen, ph, True, 0.0)
                rpg.ink_text(screen, "MOM", f["label"], scr.centerx, scr.centery, align="center", color=(40, 46, 84))
                rpg.gold_text(screen, "Ring... ring...", f["button"], w // 2, ph.bottom + 60, align="center", color=rpg.GOLD_LIGHT)
            return
        if t < self._mons_end():
            i = t // MON_MS
            p = self.team[i]
            lt = t % MON_MS
            k = min(1.0, lt / SLIDE_MS)
            x = int(w + 160 - (w // 2 + 160) * (1 - (1 - k) ** 3))
            tall = int(h * 0.42)
            own = trimmed(p.image).get_height() if getattr(p, "image", None) is not None else tall
            tall = int(max(h * 0.30, min(h * 0.46, own * 1.5)))
            foot = self._stage(screen, t, [(0.0, 0.0)], turn=8 - 16 * (lt / MON_MS) if i % 2 else -8 + 16 * (lt / MON_MS), near=1.0 - 0.12 * k)
            if foot is None:
                self._backdrop(screen, t, light_x=x)
            base = foot[0][1] if foot else int(h * 0.68)
            if foot:
                self._light(screen, w // 2, base)
            img = self._mon_img(p, tall)
            if img is not None:
                r = img.get_rect(midbottom=(x, base))
                if not foot:
                    shadow = pygame.Surface((r.w, 22), pygame.SRCALPHA)
                    pygame.draw.ellipse(shadow, (0, 0, 0, 110), shadow.get_rect())
                    screen.blit(shadow, (r.x, r.bottom - 12))
                screen.blit(img, r)
                if getattr(p, "is_shiny", False) and k >= 1:
                    for n in range(6):
                        a = t / 500 + n * 1.05
                        rpg.sparkle(screen, int(r.centerx + math.cos(a) * r.w * 0.6), int(r.centery + math.sin(a) * r.h * 0.5), 9)
            if k >= 1:
                self._plaque(screen, f, p, i)
            self._title(screen, f)
            return
        # the whole team, and you
        gt = t - self._mons_end()
        n = len(self.team)
        rights = [(-1 if j % 2 == 0 else 1) * (1.52 * (j // 2 + 1)) for j in range(n)]   # (either side of you)
        feet = self._stage(screen, t, [(0.0, 0.35)] + [(r, 0.12 * (abs(r) / 1.52 - 1)) for r in rights], turn=4 * math.sin(t / 3200), near=1.08)
        if feet is None:
            self._backdrop(screen, t)
        size = int(h * (0.24 if n > 3 else 0.32))
        base_y = feet[0][1] if feet else int(h * 0.70)
        if feet:
            self._light(screen, feet[0][0], base_y, 330)
        trainer = self.trainer
        if trainer is not None:
            th = int(h * 0.42)
            ti = trimmed(trainer)
            ti = pygame.transform.scale(ti, (int(ti.get_width() * th / ti.get_height()), th))
            screen.blit(ti, ti.get_rect(midbottom=(feet[0][0] if feet else w // 2, base_y + 8)))
        for j in sorted(range(n), key=lambda j: -abs(rights[j])):
            p = self.team[j]
            own = trimmed(p.image).get_height() if getattr(p, "image", None) is not None else 100
            img = self._mon_img(p, int(size * max(0.68, min(1.12, own / 150))))
            if img is None:
                continue
            appear = min(1.0, max(0.0, (gt - j * 120) / 300))
            if appear <= 0:
                continue
            x, y = feet[1 + j] if feet else (w // 2 + int(rights[j] / 1.52 * w * 0.138), base_y + 6 * (j // 2))
            hop = int(10 * abs(math.sin(t / 260 + j)))   # (they're thrilled)
            screen.blit(img, img.get_rect(midbottom=(x, y + int(30 * (1 - appear)) - (hop if appear >= 1 else 0))))
        if gt > 900:
            box = pygame.Rect(0, 0, int(w * 0.72), 104)
            box.midbottom = (w // 2, h - 18)
            rpg.text_box(screen, box, rpg.region_color(self.region))
            rpg.gold_text(screen, "Welcome to the Hall of Fame!", f["button"], w // 2, box.y + 36, align="center", color=rpg.GOLD_LIGHT)
            rpg.ink_text(screen, f"{getattr(self.game, 'player_name', '')} and team, Champions of {self.region.title()}!", f["label"],
                         w // 2, box.y + 72, align="center")
        self._title(screen, f)

    def _title(self, screen, f):
        rpg.ribbon(screen, screen.get_width() // 2, 14, "HALL OF FAME", f["button"], rpg.region_color(self.region), min_w=400)

    def _plaque(self, screen, f, p, i):
        """A Pokemon's plaque: its name and level, its types, whose it is."""
        w, h = screen.get_size()
        box = pygame.Rect(0, 0, 760, 112)
        box.midbottom = (w // 2, h - 18)
        types = [str(x).upper() for x in (getattr(p, "types", None) or [])]
        rpg.text_box(screen, box, rpg.type_color(types[0]) if types else rpg.region_color(self.region))
        name = str(getattr(p, "display_name", "") or "")
        rpg.gold_text(screen, name, f["button"], box.x + 34, box.y + 38, color=rpg.GOLD_LIGHT)
        rpg.ink_text(screen, f"Lv. {int(getattr(p, 'level', 0) or 0)}", f["s_med"], box.right - 34, box.y + 38, align="right")
        x = box.x + 34
        for ty in types:
            x += theme.type_tag(screen, ty, rpg.type_color(ty), f["caption"], x, box.y + 64, h=28) + 8
        ot = str(getattr(self.game, "player_name", "") or "")
        rpg.ink_text(screen, f"Trainer: {ot}" + ("   (shiny!)" if getattr(p, "is_shiny", False) else ""), f["label"], x + 14, box.y + 78,
                     color=rpg.INK_DIM)
        for n in range(len(self.team)):   # (which of the team)
            pygame.draw.circle(screen, rpg.GOLD_LIGHT if n == i else rpg.BRONZE, (box.right - 40 - (len(self.team) - 1 - n) * 20, box.y + 78),
                               6 if n == i else 4)

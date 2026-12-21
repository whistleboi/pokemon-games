"""The RADIO screen (the Pokegear's radio, HGSS; Jordan 11-15): the channels you can hear here; tap one to tune in
(src/world/radio.py). The station stays on (the March, the Lullaby, Hoenn / Sinnoh Sound) till you change it.

12-20 (UI polish, Jordan: "better screens for pokegear functions like phone, radio"): the Royal RPG look (src/ui/rpg.py) -
a tuner dial with every channel at its own place on the band and a needle that glides to the one you pick, a now-playing
card with the station's own face (the game's pictures: Professor Oak, the Pokemon the tune is about) and its sound wave,
the channels as gold buttons below."""
import math

import pygame

from src.states.base import GameState
from src.ui import rpg, theme
from src.ui.dialogue import ClassicDialogueBox
from src.utils import Utils

ACCENT = (40, 120, 170)

# channel -> (the dial's number, the picture: a trainer file or a dex id, what it does)
STATIONS = {"talk": (20.5, "oak", "Professor Oak names a Pokemon and where it lives"),
            "music": (40.5, 39, "The March brings wild Pokemon out; the Lullaby sends them to sleep"),
            "march": (40.5, 25, "Pokemon March: more wild Pokemon"), "lullaby": (40.5, 39, "Pokemon Lullaby: fewer wild Pokemon"),
            "buena": (51.0, "buena", "Today's password, for Buena at the Radio Tower"),
            "variety": (63.5, 52, "A story or a song"),
            "lucky": (73.5, 137, "Today's Loto number, for the Lottery Corner"),
            "hoenn": (82.0, 384, "Hoenn Pokemon answer its call nearby"),
            "sinnoh": (86.5, 483, "Sinnoh Pokemon answer its call nearby"),
            "flute": (90.0, 143, "The Poke Flute's tune: it wakes a sleeping Snorlax"),
            "unown": (13.5, 201, "A strange signal from the ruins"),
            "rocket": (99.5, "rocket_grunt_m", "Team Rocket's broadcast")}
LOW, HIGH = 10.0, 102.0
SHORT = {"talk": "Talk", "music": "Music", "buena": "Buena", "variety": "Variety", "lucky": "Lucky", "hoenn": "Hoenn",
         "sinnoh": "Sinnoh", "flute": "Flute", "unown": "?????", "rocket": "Rocket"}


class RadioState(GameState):
    def __init__(self, game, previous_state):
        super().__init__(game)
        from src.world import radio
        self.previous_state = previous_state
        f = game.assets.fonts
        self.btn_back = rpg.RpgButton((20, 16, 132, 48), "BACK", f["button"], self.go_back, gem=False)
        self.channels = radio.channels(game)
        self.dial_rect = pygame.Rect(40, 128, game.width - 80, 150)
        self.card_rect = pygame.Rect(40, self.dial_rect.bottom + 14, 470, game.height - 40 - self.dial_rect.bottom - 14)
        self.list_rect = pygame.Rect(self.card_rect.right + 16, self.card_rect.y, game.width - 40 - self.card_rect.right - 16, self.card_rect.h)
        self.rows = []
        cols = 2
        rows = max(1, (len(self.channels) + cols - 1) // cols)
        gap = 10
        bw = (self.list_rect.w - 32 - gap) // cols
        bh = min(58, (self.list_rect.h - 32 - gap * (rows - 1)) // rows)
        for i, (key, name) in enumerate(self.channels):
            c, r = i % cols, i // cols
            rect = (self.list_rect.x + 16 + c * (bw + gap), self.list_rect.y + 16 + r * (bh + gap), bw, bh)
            b = rpg.RpgButton(rect, name, f["label"], (lambda k=key: self.tune(k)), accent=ACCENT)
            b.key = key
            self.rows.append(b)
        self.box = None
        st = self.game.story_manager.story_flags.get("radio_station")
        self.needle = STATIONS.get(st, (LOW, None, ""))[0] if st in STATIONS else LOW
        self._pics = {}

    def _pic(self, ref, size):
        k = (ref, size)
        if k not in self._pics:
            img = None
            try:
                if isinstance(ref, int):
                    img = self.game.assets.get_pokemon_image(ref, "normal", False)
                elif ref:
                    from src.states.systems.phone import picture_file
                    img = picture_file(self.game, [ref])
            except Exception:
                img = None
            if img is not None:
                box = img.get_bounding_rect()
                img = img.subsurface(box).copy() if box.w and box.h else img
                k2 = size / max(img.get_width(), img.get_height())
                img = pygame.transform.scale(img, (max(1, int(img.get_width() * k2)), max(1, int(img.get_height() * k2))))
            self._pics[k] = img
        return self._pics[k]

    def tune(self, key):
        from src.world import radio
        self.box = ClassicDialogueBox(Utils.get_full_dialogue_rect(self.game), radio.tune(self.game, key), self.game.assets.fonts["med"],
                                      callback=self._done)

    def _done(self):
        self.box = None

    def go_back(self):
        from src.states.overworld import PlayState
        if isinstance(self.previous_state, PlayState) or hasattr(self.previous_state, "is_resuming"):
            self.previous_state.is_resuming = True
        self.game.change_state(self.previous_state)

    def start(self):
        self.game.ui_manager.add_element(self.btn_back)
        for b in self.rows:
            self.game.ui_manager.add_element(b)

    def handle_events(self, events):
        if self.box is None:
            return
        for e in events:
            if e.type == pygame.MOUSEBUTTONDOWN or (e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z)):
                self.box.advance()

    def update(self):
        if self.box is not None:
            self.box.update()
        st = self.game.story_manager.story_flags.get("radio_station")
        goal = STATIONS[st][0] if st in STATIONS else LOW
        self.needle += (goal - self.needle) * 0.18   # (the needle glides to the station)
        for b in self.rows:
            b.active = st == b.key or (b.key == "music" and st in ("march", "lullaby"))

    def _x(self, freq):
        band = self.dial_rect.inflate(-90, 0)
        return int(band.x + (freq - LOW) / (HIGH - LOW) * band.w)

    def draw(self):
        screen = self.game.screen
        f = self.game.assets.fonts
        W = self.game.width
        t = pygame.time.get_ticks()
        st = self.game.story_manager.story_flags.get("radio_station")
        rpg.leather_background(screen, ACCENT)
        rpg.ribbon(screen, W // 2, 14, "RADIO", f["button"], ACCENT, min_w=320)

        # The dial: the band, its numbers, a mark for every channel heard here, the needle.
        d = self.dial_rect
        rpg.gilded_frame(screen, d, ACCENT, fill=rpg.LEATHER_DARK)
        glass = d.inflate(-30, -30)
        pygame.draw.rect(screen, (34, 28, 20), glass, border_radius=8)
        lit = pygame.Surface(glass.size, pygame.SRCALPHA)
        for y in range(glass.h):
            pygame.draw.line(lit, (255, 200, 110, int(26 * (1 - abs(y - glass.h / 2) / (glass.h / 2)))), (0, y), (glass.w, y))
        screen.blit(lit, glass.topleft)
        pygame.draw.rect(screen, rpg.GOLD_DARK, glass, 2, border_radius=8)
        base_y = glass.y + 54
        for n in range(int(LOW), int(HIGH) + 1):
            x = self._x(n)
            h = 18 if n % 10 == 0 else 10 if n % 5 == 0 else 5
            pygame.draw.line(screen, rpg.GOLD if n % 10 == 0 else rpg.GOLD_DARK, (x, base_y - h), (x, base_y), 1 if h < 18 else 2)
            if n % 10 == 0:
                rpg.gold_text(screen, str(n), f["caption"], x, base_y - 30, align="center", color=rpg.INK_DIM)
        for k, (key, name) in enumerate(sorted(self.channels, key=lambda kn: STATIONS.get(kn[0], (LOW,))[0])):
            fr = STATIONS.get(key, (LOW,))[0]
            x = self._x(fr)
            on = st == key or (key == "music" and st in ("march", "lullaby"))
            rpg.corner_gem(screen, x, base_y + 16, (255, 196, 90) if on else ACCENT, 6)
            label = SHORT.get(key, name.title())
            ly = base_y + 36 + (k % 2) * 20   # (neighbours on two rows, so close channels never run together)
            pygame.draw.line(screen, rpg.BRONZE, (x, base_y + 22), (x, ly - 8), 1)
            rpg.ink_text(screen, label, f["caption"], x, ly, align="center", color=rpg.INK if on else rpg.INK_DIM)
        nx = self._x(self.needle)
        pygame.draw.line(screen, (200, 40, 30), (nx, glass.y + 6), (nx, glass.bottom - 6), 3)
        pygame.draw.circle(screen, (230, 70, 50), (nx, glass.y + 8), 5)
        mhz = pygame.Rect(0, 0, 120, 30)
        mhz.topright = (d.right - 26, d.y - 14)
        pygame.draw.rect(screen, rpg.LEATHER_DARK, mhz, border_radius=6)
        pygame.draw.rect(screen, rpg.GOLD, mhz, 1, border_radius=6)
        rpg.gold_text(screen, f"{self.needle:5.1f} MHz", f["label"], mhz.centerx, mhz.centery, align="center", color=rpg.GOLD_LIGHT)

        # Now playing.
        c = self.card_rect
        rpg.gilded_frame(screen, c, ACCENT, fill=rpg.LEATHER)
        rpg.gold_text(screen, "NOW PLAYING", f["label"], c.x + 24, c.y + 28, color=rpg.GOLD_LIGHT)
        rpg.divider(screen, c.x + 20, c.y + 46, c.w - 40, gem=ACCENT)
        names = dict(self.channels)
        if st in ("march", "lullaby"):
            title = "POKEMON MARCH" if st == "march" else "POKEMON LULLABY"
        else:
            title = names.get(st) or ({"hoenn": "HOENN SOUND", "sinnoh": "SINNOH SOUND", "flute": "POKE FLUTE"}.get(st) or "")
        if st in STATIONS and title:
            _f, ref, what = STATIONS[st]
            disc = pygame.Rect(c.x + 24, c.y + 64, 150, 150)
            pygame.draw.circle(screen, rpg.LEATHER_DARK, disc.center, 75)
            glow = pygame.Surface((150, 150), pygame.SRCALPHA)
            for r in range(74, 0, -8):
                pygame.draw.circle(glow, (*ACCENT, 14), (75, 75), r)
            screen.blit(glow, disc.topleft)
            img = self._pic(ref, 120)
            if img is not None:
                screen.blit(img, img.get_rect(center=disc.center))
            pygame.draw.circle(screen, rpg.GOLD, disc.center, 76, 2)
            tx = disc.right + 20
            rpg.ink_text(screen, title, f["label"] if f["label"].size(title)[0] < c.right - tx - 16 else f["caption"], tx, disc.y + 22)
            from src.ui.dialogue import wrap_text
            for k, ln in enumerate(wrap_text(what, f["caption"], c.right - tx - 20)[:4]):
                rpg.ink_text(screen, ln, f["caption"], tx, disc.y + 54 + k * 22, color=rpg.INK_DIM)
            # the sound wave
            wave = pygame.Rect(c.x + 24, disc.bottom + 18, c.w - 48, c.bottom - disc.bottom - 36)
            rpg.inset(screen, wave, fill=rpg.LEATHER_DARK)
            n = 32
            for k in range(n):
                amp = 0.5 + 0.5 * math.sin(t / 180.0 + k * 0.7) * math.sin(t / 470.0 + k * 0.23)
                h = max(3, int((wave.h - 16) * abs(amp)))
                x = wave.x + 8 + k * (wave.w - 16) // n
                pygame.draw.rect(screen, theme.mix(ACCENT, rpg.GOLD, k / n), (x, wave.centery - h // 2, (wave.w - 16) // n - 3, h),
                                 border_radius=2)
        else:
            rpg.ink_text(screen, "Static... pick a channel", f["label"], c.centerx, c.centery, align="center", color=rpg.INK_DIM)
            for k in range(60):   # (static)
                x = c.x + 30 + (k * 37 + t // 30) % (c.w - 60)
                y = c.y + 70 + (k * 53 + t // 17) % (c.h - 100)
                pygame.draw.rect(screen, rpg.BRONZE, (x, y, 2, 2))

        rpg.gilded_frame(screen, self.list_rect, ACCENT, fill=rpg.LEATHER)
        if not self.channels:
            rpg.ink_text(screen, "No signal here.", f["s_med"], self.list_rect.centerx, self.list_rect.centery, align="center")
        rpg.hint_chips(screen, [("ESC", "Back")], f["caption"], y=self.game.height - 11)
        self.game.ui_manager.draw(screen)
        if self.box is not None:
            self.box.draw(screen)

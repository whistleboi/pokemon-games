"""The Alola Photo Club (Hau'oli City; Alola gap G1, 12-14 - Jordan: "a Photo Club room"). In the studio you pick a
Pokemon, a backdrop (Alola's own battle scenes) and a pose; the photo is shown, then saved as a picture in the game's
photos folder (beside the saves). USUM's stickers, frames and editing are ours to keep simple: a frame and a caption.
src/world/alola_gaps.py "photo" runs it."""
import datetime
import os

import pygame

from src.states.base import GameState

W, H = 640, 400
BACKDROPS = (("hama1", "Beach"), ("kusa1", "Meadow"), ("city", "City"), ("mori", "Jungle"), ("yama1", "Mountain"),
             ("yuki", "Snow"), ("sea1", "Sea"), ("heya", "Studio"))
POSES = (("side", "Side by side"), ("front", "Pokemon up front"), ("jump", "Jump!"), ("close", "Close-up"))
BG_DIR = ("graphics", "battle_bg", "ALOLA")


def _fit(img, h):
    if img is None:
        return None
    w0, h0 = img.get_size()
    box = img.get_bounding_rect(min_alpha=1)
    if box.w and box.h:
        img = img.subsurface(box).copy()
        w0, h0 = img.get_size()
    return pygame.transform.scale(img, (max(1, int(w0 * h / max(1, h0))), int(h)))


def _backdrop(game, key):
    if isinstance(key, pygame.Surface):   # (a picture already: Paldea's camera, the map behind you - G11 12-15)
        return pygame.transform.smoothscale(key, (W, H))
    path = os.path.join(game.assets.assets_dir, *BG_DIR, key + ".jpg")
    try:
        return pygame.transform.smoothscale(pygame.image.load(path).convert(), (W, H))
    except (pygame.error, FileNotFoundError):
        s = pygame.Surface((W, H))
        s.fill((120, 190, 230))
        return s


def compose(game, mon, bg, pose, club="Alola Photo Club"):
    """The photo: the backdrop, you and your Pokemon in the pose, a white frame and the club's caption."""
    pic = _backdrop(game, bg)
    me = game.assets.get_player_image(getattr(game, "player_character", "red"), back=False)
    mh, ph = {"side": (150, 190), "front": (210, 150), "jump": (150, 190), "close": (250, 260)}[pose]
    mimg, pimg = _fit(mon.image, mh), _fit(me, ph)
    ground = H - 30
    spots = {"side": ((W * 0.62, ground), (W * 0.33, ground)),
             "front": ((W * 0.5, ground), (W * 0.74, ground - 40)),
             "jump": ((W * 0.62, ground - 90), (W * 0.33, ground)),
             "close": ((W * 0.64, ground + 40), (W * 0.30, ground + 70))}[pose]
    for img, (cx, bottom) in ((pimg, spots[1]), (mimg, spots[0])):   # (you first: your Pokemon stands in front)
        if img is not None:
            pic.blit(img, (int(cx - img.get_width() / 2), int(bottom - img.get_height())))
    out = pygame.Surface((W + 24, H + 64))
    out.fill((250, 250, 246))
    out.blit(pic, (12, 12))
    font = game.assets.fonts.get("label") or pygame.font.Font(None, 28)
    cap = f"{club} - {mon.display_name} - {datetime.date.today().isoformat()}"
    t = font.render(cap, True, (40, 40, 48))
    out.blit(t, ((out.get_width() - t.get_width()) // 2, H + 12 + (52 - t.get_height()) // 2))
    return out


def folder(game):
    return os.path.join(game.assets.base_dir, "photos")


def save(game, pic, prefix="alola"):
    """Saves the photo (photos/<prefix>_<date-time>.png); returns its path, or None if it couldn't be written."""
    try:
        os.makedirs(folder(game), exist_ok=True)
        path = os.path.join(folder(game), "%s_%s.png" % (prefix, datetime.datetime.now().strftime("%Y%m%d_%H%M%S")))
        pygame.image.save(pic, path)
        return path
    except (OSError, pygame.error):
        return None


class PhotoState(GameState):
    """The photo on show over the studio; any key or a tap puts it away, then done() runs."""

    def __init__(self, game, back, pic, done=None):
        super().__init__(game)
        self.back, self.pic, self.done = back, pic, done
        self.backdrop = game.screen.copy()
        self.t = 0

    def _close(self):
        if hasattr(self.back, "is_resuming"):
            self.back.is_resuming = True
        self.game.change_state(self.back)
        if self.done:
            self.done()

    def handle_events(self, events):
        for e in events:
            if self.t > 10 and (e.type == pygame.KEYDOWN or (e.type == pygame.MOUSEBUTTONDOWN and e.button == 1)):
                return self._close()

    def update(self):
        self.t += 1

    def draw(self):
        screen = self.game.screen
        screen.blit(self.backdrop, (0, 0))
        dim = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 150))
        screen.blit(dim, (0, 0))
        sw, sh = screen.get_size()
        k = min((sw - 60) / self.pic.get_width(), (sh - 60) / self.pic.get_height(), 1.6)
        img = pygame.transform.smoothscale(self.pic, (int(self.pic.get_width() * k), int(self.pic.get_height() * k)))
        screen.blit(img, ((sw - img.get_width()) // 2, (sh - img.get_height()) // 2))

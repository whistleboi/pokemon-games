"""Gym uniforms and the League Card (Galar canon gap G9, 12-15 - Bulbapedia's "League Card" and the Stadiums' pages).

- Uniforms: each Gym Leader's type uniform is the reward for beating them (Bulbapedia: "Grass Uniform - reward for
  defeating Milo"); the Champion's once you're Champion. Worn by changing at a boutique's fitting room (the clerk);
  walked on the Sprites lane's sheets (dungeon_sprites.json "players_uniform": male / female, 12-15 ea0d5f7d6) - a look
  with no uniform sheet keeps its own clothes on the map, the card still says what you wear. Galar only.
  (The Stadium shops' other eight types at $18,000 aren't here: no sheets for them.)
- Ballonlea's artist by the southern house gives TM Acrobatics to someone in Fire colours (Bulbapedia: the Fire
  Tracksuit Jacket; ours: the Fire uniform - the only Fire clothes there are).
- The League Card: the Rotomi's Card Maker, with Shield's own card art (bin/appli/trlicence, kanto_handoff/
  galar_rom_tools/swlcard.py -> dev/builders/galar_lcard.py -> assets/graphics/galar_card): a background, an effect
  behind you, a frame in front, your pose, size and place, a coating (the foils cost money, the same coating again is
  free), your League uniform number; unlocks by Bulbapedia's tables (badges, Champion, the post-game; town arrivals by
  the badges you'd have on arriving; what needs other games' save data, curry, the salon or the Battle Tower: once
  you're Champion). Viewing it shows the rare League Cards you hold (galar_cup.cards).
Map events: {"world": "galar_card", "fitting": true} (a boutique clerk), {"world": "galar_card", "acrobatics": true}.
"""
import os
import random

FLAG = "gl_card"           # {bg, fx, fr, pose, size, dx, dy, co, num, made}
WORN = "gl_uniform"        # the uniform worn (a type, "champion") or None
CHAMP = "beat_galar_champion"
EPILOGUE = "gl_pg_hop_final"
ISLE = "gl_ioa_trial1"
ISLE_DONE = "gl_ioa_final"
TUNDRA = "gl_ct_inn"
ACRO_FLAG = "gl_bl_acrobatics"
ACRO_TM = "TM014"
# Each Gym's type and badge (both versions' Stow-on-Side and Circhester: Sword's / Shield's).
GYMS = [("grass", "GRASS"), ("water", "WATER"), ("fire", "FIRE"), ("fighting", "FIGHTING"), ("ghost", "GHOST"),
        ("fairy", "FAIRY"), ("rock", "ROCK"), ("ice", "ICE"), ("dark", "DARK"), ("dragon", "DRAGON")]
LEADER = {"grass": "Milo", "water": "Nessa", "fire": "Kabu", "fighting": "Bea", "ghost": "Allister", "fairy": "Opal",
          "rock": "Gordie", "ice": "Melony", "dark": "Piers", "dragon": "Raihan", "champion": "the Champion title"}

# ---- unlock tokens: "" from the start, "b:N" N Galar badges, "B:TYPE" that badge, "champ", "epi" (the epilogue
#      done), "flag:x", "isle", "isle_done", "tundra", "made:N" (cards made)
BACKGROUNDS = [
    ("Stripes", ""), ("Red Plaid", ""), ("Green Plaid", ""), ("Blue Plaid", ""), ("Yellow Plaid", ""),
    ("Wedgehurst (Day)", ""), ("Wedgehurst (Night)", "champ"), ("Motostoke (Day)", ""), ("Galar Mine", "b:0"),
    ("Motostoke (Night)", "flag:gl_pg_motostoke"), ("Klink Line", ""), ("Turffield (Day)", "b:0"),
    ("Turffield (Night)", "flag:gl_pg_turffield"), ("Wooloo", "b:0"), ("Hulbury (Day)", "b:1"), ("Galar Mine No. 2", "b:1"),
    ("Hulbury (Night)", "flag:gl_pg_hulbury"), ("Remoraid", "b:1"), ("Kingler", "b:1"), ("Hammerlocke (Day)", "b:3"),
    ("Hammerlocke Vault", "B:DRAGON"), ("Hammerlocke (Night)", "flag:gl_pg_hammerlocke"), ("Fancy", "b:3"),
    ("Diglett Statue (Day)", "b:3"), ("Diglett Statue (Night)", "flag:gl_pg_stow"), ("Paisley", "b:3"),
    ("Ballonlea", "b:4"), ("Applin Line", "b:4"), ("Circhester (Day)", "b:5"), ("Circhester (Night)", "flag:gl_pg_circhester"),
    ("Winter", "b:5"), ("Spikemuth", "b:6"), ("Spikemuth Gym", "B:DARK"), ("Graffiti", "b:6"), ("Wyndon", "b:8"),
    ("Wyndon Close-Up", "epi"), ("Wyndon Landmarks", "b:8"), ("Let's Go, Eevee!", "champ"), ("Let's Go, Pikachu!", "champ"),
    ("Pokemon Quest", "champ"), ("Champion Cup", "champ"), ("Curry", "champ"), ("Gigantamax", "champ"),
    ("Bob's Your Uncle", "b:7"), ("Captain's Table", "b:1"), ("Ball Guy", ""), ("Gigantamax Meowth", "champ"),
    ("Rotomi", "made:10"), ("Battle Tower Bronze", "champ"), ("Battle Tower Silver", "champ"),
    ("Battle Tower Gold", "champ"), ("Battle Tower Platinum", "champ"), ("Leon", ""), ("Wyndon Stadium (Day)", "champ"),
    ("Wyndon Stadium (Night)", "champ"), ("Hair Salon", "champ"),
    ("Master Dojo Kitchen", "isle"), ("Master Dojo (Day)", "isle"), ("Master Dojo (Night)", "isle"),
    ("Dojo Battle Court", "isle"), ("Battle Court Entrance", "isle"), ("Cram-o-matic", "isle"),
    ("Tower of Waters", "isle_done"), ("Challenge Beach", "isle"), ("Tower of Darkness", "isle_done"),
    ("Challenge Road", "isle"), ("Soothing Wetlands (Day)", "isle"), ("Soothing Wetlands (Night)", "isle"),
    ("Loop Lagoon (Day)", "isle"), ("Loop Lagoon (Night)", "isle"), ("Workout Sea (Day)", "isle"),
    ("Workout Sea (Evening)", "isle"), ("Forest of Focus (Day)", "isle"), ("Forest of Focus (Night)", "isle"),
    ("Potbottom Desert (Day)", "isle"), ("Potbottom Desert (Night)", "isle"), ("Honeycalm Island (Day)", "isle"),
    ("Honeycalm Island (Night)", "isle"), ("Crown Tundra Statue", "tundra"), ("Crown Tundra Graves", "tundra"),
    ("Crown Tundra Graves (Night)", "tundra"), ("Crown Tundra Snow Forest", "tundra")]   # (78-81: in the file, not on
#  Bulbapedia's list - the Crown Tundra's, by their pictures)
EFFECTS = [
    ("Action Lines", "B:FIGHTING|GHOST"), ("Blue Energy", ""), ("Circles", ""), ("Dot Curtains", "B:DRAGON"),
    ("Fire", "B:FIRE"), ("Diamonds", ""), ("Bubbles", "B:WATER"), ("Flames", ""), ("Sparkles", "B:FAIRY"),
    ("Petals", "B:GRASS"), ("Purple Energy", "B:DARK"), ("Energy Shield", "B:ROCK|ICE"), ("Clouds", "champ"),
    ("Dot Lines", "champ"), ("Lens Flare", "champ"), ("Snowflakes", "B:ROCK|ICE"), ("Shapes", "B:WATER"),
    ("Nebula", "B:DARK"), ("Stars", "B:FAIRY"), ("Rainbow", "epi"), ("Hearts", "isle"), ("Confetti", "isle"),
    ("Neon Lights", "isle"), ("Fireworks", "isle_done"), ("Rainbow Energy", "isle_done"), ("Ghosts", "isle")]
FRAMES = [
    ("Red & Gray", ""), ("Blue & Gray", ""), ("Black & Gray", ""), ("Blue & Orange", "B:GRASS"),
    ("Purple & Green", "B:GRASS"), ("Flames", "B:FIRE"), ("Thorns", "B:DARK"), ("Triangles", "B:WATER"),
    ("Colorful", "B:DARK"), ("Metallic", "B:DRAGON"), ("Mosaic", "B:FIGHTING|GHOST"), ("Gold", "champ"),
    ("Polaroid", "B:ROCK|ICE"), ("Gears", "B:FIRE"), ("Dainty", "B:FAIRY"), ("Ribbon", "B:FAIRY"),
    ("Window", "B:FIGHTING|GHOST"), ("Let's Go, Pikachu!", "champ"), ("Let's Go, Eevee!", "champ"),
    ("Pokemon Quest", "champ"), ("Alcremie", "isle"), ("Stitched", "isle"), ("Film", "isle"), ("Caution Tape", "isle"),
    ("Neon Types", "isle_done"), ("Broken Paper", "isle"), ("Torn Paper", "isle"), ("Celebration", "isle_done")]
COATINGS = [("Clear Coating", 0, ""), ("Matte Coating", 0, ""), ("Checkered Foil", 500, "B:GRASS"),
            ("Dot Foil", 1000, "B:FIGHTING|GHOST"), ("Bubble Foil", 1200, "B:DARK"), ("Heart Foil", 1600, "B:DARK"),
            ("Starry Foil", 2400, "champ"), ("Crosshatch Foil", 3600, "champ"), ("Brilliant Foil", 5500, "epi")]
# Our poses: the frames of your own walking sheet (Shield's are 3D animations) + your battle portrait.
POSES = [("Standing", (0, 1), 0, ""), ("Stepping Out", (0, 1), 1, ""), ("Looking Left", (-1, 0), 0, ""),
         ("Looking Right", (1, 0), 0, ""), ("Walking Left", (-1, 0), 1, "B:FIRE"), ("Walking Right", (1, 0), 1, "B:FIRE"),
         ("Over the Shoulder", (0, -1), 0, "B:WATER"), ("Battle Pose", None, 0, "")]
NO_FX, NO_FR = -1, -1
CARD_W, CARD_H = 400, 480


# ------------------------------------------------------------------ uniforms
def galar(story):
    return str(story.get_current_region() if hasattr(story, "get_current_region") else "").upper() == "GALAR"


def _badges(story):
    return {str(b).upper().replace("_BADGE", "").replace(" BADGE", "") for b in (story.badges.get("GALAR") or [])}


def owned(story):
    """The uniforms you've earned: each beaten Leader's type, the Champion's."""
    got = _badges(story)
    out = [t for t, b in GYMS if b in got]
    if story.story_flags.get(CHAMP):
        out.append("champion")
    return out


def worn(story):
    t = story.story_flags.get(WORN)
    return t if t in owned(story) else None


def wear(story, t):
    if t is None or t in owned(story):
        story.story_flags[WORN] = t
        return True
    return False


def uniform_sheet(game, sheet):
    """The walking sheet to draw you on: your uniform's (in Galar, if your look has one), else your own."""
    try:
        story = game.story_manager
        t = story.story_flags.get(WORN)
        if not t or not galar(story) or t not in owned(story):
            return sheet
        from src.states.overworld.dungeon import sprite_map
        sm = sprite_map(game)
        players, uni = sm.get("players") or {}, sm.get("players_uniform") or {}
        key = "male" if sheet == players.get("male") else "female" if sheet == players.get("female") else None
        return (uni.get(key) or {}).get(t) or sheet if key else sheet
    except Exception:
        return sheet


def has_uniform_look(game):
    from src.states.overworld.dungeon import sprite_map
    sm = sprite_map(game)
    players = sm.get("players") or {}
    sheet = _walk_sheet(game, uniform=False)
    return sheet in (players.get("male"), players.get("female")) and bool(sm.get("players_uniform"))


def label(t):
    return "Everyday Clothes" if t is None else ("Champion Uniform" if t == "champion" else "%s Uniform" % t.title())


# ------------------------------------------------------------------ the card's data
def card(story):
    c = story.story_flags.get(FLAG)
    if not isinstance(c, dict):
        c = {"bg": 0, "fx": NO_FX, "fr": 0, "pose": 0, "size": 100, "dx": 0, "dy": 0, "co": 0,
             "num": random.randint(1, 999), "made": 0}
        story.story_flags[FLAG] = c
    return c


def unlocked(story, need, made=0):
    if not need:
        return True
    f = story.story_flags
    if need.startswith("b:"):
        return len(_badges(story)) >= int(need[2:])
    if need.startswith("B:"):
        return bool(_badges(story) & set(need[2:].split("|")))
    if need.startswith("flag:"):
        return bool(f.get(need[5:]))
    if need.startswith("made:"):
        return int(made) >= int(need[5:])
    return bool({"champ": f.get(CHAMP), "epi": f.get(EPILOGUE), "isle": f.get(ISLE) or f.get(ISLE_DONE),
                 "isle_done": f.get(ISLE_DONE), "tundra": f.get(TUNDRA)}.get(need))


def choices(story, kind):
    """[(index, name)] you may pick for a part (effects / frames also 'none')."""
    made = card(story).get("made", 0)
    if kind == "bg":
        return [(i, n) for i, (n, need) in enumerate(BACKGROUNDS) if unlocked(story, need, made)]
    if kind == "fx":
        return [(NO_FX, "No Effect")] + [(i, n) for i, (n, need) in enumerate(EFFECTS) if unlocked(story, need, made)]
    if kind == "fr":
        return [(NO_FR, "No Frame")] + [(i, n) for i, (n, need) in enumerate(FRAMES) if unlocked(story, need, made)]
    if kind == "co":
        return [(i, "%s%s" % (n, " ($%s)" % format(p, ",") if p else "")) for i, (n, p, need) in enumerate(COATINGS)
                if unlocked(story, need, made)]
    if kind == "pose":
        return [(i, n) for i, (n, _f, _s, need) in enumerate(POSES) if unlocked(story, need, made)]
    return []


def stars(story):
    """Bulbapedia: registering, 3, 4, 7 badges, Champion, the Isle finished, the Star Tournament won."""
    n = len(_badges(story))
    f = story.story_flags
    return sum([bool(f.get("gl_signed_MOTOSTOKE") or n), n >= 3, n >= 4, n >= 7, bool(f.get(CHAMP)),
                bool(f.get(ISLE_DONE)), bool(f.get("gl_gst_won"))])


def make(game, draft):
    """Print a new card from a draft: the coating's price unless it's the same coating as before. -> (ok, line)."""
    story = game.story_manager
    old = card(story)
    co = int(draft.get("co", 0))
    price = 0 if co == old.get("co") else COATINGS[co][1]
    if getattr(story, "money", 0) < price:
        return False, "Rotomi: That coating costs $%s. You haven't enough money." % format(price, ",")
    story.money -= price
    new = dict(old)
    new.update({k: draft[k] for k in ("bg", "fx", "fr", "pose", "size", "dx", "dy", "co", "num") if k in draft})
    new["made"] = int(old.get("made", 0)) + 1
    story.story_flags[FLAG] = new
    return True, "Rotomi: Your new League Card is printed!" + (" ($%s)" % format(price, ",") if price else "")


# ------------------------------------------------------------------ pictures
_IMG = {}


def _art(game, name):
    if name not in _IMG:
        import pygame
        base = getattr(getattr(game, "assets", None), "assets_dir", None) or os.path.join(os.path.dirname(__file__), "..", "..", "assets")
        p = os.path.join(base, "graphics", "galar_card", name)
        try:
            img = pygame.image.load(p)
            _IMG[name] = img.convert_alpha() if name.endswith(".png") and not name.startswith("co_") else img.convert() if not name.startswith("co_") else img
        except Exception:
            _IMG[name] = None
    return _IMG[name]


def _walk_sheet(game, uniform=True):
    from src.states.overworld.dungeon import sprite_map
    players = sprite_map(game).get("players") or {}
    char = str(getattr(game, "player_character", "") or "red").lower()
    sheet = players.get(char) or players.get("female" if char in players.get("girls", []) else "male")
    return uniform_sheet(game, sheet) if uniform and sheet else sheet


def player_picture(game, pose):
    """Your picture for the card: a frame of your walking sheet (in your uniform), or your battle portrait."""
    import pygame
    name, facing, step, _need = POSES[pose if 0 <= pose < len(POSES) else 0]
    if facing is None:
        char = str(getattr(game, "player_character", "") or "red").lower()
        try:
            return game.assets.get_player_image(char)
        except Exception:
            return None
    try:
        from src.states.overworld.dungeon import char_sheet, FACING_ROW
        sheet = _walk_sheet(game)
        img = pygame.image.load(char_sheet(game, sheet)).convert_alpha()
        cw, ch = img.get_width() // 4, img.get_height() // 4
        col = 1 if step else 0
        cell = img.subsurface((col * cw, FACING_ROW.get(facing, 0) * ch, cw, ch)).copy()
        box = cell.get_bounding_rect()
        return cell.subsurface(box).copy() if box.w and box.h else cell
    except Exception:
        return None


def render(game, c=None, story=None):
    """The card's front as a CARD_W x CARD_H surface."""
    import pygame
    from src.ui import theme
    story = story or game.story_manager
    c = c or card(story)
    surf = pygame.Surface((CARD_W, CARD_H)).convert_alpha()
    bg = _art(game, "bg_%02d.jpg" % int(c.get("bg", 0)))
    surf.fill((40, 40, 56))
    if bg is not None:
        surf.blit(bg, (0, 0))
    if int(c.get("fx", NO_FX)) >= 0:
        fx = _art(game, "fx_%02d.png" % int(c["fx"]))
        if fx is not None:
            surf.blit(fx, (0, 0))
    me = player_picture(game, int(c.get("pose", 0)))
    if me is not None:
        target = CARD_H * 0.62 * int(c.get("size", 100)) / 100.0
        k = target / max(1, me.get_height())
        smooth = POSES[int(c.get("pose", 0))][1] is None
        size = (max(1, int(me.get_width() * k)), max(1, int(me.get_height() * k)))
        me = pygame.transform.smoothscale(me, size) if smooth else pygame.transform.scale(me, size)
        surf.blit(me, me.get_rect(midbottom=(CARD_W // 2 + int(c.get("dx", 0)), CARD_H - 70 + int(c.get("dy", 0)))))
    if int(c.get("fr", NO_FR)) >= 0:
        fr = _art(game, "fr_%02d.png" % int(c["fr"]))
        if fr is not None:
            surf.blit(fr, (0, 0))
    co = int(c.get("co", 0))
    if co >= 2:   # (a foil: its pattern as a light shimmer)
        m = _art(game, "co_%02d.png" % co)
        if m is not None:
            m = pygame.transform.scale(m, (CARD_W, CARD_H)).convert()
            shine = pygame.Surface((CARD_W, CARD_H)).convert()
            shine.fill((34, 32, 28))   # (a faint warm glint where the foil's pattern is)
            shine.blit(m, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
            surf.blit(shine, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
    elif co == 1:
        veil = pygame.Surface((CARD_W, CARD_H)).convert_alpha()
        veil.fill((255, 255, 255, 28))
        surf.blit(veil, (0, 0))
    f = game.assets.fonts
    band = pygame.Surface((CARD_W, 56)).convert_alpha()
    band.fill((10, 12, 24, 190))
    surf.blit(band, (0, CARD_H - 56))
    theme.shadow_text(surf, "%03d" % int(c.get("num", 0)), f["button"], 14, CARD_H - 50)
    name = str(getattr(game, "player_name", "") or "YOU")
    t = f["label"].render(name, True, (255, 255, 255))
    surf.blit(t, (CARD_W - t.get_width() - 14, CARD_H - 30))
    theme.shadow_text(surf, "*" * stars(story), f["label"], CARD_W - 14 - 18 * 7, CARD_H - 54)
    w = worn(story)
    theme.shadow_text(surf, "SHIELD", f["small"] if "small" in f else f["label"], 12, 10)
    if w:
        theme.shadow_text(surf, label(w).upper(), f["small"] if "small" in f else f["label"], 12, 34)
    return surf


# ------------------------------------------------------------------ the Card Maker / viewer
ROWS = [("BACKGROUND", "bg"), ("EFFECT", "fx"), ("FRAME", "fr"), ("POSE", "pose"), ("SIZE", "size"),
        ("LEFT / RIGHT", "dx"), ("UP / DOWN", "dy"), ("COATING", "co"), ("NUMBER", "num"), ("PRINT THE CARD", "print")]


def _card_class():
    import pygame
    from src.states.base import GameState
    from src.ui import rpg, theme

    class LeagueCardState(GameState):
        def __init__(self, game, back, edit=True):
            super().__init__(game)
            self.back, self.edit = back, edit
            self.story = game.story_manager
            self.draft = dict(card(self.story))
            self.row = 0
            self.message = ("Rotomi: Card Maker! Up / Down picks a part, Left / Right changes it." if edit else
                            "Your League Card.")
            f = game.assets.fonts
            self.btn_back = rpg.back_button(game, self.close)
            self.preview = None

        def close(self):
            self.game.change_state(self.back)

        def _step(self, key, d):
            dr = self.draft
            if key in ("bg", "fx", "fr", "co", "pose"):
                opts = [i for i, _n in choices(self.story, key)]
                cur = dr.get(key, opts[0])
                i = opts.index(cur) if cur in opts else 0
                dr[key] = opts[(i + d) % len(opts)]
            elif key == "size":
                dr["size"] = max(60, min(160, int(dr.get("size", 100)) + 10 * d))
            elif key in ("dx", "dy"):
                dr[key] = max(-140, min(140, int(dr.get(key, 0)) + 10 * d))
            elif key == "num":
                dr["num"] = (int(dr.get("num", 1)) - 1 + d) % 999 + 1
            self.preview = None

        def _name(self, key):
            dr = self.draft
            if key in ("bg", "fx", "fr", "co", "pose"):
                return dict(choices(self.story, key)).get(dr.get(key), "-")
            if key == "size":
                return "%d%%" % int(dr.get("size", 100))
            if key in ("dx", "dy"):
                return "%+d" % int(dr.get(key, 0))
            if key == "num":
                return "%03d" % int(dr.get("num", 1))
            return ""

        def do_print(self):
            ok, line = make(self.game, self.draft)
            self.message = line
            if ok:
                self.draft = dict(card(self.story))

        def handle_events(self, events):
            for e in events:
                if e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_ESCAPE:
                        self.close()
                    elif not self.edit:
                        if e.key in (pygame.K_RETURN, pygame.K_SPACE):
                            self.close()
                    elif e.key in (pygame.K_UP, pygame.K_w):
                        self.row = (self.row - 1) % len(ROWS)
                    elif e.key in (pygame.K_DOWN, pygame.K_s):
                        self.row = (self.row + 1) % len(ROWS)
                    elif e.key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
                        key = ROWS[self.row][1]
                        if key != "print":
                            self._step(key, -1 if e.key in (pygame.K_LEFT, pygame.K_a) else 1)
                    elif e.key in (pygame.K_RETURN, pygame.K_SPACE) and ROWS[self.row][1] == "print":
                        self.do_print()
                elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    if self.btn_back.rect.collidepoint(e.pos):
                        self.close()
                    elif self.edit:
                        for i, r in enumerate(self._row_rects()):
                            if r.collidepoint(e.pos):
                                self.row = i
                                key = ROWS[i][1]
                                if key == "print":
                                    self.do_print()
                                else:
                                    self._step(key, -1 if e.pos[0] < r.centerx else 1)

        def _row_rects(self):
            x0, y0 = 536, 108
            return [pygame.Rect(x0, y0 + i * 49, self.game.width - x0 - 56, 43) for i in range(len(ROWS))]

        def update(self):
            pass

        def draw(self):
            screen = self.game.screen
            f = self.game.assets.fonts
            accent = rpg.region_color("GALAR")
            rpg.page(screen, accent, "LEAGUE CARD MAKER" if self.edit else "LEAGUE CARD", f["button"])
            if self.preview is None:
                self.preview = render(self.game, self.draft if self.edit else card(self.story))
            rpg.gilded_frame(screen, (44, 84, CARD_W + 32, CARD_H + 32), accent)
            screen.blit(self.preview, (60, 100))
            side = pygame.Rect(520, 84, self.game.width - 552, 532)
            rpg.gilded_frame(screen, side, accent)
            if self.edit:
                for i, (r, (lab, key)) in enumerate(zip(self._row_rects(), ROWS)):
                    on = i == self.row
                    if key == "print":
                        rpg.plate(screen, r, lab, f["label"], accent, gem=True, active=on)
                        continue
                    rpg.inset(screen, r, fill=theme.mix(accent, rpg.LEATHER_DARK, 0.6) if on else rpg.LEATHER_DARK, line=rpg.GOLD if on else rpg.BRONZE)
                    rpg.ink_text(screen, lab, f["label"], r.x + 18, r.centery, color=rpg.INK if on else rpg.INK_DIM)
                    v, room = self._name(key), 300
                    mid = r.right - 32 - room // 2
                    rpg.gold_text(screen, v, f["label"] if f["label"].size(v)[0] < room - 40 else f["caption"], mid, r.centery, align="center",
                                  color=rpg.GOLD_LIGHT if on else rpg.INK)
                    for x, way in ((mid - room // 2, -1), (mid + room // 2, 1)):
                        pygame.draw.polygon(screen, rpg.GOLD if on else rpg.BRONZE, [(x + 9 * way, r.centery), (x - 5 * way, r.centery - 10), (x - 5 * way, r.centery + 10)])
            else:
                from src.world import galar_cup
                held = galar_cup.cards(self.game)
                rpg.gold_text(screen, "RARE LEAGUE CARDS: %d" % len(held), f["label"], side.x + 32, side.y + 40, color=rpg.GOLD_LIGHT)
                rpg.divider(screen, side.x + 28, side.y + 66, side.w - 56, gem=accent)
                for i, n in enumerate(held):
                    rpg.ink_text(screen, "%s's rare card" % n, f["label"], side.x + 40 + (i // 11) * 330, side.y + 100 + (i % 11) * 38)
                if not held:
                    rpg.wrapped(screen, "None yet - the Leaders hand theirs over after the title.", f["label"], side.x + 32, side.y + 104, side.w - 64,
                                step=32, color=rpg.INK_DIM)
            box = pygame.Rect(32, self.game.height - 92, self.game.width - 64, 76)
            rpg.text_box(screen, box, accent)
            rpg.ink_text(screen, self.message, f["label"], box.x + 30, box.centery)
            self.btn_back.draw(screen)

    return LeagueCardState


def card_state(game, back, edit=True):
    return _card_class()(game, back, edit)


# ------------------------------------------------------------------ map events
def rotomi_rows():
    from src.ui import theme
    from src.world import galar_dynamax   # (the Mystery Gift: a Dynamax Crystal a day once you're Champion - G12)
    gifts = galar_dynamax.gift_rows(theme.GAME.story_manager) if theme.GAME is not None else []
    return [("LEAGUE CARD MAKER", "card_make"), ("SEE YOUR LEAGUE CARD", "card_view")] + gifts


def rotomi_pick(state_, v):
    """The Rotomi's League Card rows (galar_jobs adds them to its menu). True if it was one of them."""
    if v == "card_make":
        state_.game.change_state(card_state(state_.game, state_, True))
        return True
    if v == "card_view":
        state_.game.change_state(card_state(state_.game, state_, False))
        return True
    if v == "mystery_gift":
        from src.world import galar_dynamax, galar_jobs
        galar_jobs._say(state_, galar_dynamax.gift(state_.game.story_manager))
        return True
    return False


def event(state_, ev, lines, show):
    from src.world import galar_jobs
    game = state_.game
    story = game.story_manager
    if ev.get("acrobatics"):
        if story.story_flags.get(ACRO_FLAG):
            return show(["Artist: Acrobatics! Light on your feet, light on the canvas. That's the trick."])
        if worn(story) != "fire":
            return show(list(lines or []) or ["Artist: The mushrooms' glow changes every hour. I'll never finish this painting!"])
        story.story_flags[ACRO_FLAG] = True
        story.add_item(ACRO_TM, 1)
        return show(["Artist: Ooh, those Fire colours! Kabu's lot, are you? I love that blazing red.",
                     "Artist: Here - this one's got the same spirit. Take it!",
                     "You received TM014 (Acrobatics)!"])
    if ev.get("fitting"):
        have = owned(story)
        hello = list(lines or []) or ["Clerk: Welcome! Want to use the fitting room?"]
        if not have:
            return show(hello + ["Clerk: Win a Gym's badge and its Leader sends you their uniform. Bring it by to change!"])
        rows = [(label(None).upper(), "none")] + [(label(t).upper(), t) for t in have]

        def chose(v):
            if v is None:
                return
            wear(story, None if v == "none" else v)
            out = ["You changed into your %s!" % label(worn(story))]
            if worn(story) and not has_uniform_look(game):
                out.append("(Your look has no uniform sheet yet: it shows on your League Card.)")
            galar_jobs._say(state_, out)
        galar_jobs._pick(state_, "FITTING ROOM", rows, chose, hello)
        return True
    return show(list(lines or []))

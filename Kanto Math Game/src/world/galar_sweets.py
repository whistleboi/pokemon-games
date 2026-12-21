"""Alcremie's sweets, its spin and the Battle Cafes (Sword/Shield; canon gap G8, 12-15 - Bulbapedia's "Sweet", "Milcery",
"Alcremie" and "Battle Cafe").

The seven Sweets: give one to Milcery from the Bag and spin (the spin scene, SpinState: hold LEFT to spin anticlockwise or
RIGHT clockwise, or the on-screen buttons; let go to strike a pose). Milcery evolves; the Sweet is used up. Its sweet
decides the decoration, the spin its cream (Bulbapedia's Milcery evolution data):
    day   (6:00-18:59): clockwise under 5 s Vanilla Cream, over 5 s Caramel Swirl; anticlockwise under 5 s Ruby Cream,
                        over 5 s Ruby Swirl
    night (19:00-5:59): clockwise under 5 s Matcha Cream, over 5 s Lemon Cream; anticlockwise under 5 s Salted Cream,
                        over 5 s Mint Cream
    evening (19:00-19:59), either way over 10 s: Rainbow Swirl
The 63 looks: FORM_MAP 8101-8162 in galar_area_data.json (8100 + cream * 7 + sweet; Vanilla Cream + Strawberry Sweet is
plain Alcremie, 869), each "plain" (named just Alcremie, as the games do), art from Everlasting X Devastating Y's sprites
(dev/builders/galar_alcremie.py).

The Battle Cafes (Motostoke, Hammerlocke, Wyndon - Yoshida's Coffee): the Cafe Master battles once a day (a loss can try
again), Double Battles but Motostoke's before the Water Badge; a win gives one prize at random from the cafe's list.
"""
import math
import random

import pygame

SWEETS = ["STRAWBERRY_SWEET", "BERRY_SWEET", "LOVE_SWEET", "STAR_SWEET", "CLOVER_SWEET", "FLOWER_SWEET", "RIBBON_SWEET"]
CREAMS = ["VANILLA_CREAM", "RUBY_CREAM", "MATCHA_CREAM", "MINT_CREAM", "LEMON_CREAM", "SALTED_CREAM", "RUBY_SWIRL",
          "CARAMEL_SWIRL", "RAINBOW_SWIRL"]
MILCERY, ALCREMIE, FORM_BASE = 868, 869, 8100


def form_id(cream, sweet):
    """Our id for a cream + sweet (869 for Vanilla Cream + Strawberry Sweet)."""
    n = CREAMS.index(cream) * 7 + SWEETS.index(sweet)
    return ALCREMIE if n == 0 else FORM_BASE + n


def form_name(cream, sweet):
    """The FORM_MAP form ("ruby_cream_berry"), "normal" for plain Alcremie."""
    if form_id(cream, sweet) == ALCREMIE:
        return "normal"
    return "%s_%s" % (cream.lower(), sweet.split("_")[0].lower())


def label(cream, sweet=None):
    out = cream.replace("_", " ").title()
    return out + (" with a %s" % sweet.replace("_", " ").title() if sweet else "")


def cream_for(hour, clockwise, seconds):
    """Bulbapedia's spin rule: the cream Milcery's spin gives at this hour."""
    if hour == 19 and seconds > 10:
        return "RAINBOW_SWIRL"
    day = 6 <= hour <= 18
    long = seconds > 5
    if day:
        if clockwise:
            return "CARAMEL_SWIRL" if long else "VANILLA_CREAM"
        return "RUBY_SWIRL" if long else "RUBY_CREAM"
    if clockwise:
        return "LEMON_CREAM" if long else "MATCHA_CREAM"
    return "MINT_CREAM" if long else "SALTED_CREAM"


def is_milcery(p):
    return p is not None and MILCERY in (int(getattr(p, "id", 0) or 0), int(getattr(p, "meta_id", 0) or 0))


def evolve_to(game, sweet, clockwise, seconds, hour=None):
    """(target id, form name, cream) for a finished spin."""
    if hour is None:
        from src.world import game_clock
        hour = game_clock.now().hour
    cream = cream_for(hour, clockwise, seconds)
    return ALCREMIE, form_name(cream, sweet), cream


def _spin_class():
    from src.states.base import GameState
    from src.ui import rpg, spot_stage
    from src.ui.change_show import trimmed
    ACCENT = (222, 120, 160)

    class _Spin(GameState):
        TURN = ((0, 1), (-1, 0), (0, -1), (1, 0))   # (facing down, left, up, right: anticlockwise as seen from above)

        def __init__(self, game, pokemon, slot, sweet, return_state):
            super().__init__(game)
            self.pokemon, self.slot, self.sweet, self.return_state = pokemon, slot, sweet, return_state
            self.dir = None          # "cw" / "ccw" while spinning
            self.started = None      # ms
            self.seconds = 0.0
            self.done = False
            self.facing = 0
            chain, s = [], return_state   # (the map you opened the Bag on: its own sprite of you, turning)
            for _ in range(4):
                if s is None:
                    break
                chain.append(s)
                s = getattr(s, "previous_state", None) or getattr(s, "return_state", None)
            self.walker = next((s for s in chain + list(game.states.values()) if hasattr(s, "_player_img")
                                and getattr(s, "run", None) is not None or isinstance(getattr(s, "people", None), dict)
                                and hasattr(s, "_player_img")), None)
            f = game.assets.fonts
            w, h = game.width, game.height
            self.btn_ccw = rpg.RpgButton((w // 2 - 330, h - 92, 300, 66), "SPIN LEFT", f["button"], lambda: None, accent=ACCENT)
            self.btn_cw = rpg.RpgButton((w // 2 + 30, h - 92, 300, 66), "SPIN RIGHT", f["button"], lambda: None, accent=ACCENT)
            self.btn_back = rpg.back_button(game, self.cancel)
            self.place = spot_stage.Still(game, "GALAR")   # (out in Galar, in 3D)

        # --------------------------------------------------------------- input
        def _begin(self, d):
            if self.dir is None and not self.done:
                self.dir, self.started = d, pygame.time.get_ticks()

        def _end(self):
            if self.dir is None or self.done:
                return
            self.seconds = (pygame.time.get_ticks() - self.started) / 1000.0
            self.finish(self.dir == "cw", self.seconds)

        def handle_events(self, events):
            for e in events:
                if e.type == pygame.KEYDOWN and e.key in (pygame.K_LEFT, pygame.K_a):
                    self._begin("ccw")
                elif e.type == pygame.KEYDOWN and e.key in (pygame.K_RIGHT, pygame.K_d):
                    self._begin("cw")
                elif e.type == pygame.KEYUP and e.key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
                    self._end()
                elif e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE and self.dir is None:
                    self.cancel()
                elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    if self.btn_ccw.rect.collidepoint(e.pos):
                        self._begin("ccw")
                    elif self.btn_cw.rect.collidepoint(e.pos):
                        self._begin("cw")
                    elif self.btn_back.rect.collidepoint(e.pos) and self.dir is None:
                        self.cancel()
                elif e.type == pygame.MOUSEBUTTONUP and e.button == 1:
                    self._end()

        def loading(self):
            return self.place.spot is not None

        def cancel(self):
            self.place.release()
            self.game.change_state(self.return_state)

        def finish(self, clockwise, seconds, hour=None):
            """The pose: the Sweet is used and Milcery evolves (EvolutionState)."""
            from src.states.systems.evolution_scene import EvolutionState
            self.done = True
            self.place.release()
            story = self.game.story_manager
            tid, form, cream = evolve_to(self.game, self.sweet, clockwise, seconds, hour)
            story.inventory[self.sweet] = max(0, story.inventory.get(self.sweet, 0) - 1)
            from src.world import feats as _feats
            _feats.note(story, "evo_items")
            self.result = (tid, form, cream)
            self.game.change_state(EvolutionState(self.game, self.pokemon, tid, self.slot, next_form=form,
                                                  return_state=self.return_state))

        # --------------------------------------------------------------- frame
        def update(self):
            if self.dir is not None and not self.done:
                self.seconds = (pygame.time.get_ticks() - self.started) / 1000.0
                step = int(self.seconds * 8)   # (eight quarter-turns a second)
                self.facing = (step if self.dir == "ccw" else -step) % 4

        def draw(self):
            screen = self.game.screen
            f = self.game.assets.fonts
            w, h = self.game.width, self.game.height
            rpg.page(screen, ACCENT, "STRIKE A POSE!", f["button"])
            card = pygame.Rect(w // 2 - 480, 88, 960, 420)
            rpg.gilded_frame(screen, card, ACCENT)
            stage = card.inflate(-24, -24)
            pic = self.place.picture(stage.size)
            if pic is not None:
                screen.blit(pic, stage)
            else:
                rpg.stage(screen, stage, ACCENT)
            pygame.draw.rect(screen, rpg.GOLD_DARK, stage, 2)
            floor = stage.bottom - 70
            for x in ([card.centerx - 170] if self.walker is not None else []) + [card.centerx + 170]:
                shade = pygame.Surface((170, 30), pygame.SRCALPHA)
                pygame.draw.ellipse(shade, (0, 0, 0, 90), shade.get_rect())
                screen.blit(shade, shade.get_rect(center=(x, floor - 4)))
            me = None
            if self.walker is not None:
                keep = (getattr(self.walker, "facing", None), getattr(self.walker, "anim", None))
                try:
                    self.walker.facing = self.TURN[self.facing]
                    self.walker.anim = 0
                    me = self.walker._player_img()
                except Exception:
                    me = None
                finally:
                    self.walker.facing, self.walker.anim = keep
            if me is not None:
                me = trimmed(me)
                k = max(3, 210 // me.get_height())
                me = pygame.transform.scale(me, (me.get_width() * k, me.get_height() * k))
                screen.blit(me, me.get_rect(midbottom=(card.centerx - 170, floor)))
            img = getattr(self.pokemon, "image", None)
            if img is not None:
                img = trimmed(img)
                k = 190 / max(img.get_size())
                img = pygame.transform.scale(img, (int(img.get_width() * k), int(img.get_height() * k)))
                if self.dir is not None:   # (whirling round: seen from the side, it narrows and turns)
                    turn = math.cos(self.seconds * 2 * math.pi * 1.5)
                    img = pygame.transform.scale(img, (max(6, int(img.get_width() * abs(turn))), img.get_height()))
                    if turn < 0:
                        img = pygame.transform.flip(img, True, False)
                    for n in range(6):
                        a = self.seconds * (7 if self.dir == "cw" else -7) + n * math.pi / 3
                        rpg.sparkle(screen, int(card.centerx + 170 + math.cos(a) * 130), int(floor - 90 + math.sin(a) * 44), 8)
                screen.blit(img, img.get_rect(midbottom=(card.centerx + 170, floor)))
            name = self.sweet.replace("_", " ").title()
            top = ("Spinning... %.1f s - let go to strike a pose!" % self.seconds if self.dir else
                   "%s is holding the %s. Hold a direction to spin!" % (self.pokemon.display_name, name))
            rpg.text_box(screen, (w // 2 - 480, 524, 960, 84), ACCENT)
            rpg.ink_text(screen, top, f["label"], w // 2, 566, align="center")
            for b in (self.btn_ccw, self.btn_cw, self.btn_back):
                b.active = b is (self.btn_cw if self.dir == "cw" else self.btn_ccw if self.dir else None)
                b.draw(screen)

    return _Spin


def spin_state(game, pokemon, slot, sweet, return_state):
    return _spin_class()(game, pokemon, slot, sweet, return_state)


# ------------------------------------------------------------------ the Battle Cafes
PRIZES_ALL = ["RARE_CANDY", "BERRY_JUICE", "MOOMOO_MILK", "SWEET_HEART", "PEWTER_CRUNCHIES", "RAGE_CANDY_BAR", "LAVA_COOKIE",
              "OLD_GATEAU", "CASTELIACONE", "LUMIOSE_GALETTE", "SHALOUR_SABLE", "BIG_MALASADA", "SACHET", "WHIPPED_DREAM",
              "STRAWBERRY_SWEET", "LOVE_SWEET", "BERRY_SWEET", "CLOVER_SWEET", "FLOWER_SWEET"]
CAFE_CANDY = {"motostoke": ["EXP_CANDY_XS", "EXP_CANDY_S"], "hammerlocke": ["EXP_CANDY_S", "EXP_CANDY_M"],
              "wyndon": ["EXP_CANDY_M", "EXP_CANDY_L"]}
_DIALOGUE = {"intro": ["Cafe Master: Welcome to the Battle Cafe! A battle with a sweet reward - shall we?"],
             "player_won": ["Cafe Master: Splendid! Please accept a little something from the kitchen."],
             "player_lost": ["Cafe Master: Come back and try again whenever you like."]}
# Bulbapedia's Cafe Masters: (name, team, levels, movesets by slot, double)
CAFES = {
    "motostoke": [("Dwight", [415], [10], [["SWEET-SCENT", "GUST", "STRUGGLE-BUG", "BUG-BITE"]], False, ["not:has_water_badge"]),
                  ("Dwight", [684, 868], [24, 24], [["COTTON-SPORE", "FAIRY-WIND", "ROUND", "PLAY-NICE"],
                                                    ["ATTRACT", "SWEET-KISS", "SWEET-SCENT", "DRAINING-KISS"]], True,
                   ["has_water_badge"])],
    "hammerlocke": [("Bernard", [685, 8107], [37, 37], [["PLAY-ROUGH", "ROUND", "HELPING-HAND", "ENERGY-BALL"],
                                                        ["DAZZLING-GLEAM", "ROUND", "ATTRACT", "MAGICAL-LEAF"]], True, [])],
    "wyndon": [("Richard", [685, 8149], [47, 47], [["DAZZLING-GLEAM", "FLAMETHROWER", "HELPING-HAND", "THUNDERBOLT"],
                                                   ["DAZZLING-GLEAM", "RECOVER", "PSYCHIC", "MAGICAL-LEAF"]], True, [])],
}
PRIZE_MONEY = {"motostoke": (800, 1920), "hammerlocke": (4440,), "wyndon": (7520,)}


def flag(cafe):
    return "gl_cafe_" + cafe


def _met(story, cond):
    ok = True
    for c in cond:
        neg = c.startswith("not:")
        k = c[4:] if neg else c
        got = story.special_condition(k)
        v = bool(got) if got is not None else bool(story.check_requirements(k))   # (has_water_badge, a flag)
        ok = ok and (v != neg)
    return ok


def entry(story, cafe):
    return next((r for r in CAFES[cafe] if _met(story, r[5])), CAFES[cafe][-1])


def prize(cafe, rng=None):
    rng = rng or random
    return rng.choice(PRIZES_ALL + CAFE_CANDY.get(cafe, []))


def battle_info(story, cafe):
    name, team, levels, moves, double, _c = entry(story, cafe)
    info = {"name": "Cafe Master " + name, "class": "CAFE_MASTER", "sprite": "exdy_waiter.png", "team": list(team),
            "levels": list(levels), "team_moves": [list(m) for m in moves], "dialogue": _DIALOGUE, "rewards": {"balls": 0}}
    if double:
        info["battle_options"] = {"double": True}
    return info


def battle(game, cafe):
    from src.states.overworld.common import _start_event_battle
    story = game.story_manager
    info = battle_info(story, cafe)
    intro = _start_event_battle(game, story.current_area_key, dict(info, _intro_lines=_DIALOGUE["intro"]), None)
    b = getattr(intro, "next_state", None) or intro
    b.facility = {"world": "galar_sweets", "cafe": cafe}
    game.change_state(intro)


def after_battle(game, facility, won):
    """(battle.py, a facility battle's end) a win: today's prize, and the cafe's done for the day; a loss: try again."""
    from src.world import frontier
    story = game.story_manager
    frontier.heal(game)
    cafe = facility.get("cafe", "motostoke")
    if not won:
        return ["Cafe Master: Come back and try again whenever you like."]
    import datetime
    story.story_flags[flag(cafe)] = datetime.date.today().isoformat()
    got = prize(cafe)
    story.inventory[got] = story.inventory.get(got, 0) + 1
    from src.pokemon import forms
    return ["Cafe Master: A sweet reward for a sweet victory!", "You received a %s!" % forms.item_label(got)]


def done_today(story, cafe):
    import datetime
    return story.story_flags.get(flag(cafe)) == datetime.date.today().isoformat()


def event(state_, ev, lines, show):
    """{"world": "galar_sweets", "cafe": "motostoke" | "hammerlocke" | "wyndon"}: the Cafe Master's counter."""
    game = state_.game
    story = game.story_manager
    cafe = ev.get("cafe", "motostoke")
    if done_today(story, cafe):
        return show(["Cafe Master: That's today's battle done, I'm afraid. Do come back tomorrow!"])
    from src.states.overworld.common import _say_then
    _say_then(state_, ["Cafe Master: Welcome to the Battle Cafe! Win a battle and you'll go home with a sweet treat."],
              lambda: battle(game, cafe))
    return True

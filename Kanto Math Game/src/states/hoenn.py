# [REF-0077: Hoenn version choice]
"""Choose Omega Ruby (Team Magma, Groudon) or Alpha Sapphire (Team Aqua, Kyogre), and Wally's Ralts catch."""
import math

import pygame

from src.states.poffin import _MenuState
from src.ui import rpg, spot_stage
from src.ui.change_show import trimmed
from src.ui.story_page import StoryPage
from src.utils import Utils
from src.world import hoenn


class HoennVersionState(_MenuState):
    def __init__(self, game, next_state_factory):
        super().__init__(game, None)
        self.next_state_factory = next_state_factory
        cards = []
        for key, v in hoenn.VERSIONS.items():
            img = game.assets.get_pokemon_image(v["legend_id"], "primal", False, placeholder=False)
            cards.append({"accent": v["color"], "title": v["title"], "caption": f"{v['team']}  -  {v['legend']}",
                          "img": img or game.assets.get_pokemon_image(v["legend_id"], "normal", False), "place": spot_stage.STORY.get(key)})
        self.page = StoryPage(game, "HOENN", "CHOOSE YOUR STORY", cards)

    def loading(self):
        return self.page.loading()

    def start(self):
        self.game.ui_manager.add_element(self.dialogue_box)
        self.say(["Welcome to Hoenn!",
                  "Two teams want to reshape the world with the ancient Pokemon Groudon and Kyogre.",
                  "Which story will you play?"], self.show_choices)

    def show_choices(self):
        self.dialogue_box.set_visibility(False)
        self.set_buttons(self.page.buttons([(v["title"], (lambda k=key: self.choose(k))) for key, v in hoenn.VERSIONS.items()]))

    def choose(self, key):
        story = self.game.story_manager
        story.story_flags["hoenn_version"] = key
        hoenn.apply_version(self.game)
        v = hoenn.VERSIONS[key]
        self.say([f"You chose {v['title']}!",
                  f"{v['team']} and its leader {v['leader']} want to awaken {v['legend']} to {v['goal']}.",
                  "Good luck on your journey!"], self.finish)

    def finish(self):
        self.set_buttons([])
        self.page.release()
        self.game.change_state(self.next_state_factory())

    def draw(self):
        screen = self.game.screen
        self.page.draw(screen)
        if not self.dialogue_box.visible:
            Utils.draw_textbox(screen, *self.box_rect)
        self.game.ui_manager.draw(screen)


class WallyCatchState(_MenuState):
    """Wally catches his first Pokemon on Route 102 with Norman's Zigzagoon (a scene that plays
    itself, like the games' catching tutorial): Wally's back sprite stands on the player's side,
    a wild Ralts appears, Zigzagoon tackles it, Wally throws a Poke Ball and it's caught.
    Tapping speeds it up; done() runs at the end."""

    RALTS = 280
    WAIT = 70  # frames each finished line stays up before the scene moves on

    def __init__(self, game, done):
        super().__init__(game, None)
        self.done = done
        top = self.box_rect.top
        bg = game.assets.get_random_battle_background("grass", "HOENN_ROUTE_102")
        self.bg = pygame.transform.scale(bg, (game.width, top)) if bg else None
        wally = game.assets.get_trainer_image("wally_back.png")
        h = int(top * 0.6)
        self.wally = (pygame.transform.scale(wally, (int(wally.get_width() * h / wally.get_height()), h))
                      if wally else None)
        from src.pokemon.data import Pokemon
        self.ralts = trimmed(Pokemon(game.loader.fetch_specific(self.RALTS), game.assets, size_mult=3.125).image)
        self.spot = None   # (Route 102's own grass in 3D, Omega Ruby's: src/ui/spot_stage.py FIELD)
        spec = spot_stage.FIELD["HOENN_ROUTE_102"]
        if spot_stage.usable(game, spec):
            try:
                self.spot = spot_stage.Spot(game, spec)
                self.ralts_pos = (int(game.width * 0.68), int(game.height * 0.52))
            except Exception as e:
                print(f"Route 102: {e}")
        self.ball = pygame.transform.scale(game.assets.ball_imgs[0], (40, 40))
        self.ralts_pos = (int(game.width * 0.73), int(game.height * 0.39))  # where battles put a foe
        self.hand_pos = (int(game.width * 0.3), top - h + 40)
        self.hp, self.hp_to = 1.0, 1.0
        self.ralts_shown, self.ball_t = True, None
        self.step, self.wait, self.frame = -1, 0, 0
        self.steps = [
            ("A wild RALTS appeared!", None),
            ("WALLY: I-I'll do my best... Zigzagoon, please help me!", None),
            ("ZIGZAGOON used TACKLE!", self._tackle),
            ("WALLY threw a POKE BALL!", self._throw),
            ("...", None),
            ("Gotcha! RALTS was caught!", None),
            ("WALLY: I did it... I really caught a Pokemon!", None),
        ]

    def start(self):
        self.game.ui_manager.add_element(self.dialogue_box)
        self.next_step()

    def next_step(self):
        self.step += 1
        if self.step >= len(self.steps):
            if self.dialogue_box in self.game.ui_manager.elements:
                self.game.ui_manager.elements.remove(self.dialogue_box)
            if self.spot is not None:
                self.spot.release()
            self.done()
            return
        text, action = self.steps[self.step]
        if action:
            action()
        self.wait = 0
        self.dialogue_box.reset([text])
        self.dialogue_box.callback = self.next_step
        self.dialogue_box.set_visibility(True)

    def _tackle(self):
        self.hp_to = 0.3

    def _throw(self):
        self.ball_t = 0.0

    def handle_events(self, events):
        pass

    def update(self):
        if self.spot is not None and not self.spot.ready:
            self.spot.step(0.03)
        super().update()
        self.frame += 1
        if self.hp > self.hp_to:
            self.hp = max(self.hp_to, self.hp - 0.02)
        if self.ball_t is not None and self.ball_t < 1.0:
            self.ball_t = min(1.0, self.ball_t + 1 / 40)
            if self.ball_t >= 1.0:
                self.ralts_shown = False
        box = self.dialogue_box
        if box.is_waiting_for_click and not box.is_finished:
            self.wait += 1
            if self.wait >= self.WAIT:
                self.wait = 0
                box.advance()

    def _ball_pos(self):
        (x0, y0), (x1, y1) = self.hand_pos, self.ralts_pos
        t = self.ball_t or 0.0
        return (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t - math.sin(t * math.pi) * 160)

    def draw(self):
        screen = self.game.screen
        top = self.box_rect.top
        live = self.spot is not None and self.spot.ready
        if live:
            wild = self.spot.point(1.6, 1.2)
            t = 0.0 if self.ball_t is None else self.ball_t
            screen.blit(self.spot.draw((self.game.width, self.game.height), near=1.0 - 0.06 * t, aim=(0.4, -0.7),
                                       shadows=[wild] if self.ralts_shown else []), (0, 0))
            self.ralts_pos = self.spot.on_screen(wild) or self.ralts_pos
        elif self.bg:
            screen.blit(self.bg, (0, 0))
        else:
            screen.fill((120, 190, 110))
        if self.ralts and self.ralts_shown:
            img = self.ralts
            if live:   # (its feet on the grass)
                h = 150
                img = pygame.transform.scale(img, (img.get_width() * h // img.get_height(), h))
            screen.blit(img, img.get_rect(midbottom=self.ralts_pos) if live else img.get_rect(center=self.ralts_pos))
        if self.wally:
            screen.blit(self.wally, self.wally.get_rect(midbottom=(int(self.game.width * 0.25), top)))
        # The wild Ralts's HP bar.
        fonts = self.game.assets.fonts
        panel = pygame.Rect(26, 26, 420, 96)  # the battle screen's info box
        rpg.text_box(screen, panel, rpg.region_color("HOENN"))
        rpg.ink_text(screen, "RALTS", fonts["s_med"], panel.x + 26, panel.y + 34)
        rpg.gold_text(screen, "Lv5", fonts["label"], panel.right - 26, panel.y + 34, align="right", color=rpg.GOLD_LIGHT)
        rpg.meter(screen, (panel.x + 28, panel.y + 62, panel.w - 56, 14), self.hp,
                  (96, 214, 120) if self.hp > 0.5 else (240, 196, 70) if self.hp > 0.2 else (226, 80, 66))
        if self.ball_t is not None:
            x, y = self._ball_pos()
            angle = 0
            if self.ball_t >= 1.0 and self.step == 4:  # three wobbles, then still
                angle = math.sin(self.frame * 0.25) * 25
            img = pygame.transform.rotate(self.ball, angle)
            screen.blit(img, img.get_rect(center=(int(x), int(y) + (50 if self.ball_t >= 1.0 else 0))))
        if not self.dialogue_box.visible:
            Utils.draw_textbox(screen, *self.box_rect)
        self.game.ui_manager.draw(screen)

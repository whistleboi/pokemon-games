# [REF-0074: Weather Dial]
"""
The Weather Dial (from Hoenn's Weather Institute, after Rayquaza calms the skies).
Used from the Bag on an outdoor route, once per day: a weather rock is used up to set that
route's weather until midnight, or the skies can be cleared for free. The season can't be changed.
"""
from src.states.poffin import _MenuState, _button_row
from src.utils import Utils
from src.config import WHITE, GOLD, RED
from src.world import seasons
import math
import pygame
from src.ui import rpg, theme

ROCK_COLORS = {"DAMP_ROCK": (50, 90, 200), "HEAT_ROCK": (210, 90, 40),
               "SMOOTH_ROCK": (170, 130, 70), "ICY_ROCK": (90, 170, 220)}
SET_TEXT = {
    "RAIN": "Dark clouds gather and rain begins to fall!",
    "SUN": "The clouds part and the sunlight turns harsh!",
    "SAND": "The wind picks up and a sandstorm sweeps in!",
    "SNOW": "The air turns cold and snow begins to fall!",
    None: "The weather calms and the skies clear.",
}


class WeatherDialState(_MenuState):
    def __init__(self, game, previous_state):
        super().__init__(game, previous_state)
        self.area_key = self.story.current_area_key
        area = self.story.get_current_area_data()
        self.area_name = area.get("route_name") or self.area_key.replace("_", " ").title()
        self.backdrop = game.screen.copy()   # (the route you're standing on, behind the dial - batch 15)

    def start(self):
        self.game.ui_manager.add_element(self.dialogue_box)
        if not seasons.can_change_weather(self.game, self.area_key):
            self.say(["The WEATHER DIAL only works outdoors on routes",
                      "in regions that have weather."], self.back)
            return
        if seasons.dial_used_today(self.game):
            self.say(["The WEATHER DIAL is still recharging.",
                      "It can only be used once a day. Try again tomorrow!"], self.back)
            return
        now = seasons.weather_name(seasons.area_weather(self.game, self.area_key))
        self.say([f"{seasons.season_name()} on {self.area_name}. Today's weather: {now}.",
                  "Set a weather rock in the dial to change it until midnight (once a day).",
                  "The dial can't change the season, though!"], self.show_choices)

    def show_choices(self):
        self.dialogue_box.set_visibility(False)
        inv = self.story.inventory
        specs = []
        for rock, weather in seasons.ROCK_WEATHER.items():
            qty = inv.get(rock, 0)
            if qty > 0:
                specs.append((f"{seasons.weather_name(weather)} x{qty}",
                              (lambda r=rock: self.use_rock(r)), ROCK_COLORS[rock], self.icon(rock)))
        specs.append(("CLEAR SKIES", (lambda: self.apply(None, None)), (90, 160, 90), None))
        buttons = _button_row(self.game, specs, 336, width=280, height=64, per_row=3)
        buttons += _button_row(self.game, [("BACK", self.back, RED, None)], self.box_rect.top + 45, width=220)
        self.set_buttons(buttons)

    def use_rock(self, rock):
        self.story.inventory[rock] -= 1
        self.apply(seasons.ROCK_WEATHER[rock], rock)

    def apply(self, weather, rock):
        seasons.set_weather(self.game, self.area_key, weather)
        lines = []
        if rock:
            lines.append(f"You set the {rock.replace('_', ' ').title()} in the WEATHER DIAL...")
            lines.append("It crumbled to dust!")
        lines += [SET_TEXT[weather], f"It will stay this way on {self.area_name} until midnight."]
        self.say(lines, self.back)

    def back(self):
        self.set_buttons([])
        self.game.change_state(self.previous_state)

    def draw(self):
        """The route behind, dimmed; a gilded dial with the season and today's weather; the rocks under it (batch 15)."""
        screen = self.game.screen
        f = self.game.assets.fonts
        w = self.game.width
        season = seasons.current_season()
        now = seasons.area_weather(self.game, self.area_key)
        accent = seasons.SEASON_COLORS[season]
        screen.blit(self.backdrop, (0, 0))
        dim = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        dim.fill((8, 6, 10, 150))
        screen.blit(dim, (0, 0))
        rpg.ribbon(screen, w // 2, 14, "WEATHER DIAL", f["button"], accent, min_w=380)
        panel = pygame.Rect(w // 2 - 440, 86, 880, self.box_rect.top - 102)
        rpg.gilded_frame(screen, panel, accent, radius=14)
        dial = (panel.x + 130, panel.y + 118)   # (the dial: four weathers round its rim, the needle on today's)
        pygame.draw.circle(screen, rpg.LEATHER_DARK, dial, 92)
        pygame.draw.circle(screen, rpg.GOLD_DARK, dial, 92, 6)
        pygame.draw.circle(screen, rpg.GOLD, dial, 88, 2)
        marks = [("RAIN", (50, 90, 200)), ("SUN", (210, 90, 40)), ("SAND", (170, 130, 70)), ("SNOW", (90, 170, 220))]
        pointing = None
        for k, (wx, col) in enumerate(marks):
            ang = -math.pi / 2 + k * math.pi / 2
            at = (int(dial[0] + 62 * math.cos(ang)), int(dial[1] + 62 * math.sin(ang)))
            on = now == wx
            pygame.draw.circle(screen, theme.mix(col, rpg.LEATHER_DARK, 0.1 if on else 0.55), at, 17)
            pygame.draw.circle(screen, rpg.GOLD_LIGHT if on else rpg.BRONZE, at, 17, 2)
            rpg.ink_text(screen, wx[:2], f["caption"], at[0], at[1], align="center", color=rpg.INK if on else rpg.INK_DIM)
            if on:
                pointing = ang
        if pointing is not None:
            tip = (dial[0] + 40 * math.cos(pointing), dial[1] + 40 * math.sin(pointing))
            pygame.draw.line(screen, rpg.GOLD_LIGHT, dial, tip, 5)
        pygame.draw.circle(screen, rpg.GOLD, dial, 10)
        x = panel.x + 260
        rpg.gold_text(screen, self.area_name, f["s_med"], x, panel.y + 52, color=rpg.GOLD_LIGHT)
        rpg.divider(screen, x, panel.y + 80, panel.right - 40 - x, gem=accent)
        rpg.ink_text(screen, f"Season: {seasons.season_name(season)}", f["label"], x, panel.y + 116, color=accent)
        rpg.ink_text(screen, f"Today: {seasons.weather_name(now)}", f["label"], x, panel.y + 156)
        rpg.ink_text(screen, "A rock sets the weather here till midnight.", f["caption"], x, panel.y + 196, color=rpg.INK_DIM)
        if self.buttons:
            rpg.divider(screen, panel.x + 40, panel.y + 236, panel.w - 80, gem=accent)
        if not self.dialogue_box.visible:
            rpg.text_box(screen, self.box_rect, accent)
        self.game.ui_manager.draw(screen)

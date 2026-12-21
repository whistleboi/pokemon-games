"""Poke-Math Infinite: the endless math mode."""

import pygame
from src.states.base import GameState
from src.ui import arcade, rpg, theme
from src.pokemon.data import Pokemon
import random


class PokeMathInfiniteState(GameState):
    def __init__(self, game, previous_state):
        super().__init__(game)
        self.previous_state = previous_state
        self.score, self.balls = 0, 5
        self.pool = [i for i in range(1, 151)]
        self.p_data = [None] * 3
        self.problem_str, self.correct_ans, self.options = "", "", []
        self.answer_btn_rects = [pygame.Rect(0, 0, 0, 0) for _ in range(3)]
        self.ball_active = False
        self.ball_pos, self.ball_target = [0, 0], [0, 0]
        self.pause_timer, self.caught_idx = 0, -1
        self.ball_img = game.assets.ball_imgs[0]
        self.sprite_y = 340
        self.base_level = game.story_manager.get_math_level()
        self.generate_round()

    def generate_round(self):
        self.p_data = [Pokemon(self.game.loader.fetch_specific(random.choice(self.pool)), self.game.assets, size_mult=3.125) for _ in range(3)]
        # Starts at the player's level and climbs one level every 10 points
        engine = self.game.math
        level = engine.clamp_level(min(engine.max_level, self.base_level + self.score // 10))
        self.problem_str, self.correct_ans, self.options = engine.generate(level, num_options=3)

    def get_cx(self, i): return (i * self.game.width // 3) + (self.game.width // 6)

    def get_btn_rect(self, i):
        return pygame.Rect(self.get_cx(i) - 120, 510, 240, 92)

    def nav_rects(self):
        return [self.get_btn_rect(i) for i in range(3)] if not self.ball_active and self.pause_timer == 0 else []

    def start(self):
        self.game.ui_manager.elements.clear()

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and not self.ball_active and self.pause_timer == 0:
                for i in range(3):
                    if self.get_btn_rect(i).collidepoint(event.pos):
                        self.process_answer(i)
                        return

    def process_answer(self, idx):
        self.balls -= 1
        is_correct = self.options[idx] == self.correct_ans
        self.ball_active = True
        self.ball_pos, self.ball_target = [self.game.width // 2, self.game.height], [self.get_cx(idx), self.sprite_y]
        self.caught_idx = idx
        if is_correct:
            self.score += 1
            if self.score % 10 == 0:
                self.balls += 1

    def update(self):
        if self.ball_active:
            self.ball_pos[0] += (self.ball_target[0] - self.ball_pos[0]) * 0.25
            self.ball_pos[1] += (self.ball_target[1] - self.ball_pos[1]) * 0.25
            if abs(self.ball_pos[1] - self.ball_target[1]) < 10:
                self.ball_active = False
                self.pause_timer = 30
        if self.pause_timer > 0:
            self.pause_timer -= 1
            if self.pause_timer == 0:
                if self.balls <= 0:
                    self.previous_state.handle_infinite_result(self.score)
                    self.game.change_state(self.previous_state)
                else:
                    self.generate_round()

    def draw(self):
        screen, f, accent = self.game.screen, self.game.assets.fonts, (56, 112, 176)
        rpg.leather_background(screen, accent)
        for x, word, value in ((16, "SCORE", str(self.score)), (self.game.width - 176, "BALLS", str(self.balls))):
            arcade.side_bar(screen, pygame.Rect(x, 14, 160, 92), word, value, f)
        asking = not self.ball_active and self.pause_timer == 0
        mouse = pygame.mouse.get_pos()
        for i, p in enumerate(self.p_data):
            pen = pygame.Rect(self.get_cx(i) - 190, 146, 380, 480)
            rpg.gilded_frame(screen, pen, accent)
            rpg.stage(screen, pygame.Rect(pen.x + 22, pen.y + 22, pen.w - 44, 320), accent)
            if p and p.image and not (self.pause_timer > 0 and i == self.caught_idx):
                screen.blit(p.image, p.image.get_rect(center=(self.get_cx(i), self.sprite_y - 14)))
            rect = self.get_btn_rect(i)
            arcade.tile(screen, rect, accent, on=asking and rect.collidepoint(mouse))
            if asking:
                theme.answer_text(screen, str(self.options[i]), f["num"], rect.centerx, rect.centery)
        right = self.caught_idx >= 0 and self.options[self.caught_idx] == self.correct_ans
        said = "Go, Poké Ball!" if self.ball_active else "Right! It's yours!" if right else "That one wasn't it..."
        card = pygame.Rect(0, 0, max(420, f["big"].size(self.problem_str)[0] + 120), 100)
        card.center = (self.game.width // 2, 72)
        rpg.gilded_frame(screen, card, accent, radius=14)
        if asking:
            theme.math_text(screen, self.problem_str, f["big"], card.centerx, card.centery)
        else:
            rpg.ink_text(screen, said, f["button"], card.centerx, card.centery, align="center")
        arcade.message(screen, "Tap the right answer to throw a ball at that Pokémon. Ten right earns another ball!", f, accent)
        if self.ball_active:
            screen.blit(self.ball_img, (self.ball_pos[0] - 42, self.ball_pos[1] - 42))

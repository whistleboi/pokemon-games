"""The Game Over screen."""

import pygame
import sys
from src.states.base import GameState
from src.ui import rpg


# [REF-0039: Game Over State]
class GameOverState(GameState):
    def __init__(self, game):
        super().__init__(game)
        f, x, w = game.assets.fonts["button"], game.width // 2 - 210, 420
        self.behind = game.screen.copy()
        self.btn_retry = rpg.RpgButton((x, 420, w, 72), "RETRY", f, self.retry_game, accent=(92, 170, 104))
        self.btn_reset = rpg.RpgButton((x, 508, w, 72), "RESET STREAK", f, self.reset_streak, accent=(214, 150, 60))
        self.btn_exit = rpg.RpgButton((x, 596, w, 72), "EXIT GAME", f, self.exit_game, accent=(196, 70, 62))

    def start(self):
        self.game.ui_manager.add_element(self.btn_retry)
        self.game.ui_manager.add_element(self.btn_reset)
        self.game.ui_manager.add_element(self.btn_exit)

    def handle_events(self, events):
        pass

    def retry_game(self):
        if self.game.assets.heal_sfx:
            self.game.assets.heal_sfx.play()
        self.game.story_manager.load_last_checkpoint(self.game)

    def reset_streak(self):
        if self.game.assets.heal_sfx:
            self.game.assets.heal_sfx.play()
        self.game.data.set_high_score(0)
        self.game.data.save()
        from src.states.overworld import PlayState
        self.game.change_state(PlayState(self.game))

    def exit_game(self):
        pygame.quit()
        sys.exit()

    def update(self):
        pass

    def draw(self):
        screen = self.game.screen
        f = self.game.assets.fonts
        w, h = self.game.width, self.game.height
        screen.blit(self.behind, (0, 0))   # (where it happened, gone dark)
        veil = pygame.Surface((w, h), pygame.SRCALPHA)
        veil.fill((14, 4, 6, 200))
        screen.blit(veil, (0, 0))
        accent = (176, 52, 52)
        box = pygame.Rect(w // 2 - 330, 76, 660, 622)
        rpg.gilded_frame(screen, box, accent, radius=14)
        rpg.ribbon(screen, w // 2, 48, "GAME OVER", f["button"], accent, min_w=440)
        stage = pygame.Rect(box.x + 40, 126, box.w - 80, 268)
        rpg.stage(screen, stage, accent)
        img = self.game.assets.go_img
        if img:
            k = min(1.0, (stage.h - 24) / img.get_height(), (stage.w - 24) / img.get_width())
            pic = pygame.transform.smoothscale(img, (int(img.get_width() * k), int(img.get_height() * k))) if k < 1 else img
            screen.blit(pic, pic.get_rect(center=stage.center))
        else:   # (your team, worn out)
            from src.ui.change_show import trimmed
            team = [trimmed(p.image) for p in self.game.story_manager.player_team if p and getattr(p, "image", None) is not None][:6]
            for i, pic in enumerate(team):
                k = 130 / max(pic.get_size())
                pic = pygame.transform.scale(pic, (int(pic.get_width() * k), int(pic.get_height() * k)))
                pic.fill((120, 104, 116, 255), special_flags=pygame.BLEND_RGBA_MULT)
                screen.blit(pic, pic.get_rect(midbottom=(stage.centerx + int((i - (len(team) - 1) / 2) * 92), stage.bottom - 50 - (i % 2) * 44)))
        self.game.ui_manager.draw(screen)

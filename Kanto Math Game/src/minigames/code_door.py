"""The Code Door (the Decolore Islands' deserted island, D6 12-21; the anime's BW135): a stone door cut in nine squares, each turned
the wrong way. Turn them until the door shows the same picture as the joined chart. No clock, and no way to lose. The picture is the
island itself, seen from above: its own 3D scene, rendered and aged (kanto_handoff/decolore_map_tools/door_art.py); so is the cliff
behind it. An event on a map asks for it with "minigame": "code_door" and "win_flag"."""
import os

import pygame

from src.minigames.base import Minigame

N, SIDE, GAP = 3, 168, 6


class CodeDoor(Minigame):
    key = "code_door"
    title = "The Code Door"
    how = "Nine stone squares, all turned the wrong way! Turn each one until the door shows the same picture as your chart."
    controls = (("Tap a square / Space", "Turn it"), ("Arrow keys", "Choose a square"))
    accent = (150, 122, 84)
    in_pool = False
    win_line = "Clunk... clunk... CLUNK! Behind the stone, something heavy begins to roll."

    def target(self):
        return N * N

    def goal_text(self):
        return "Match the chart!"

    def progress(self):
        return sum(t == 0 for t in self.turned), N * N

    def setup(self):
        folder = os.path.join(self.game.assets.assets_dir, "graphics", "minigames", "code_door")
        self.backdrop = None
        self.bg = pygame.transform.smoothscale(pygame.image.load(os.path.join(folder, "door.png")).convert(), (self.W, self.H))
        side = min(SIDE, (self.H - self.area.top - 60) // N - GAP)
        self.side = side
        chart = pygame.image.load(os.path.join(folder, "chart.png")).convert()
        whole = pygame.transform.smoothscale(chart, (side * N, side * N))
        self.small = pygame.transform.smoothscale(chart, (int(side * 1.7), int(side * 1.7)))
        self.pieces = []
        for i in range(N * N):
            p = whole.subsurface((i % N * side, i // N * side, side, side)).copy()
            p.fill((214, 212, 208), special_flags=pygame.BLEND_MULT)   # (cut in stone: greyer than the paper)
            self.pieces.append(p)
        self.turned = [self.rng.randint(1, 3) for _ in range(N * N)]   # quarter turns away from right
        self.spin = [0.0] * (N * N)
        self.at = N * N // 2
        full = N * side + (N - 1) * GAP
        self.left, self.top = self.W // 2 - full - 10 + side, self.area.top + (self.area.h - full) // 2

    def rect(self, i):
        return pygame.Rect(self.left + i % N * (self.side + GAP), self.top + i // N * (self.side + GAP), self.side, self.side)

    def turn(self, i):
        self.at = i
        self.turned[i] = (self.turned[i] - 1) % 4
        self.spin[i] = 90.0
        self.check_goal()

    def step(self):
        self.spin = [max(0.0, s - 12) for s in self.spin]

    def on_tap(self, pos):
        for i in range(N * N):
            if self.rect(i).collidepoint(pos):
                self.turn(i)
                return

    def on_key(self, key):
        x, y = self.at % N, self.at // N
        dx, dy = {pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0), pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0), pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
                  pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1)}.get(key, (0, 0))
        if dx or dy:
            self.at = (y + dy) % N * N + (x + dx) % N
        elif key in (pygame.K_SPACE, pygame.K_RETURN):
            self.turn(self.at)

    def render(self, screen):
        full = self.rect(0).union(self.rect(N * N - 1))
        frame = full.inflate(36, 36)
        pygame.draw.rect(screen, (62, 54, 48), frame, border_radius=12)
        pygame.draw.rect(screen, (128, 116, 102), frame, 6, border_radius=12)
        for i, p in enumerate(self.pieces):
            r, a = self.rect(i), self.turned[i] * 90 + self.spin[i]
            q = pygame.transform.rotate(p, -a)
            if self.spin[i]:
                q = pygame.transform.smoothscale(q, (int(q.get_width() * .8), int(q.get_height() * .8)))
            screen.blit(q, q.get_rect(center=r.center))
            pygame.draw.rect(screen, (92, 82, 72), r, 3)
            if i == self.at and self.phase == "PLAY":
                pygame.draw.rect(screen, (255, 226, 130), r.inflate(6, 6), 4, border_radius=6)
        x = frame.right + 46
        w, h = self.small.get_size()
        y = full.centery - h // 2
        pygame.draw.rect(screen, (92, 66, 40), (x - 10, y - 10, w + 20, h + 20), border_radius=6)
        screen.blit(self.small, (x, y))
        for dx, dy, c in ((2, 2, (24, 20, 16)), (0, 0, (255, 246, 214))):
            t = self.fonts["button"].render("Your chart", True, c)
            screen.blit(t, t.get_rect(midbottom=(x + w // 2 + dx, y - 18 + dy)))


def play(state, ev, back, show, say_then):
    """Run a map event's door: its lines, the door, then back to the map; opened, "win_flag" and its lines."""
    game = state.game
    lead = next((m.id for m in game.story_manager.player_team if m), 25)

    def done(won):
        back()
        if won:
            game.story_manager.story_flags[ev["win_flag"]] = True
            show(ev.get("won") or ["The door is open!"])
    say_then(lambda: game.change_state(CodeDoor(game, done, partner=lead, team=[37])))

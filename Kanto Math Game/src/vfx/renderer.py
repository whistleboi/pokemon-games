# [REF-0001: System Imports]
import pygame
from src.vfx.animations import MAX_HEIGHT, battle_sprite, sprite_rect, look
from src.vfx.move_anim import tinted
import math
from src.utils import Utils
from src.config import WHITE, BLACK
from src.ui import theme


# [REF-0023: Battle Renderer]
class BattleRenderer:
    """The battle scene, in the games' layout (redesign, see src/ui/theme.py): the foe's info box
    top left, yours bottom right above the text box; light boxes with dark text, an "HP" label,
    an HP bar that drains at a steady speed (the battle text waits for it), your HP numbers and
    EXP bar. Attacks lunge and the target blinks (src/vfx/animations.py)."""

    FOE_BOX = (470, 104)
    MY_BOX = (500, 134)
    MARGIN = 26
    HP_SPEED = 0.022   # share of the bar per frame (a full bar drains in ~2 s at 25 FPS)

    def __init__(self, game):
        self.game = game
        self.font_med = game.assets.fonts["med"]
        self.font_small = game.assets.fonts["small"]
        self.font_tiny = game.assets.fonts["tiny"]
        self._hp_bars = {}
        self._hp_abs = {}   # (each bar's HP at its last rest and now: the number a blow shows - Jordan 12-17)
        self.pops = []      # ([text, (x, y), frames left]: damage numbers floating up from the one hit)
        self.exp_hold = False   # (the Exp. bar waits: the battle sets it till the fainted Pokemon has fallen)
        try:
            ball_raw = game.assets.ball_imgs[0] if game.assets.ball_imgs else None
            self.pokeball_icon = pygame.transform.scale(ball_raw, (24, 24)) if ball_raw else None
        except Exception:
            self.pokeball_icon = None

    # Status tags, in the games' colours.
    STATUS_TAGS = {"burn": ("BRN", (232, 120, 48)), "paralysis": ("PAR", (216, 176, 32)),
                   "poison": ("PSN", (152, 64, 160)), "toxic": ("TOX", (112, 40, 112)),
                   "sleep": ("SLP", (128, 128, 136)), "freeze": ("FRZ", (96, 176, 216))}

    # ------------------------------------------------------------------ pieces
    def hp_animating(self):
        """True while an HP bar is still sliding (the battle waits before the next message)."""
        return any(abs(shown - target) > 0.002 for shown, _ghost, target in self._hp_bars.values())

    def tick(self):
        """Slide the HP bars one frame toward their values (called from the battle's update, so
        the bars move, and the battle's wait ends, even on frames that aren't drawn)."""
        for key, (shown, ghost, target) in list(self._hp_bars.items()):
            if shown > target:
                shown = max(target, shown - self.HP_SPEED)
            elif shown < target:
                shown = min(target, shown + self.HP_SPEED)
            ghost = max(shown, ghost - self.HP_SPEED * 0.6) if ghost > shown else shown
            self._hp_bars[key] = (shown, ghost, target)
            if shown == target and key in self._hp_abs:
                self._hp_abs[key][0] = self._hp_abs[key][1]

    def hp_share(self, key, hp, max_hp):
        """A bar's share shown now (0..1), its HP set to hp: the bar slides there only as tick() moves it."""
        target = max(0.0, min(1.0, hp / max_hp)) if max_hp else 0.0
        shown, ghost, _ = self._hp_bars.get(key, (target, target, target))
        self._hp_bars[key] = (shown, ghost, target)
        self._hp_abs.setdefault(key, [hp, hp])[1] = hp
        return shown

    def hits(self):
        """[(bar key, HP lost)]: every bar about to drain - a blow has landed on it and not shown yet."""
        out = []
        for key, (shown, _ghost, target) in self._hp_bars.items():
            rest, now = self._hp_abs.get(key, (0, 0))
            if shown > target + 0.002 and rest - now >= 0.5:
                out.append((key, int(round(rest - now))))
        return out

    def pop(self, text, at, color=(255, 255, 255)):
        """A damage number at the moment of impact, beside the Pokemon hit (it floats up and fades)."""
        self.pops.append([text, (int(at[0]), int(at[1])), self.POP_FRAMES, color])

    POP_FRAMES = 36

    def draw_pops(self, screen):
        font = self.game.assets.fonts["med"]
        for p in self.pops:
            text, (x, y), left, color = p
            lift = (self.POP_FRAMES - left) * 1.5
            theme.shadow_text(screen, text, font, x, int(y - lift), color=color, shadow=(20, 20, 30), align="center")
            p[2] -= 1
        self.pops = [p for p in self.pops if p[2] > 0]

    def _status_tag(self, screen, pokemon, x, y):
        tag = self.STATUS_TAGS.get(getattr(pokemon, "status", None))
        if not tag or pokemon.current_hp <= 0:
            return 0
        text, color = tag
        font = self.game.assets.fonts["label"]
        rect = pygame.Rect(x, y, font.size(text)[0] + 18, 26)
        pygame.draw.rect(screen, color, rect, border_radius=7)
        pygame.draw.rect(screen, theme.INFOBOX_FRAME, rect, 2, border_radius=7)
        Utils.draw_text_outline(screen, text, font, WHITE, rect.centerx, rect.centery, outline_color=color, thickness=1)
        return rect.w + 8

    def _hp_bar(self, screen, key, x, y, w, hp, max_hp):
        """'HP' label, then the bar: green / yellow / red, sliding to its new value."""
        self.hp_share(key, hp, max_hp)   # (tick() slides it)
        shown, ghost, _ = self._hp_bars[key]
        font = self.game.assets.fonts["label"]
        pill = pygame.Rect(x, y - 3, 42, 22)
        pygame.draw.rect(screen, (232, 152, 40), pill, border_radius=6)
        Utils.draw_text_outline(screen, "HP", font, WHITE, pill.centerx, pill.centery, outline_color=(150, 80, 20),
                                thickness=1)
        bar = pygame.Rect(pill.right + 6, y, w - 48, 16)
        pygame.draw.rect(screen, theme.INFOBOX_FRAME, bar.inflate(6, 6), border_radius=6)
        pygame.draw.rect(screen, (88, 88, 96), bar, border_radius=4)
        if ghost > shown:
            pygame.draw.rect(screen, (248, 168, 160), (bar.x, bar.y, int(bar.w * ghost), bar.h), border_radius=4)
        color = theme.HP_GREEN if shown > 0.5 else theme.HP_YELLOW if shown > 0.2 else theme.HP_RED
        if shown > 0:
            fill = pygame.Rect(bar.x, bar.y, max(3, int(bar.w * shown)), bar.h)
            pygame.draw.rect(screen, color, fill, border_radius=4)
            pygame.draw.rect(screen, tuple(min(255, c + 60) for c in color), (fill.x + 2, fill.y + 2,
                                                                              max(1, fill.w - 4), 4), border_radius=2)
        return bar

    def _box(self, screen, rect, slant):
        """An info box with one slanted side ('right' for the foe's, 'left' for yours)."""
        x, y, w, h = rect
        cut = 34
        if slant == "right":
            pts = [(x, y), (x + w - cut, y), (x + w, y + h // 2), (x + w - cut, y + h), (x, y + h)]
        else:
            pts = [(x + cut, y), (x + w, y), (x + w, y + h), (x + cut, y + h), (x, y + h // 2)]
        shadow = [(px + 6, py + 6) for px, py in pts]
        # (the shadow on a surface just its own size, not the whole screen's: the same pixels, drawn many times
        #  faster - Checks C4, 11-24: the full-screen one was most of a battle frame's time)
        sx, sy = min(p[0] for p in shadow), min(p[1] for p in shadow)
        sh = pygame.Surface((max(p[0] for p in shadow) - sx + 1, max(p[1] for p in shadow) - sy + 1), pygame.SRCALPHA)
        pygame.draw.polygon(sh, (0, 0, 0, 90), [(px - sx, py - sy) for px, py in shadow])
        screen.blit(sh, (sx, sy))
        pygame.draw.polygon(screen, theme.INFOBOX, pts)
        band = pygame.Rect(x + (cut if slant == "left" else 8), y + h - 14, w - cut - 8, 8)
        pygame.draw.rect(screen, theme.INFOBOX_ACCENT, band, border_radius=4)
        pygame.draw.polygon(screen, theme.INFOBOX_FRAME, pts, 4)

    def _name_line(self, screen, pokemon, x, y, right):
        fonts, label = self.game.assets.fonts, self.game.assets.fonts["label"]
        lv = f"Lv{getattr(pokemon, 'level', 5)}"
        room = right - label.size(lv)[0] - 14 - x
        name = pokemon.display_name.upper()
        # long names (SHADOW BULBASAUR) step down a size, then squeeze to fit, instead of running into the level
        name_font = fonts["s_med"] if fonts["s_med"].size(name)[0] <= room else fonts["label"]
        dy = (fonts["s_med"].get_height() - name_font.get_height()) // 2
        tw, th = name_font.size(name)
        if tw <= room:
            r = theme.shadow_text(screen, name, name_font, x, y + dy)
        else:
            tmp = pygame.Surface((tw + 4, th + 4), pygame.SRCALPHA)
            theme.shadow_text(tmp, name, name_font, 0, 0)
            tmp = pygame.transform.smoothscale(tmp, (max(1, room), th + 4))
            r = screen.blit(tmp, (x, y + dy))
        theme.shadow_text(screen, lv, label, right, y + 4, align="right")
        return r

    # ------------------------------------------------------------------ the scene
    def draw(self, screen, opponent_pokemon, player_pokemon, opp_hp, player_hp, opp_max_hp, player_max_hp,
             adv_opp=1.0, adv_player=1.0, is_trainer_battle=False, trainer_img=None, background=None,
             anim_ctrl=None, fainting_side=None, trainer_x_offset=0, hide_opponent=False, show_fainted=False,
             move_anim=None, keep_battlers=False):
        w, h = self.game.width, self.game.height
        keep_opp, keep_me = keep_battlers if isinstance(keep_battlers, tuple) else (keep_battlers, keep_battlers)   # (each side:
        #  a Pokemon knocked out stays standing till its own fall - Jordan 12-17)
        screen.fill(BLACK)
        if background:
            screen.blit(background, (0, 0))
        else:
            screen.fill((95, 145, 185))
        lk = look()
        if lk is not None:   # (a raid at its den on the map: its clouds, helpers and you - src/states/overworld/raid_view.py)
            lk.draw_field(screen)
        if move_anim:  # a move's background picture (src/vfx/move_anim.py)
            move_anim.draw_back(screen)

        reach = anim_ctrl.lunge_amount() if anim_ctrl else 0.0
        lunge_side = anim_ctrl.lunge_side if anim_ctrl and anim_ctrl.is_lunging else None

        # The foe.
        # (show_fainted: a knocked-out wild Pokemon stays in view for the catch window; both stay while a
        # move's text, animation and HP drop play: the blow lands before it faints)
        if fainting_side != "opponent" and not hide_opponent and (opponent_pokemon.current_hp > 0 or show_fainted or keep_opp) \
                and (not anim_ctrl or anim_ctrl.hit_visible("opponent")):
            img = battle_sprite(opponent_pokemon, "opponent")
            ox, oy = 0, 0
            if opponent_pokemon.id in self.game.loader.all_boss_ids and lk is None:  # bosses: bigger, hovering
                oy += math.sin(pygame.time.get_ticks() * opponent_pokemon.bob_speed + opponent_pokemon.bob_offset) \
                    * opponent_pokemon.bob_amount
                room = h * MAX_HEIGHT["opponent"] * 1.1  # a little bigger than others, still on screen
                k = min(1.25, room / max(1, img.get_bounding_rect().height))
                if k > 1.0:
                    img = pygame.transform.scale(img, (int(img.get_width() * k), int(img.get_height() * k)))
            if lunge_side == "opponent":
                ox, oy = ox - 70 * reach, oy + 30 * reach
            if anim_ctrl:
                ox += anim_ctrl.knockback("opponent")
            shown = True
            if move_anim:  # the move's animation moves, hides, fades or tints it
                dx, dy, shown, opacity, tint = move_anim.battler("opponent")
                ox, oy = ox + dx, oy + dy
                img = tinted(img, tint, opacity)
            rect = sprite_rect(self.game, img, "opponent").move(int(ox), int(oy))
            if shown:
                screen.blit(img, rect)
                self._shadow_fog(screen, opponent_pokemon, rect)

        # Your Pokemon.
        if fainting_side not in ("player", "player_switch") and (player_pokemon.current_hp > 0 or keep_me) \
                and (not anim_ctrl or anim_ctrl.hit_visible("player")):
            img = battle_sprite(player_pokemon, "player")
            px, py = 0, 0
            if lunge_side == "player":
                px, py = 70 * reach, -30 * reach
            if anim_ctrl:
                px -= anim_ctrl.knockback("player")
            if img is not None:
                shown = True
                if move_anim:
                    dx, dy, shown, opacity, tint = move_anim.battler("player")
                    px, py = px + dx, py + dy
                    img = tinted(img, tint, opacity)
                rect = sprite_rect(self.game, img, "player").move(int(px), int(py))
                if shown:
                    screen.blit(img, rect)
                    self._shadow_fog(screen, player_pokemon, rect)
                    if getattr(player_pokemon, "capsule", None):   # (its Ball Capsule's Seals burst out as it comes out: HGSS / DP, 12-14)
                        from src.vfx import seal_burst
                        seal_burst.draw(screen, player_pokemon, rect)

        if is_trainer_battle and trainer_img:
            screen.blit(trainer_img, trainer_img.get_rect(center=(w * 0.78 + trainer_x_offset, h * 0.26)))
        if move_anim:
            move_anim.draw(screen)
        self.draw_pops(screen)

        self.draw_foe_box(screen, opponent_pokemon, opp_hp, opp_max_hp)
        self.draw_my_box(screen, player_pokemon, player_hp, player_max_hp)

    def _shadow_fog(self, screen, pokemon, rect):
        """Orre's Shadow Pokemon roll in dark fog, as in Pokemon Orre (src/vfx/animations.py)."""
        story = getattr(self.game, "story_manager", None)
        if story is not None and story.is_shadow(pokemon):
            from src.world import shadow   # (Orre, Q10: only once Rui or the Aura Reader is with you)
            if not shadow.aura_visible(self.game):
                return
            from src.vfx.animations import draw_shadow_fog
            draw_shadow_fog(screen, rect, pygame.time.get_ticks(), self.game.assets.assets_dir)

    def draw_foe_box(self, screen, opponent_pokemon, opp_hp, opp_max_hp, dx=0):
        """The foe's box (top left); dx slides it (the trainer intro)."""
        if getattr(self, "boss", None) is not None:   # (a Paldea boss: one wide named bar along the top; F8 12-12)
            from src.world import paldea_bosses
            paldea_bosses.draw_bar(self, screen, opponent_pokemon, opp_hp, opp_max_hp, dx)
            return
        bw, bh = self.FOE_BOX
        box = pygame.Rect(self.MARGIN + int(dx), self.MARGIN, bw, bh)
        self._box(screen, box, "right")
        name = self._name_line(screen, opponent_pokemon, box.x + 22, box.y + 12, box.right - 44)
        caught = any(isinstance(v, dict) and v.get("id") == opponent_pokemon.id
                     for v in self.game.data.data.get("pokedex", {}).values())
        if caught and self.pokeball_icon:
            screen.blit(self.pokeball_icon, (name.right + 10, name.y + 2))
        tag_w = self._status_tag(screen, opponent_pokemon, box.x + 22, box.y + 58)
        self._hp_bar(screen, ("opp", id(opponent_pokemon)), box.x + 22 + max(tag_w, 0), box.y + 61,
                     bw - 80 - max(tag_w, 0), opp_hp, opp_max_hp)


    def draw_my_box(self, screen, player_pokemon, player_hp, player_max_hp, dx=0):
        """Your box (bottom right, above the text box); dx slides it (the trainer intro)."""
        w = self.game.width
        bw, bh = self.MY_BOX
        text_top = Utils.get_full_dialogue_rect(self.game).top
        box = pygame.Rect(w - self.MARGIN - bw + int(dx), text_top - self.MARGIN - bh, bw, bh)
        self._box(screen, box, "left")
        self._name_line(screen, player_pokemon, box.x + 52, box.y + 12, box.right - 22)
        tag_w = self._status_tag(screen, player_pokemon, box.x + 52, box.y + 56)
        bar = self._hp_bar(screen, ("player", id(player_pokemon)), box.x + 52 + tag_w, box.y + 59,
                           bw - 74 - tag_w, player_hp, player_max_hp)
        _sh = self._hp_bars.get(("player", id(player_pokemon)))   # (the numbers drain with the bar)
        _now = int(round(_sh[0] * player_max_hp)) if _sh and abs(_sh[0] - _sh[2]) > 0.002 else int(player_hp)
        theme.shadow_text(screen, f"{_now}/{int(player_max_hp)}", self.game.assets.fonts["label"],
                          bar.right, bar.bottom + 6, align="right")
        self._exp_bar(screen, player_pokemon, box.x + 52, box.bottom - 24, bw - 74)

    def _exp_bar(self, screen, pokemon, x, y, w):
        """Progress to the next level (gold at Lv 100), sliding like the HP bar."""
        maxed = pokemon.level >= pokemon.MAX_LEVEL
        target = pokemon.level_progress
        key = (id(pokemon), pokemon.level)
        if self.exp_hold and getattr(self, "_xp_bar_key", (None,))[0] == id(pokemon):   # (Exp. after the faint: the bar waits)
            key, target, maxed = self._xp_bar_key, self._xp_bar_shown, False
        if getattr(self, "_xp_bar_key", None) != key:
            self._xp_bar_key, self._xp_bar_shown = key, target
        self._xp_bar_shown += (target - self._xp_bar_shown) * 0.08
        if abs(target - self._xp_bar_shown) < 0.002:
            self._xp_bar_shown = target
        label = self.game.assets.fonts["tiny"]
        Utils.draw_text_outline(screen, "EXP", label, theme.EXP_BLUE, x, y - 2, align="left",
                                outline_color=theme.INFOBOX_FRAME, thickness=1)
        bar = pygame.Rect(x + 36, y, w - 36, 8)
        pygame.draw.rect(screen, (72, 72, 84), bar, border_radius=3)
        if self._xp_bar_shown > 0:
            pygame.draw.rect(screen, (240, 200, 40) if maxed else theme.EXP_BLUE,
                             (bar.x, bar.y, int(bar.w * self._xp_bar_shown), bar.h), border_radius=3)

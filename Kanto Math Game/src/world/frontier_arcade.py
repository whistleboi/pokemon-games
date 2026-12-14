"""Sinnoh's Battle Arcade by Platinum's rules (Sinnoh G9-4, 12-14; Bulbapedia's "Battle Arcade" page).

- Enter three Pokemon; they battle at Lv 50 (higher ones brought down for the battle) and their own held items are put
  away. Every battle is a "game", healed in full after each win as in the other facilities.
- Before each game the game board spins: a grid of events with a light running over it. Stop it (ENTER / a tap, or it
  stops by itself after 30 seconds) and the event it lands on decides that battle: something done to the foes (red),
  to your Pokemon (blue), to the field (grey), or to the board itself.
- Platinum's events, each only in the sets Platinum has it: HP down 20%, poisoned / paralyzed / burned (all), one asleep /
  frozen, Berries, held items, +3 levels - for the foes or for yours; sun, rain, sandstorm, hail, Trick Room (5 turns);
  the two teams swapped; the board faster / slower / jumping about; 1 BP or 3 BP; no battle at all (the game counts as a
  win); no event. Your Berries and items last the rest of the streak, everything else that one battle.
- Platinum's Berry and item lists by set. OURS: each game of our short streak (5, then 10: frontier.py) counts as one of
  Platinum's sets - game 1 = set 1 ... game 7 and after = set 7+, two sets on for the Gold streak; Platinum's set of
  seven battles gives the "battle 1-6 / odd / even" rules, read here from the game number. The board's squares are drawn
  at random from what the set has (Platinum's fixed board files, and its hidden score that shifts the odds, left out);
  no fog (our battles have none); hail is our snow.
Flags: frontier_sarcade_mons [species], _items {species: item}, _speed (board speed +/-), _random (next spin jumps),
_event (this game's event), _foe_items [item per foe]."""
import random

import pygame

from src.states.base import GameState

FAC = "sarcade"
LEVEL = 50
SPIN_FRAMES = 30 * 60   # (the board stops by itself after 30 seconds)

# event: (label on the board, target - "foe" / "ally" / "field" / "board")
EVENTS = {
    "foe_hp": ("Foes' HP down", "foe"), "foe_poison": ("Foes poisoned", "foe"), "foe_paralysis": ("Foes paralyzed", "foe"),
    "foe_burn": ("Foes burned", "foe"), "foe_sleep": ("A foe asleep", "foe"), "foe_freeze": ("A foe frozen", "foe"),
    "foe_berry": ("Foes get Berries", "foe"), "foe_item": ("Foes get items", "foe"), "foe_level": ("Foes +3 levels", "foe"),
    "ally_hp": ("Your HP down", "ally"), "ally_poison": ("Yours poisoned", "ally"), "ally_paralysis": ("Yours paralyzed", "ally"),
    "ally_burn": ("Yours burned", "ally"), "ally_sleep": ("One asleep", "ally"), "ally_freeze": ("One frozen", "ally"),
    "ally_berry": ("You get Berries", "ally"), "ally_item": ("You get items", "ally"), "ally_level": ("Yours +3 levels", "ally"),
    "sun": ("Sunny", "field"), "rain": ("Rain", "field"), "sand": ("Sandstorm", "field"), "hail": ("Hail", "field"),
    "trick_room": ("Trick Room", "field"),
    "swap": ("Swap teams", "board"), "speed_up": ("Speed up", "board"), "speed_down": ("Speed down", "board"),
    "random": ("Random", "board"), "bp1": ("Get 1 BP", "board"), "pass": ("No battle", "board"),
    "none": ("No event", "board"), "bp3": ("Get 3 BP", "board"),
}
COLOR = {"foe": (190, 60, 60), "ally": (84, 70, 170), "field": (120, 124, 134), "board": (150, 150, 158)}
WEATHER = {"sun": "SUN", "rain": "RAIN", "sand": "SAND", "hail": "SNOW"}
STATUS = {"poison": "poison", "paralysis": "paralysis", "burn": "burn", "sleep": "sleep", "freeze": "freeze"}

BERRIES = {1: ["CHERI_BERRY", "CHESTO_BERRY", "PECHA_BERRY", "RAWST_BERRY", "ASPEAR_BERRY", "PERSIM_BERRY", "SITRUS_BERRY", "LUM_BERRY"],
           4: ["PERSIM_BERRY", "SITRUS_BERRY", "LUM_BERRY"] + [b + "_BERRY" for b in (
               "OCCA", "PASSHO", "WACAN", "RINDO", "YACHE", "CHOPLE", "KEBIA", "SHUCA", "COBA", "PAYAPA", "TANGA", "CHARTI",
               "KASIB", "HABAN", "COLBUR", "BABIRI", "CHILAN")],
           8: ["PERSIM_BERRY", "SITRUS_BERRY", "LUM_BERRY"] + [b + "_BERRY" for b in (
               "LIECHI", "GANLON", "SALAC", "PETAYA", "APICOT", "LANSAT", "STARF")]}
ITEMS = {1: ["KINGS_ROCK", "QUICK_CLAW", "BRIGHT_POWDER", "METRONOME", "BIG_ROOT", "FOCUS_BAND", "FOCUS_SASH", "LEFTOVERS",
             "IRON_BALL", "LAGGING_TAIL", "BLACK_SLUDGE"],
         4: ["IRON_BALL", "LAGGING_TAIL", "BLACK_SLUDGE", "WHITE_HERB", "POWER_HERB", "MUSCLE_BAND", "WISE_GLASSES",
             "SHELL_BELL", "SCOPE_LENS", "WIDE_LENS", "ZOOM_LENS", "EXPERT_BELT", "LIFE_ORB"],
         8: ["FOCUS_BAND", "FOCUS_SASH", "LEFTOVERS", "SCOPE_LENS", "WIDE_LENS", "ZOOM_LENS", "EXPERT_BELT", "LIFE_ORB",
             "CHOICE_BAND", "CHOICE_SCARF", "CHOICE_SPECS"]}


def _f(game):
    return game.story_manager.story_flags


def game_no(game):
    from src.world import frontier
    return frontier.wins(game, FAC) + 1


def set_no(game):
    """OURS: each game counts as one of Platinum's sets (two on for the Gold streak)."""
    bonus = 2 if _f(game).get(f"frontier_{FAC}_silver") else 0
    return min(8, game_no(game) + bonus)


def _list_for(table, s):
    return table[8] if s >= 8 else table[4] if s >= 4 else table[1]


def available(game, s=None, n=None):
    """The events this game's board can have (Platinum's table: by set s, and n = the battle in its set of seven)."""
    from src.world import frontier
    s = set_no(game) if s is None else s
    n = ((game_no(game) - 1) % 7 + 1) if n is None else n
    out = []
    for k in EVENTS:
        kind = k.split("_", 1)[-1] if k.startswith(("foe_", "ally_")) else k
        ok = {"hp": s >= 2, "poison": s in (1, 3) or s >= 7, "paralysis": s in (1, 3) or s >= 7, "burn": s in (1, 3) or s >= 7,
              "sleep": s >= 5, "freeze": s >= 5, "berry": s <= 3 or s >= 7, "item": s >= 4, "level": s >= 2,
              "sun": s in (2, 3) or s >= 7, "rain": s in (2, 3) or s >= 7, "sand": s in (2, 3) or s >= 7,
              "hail": s in (2, 3) or s >= 7, "trick_room": s == 4 or s >= 6,
              "swap": n <= 6, "speed_up": n <= 6, "speed_down": (s <= 3 or s >= 7) and n <= 6, "random": n <= 6,
              "bp1": s >= 4 and n in (1, 3, 5), "pass": s >= 5 and n in (2, 4, 6), "none": True,
              "bp3": s >= 7 and n in (2, 4, 6)}[kind]
        if k == "pass" and frontier.brain_next(game, FAC):   # (no skipping the Arcade Star)
            ok = False
        if ok:
            out.append(k)
    return out


def board(game, rng=random):
    """The 16 squares of this game's board."""
    ev = available(game)
    cells = list(ev) if len(ev) >= 16 else list(ev) + [rng.choice(ev) for _ in range(16 - len(ev))]
    rng.shuffle(cells)
    return cells[:16]


def speed(game):
    """Frames the light stays on each square: quicker each set, Speed Up / Down shift it."""
    return max(2, min(14, 10 - set_no(game) - int(_f(game).get("frontier_sarcade_speed", 0) or 0)))


def entered(game):
    team = game.story_manager.player_team
    out, used = [], set()
    for pid in _f(game).get("frontier_sarcade_mons") or []:
        for i, p in enumerate(team):
            if p and p.id == pid and i not in used:
                out.append((i, p)); used.add(i)
                break
    return out


def reset(game):
    for k in ("items", "speed", "random", "event", "foe_items"):
        _f(game).pop(f"frontier_sarcade_{k}", None)


# ---------------------------------------------------------------- landing on an event (at the counter)
def land(game, ev, rng=random):
    """The board stopped on ev: what happens now (board events, Berries / items handed out). Returns the lines."""
    from src.world import battle_points as _bp
    from src.world import frontier
    flags = _f(game)
    flags["frontier_sarcade_event"] = ev
    flags.pop("frontier_sarcade_random", None)
    flags.pop("frontier_sarcade_foe_items", None)
    s = set_no(game)
    label = EVENTS[ev][0]
    lines = [f"The board stopped on {label}!"]
    if ev in ("speed_up", "speed_down"):
        flags["frontier_sarcade_speed"] = int(flags.get("frontier_sarcade_speed", 0) or 0) + (1 if ev == "speed_up" else -1)
        lines.append("The board will spin " + ("faster" if ev == "speed_up" else "slower") + " from now on.")
    elif ev == "random":
        flags["frontier_sarcade_random"] = True
        lines.append("Next time the light will jump about the board!")
    elif ev in ("bp1", "bp3"):
        got = _bp.add_bp(game.story_manager, 1 if ev == "bp1" else 3)
        lines.append(f"You got {got} BP! You have {_bp.bp(game.story_manager)} BP.")
    elif ev in ("ally_berry", "ally_item"):
        pool = _list_for(BERRIES if ev == "ally_berry" else ITEMS, s)
        held = dict(flags.get("frontier_sarcade_items") or {})
        for _, p in entered(game):
            held[str(p.id)] = rng.choice(pool)
        flags["frontier_sarcade_items"] = held
        lines.append("Your Pokemon will hold them for the rest of the streak: "
                     + ", ".join(it.replace("_", " ").title() for it in held.values()) + ".")
    elif ev in ("foe_berry", "foe_item"):
        flags["frontier_sarcade_foe_items"] = [rng.choice(_list_for(BERRIES if ev == "foe_berry" else ITEMS, s)) for _ in range(3)]
    elif ev == "pass":
        return lines + ["No battle this game - it counts as a win!"] + frontier.after_battle(game, FAC, True)
    return lines


# ---------------------------------------------------------------- the battle (frontier_rules.rental_apply / _restore)
def apply(b):
    opts = getattr(b, "battle_options", None) or {}
    idxs = opts.get("arcade_team")
    if idxs is None:
        return False
    game, story = b.game, b.game.story_manager
    team = story.player_team
    mine = [team[i] for i in idxs if i < len(team) and team[i] is not None]
    foes = [p for p in b.opponent_team if p is not None]
    ev = opts.get("arcade_event") or "none"
    held = dict(_f(game).get("frontier_sarcade_items") or {})
    b._arcade_saved = [(p, p.held_item, p.level) for p in mine]
    for p in mine:   # (your own items put away; the Arcade's last the streak)
        p.held_item = held.get(str(p.id))
    for p, it in zip(foes, _f(game).get("frontier_sarcade_foe_items") or []):
        p.held_item = it
    side, kind = (ev.split("_", 1) + [""])[:2] if ev.startswith(("foe_", "ally_")) else ("", ev)
    who = foes if side == "foe" else mine
    if kind == "level":
        for p in who:
            p.level += 3
            p.current_hp = p.get_max_hp()
    elif kind == "hp":
        for p in who:
            p.current_hp = max(1, p.current_hp - p.get_max_hp() // 5)
    elif kind in ("poison", "paralysis", "burn"):
        for p in who:
            if not (b.IMMUNE_TO.get(kind, set()) & set(getattr(p, "types", None) or [])):
                p.status = kind
    elif kind in ("sleep", "freeze"):
        ok = [p for p in who if not (b.IMMUNE_TO.get(kind, set()) & set(getattr(p, "types", None) or []))]
        if ok:
            p = random.choice(ok)
            p.status = kind
            if kind == "sleep":
                p.sleep_turns = random.randint(1, 3)
    b._rental_saved = team
    if ev == "swap":   # (the two teams swapped for this battle)
        story.player_team = foes
        b.opponent_team[:] = mine
        b.opponent_pokemon = mine[0]
    else:
        story.player_team = mine
    return True


def field_start(b):
    """(battle.py, after the area's weather) the board's weather or Trick Room."""
    ev = (getattr(b, "battle_options", None) or {}).get("arcade_event")
    if ev in WEATHER and not getattr(b, "weather_primal", False):
        b.weather, b.weather_turns = WEATHER[ev], 99
    elif ev == "trick_room":
        b.field()["trick_room"] = 5


def restore(b):
    saved = getattr(b, "_arcade_saved", None)
    if not saved:
        return
    for p, item, level in saved:
        p.held_item, p.level = item, level
    b._arcade_saved = None


# ---------------------------------------------------------------- frontier.py hooks
def next_trainer(game, info):
    info["levels"] = [LEVEL] * len(info.get("team") or [])
    info["battle_options"] = dict(info.get("battle_options") or {}, arcade_team=[i for i, _ in entered(game)],
                                  arcade_event=_f(game).get("frontier_sarcade_event") or "none", level_cap=LEVEL, no_bag=True)
    return info


def after_battle(game, won):
    from src.world import frontier
    _f(game).pop("frontier_sarcade_event", None)
    _f(game).pop("frontier_sarcade_foe_items", None)
    if not won or frontier.wins(game, FAC) == 0:
        reset(game)
    return []


# ---------------------------------------------------------------- the game board
class ArcadeBoardState(GameState):
    """The spinning board: a 4 x 4 grid; ENTER / SPACE / a tap stops the light; it lands, flashes, then done(event)."""

    def __init__(self, game, back, cells, frames_per, jumpy, title, done):
        super().__init__(game)
        self.back, self.cells, self.per, self.jumpy, self.title, self.done = back, cells, frames_per, jumpy, title, done
        self.backdrop = game.screen.copy()
        self.at, self.t, self.left, self.landed = 0, 0, SPIN_FRAMES, None

    def start(self):
        pass

    def board_stop(self, ev=None):
        """Stop now (on ev's square if given: the checks) and hand the event on."""
        if ev is not None:   # (not on this board: it takes the lit square's place)
            if ev not in self.cells:
                self.cells[self.at] = ev
            self.at = self.cells.index(ev)
        self.landed = 1
        self._finish()

    def _finish(self):
        if hasattr(self.back, "is_resuming"):
            self.back.is_resuming = True
        self.game.change_state(self.back)
        self.done(self.cells[self.at])

    def handle_events(self, events):
        for e in events:
            if self.landed is None and ((e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_x, pygame.K_z))
                                        or (e.type == pygame.MOUSEBUTTONDOWN and e.button == 1)):
                self.landed = 45   # (the square flashes a moment)

    def update(self):
        if self.landed is not None:
            self.landed -= 1
            if self.landed <= 0:
                self._finish()
            return
        self.t += 1
        self.left -= 1
        if self.left <= 0:
            self.landed = 45
        if self.t % self.per == 0:
            self.at = random.randrange(len(self.cells)) if self.jumpy else (self.at + 1) % len(self.cells)

    def draw(self):
        from src.ui import theme
        from src.utils import Utils
        screen, f = self.game.screen, self.game.assets.fonts
        screen.blit(self.backdrop, (0, 0))
        w, h = self.game.width, self.game.height
        cw, ch, gap = 150, 78, 10
        x0, y0 = (w - 4 * cw - 3 * gap) // 2, 100
        panel = pygame.Rect(x0 - 24, y0 - 80, 4 * cw + 3 * gap + 48, 4 * ch + 3 * gap + 130)
        theme.draw_panel(screen, panel, radius=12)
        Utils.draw_text_outline(screen, self.title, f["label"], (255, 214, 64), panel.centerx, panel.y + 18,
                                align="center", outline_color=(14, 14, 18), thickness=2)
        for i, ev in enumerate(self.cells):
            r = pygame.Rect(x0 + (i % 4) * (cw + gap), y0 + (i // 4) * (ch + gap), cw, ch)
            lit = i == self.at and (self.landed is None or (self.landed // 6) % 2 == 0)
            pygame.draw.rect(screen, (255, 214, 64) if lit else COLOR[EVENTS[ev][1]], r, border_radius=8)
            pygame.draw.rect(screen, (255, 255, 255) if lit else (20, 20, 26), r, 3, border_radius=8)
            ws = EVENTS[ev][0].split()
            cut = min(range(1, len(ws) + 1), key=lambda c: max(len(" ".join(ws[:c])), len(" ".join(ws[c:]))))
            words = [x for x in (" ".join(ws[:cut]), " ".join(ws[cut:])) if x]
            top = r.centery - 13 * len(words)
            for k, line in enumerate(words):
                Utils.draw_text_outline(screen, line, f["label"], (255, 255, 255), r.centerx, top + 2 + k * 26,
                                        align="center", outline_color=(14, 14, 18), thickness=2)
        hint = "Press ENTER or tap to stop the board!" if self.landed is None else f"{EVENTS[self.cells[self.at]][0]}!"
        Utils.draw_text_outline(screen, hint, f["label"], (255, 255, 255), panel.centerx, panel.bottom - 40,
                                align="center", outline_color=(14, 14, 18), thickness=2)


# ---------------------------------------------------------------- the counter, before each game
def counter(state, game, then):
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    from src.world import frontier
    flags = _f(game)
    go = game.change_state

    def spin():
        title = f"BATTLE ARCADE - GAME {game_no(game)}"
        go(ArcadeBoardState(game, game.current_state, board(game), speed(game), bool(flags.get("frontier_sarcade_random")), title, stopped))

    def stopped(ev):
        lines = land(game, ev)
        if ev == "pass":
            if frontier.wins(game, FAC) == 0:   # (that pass ended the streak)
                return _say_then(game.current_state, lines, lambda: None)
            return _say_then(game.current_state, lines + ["On to the next game!"], spin)
        return _say_then(game.current_state, lines, then)

    if len(entered(game)) == 3 and frontier.wins(game, FAC) > 0:
        return _say_then(state, [f"On to Game {game_no(game)}! Here comes the board."], spin) or True
    team = [(i, p) for i, p in enumerate(game.story_manager.player_team) if p]
    if len(team) < 3:
        _say_then(state, ["The Battle Arcade takes three Pokemon. Come back with three!"], lambda: None)
        return True
    picked = []

    def ask():
        rows = [(f"{p.display_name.title()}  Lv {p.level}", p.id) for i, p in team if i not in [j for j, _ in picked]]
        go(PickListState(game, game.current_state, f"ENTER POKEMON {len(picked) + 1} OF 3", rows, took))

    def took(pid):
        if pid is None:
            return
        idx = next(i for i, p in team if p.id == pid and i not in [j for j, _ in picked])
        picked.append((idx, pid))
        if len(picked) < 3:
            return ask()
        reset(game)
        flags["frontier_sarcade_mons"] = [pid for _, pid in picked]
        _say_then(game.current_state, ["Before every game the board spins. Stop it, and what it lands on happens in "
                                        "that battle - good or bad!"], spin)
    _say_then(state, ["Welcome to the Battle Arcade! Enter three Pokemon. They battle at Lv 50, and their held items "
                      "stay with us."], ask)
    return True

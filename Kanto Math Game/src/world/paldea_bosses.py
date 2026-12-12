"""Paldea's boss battles as Scarlet plays them (F8, paldea-2 12-12): the wide HP bar along the top of the screen that names
the boss, and the rules only those battles have. Sources: Scarlet's own battle table (world/data/battle/eventBattlePokemon),
Bulbapedia's Area Zero Underdepths, Zero Lab, Titan Pokemon and Pecharunt pages.

A story battle's "boss" (src/world/story_events.py, the Paldea map source) or a wild legend's (kalos_story's "legend"):
    {"title": "Terapagos, the Hidden Treasure of Area Zero", "rules": "terapagos"}      ("rules" only where it has any)
A Titan, a Starmobile and the Titanic Loyal Three take the bar without saying so (TITLES, title_for).

rules "terapagos" - its Stellar Form, a tag battle:
- Three shields, each over 27% of the HP bar: one as the battle opens, the next as soon as one breaks. The hit that breaks
  one does nothing past it. Behind a shield most status moves do nothing and hits do less; a Terastallized Pokemon's more.
- A new shield: its condition cured, every stat change on the field gone (weather and screens stay), your Terastallized
  Pokemon back to normal, and the Tera Orb empty: two damaging hits charge it again.
- Phase 1 it is Normal, Carmine's Sinistcha beside you (knocked out as the shield breaks); 2 Psychic, you alone; 3 Water,
  Kieran beside you with his other five - and it stays Water to the end. It never runs out of PP.
rules "guardian" - the rogue Koraidon / Miraidon in the Zero Lab (event() below): your Poke Balls are locked, your ride fights.
Its Tera Orb charges as it holds on; it can't fall before then. Terastallized, it's an ordinary battle.
How much a shield lets through is ours (the file gives no number for this one)."""
import pygame

EVENT_HANDLES = ("flag",)

TITLES = {950: "Klawf, the Stony Cliff Titan", 962: "Bombirdier, the Open Sky Titan", 968: "Orthworm, the Lurking Steel Titan",
          984: "Great Tusk, the Quaking Earth Titan", 990: "Iron Treads, the Quaking Earth Titan",
          977: "Dondozo, the False Dragon Titan", 978: "Tatsugiri, the False Dragon Titan"}

# ---- Terapagos
SHARE = 0.27
THRESHOLDS = (0.73, 0.46, 0.19)         # (where each shield breaks, of its HP)
TYPES = ("NORMAL", "PSYCHIC", "WATER", "WATER")
CHARGE = 2                              # (damaging hits that fill the Tera Orb)
THROUGH = 0.5                           # (a shield's share of an ordinary hit: ours)
THROUGH_TERA, THROUGH_MATCH = 1.0, 1.2  # (from a Terastallized Pokemon; with a move of its Tera Type)
KIERAN = {"name": "Kieran", "class": "PKMN_TRAINER", "sprite": "sd_kieran-champion.png", "team": [1019, 149, 474, 861, 727],
          "levels": [82, 80, 81, 81, 81],
          "movesets": {"1019": ["SYRUP-BOMB", "FICKLE-BEAM", "DRAGON-CHEER", "BODY-PRESS"],
                       "149": ["HURRICANE", "THUNDER", "EXTREME-SPEED", "BREAKING-SWIPE"],
                       "474": ["HYPER-BEAM", "SHADOW-BALL", "THUNDERBOLT", "ICE-BEAM"],
                       "861": ["SUCKER-PUNCH", "SPIRIT-BREAK", "REFLECT", "LIGHT-SCREEN"],
                       "727": ["FLARE-BLITZ", "DARKEST-LARIAT", "FAKE-OUT", "BRICK-BREAK"]}}

# ---- the rogue Koraidon / Miraidon (Scarlet's sub018_ rows; your own: lastbattle_ / gameclear_)
GUARDIAN = {
    "SCARLET": {"id": 1007, "name": "Koraidon", "weather": "SUN", "item": "HEAT_ROCK", "own_tera": "DRAGON",
                "foe": ["GIGA-IMPACT", "BULK-UP", "TAUNT", "FLAMETHROWER"],
                "own": ["FLAMETHROWER", "COLLISION-COURSE", "ENDURE", "TERA-BLAST"]},
    "VIOLET": {"id": 1008, "name": "Miraidon", "weather": None, "item": "TERRAIN_EXTENDER", "own_tera": "DRAGON",
               "foe": ["HYPER-BEAM", "CHARGE", "TAUNT", "POWER-GEM"],
               "own": ["POWER-GEM", "ELECTRO-DRIFT", "ENDURE", "TERA-BLAST"]}}
GUARDIAN_LEVEL, OWN_LEVEL = 72, 68
ORB_TURNS = 3   # (turns your ride holds on before the Tera Orb is full: ours)


# ------------------------------------------------------------------------------------------- the bar
def title_for(info):
    """The bar's words for a story battle, or None (an ordinary battle)."""
    if not isinstance(info, dict):
        return None
    if isinstance(info.get("boss"), dict):
        return info["boss"].get("title") or info.get("name")
    from src.states.overworld import titan_view
    if titan_view.titan(info):
        team = info.get("team") or [0]
        return TITLES.get(int(team[0]), info.get("name"))
    if str(info.get("name") or "").endswith("Starmobile"):
        return info["name"]
    return None


def attach(battle, info):
    """Give a story battle its bar and its rules (common._start_event_battle)."""
    title = title_for(info)
    if not title:
        return battle
    boss = info.get("boss") or {}
    set_bar(battle, title)
    battle.lost_clears = list(boss.get("lost_clears") or ())
    if boss.get("rules") == "terapagos":
        battle.boss_rules = {"kind": "terapagos", "phase": 0, "charge": CHARGE}
        foe = battle.opponent_team[0]
        foe._boss_types = list(foe.types or [])
        battle.__dict__.setdefault("_form_msgs", []).append(f"{foe.display_name.upper()} put up a shield of Tera energy!")
    return battle


def set_bar(battle, title):
    battle.boss_title = title
    battle.renderer.boss = battle   # (renderer.draw_foe_box asks)


def rules(battle, kind=None):
    r = battle.__dict__.get("boss_rules")
    return r if r and (kind is None or r["kind"] == kind) else None


def shield_up(battle):
    r = rules(battle, "terapagos")
    return bool(r and r["phase"] < len(THRESHOLDS))


def draw_bar(renderer, screen, mon, hp, max_hp, dx=0):
    """The boss's bar: its title over a wide HP bar along the top, a shield over the part it covers, the Tera Orb's charge."""
    from src.ui import theme
    battle, fonts = renderer.boss, renderer.game.assets.fonts
    w = renderer.game.width
    box = pygame.Rect(int(w * 0.15) + int(dx), 12, int(w * 0.70), 78)
    plate = pygame.Surface(box.size, pygame.SRCALPHA)
    pygame.draw.rect(plate, (18, 20, 34, 205), plate.get_rect(), border_radius=12)
    screen.blit(plate, box)
    pygame.draw.rect(screen, (236, 92, 140), box, 3, border_radius=12)
    title, font = str(battle.boss_title), fonts["s_med"]
    if font.size(title)[0] > box.w - 40:
        font = fonts["label"]
    theme.shadow_text(screen, title, font, box.centerx, box.y + 26, color=(255, 255, 255), shadow=(10, 10, 20), align="center")
    tag_w = renderer._status_tag(screen, mon, box.x + 18, box.bottom - 32)
    bar = renderer._hp_bar(screen, ("opp", id(mon)), box.x + 18 + tag_w, box.bottom - 28, box.w - 36 - tag_w, max(0, hp), max_hp)
    r = rules(battle, "terapagos")
    if r:
        if shield_up(battle):   # (what's left to break: from where the bar stands down to the threshold)
            share, low = max(0, hp) / max(1, max_hp), THRESHOLDS[r["phase"]]
            x0, x1 = bar.x + int(bar.w * low), bar.x + int(bar.w * max(low, share))
            if x1 > x0:
                glass = pygame.Surface((x1 - x0, bar.h + 8), pygame.SRCALPHA)
                glass.fill((120, 220, 255, 150))
                screen.blit(glass, (x0, bar.y - 4))
                pygame.draw.rect(screen, (214, 246, 255), (x0, bar.y - 4, x1 - x0, bar.h + 8), 2, border_radius=4)
    if r or rules(battle, "guardian"):
        _draw_orb(renderer, screen, box, rules(battle))
    return box


def _draw_orb(renderer, screen, box, r):
    """The Tera Orb's charge, under the bar: a dot a hit."""
    from src.ui import theme
    top = CHARGE if r["kind"] == "terapagos" else ORB_TURNS
    have = min(top, r["charge"])
    tag = pygame.Rect(box.x, box.bottom + 6, 190, 30)
    pygame.draw.rect(screen, (30, 36, 58), tag, border_radius=10)
    pygame.draw.rect(screen, (236, 92, 140) if have >= top else (110, 116, 140), tag, 2, border_radius=10)
    theme.shadow_text(screen, "TERA ORB", renderer.game.assets.fonts["caption"], tag.x + 12, tag.y + 6, color=(255, 255, 255),
                      shadow=(10, 10, 20))
    for i in range(top):
        c = (tag.right - 20 - (top - 1 - i) * 22, tag.centery)
        pygame.draw.circle(screen, (255, 150, 200) if i < have else (70, 76, 100), c, 8)
        pygame.draw.circle(screen, (255, 255, 255), c, 8, 1)


# ------------------------------------------------------------------------------------------- hits on the boss
def blocks(battle, user, target, move):
    """Does Terapagos's shield stop this status move?"""
    return bool(shield_up(battle) and target is battle.opponent_team[0] and user is not target
                and str(move.get("category") or "").upper() == "STATUS"
                and str(move.get("target") or "") in ("selected-pokemon", "all-opponents", "random-opponent", "all-other-pokemon"))


def hit(battle, user, target, move, damage, lines):
    """A damaging hit that landed: the Tera Orb's charge, the shield's share, nothing past the shield. Returns the damage."""
    r = rules(battle, "terapagos")
    foe = battle.opponent_team[0]
    if not r or damage <= 0 or target is not foe or battle.side_of(user) != "player":
        return damage
    if not battle.is_partner(user) and r["charge"] < CHARGE:
        r["charge"] += 1
        if r["charge"] >= CHARGE:
            lines.append("Your Tera Orb is full of energy again!")
    if not shield_up(battle):
        return damage
    k = THROUGH
    if getattr(user, "_tera_types", None):
        own = str(getattr(user, "tera_type", "") or "").upper()
        k = THROUGH_MATCH if own == "STELLAR" or str(move.get("type") or "").upper() == own else THROUGH_TERA
    return min(max(1, int(damage * k)), max(1, target.current_hp - _floor(foe, r["phase"])))


def _floor(foe, phase):
    return int(round(foe.get_max_hp() * THRESHOLDS[phase]))


def settle(battle):
    """After anyone acts, and at the turn's end: has the shield's share of its HP gone? The shield breaks, and the next phase
    begins. Returns the lines (battle_double._collect_faints, before anyone is counted out)."""
    r = rules(battle, "terapagos")
    if not r or r.get("busy"):
        return []
    foe = battle.opponent_team[0]
    foe.__dict__.pop("pp", None)   # (it never runs out)
    if not shield_up(battle) or foe.current_hp > _floor(foe, r["phase"]):
        return []
    r["busy"] = True
    try:
        return _break(battle, r, foe)
    finally:
        r["busy"] = False


def _set_hp(battle, mon, hp):
    mon.current_hp = int(hp)
    if mon is battle.opponent_pokemon:
        battle.opponent_hp = mon.current_hp
    if mon is battle.player_pokemon:
        battle.player_hp = mon.current_hp


def _break(battle, r, foe):
    name = foe.display_name.upper()
    _set_hp(battle, foe, _floor(foe, r["phase"]))
    lines = ["The shield shattered!"]
    r["phase"] += 1
    act = battle._act_of.get(id(foe))   # (its move of this turn goes with the old shield)
    if act in battle.turn_actions:
        battle.turn_actions.remove(act)
    if r["phase"] == 1:
        mate = battle.p_slots[1]
        if mate is not None and mate.current_hp > 0:
            lines += [f"{name} used ZEN HEADBUTT!", f"{mate.display_name.upper()} took the full force of it!"]
            _set_hp(battle, mate, 0)
    kind = TYPES[r["phase"]]
    if list(foe.types or []) != [kind]:
        foe.types = [kind]
        if getattr(foe, "_tera_types", None):
            foe._tera_types = [kind]   # (its own type, for its moves' boost, goes with it)
        lines.append(f"{name} became the {kind.title()} type!")
    if r["phase"] < len(THRESHOLDS):
        lines += _new_shield(battle, r, foe)
    if r["phase"] == 2:
        lines += _kieran_joins(battle)
    return lines


def _new_shield(battle, r, foe):
    foe.cure_status()
    for mon in [m for m in battle.p_slots + battle.o_slots if m is not None]:
        st = battle.stages(mon)
        for k in st:
            st[k] = 0
    lines = [f"{foe.display_name.upper()} put up another shield! Every stat change was wiped away!"]
    for mon in battle.game.story_manager.player_team:
        if mon is not None and getattr(mon, "_tera_types", None):
            untera(battle, mon)
            lines.append(f"{mon.display_name.upper()}'s Terastallization was undone!")
    battle._gimmicks()["tera_used"]["player"] = False
    r["charge"] = 0
    return lines + ["The Tera Orb ran dry! (Land %d damaging hits to charge it.)" % CHARGE]


def untera(battle, mon):
    """Back to its own types, mid-battle (Terapagos of yours: back to its Terastal Form)."""
    from src.pokemon import forms, items
    mon.types = list(mon._tera_types)
    mon._tera_types = None
    mon.__dict__.pop("_stellar", None)
    mon.__dict__.pop("_stellar_used", None)
    if int(getattr(mon, "id", 0) or 0) == items.TERAPAGOS and forms.is_changed(mon):
        forms.revert_form(mon)
        items.terapagos_form(battle.game.assets, mon, "terastal")
    if mon is battle.player_pokemon:
        battle.player_max_hp, battle.player_hp = mon.get_max_hp(), max(0, mon.current_hp)


def _kieran_joins(battle):
    """Phase 3: Kieran takes the spot beside you, with the five he has left."""
    from src.states.overworld.common import _story_team, _trainer_sprite
    area = getattr(battle, "area_name", None) or battle.game.story_manager.current_area_key
    five = [p for p in _story_team(battle.game, area, dict(KIERAN)) if p is not None]
    for p in five:
        p.current_hp = p.get_max_hp()
    battle.partner_team = list(battle.partner_team) + five   # (Sinistcha stays on the list: knocked out, never sent again)
    battle.partner_name = KIERAN["name"]
    battle.partner_sprite = _trainer_sprite(battle.game, KIERAN["sprite"])
    battle.partner_back = battle._back_sprite(KIERAN["sprite"])
    return ["Kieran: ...I started this. I'm not leaving it to you!", "Kieran stepped up beside you!"]


def tera_ready(battle):
    """False while a boss's rules keep the Tera Orb empty (battle_gimmicks.tera_option)."""
    r = rules(battle)
    return not r or r["charge"] >= (CHARGE if r["kind"] == "terapagos" else ORB_TURNS)


def lost(battle):
    """Beaten by it: the story flags that go back (Terapagos: to before Kieran's battle)."""
    for f in battle.__dict__.get("lost_clears") or ():
        battle.game.story_manager.story_flags.pop(f, None)


# ------------------------------------------------------------------------------------------- the Guardian of Paradise
def _legend(game, spec, level, moves, tera=None):
    from src.pokemon.data import Pokemon
    mon = Pokemon(game.loader.fetch_specific(spec["id"]), game.assets, size_mult=3.125).max_ivs()
    mon.level, mon.moves, mon.is_shiny = level, list(moves), False
    if tera:
        mon.tera_type = tera
    mon.current_hp = mon.get_max_hp()
    return mon


def guardian_battle_class():
    from src.states.battle import TrainerBattleState

    class GuardianBattle(TrainerBattleState):
        """Your ride against the other one: see the module's notes. Your own team waits outside it, as in a Sky Battle."""

        def resolve_turn(self, player_was_correct):
            super().resolve_turn(player_was_correct)
            self.turn_actions.append(self._orb_turn)

        def _orb_turn(self):
            r = self.boss_rules
            if self.opponent_hp <= 0 or self.player_hp <= 0 or r["charge"] >= ORB_TURNS:
                return
            r["charge"] += 1
            me = self.player_pokemon.display_name.upper()
            lines = [(f"Arven: Hold on, {me}! Don't give up!", "Nemona: You can do it! We're all with you!",
                      "Penny: Come on... come on!")[(r["charge"] - 1) % 3]]
            if r["charge"] >= ORB_TURNS:
                lines += ["Your Tera Orb is shining! Every bit of energy in the room is pouring into it!",
                          f"(Now - Terastallize {me}!)"]
                self.setup_action_menu()
                self.action_menu.set_visibility(False)
            self.dialogue_box.reset(lines)
            self.dialogue_box.set_visibility(True)
            self.feedback_timer = 30

        def _use_move(self, attacker, defender, name, *a, **k):
            dmg, lines, eff = super()._use_move(attacker, defender, name, *a, **k)
            if attacker is self.opponent_pokemon and defender is self.player_pokemon \
                    and self.boss_rules["charge"] < ORB_TURNS and dmg >= self.player_hp > 0:
                dmg = self.player_hp - 1   # (it can't fall before the Orb is full)
                lines = list(lines) + [f"{defender.display_name.upper()} held on for its friends!"]
            return dmg, lines, eff

        def tera_option(self):   # (the Orb fills here however it was spent before, starter or not)
            mon = self.player_pokemon
            return bool(mon and self.__dict__.get("boss_rules") and self.boss_rules["charge"] >= ORB_TURNS and not getattr(mon, "_tera_types", None)
                        and not self._gimmicks()["tera_used"].get("player"))

        def open_party_menu(self):
            team = [p.display_name.upper() for p in (self._sky_saved or []) if p is not None][:1]
            self.show_message(["Your Poke Balls won't open! The protection protocol has locked them all.",
                               f"(Only {self.player_pokemon.display_name.upper()}'s opens: it was never yours to begin with.)"]
                              + ([f"({team[0]}'s Poke Ball rattles. It wants to help!)"] if team else []),
                              callback=self.return_to_menu)

        def _open_bag(self):
            self.show_message("The Bag's locked up tight, too! Trust your ride!", callback=self.return_to_menu)

        def _sky_apply(self):
            story = self.game.story_manager
            self._sky_saved = list(story.player_team)
            story.player_team = [self.battle_options["own"]]

        def _sky_soft_loss(self):   # (beaten: back where you stood, to try again)
            return True

        def exit_battle(self, lost=False):
            if lost or not self.player_won:
                self.victory_flag = None
            super().exit_battle(lost=lost)

        def _award_battle_xp(self):   # (it isn't one of your team: nothing to earn)
            return []
    return GuardianBattle


def guardian(game, area=None, dialogue=None, flag="pd_zero_koraidon"):
    """The battle itself: your Koraidon / Miraidon (by side) against the other."""
    from src.world import paldea_version as pv
    spec = GUARDIAN[pv.version(game.story_manager) or "SCARLET"]
    foe = _legend(game, spec, GUARDIAN_LEVEL, spec["foe"])
    foe.held_item = spec["item"]
    own = _legend(game, spec, OWN_LEVEL, spec["own"], spec["own_tera"])
    from src.states.overworld.common import _resolve_lines
    battle = guardian_battle_class()(
        game, [foe], trainer_sprite=None, trainer_class="POKEMON", trainer_name=spec["name"],
        custom_dialogue={k: _resolve_lines(game, v) for k, v in (dialogue or {}).items()}, rewards={"balls": 10},
        battle_type="event", is_boss_battle=True, area_name=area or game.story_manager.current_area_key, victory_flag=flag,
        options={"own": own})
    battle.boss_rules = {"kind": "guardian", "charge": 0}
    set_bar(battle, f"{spec['name']}, the Guardian of Paradise")
    return battle


def event(state, ev, lines, show):
    """{"world": "paldea_bosses", "guardian": true, "flag", "dialogue"}: the Zero Lab's last battle."""
    from src.states.battle import TrainerIntroState
    from src.states.overworld.area_transition import heal_team
    game = state.game
    heal_team(game)
    battle = guardian(game, getattr(state, "area_key", None), ev.get("dialogue"), ev.get("flag"))
    from src.states.overworld.common import _trainer_sprite
    sprite = _trainer_sprite(game, "mon:%d" % battle.opponent_pokemon.id)
    battle.trainer_sprite = sprite
    game.change_state(TrainerIntroState(game, sprite, list(lines or ["..."]), battle))
    return True


# ------------------------------------------------------------------------------------------- Pecharunt
def pecharunt_lines(game):
    """What it makes of who you brought (our words for Scarlet's little extras): Ogerpon, the Loyal Three."""
    with_you = {int(getattr(p, "id", 0) or 0) for p in game.story_manager.player_team if p is not None}
    out = []
    if 1017 in with_you:
        out.append("Pecharunt spotted Ogerpon... and shrank back into its shell, glaring!")
    if with_you & {1014, 1015, 1016}:
        out.append("Pecharunt called out to its old retainer... but it stayed by your side!")
    return out

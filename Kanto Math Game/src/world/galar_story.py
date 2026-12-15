"""Galar's own story mechanics on its walked maps (12-06, batch 1: Sword / Shield's opening, in our words).

{"world": "galar_story", "wild_fixed": [species, level]}: a wild Pokemon that jumps out at a set spot (the Slumbering
Weald's Skwovet and Rookidee, as Shield's script has them on the way in) - a wild battle you can win, run from or catch in.

{"world": "galar_story", "mist": {"id", "level"}}: the Slumbering Weald's mist battle (Shield's MAIN_EV0160). A
Pokemon shown only as "?????" stands in the fog: no move of yours touches it, you can't run, the Bag stays shut, it only
howls, and after three turns the mist swallows everything and the battle ends (Bulbapedia's walkthrough, part 1). Shield's
is Zamazenta, Sword's Zacian (the save's version). Nothing is won or lost; the event's flag says it happened.

{"world": "galar_story", "starter_item": {starter id: item}}: Leon's present by Motostoke's lift (batch 2) - the held
item that powers up your first partner's type (Miracle Seed, Charcoal, Mystic Water: Bulbapedia's walkthrough, part 4).

{"world": "galar_story", "boss": {"id", "level", "flag", "catch"?, "stages"?}}: a wild Pokemon you must beat and can't catch or run from -
Eternatus on the Energy Plant's roof, then its Eternamax form (batch 8; Bulbapedia's walkthrough, part 19: "you can't
throw any balls"). The win sets the flag; the catch afterwards is its own event (a gift: the game's forced catch).
"stages": {"SPE": 6, ...} - its stat stages as the battle opens (G1 12-14: the Isle's first-trial Slowpoke, +6 Speed in
Shield), with "stages_line" said first.
"""
MIST_TURNS = 3
STOW_BADGES, CIRCHESTER_BADGES = ("GHOST", "FIGHTING"), ("ICE", "ROCK")   # (Shield's Leader, Sword's: Allister / Bea, Melony / Gordie)


def condition(story, arg):
    """"world:galar_story:<arg>": version_sword / version_shield (src/world/galar_version.py); badge_stow / badge_circhester -
    Stow-on-Side's or Circhester's badge, whichever Leader this save's version has (Ghost or Fighting, Ice or Rock); diglett_<n> -
    the Isle of Armor's Diglett found, n or more; items:<ITEM>:<n> - n or more of that item in the Bag (the Crown Tundra's
    Dynite Ore, batch 11); steed:ice / steed:shadow - the steed you lured with your carrot (gl_ct_steed); flag:<name>:<value>; count:<prefix>:<n>
    (the Swords of Justice's footprints); lead_holds:<ITEM> (Rock Peak Ruins' Everstone); wins_since:<flag>:<n> (Spiritomb's
    32 trainers, counted from the tombstone's first look - {"count_wins": flag})."""
    from src.world import galar_version
    if arg in ("version_sword", "version_shield"):
        return galar_version.version(story) == arg[8:].upper()
    if arg in ("badge_stow", "badge_circhester"):
        from src.world.hms import _norm
        got = {_norm(b) for b in (story.badges or {}).get("GALAR", [])}
        return bool(got & set(STOW_BADGES if arg == "badge_stow" else CIRCHESTER_BADGES))
    if arg.startswith("diglett_"):   # (the Isle of Armor's Diglett hunt: at least this many found - gl_ioa_dig_<n>, batch 10)
        return sum(1 for k, v in (story.story_flags or {}).items() if v and k.startswith("gl_ioa_dig_")
                   and k[11:].isdigit()) >= int(arg[8:])
    if arg.startswith("items:"):
        item, n = arg[6:].rsplit(":", 1)
        return int((story.inventory or {}).get(item, 0)) >= int(n)
    if arg.startswith("steed:"):
        return (story.story_flags or {}).get("gl_ct_steed") == arg[6:]
    if arg.startswith("flag:"):   # (flag:<name>:<value> - a flag a pick set to that value: Split-Decision's Regi)
        name, val = arg[5:].rsplit(":", 1)
        return str((story.story_flags or {}).get(name)) == val
    if arg.startswith("count:"):   # (count:<prefix>:<n> - n or more flags set that start with prefix: the footprints)
        pre, n = arg[6:].rsplit(":", 1)
        return sum(1 for k, v in (story.story_flags or {}).items() if v is True and k.startswith(pre)) >= int(n)
    if arg.startswith("lead_holds:"):   # (the first Pokemon in the party holds that item: Rock Peak's Everstone)
        team = [p for p in (story.player_team or []) if p is not None and not getattr(p, "is_egg", False)]
        return bool(team) and str(getattr(team[0], "held_item", None) or "").upper() == arg[11:].upper()
    if arg.startswith("wins_since:"):   # (wins_since:<flag>:<n> - n trainer wins since the flag's count was taken)
        name, n = arg[11:].rsplit(":", 1)
        base = (story.story_flags or {}).get(name)
        return isinstance(base, int) and not isinstance(base, bool) and             int((story.story_flags or {}).get("trainer_wins", 0)) - base >= int(n)
    return False


def event(state, ev, lines, show):
    if ev.get("wild_fixed"):
        return _wild_fixed(state, ev, lines)
    if ev.get("mist"):
        return _mist(state, ev, lines)
    if ev.get("starter_item"):
        return _starter_item(state, ev, lines, show)
    if ev.get("boss"):
        return _boss(state, ev, lines)
    if ev.get("tower"):
        return _tower(state, ev)
    if ev.get("cheer_battle"):
        return _cheer_battle(state, ev, lines)
    if ev.get("twig_trade"):   # (Galarica Twigs for a Cuff or a Wreath: G3 12-14)
        return _twig_trade(state, ev, lines, show)
    if ev.get("bp"):   # (Battle Points for a win: the Galarian Star Tournament's, batch 11)
        from src.world import battle_points
        got = battle_points.add_bp(state.game.story_manager, int(ev["bp"]))
        if ev.get("also_flag"):   # (a flag that stays: the Star Tournament won once - gl_gst_won, for the Champion tournaments)
            state.game.story_manager.story_flags[ev["also_flag"]] = True
        show(list(lines or []) + ["You got %d BP!" % got])
        return True
    if ev.get("max_soup"):   # (the Isle's secret armour: Max Soup from the Max Honey - your Urshifu, or Kubfu, can Gigantamax)
        return _max_soup(state, ev, lines, show)
    if ev.get("count_wins"):   # (the Old Cemetery's tombstone: the trainer wins so far, kept in the named flag)
        flags = state.game.story_manager.story_flags
        flags[ev["count_wins"]] = int(flags.get("trainer_wins", 0))
        show(lines or ["..."])
        return True
    show(lines or ["..."])
    return True


URSHIFU_LINE = (891, 892, 8004, 8005)   # (Kubfu, Urshifu and its two styles)


def _max_soup(state, ev, lines, show):
    """{"max_soup": true, "take_item": {...}}: the ingredients go into the pot, and the first Kubfu / Urshifu in your party
    (else your boxes) gets the Gigantamax Factor (Bulbapedia, The Isle of Armor part 6)."""
    story = state.game.story_manager
    for item, n in (ev.get("take_item") or {}).items():
        story.inventory[item] = max(0, int(story.inventory.get(item, 0)) - int(n))
    mons = [p for p in list(story.player_team or []) + list(story.pc_pokemon or [])
            if p is not None and int(getattr(p, "id", 0)) in URSHIFU_LINE]
    if mons:
        mons[0].gmax_factor = True
    show(list(lines or []) if mons else list(lines or [])[:2] + ["(...but there's no Urshifu here to drink it.)"])
    return True


def _back(state, battle):
    if hasattr(state, "_play_data"):   # (a walked route: back to it as it was)
        battle.play_state_data = state._play_data()
    else:
        battle.back_to_town = True


def _wild_fixed(state, ev, lines):
    from src.pokemon.data import Pokemon
    from src.states.battle import WildBattleState
    from src.states.overworld.common import _say_then
    game = state.game
    pid, level = ev["wild_fixed"][:2]
    mon = Pokemon(game.loader.fetch_specific(int(pid)), game.assets, size_mult=3.125)
    mon.level = int(level)
    mon.current_hp = mon.get_max_hp()

    def go():
        battle = WildBattleState(game, mon, getattr(state, "area_key", None) or game.story_manager.current_area_key)
        battle.catch_flag = ev.get("catch_flag")   # (set only if you catch it: Wedgehurst station's Galarian Slowpoke)
        _back(state, battle)
        game.change_state(battle)
    _say_then(state, list(lines or []), go)
    return True


def mist_battle_class():
    from src.states.battle import WildBattleState

    class MistBattle(WildBattleState):
        """The Weald's fog battle: see the module's notes."""
        mist_turns = MIST_TURNS

        def _use_move(self, attacker, defender, name, att_label, def_label, defender_max_hp, defender_hp):
            used = self.game.assets.get_text("used_move", name=att_label, move=name.replace("-", " "))
            if attacker is self.opponent_pokemon:
                return 0, [f"{att_label} let out a piercing howl!", "The mist grew thicker..."], False
            return 0, [used, "...but it passed straight through, as if into the mist!"], False

        def handle_run(self):
            self.show_message("You can't escape! The mist is everywhere!", callback=self.return_to_menu)

        def _open_bag(self):
            self.show_message("There's no time for that!", callback=self.return_to_menu)

        def resolve_turn(self, player_was_correct):
            super().resolve_turn(player_was_correct)
            if self.turn_count >= self.mist_turns:
                self.turn_actions.append(self._mist_over)

        def _mist_over(self):
            self.turn_actions.clear()
            self.show_message(["The mist rolled in thicker than ever...", "Everything went white..."],
                              callback=self.on_flee_complete)

    return MistBattle


def _mist(state, ev, lines):
    from src.pokemon.data import Pokemon
    from src.states.overworld.common import _say_then
    game, b = state.game, ev["mist"]
    pid = int(b["id"])
    if pid in (888, 889):   # (the fog hides this save's own hero: Zacian on Sword, Zamazenta on Shield - Jordan 12-06)
        from src.world import galar_version
        pid = galar_version.info(game.story_manager)["legend_id"]
    raw = dict(game.loader.fetch_specific(pid))
    raw["name"] = raw["display_name"] = b.get("name") or "?????"
    mon = Pokemon(raw, game.assets, size_mult=2.0)
    mon.level = int(b.get("level", 70))
    mon.current_hp = mon.get_max_hp()

    def go():
        battle = mist_battle_class()(game, mon, getattr(state, "area_key", None) or game.story_manager.current_area_key,
                                     is_boss_battle=True)
        _back(state, battle)
        game.change_state(battle)
    _say_then(state, list(lines or []), go)
    return True


def _starter_item(state, ev, lines, show):
    from src.states.overworld.common import _region_starter_id
    game = state.game
    sid = _region_starter_id(game)
    fam = {811: 810, 812: 810, 814: 813, 815: 813, 817: 816, 818: 816}
    item = ev["starter_item"].get(str(fam.get(int(sid or 0), sid))) or "CHARCOAL"
    bag = game.story_manager.inventory
    bag[item] = bag.get(item, 0) + 1
    name = item.replace("_", " ").title()
    show(list(lines or []) + ["Leon: Here - a little something for your partner. It'll power up its moves!",
                              "{} received a {}!".format(getattr(game, "player_name", None) or "You", name)])
    return True


# G14 (12-15): the boss battles fought as Max Raids, partners as Bulbapedia has them - Sordward and Shielbert's Dynamax
# Pokemon at Turffield, Hulbury and Motostoke with Hop, Piers and the Leader (Stow-on-Side, Circhester and Hammerlocke
# you fight with your own party, as in Shield); Eternamax Eternatus with Hop and the crowned Zacian and Zamazenta
# (their levels and moves ours: Lv 70, their learnsets; Hop's ace his starter's last form, Lv 60).
RAID_KOS = 4
HOP_ACE = {810: 818, 813: 812, 816: 815}   # (your starter -> Hop's: the one yours is strong against)
_PIERS = {"name": "Piers", "sprite": "piers.png", "id": 862, "level": 62,
          "moves": ["CROSS-CHOP", "SNARL", "THROAT-CHOP", "SHADOW-CLAW"]}
_HOP_MOVES = {818: ["SNIPE-SHOT", "SUCKER-PUNCH", "LIQUIDATION"], 812: ["DRUM-BEATING", "SLAM", "UPROAR"],
              815: ["DOUBLE-EDGE", "HEADBUTT", "PYRO-BALL", "AGILITY"]}
RAID_PARTNERS = {
    "pg_milo": [{"name": "Milo", "sprite": "milo.png", "id": {"SWORD": 841, "SHIELD": 842}, "level": 62,
                 "moves": {"SWORD": ["GRAV-APPLE", "DRAGON-PULSE", "DRAGON-DANCE", "SEED-BOMB"],
                           "SHIELD": ["APPLE-ACID", "DRAGON-PULSE", "ROUND", "IRON-DEFENSE"]}}],
    "pg_nessa": [{"name": "Nessa", "sprite": "nessa.png", "id": 834, "level": 62,
                  "moves": ["LIQUIDATION", "JAW-LOCK", "BODY-SLAM", "ROCK-TOMB"]}],
    "pg_kabu": [{"name": "Kabu", "sprite": "kabu.png", "id": 851, "level": 62, "moves": ["FIRE-SPIN", "CRUNCH", "X-SCISSOR"]}],
    "eternamax": [{"name": "Ally", "sprite": None, "id": 8001, "level": 70},   # ("Ally's ZACIAN": no trainer)
                  {"name": "Ally", "sprite": None, "id": 8002, "level": 70}],
}


def raid_partners(story, key):
    """The partners' list for battle_many.raid_partners: Hop first (his ace by your starter), then the rest."""
    from src.world import galar_version
    v = galar_version.version(story)
    ace = HOP_ACE.get(int(story.story_flags.get("starter_galar") or 810), 818)
    out = [{"name": "Hop", "sprite": "hop.png", "id": ace, "level": 60, "moves": list(_HOP_MOVES[ace])}]
    if key != "eternamax":
        out.append(dict(_PIERS))
    for p in RAID_PARTNERS.get(key, []):
        q = dict(p)
        for k in ("id", "moves"):
            if isinstance(q.get(k), dict):
                q[k] = q[k].get(v) or next(iter(q[k].values()))
        out.append(q)
    return out


def _boss(state, ev, lines):
    from src.pokemon.data import Pokemon
    from src.states.battle import WildBattleState
    from src.states.overworld.common import _say_then
    game, b = state.game, ev["boss"]
    mon = Pokemon(game.loader.fetch_specific(int(b["id"])), game.assets, size_mult=2.0)
    mon.level = int(b.get("level", 60))
    mon.current_hp = mon.get_max_hp()

    class BossBattle(WildBattleState):
        def handle_run(self):
            self.show_message("There's no running from this one!", callback=self.return_to_menu)

        def return_to_menu(self):
            if b.get("stages") and not self.__dict__.get("_gl_staged") and self.opponent_team:
                self._gl_staged = True   # (once, as the battle opens - Galar's own, no engine change)
                foe = self.opponent_team[0]
                changes = [[self.TOTEM_STATS.get(str(k).upper(), str(k).upper()), int(n)] for k, n in b["stages"].items()]
                lines = ([b["stages_line"]] if b.get("stages_line") else []) + self.change_stages(foe, changes)
                if lines:
                    self.show_message(lines, callback=self.return_to_menu)
                    return
            super().return_to_menu()

    def go():
        battle = BossBattle(game, mon, getattr(state, "area_key", None) or game.story_manager.current_area_key,
                            is_boss_battle=True)
        battle.no_catch = not b.get("catch")   # (no balls: the win goes through trigger_outro and sets the flag;
        #  "catch": a legend you may catch - the flag on the catch, or on a win with its rematch the next day)
        battle.victory_flag = b.get("flag")
        if b.get("partners"):   # (G14 12-15: a Max Raid with partners beside you - Bulbapedia's stadium pages, part 19)
            from src.states import battle_many
            battle_many.give_raid_partners(battle, raid_partners(game.story_manager, b["partners"]), kos=RAID_KOS)
        if b.get("win_lines"):   # (after the win: the post-game stadiums' Leaders hand over their rare League Cards)
            who = getattr(game, "player_name", None) or "You"
            battle.win_lines = [str(x).replace("{player_name}", who) for x in b["win_lines"]]
        _back(state, battle)
        game.change_state(battle)
    _say_then(state, list(lines or []), go)
    return True


# Team Yell's cheers in Wyndon (G2 12-14; Bulbapedia's walkthrough, part 17): Macro Cosmos's Eric, three times, and after
# the first turn of each battle Marnie and Team Yell cheer you on - Speed, then Defense and Sp. Def, then Attack and
# Sp. Atk, two stages each on your Pokemon out. Galar's own: the battle's turn-end hook is wrapped on this battle only.
CHEERS = {"galar_wy_eric_1": ("SPEED",), "galar_wy_eric_2": ("DEFENSE", "SPDEF"), "galar_wy_eric_3": ("ATTACK", "SPATK")}
CHEER_LINE = "Marnie and Team Yell are cheering you on!"


def cheer(battle, stats):
    """Wrap this battle's turn-end hook: the cheer once, at the end of the first turn your Pokemon is still standing."""
    orig = battle._turn_quiz

    def turn_end():
        if not battle.__dict__.get("_gl_cheered") and battle.turn_count >= 1 and battle.player_pokemon \
                and battle.player_hp > 0 and battle.opponent_hp > 0:
            battle._gl_cheered = True
            out = [CHEER_LINE] + battle.change_stages(battle.player_pokemon, [[s, 2] for s in stats])
            battle.phase = "RESOLVE_TURN"
            battle.dialogue_box.reset(out)
            battle.dialogue_box.set_visibility(True)
            battle.feedback_timer = 30
            return True
        return orig()
    battle._turn_quiz = turn_end
    return battle


def _twig_trade(state, ev, lines, show):
    """{"twig_trade": {"need": 8, "give": "GALARICA_CUFF", "flag": ..., "done": [...], "short": [...]}}: Shield's two
    women who weave Galarica Twigs - the Workout Sea's Cuff for eight, the Roaring-Sea Caves' Wreath for fifteen. Once each."""
    from src.pokemon import forms
    story = state.game.story_manager
    t = ev["twig_trade"]
    if story.story_flags.get(t["flag"]):
        show(list(t.get("done") or ["..."]))
        return True
    have = int(story.inventory.get("GALARICA_TWIG", 0) or 0)
    need = int(t["need"])
    if have < need:
        show(list(lines or []) + [line.replace("{need}", str(need)).replace("{have}", str(have))
                                  for line in (t.get("short") or [])])
        return True
    story.inventory["GALARICA_TWIG"] = have - need
    story.inventory[t["give"]] = story.inventory.get(t["give"], 0) + 1
    story.story_flags[t["flag"]] = True
    show(list(lines or []) + ["You handed over %d Galarica Twigs." % need] + list(t.get("thanks") or [])
         + ["%s received the %s!" % (getattr(state.game, "player_name", "You"), forms.item_label(t["give"]).upper())])
    return True


def _cheer_battle(state, ev, lines):
    """{"world": "galar_story", "cheer_battle": a story_events key}: that event's battle, with Team Yell's cheer."""
    from src.world import story_events as _se
    from src.states.overworld.common import _start_event_battle, _resolve_lines
    game, key = state.game, ev["cheer_battle"]
    base = _se.EVENTS[key]
    pre = _resolve_lines(game, list(lines or []) + list(base.get("lines") or []))
    intro = _start_event_battle(game, game.story_manager.current_area_key, dict(base["battle"], _intro_lines=pre or None),
                                base.get("flag"))
    cheer(getattr(intro, "next_state", None) or intro, CHEERS.get(key, ()))
    game.change_state(intro)
    return True


def _tower(state, ev):
    """{"world": "galar_story", "tower": "gtower" | "gtower2"}: Wyndon's Battle Tower desk (batch 9) - the streak's next battle
    (src/world/frontier.py's Galar facilities) from the walked town: healed first, no whiting out, BP for each win, Leon at
    the end of the streak (as Kalos's Maison, kalos_story._maison)."""
    from src.world import frontier
    from src.states.overworld.common import _say_then, _start_event_battle
    game, fac = state.game, ev["tower"]
    able = [p for p in game.story_manager.player_team if p is not None and not getattr(p, "is_egg", False)]
    if fac in frontier.DOUBLES and len(able) < 2:
        return _say_then(state, ["Double Battles take at least two Pokemon. Bring more, then come back."], lambda: None) or True
    frontier.heal(game)
    info = frontier.next_trainer(game, fac)
    intro = _start_event_battle(game, game.story_manager.current_area_key, dict(info, _intro_lines=["..."]), None)
    battle = getattr(intro, "next_state", None) or intro
    battle.frontier = fac
    _say_then(state, frontier.intro_lines(game, fac), lambda: game.change_state(intro))
    return True

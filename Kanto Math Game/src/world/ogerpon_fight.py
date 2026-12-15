"""Ogerpon at the Dreaded Den, one continuous fight (Jordan 12-09: "Ogerpon as one continuous fight, which needs new battle
code").

How The Teal Mask stages it (IGN, "Fighting and Capturing Ogerpon"; Bulbapedia, Dreaded Den): after Kieran's last battle,
Ogerpon battles you in all four of its masks, one after another, in a single battle. Each time its HP runs out it gets
back up - remembering its time with you - in a fresh mask, Terastallized in that mask's type, at full HP; your Pokemon
stay as they are. Hearthflame (Fire), Wellspring (Water), Cornerstone (Rock), then the Teal Mask (Grass). Knocked out in
the last, it can be caught.

The battle engine's phases (src/states/battle.py, battle.phases) do the comeback; this module builds the battle:
{"world": "ogerpon_fight", "level": n, "lines": [...]} - a story event (story_events.py's kitakami_ogerpon_hearthflame).
Beaten in the Teal Mask, the three mask flags are set (the map's later Ogerpon events step aside) and the battle's own
victory flag, pd_kt_ogerpon, follows as any legend's: caught, or back another day (legend_back) if you let it go."""
EVENT_HANDLES = ("flag",)

OGERPON = 1017
VICTORY = "pd_kt_ogerpon"
HP_MULT = 1.7   # (170% of its HP in each mask, as in Scarlet; its own again once caught - battle.py; F8 12-12)
MASK_FLAGS = ("pd_kt_og_hearthflame", "pd_kt_og_wellspring", "pd_kt_og_cornerstone")
# The four phases, in the game's order; embody: Embody Aspect's stat (Bulbapedia, Ogerpon: Teal Speed, Wellspring Sp. Def,
# Hearthflame Attack, Cornerstone Defense)
PHASES = [
    {"mask": "HEARTHFLAME_MASK", "tera": "FIRE", "embody": "ATK"},
    {"mask": "WELLSPRING_MASK", "tera": "WATER", "embody": "SPD",
     "lines": ["Ogerpon staggers... then gets back up, remembering your journey together!",
               "Ogerpon put on the Wellspring Mask!"]},
    {"mask": "CORNERSTONE_MASK", "tera": "ROCK", "embody": "DEF",
     "lines": ["Ogerpon won't give up! It's back on its feet!", "Ogerpon put on the Cornerstone Mask!"]},
    {"mask": None, "tera": "GRASS", "embody": "SPE",
     "lines": ["Ogerpon rises one last time - in the Teal Mask, its own!"]},
]


def make(game, level):
    """Ogerpon at this level, full HP (a boss's size, as the legends met on the map)."""
    from src.pokemon.data import Pokemon
    raw = game.loader.fetch_specific(OGERPON, "normal")
    raw["name"] = raw["display_name"] = "Ogerpon"
    mon = Pokemon(raw, game.assets, size_mult=2.0)
    mon.level = int(level)
    mon.is_shiny = False
    mon.moves = (["IVY-CUDGEL", "LOW-KICK", "SLAM", "GRASSY-TERRAIN"] if mon.level >= 50   # (Scarlet's battle table, F8 12-12)
                 else ["IVY-CUDGEL", "SLAM", "GROWTH", "VINE-WHIP"])
    mon.__dict__["_hp_mult"] = HP_MULT
    mon.current_hp = mon.get_max_hp()
    return mon


MASK_LOOK = {"HEARTHFLAME_MASK": "fire_mask", "WELLSPRING_MASK": "water_mask", "CORNERSTONE_MASK": "rock_mask"}
# (each mask's own walking sheet, assets/graphics/dungeon/followers/1017_<look>.png - the Paldea branch's, 12-09)


def view(game, battle):
    """Fought where you stand, as Scarlet fights it (Jordan 12-09, "the Ogerpon fight in 3D"): the map you walked as the
    battle's place - the live 3D den - Ogerpon's walking sprite at its own size, wearing the mask it has on; the Titans'
    view (src/states/overworld/titan_view.py), alone and not giant. None with no map to draw it from."""
    from src.states.overworld import titan_view as tv
    from src.vfx import animations

    class OgerponView(tv.TitanView):
        GIANT = 0.30   # (Ogerpon's 1.2 m, close to the camera: not a Titan's tower)

        def _snap(self):
            """The den without its own Ogerpon figure (the battle draws it) or the place's name banner: the den's Ogerpon
            entries step aside by their flags, so those are set for the one picture and put back."""
            flags = self.play.game.story_manager.story_flags
            keep = {f: flags.get(f) for f in MASK_FLAGS + (VICTORY,)}
            banner = getattr(self.play, "banner", None)
            for f in keep:
                flags[f] = True
            if banner is not None:
                self.play.banner = 0
            try:
                return super()._snap()
            finally:
                for f, v in keep.items():
                    if v is None:
                        flags.pop(f, None)
                    else:
                        flags[f] = v
                if banner is not None:
                    self.play.banner = banner

        def sprite(self, pokemon, side):
            if side != "player" and int(getattr(pokemon, "id", 0) or 0) == OGERPON:
                form = MASK_LOOK.get(getattr(pokemon, "held_item", None))
                if form:   # (the mask it has on now: its own sheet, else the Teal Mask's)
                    class _Look:
                        id, is_shiny, meta_id, gender = OGERPON, False, None, None
                    _Look.form = form
                    img = self.play._follower_img(_Look(), (0, 1))
                    if img is not None:
                        return self._scaled(("foe", form, (tv.pygame.time.get_ticks() // 160) % 4), img, self.game.height * self.GIANT)
            return super().sprite(pokemon, side)

    play = tv.find_play(game)
    if play is None:
        return None
    try:
        v = OgerponView(play, battle, 1, None)
        battle.titan_view = animations.LOOK = v
        battle.background = v.background()
    except Exception:   # (the map couldn't be drawn: the battle's own picture stays)
        return None
    return v


def phases_done(battle):
    """The Teal Mask knocked out: every mask beaten (the map's step-by-step Ogerpon events step aside)."""
    flags = battle.game.story_manager.story_flags
    for f in MASK_FLAGS:
        flags[f] = True


def build(game, level, area=None):
    """The battle: a wild boss battle you can catch Ogerpon in at the end, in four phases."""
    from src.states.battle import WildBattleState
    mon = make(game, level)
    battle = WildBattleState(game, mon, area or game.story_manager.current_area_key, is_boss_battle=True)
    battle.victory_flag = VICTORY
    battle.back_to_town = True
    from src.world import paldea_bosses
    paldea_bosses.set_bar(battle, "Ogerpon")   # (the wide HP bar along the top)
    battle.phases = [dict(p) for p in PHASES]
    battle.phases_done = phases_done
    # (the battle has met its Pokemon already as it was made: the first mask now, its lines as the battle opens)
    battle.__dict__.setdefault("_form_msgs", []).extend(battle._phase_open(battle.opponent_pokemon))
    return battle


def event(state, ev, lines, show):
    from src.states.overworld.area_transition import heal_team
    from src.states.overworld.common import _say_then
    game = state.game
    heal_team(game)   # (as Kieran's battle before it: your team fresh for Ogerpon)

    def go():
        battle = build(game, int(ev.get("level") or 20), getattr(state, "area_key", None))
        view(game, battle)
        game.change_state(battle)
    _say_then(state, list(lines or []), go)
    return True

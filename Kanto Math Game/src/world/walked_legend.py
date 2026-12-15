"""A legendary (or another lone Pokemon) met on a walked map: a wild boss battle you can catch it in (Kalos batch 14d; its own
module since 12-12, for Lumiose, Paldea and Kitakami alike)."""
import datetime


def event(state, ev, lines, show):
    """{"world": "walked_legend", "legend": {"id", "name", "level", "victory_flag", "form"?, "rematch"?, "hp_mult"?, "title"? (the
    wide boss bar, its words), "moves"?, "mint"? (its nature), "tera"?, "no_shiny"?, "worn"? (lines as it's worn out),
    "base_stats"? (its own stats: a form the loader keeps only a name and picture for - Zygarde's 10% Forme), "hp_forms"? (it
    changes form as it's worn down: src/states/battle_hp_forms.py - Z-A's Zygarde, 12-14)}}: a legendary met on a walked Lumiose map
    (Legends: Z-A's Xerneas, Yveltal, Zygarde; batch 14d) - a wild boss battle you can catch it in, as a route's BOSS button
    gives (a beaten, uncaught one is back the next day: legend_back), then back to the map. Towns have no BOSS button."""
    from src.pokemon.data import Pokemon
    from src.states.battle import WildBattleState
    from src.states.overworld.common import _say_then
    b, game = ev["legend"], state.game
    raw = game.loader.fetch_specific(int(b["id"]), b.get("form") or "normal")   # (Zygarde's Complete Forme)
    raw["name"] = raw["display_name"] = b.get("name") or raw.get("name")
    mon = Pokemon(raw, game.assets, size_mult=2.0)
    mon.level = int(b["level"])
    mon._set_tera = True   # (a set encounter: no shimmering wild Tera on top - zpower.wild_tera, 12-15)
    if b.get("hp_mult"):   # (a boss with more HP: Kitakami's Bloodmoon Beast, five times - F6 12-12; taken off on a catch, battle.py)
        mon.__dict__["_hp_mult"] = int(b["hp_mult"])
    if b.get("moves"):
        mon.moves = list(b["moves"])
    if b.get("mint"):
        mon.mint = b["mint"]
    if b.get("tera"):   # (its Tera Type: Snacksworth's legends, 12-12)
        mon.tera_type = b["tera"]
    if b.get("no_shiny"):
        mon.is_shiny = False
    if b.get("base_stats"):
        mon.base_stats = dict(b["base_stats"])
    if b.get("fog"):   # (the Black Fog, at the area key given: as strong as your strongest, and back some days - black_fog.py)
        from src.world import black_fog
        mon.level = black_fog.level(game.story_manager)
    mon.current_hp = mon.get_max_hp()

    def go():
        battle = WildBattleState(game, mon, getattr(state, "area_key", None) or game.story_manager.current_area_key,
                                 is_boss_battle=True)
        battle.victory_flag = b["victory_flag"]
        battle.back_to_town = True
        if b.get("fog"):
            game.story_manager.story_flags.pop(b["victory_flag"], None)
            game.story_manager.story_flags["black_fog_back_" + b["fog"]] = datetime.date.today().isoformat()
        if b.get("no_catch"):   # (beaten, not caught; "won": what's said then, "rewards": what it leaves)
            battle.no_catch = True
            battle.win_lines = list(b.get("won") or [])
            battle.boss_rewards = dict(b.get("rewards") or {})
        if b.get("hp_forms"):
            battle.battle_options["hp_forms"] = [dict(st) for st in b["hp_forms"]]
        battle.worn_lines = list(b.get("worn") or ())
        if b.get("title"):   # (Paldea's bosses: F8 12-12)
            from src.world import paldea_bosses
            paldea_bosses.set_bar(battle, b["title"])
            if mon.id == 1025:
                battle.__dict__.setdefault("_form_msgs", []).extend(paldea_bosses.pecharunt_lines(game))
        if b.get("rematch"):   # (not a legendary, but back the next day if beaten and not caught, as one is: Kitakami's
                               #  Bloodmoon Ursaluna, 12-09 - a catch takes the flag away again, battle.py)
            game.story_manager.story_flags[f"legend_rematch_{b['victory_flag']}"] = datetime.date.today().toordinal()
        game.change_state(battle)
    _say_then(state, list(lines or []), go)
    return True

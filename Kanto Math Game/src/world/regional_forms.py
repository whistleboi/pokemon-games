# [REF-0081: Regional forms everywhere]
"""
Regional forms (Alolan, Galarian, Hisuian, Paldean) live in their home region. Once the
player has caught every form from one region, those forms start turning up everywhere
else too: wherever the ordinary counterpart can be found, the regional form joins the
pool at about 1% (like Kanto and Johto's hand-placed 1% regional forms).

Hisuian forms are only found in Hisui until then: its own region since 12-01 (Legends: Arceus, region HISUI); the menu-era
Hisui places (Sinnoh areas with `"subregion": "HISUI"`) count as Hisui too until the walked Hisui replaces them.
"""
FORM_REGIONS = {"alolan": "Alolan", "galarian": "Galarian", "hisuian": "Hisuian", "paldean": "Paldean"}
SPAWN_SHARE = 0.01
HISUI_ONLY_EVOLUTIONS = {899, 900, 901, 902}  # Wyrdeer, Kleavor, Ursaluna, Basculegion


def form_sets(game):
    """{form: {smart_id: base_id}} from FORM_MAP."""
    cache = getattr(game, "_form_sets", None)
    if cache is None:
        cache = {f: {} for f in FORM_REGIONS}
        for sid, m in game.loader.area_data.get("FORM_MAP", {}).items():
            if m.get("form") in cache and m.get("id"):
                cache[m["form"]][int(sid)] = int(m["id"])
        game._form_sets = cache
    return cache


def caught_ids(game):
    return {int(v["id"]) for v in game.data.data.get("pokedex", {}).values()
            if isinstance(v, dict) and str(v.get("id", "")).isdigit()}


def complete(game, form):
    forms = form_sets(game).get(form, {})
    return bool(forms) and set(forms) <= caught_ids(game)


def unlocked(game):
    flags = game.story_manager.story_flags
    return [f for f in FORM_REGIONS if flags.get(f"forms_complete_{f}")]


# Home region of each regional form (Hisui: its own region from 12-01).
FORM_HOME = {"alolan": "ALOLA", "galarian": "GALAR", "hisuian": "HISUI", "paldean": "PALDEA"}


def _here(game):
    """The region whose forms are at home here: the current region, HISUI in the menu-era Hisui places (Sinnoh areas)."""
    return "HISUI" if in_hisui(game) else game.story_manager.get_current_region()


def counts_for_area(game, pid):
    """Whether a species in an area's pool counts toward "Area Complete!" (Jordan, 11-02): the
    region's own Pokemon and its own regional forms (Alolan ones in Alola), never another region's
    forms (Hoenn's Galarian Zigzagoon) or the other special forms."""
    pid = int(pid)
    mapping = game.loader.area_data.get("FORM_MAP", {}).get(str(pid))
    if mapping:
        home = FORM_HOME.get(str(mapping.get("form", "")).lower())
        return bool(home) and home == _here(game)
    return pid < 2000


# Kanto and Johto stay Gen 1-2 until the player has played later regions ("Kanto stays Kanto",
# "Johto stays Johto"), and so do the Orange Islands; the later regions keep their mixed pools.
CLASSIC_REGIONS = ("KANTO", "JOHTO", "ORANGE")
# (The Sinjoh Ruins are a Sinnoh sub-region, "region": "SINNOH", reached from Johto's Ruins of Alph
# once the player is Sinnoh Champion, so they keep Sinnoh's mixed pools: no Johto filter there.)


def _in_kanto(game):
    """True in Kanto, Johto or the Orange Islands (the regions that keep later regions' Pokemon out)."""
    return game.story_manager.get_current_region() in CLASSIC_REGIONS


# Regions whose own games put other regions' forms in the wild (Kitakami's and the Terarium's
# Alolan, Galarian and Hisuian Pokemon in Scarlet/Violet's DLC).
FORMS_IN_THE_WILD = {"PALDEA"}


def form_allowed(game, form):
    """Another region's forms only show up once the player has been there (Hoenn's hand-placed
    Galarian Zigzagoon included, Jordan 10-29), except where the region's own game has them."""
    home = FORM_HOME.get(str(form).lower())
    region = _here(game)
    if not home or region == home or region in FORMS_IN_THE_WILD:
        return True
    if game.story_manager.story_flags.get(f"forms_complete_{str(form).lower()}"):
        return True  # every form of that region caught: they turn up everywhere (extend_pool)
    return home in game.story_manager.visited_regions()


# Sub-regions that open a later region's Pokemon early (the Sevii Islands: Johto's, as in FireRed).
SUBREGION_OPENS = {"SEVII": {"JOHTO"}}


def species_allowed(game, pid):
    """In Kanto and Johto, a wild Pokemon from a later region (or another region's form) only
    shows up once the player has played that region. Other regions keep their mixed pools."""
    if not _in_kanto(game):
        return True
    pid = int(pid)
    opens = SUBREGION_OPENS.get(game.story_manager.get_current_area_data().get("subregion"), set())
    mapping = game.loader.area_data.get("FORM_MAP", {}).get(str(pid))
    if mapping:
        return form_allowed(game, mapping.get("form")) and species_allowed(game, mapping.get("id", pid))
    from src.pokemon import evolution
    return evolution.evolution_allowed(game, pid) or evolution.native_region(game, pid) in opens


def restrict(game, pool):
    """Drop Pokemon the player can't meet here yet (see species_allowed). Outside Kanto, Johto and
    Orange only other regions' forms are dropped (see form_allowed)."""
    if not pool:
        return pool
    if not _in_kanto(game):
        fm = game.loader.area_data.get("FORM_MAP", {})
        out = {k: v for k, v in pool.items() if form_allowed(game, (fm.get(str(k)) or {}).get("form"))}
        return out or pool
    out = {k: v for k, v in pool.items() if species_allowed(game, k)}
    return out or pool


def extend_pool(game, pool):
    """Add unlocked regional forms (about 1%) wherever their counterpart is in the pool,
    then keep Kanto free of Pokemon from regions not played yet."""
    forms = unlocked(game)
    if not pool or not forms:
        return restrict(game, pool)
    total = sum(pool.values()) or 1
    out = dict(pool)
    for form in forms:
        for sid, base in form_sets(game)[form].items():
            if str(base) in pool and str(sid) not in out:
                out[str(sid)] = max(total * SPAWN_SHARE, 0.5)
    return restrict(game, out)


def check_completion(game):
    """After a catch: unlock any region whose forms are now all caught. Returns message lines."""
    flags = game.story_manager.story_flags
    lines = []
    for form, label in FORM_REGIONS.items():
        if not flags.get(f"forms_complete_{form}") and complete(game, form):
            flags[f"forms_complete_{form}"] = True
            lines += [f"You've caught every {label} form!",
                      f"{label} Pokemon may now appear anywhere their usual forms live."]
    return lines


def in_hisui(game):
    """In Hisui: the walked region (HISUI) or a menu-era Hisui place (a Sinnoh area with "subregion": "HISUI")."""
    s = game.story_manager
    return s.get_current_area_data().get("subregion") == "HISUI" or s.get_current_region() == "HISUI"


def hisuian_entry(game, target_id):
    """'NAME_HISUIAN' if the target has a Hisuian form (evolving inside Hisui), else None."""
    for sid, base in form_sets(game)["hisuian"].items():
        if base == target_id:
            name = game.assets.pokemon_names.get(str(target_id), "").upper()
            return f"{name}_HISUIAN" if name else None
    return None

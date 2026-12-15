"""HMs (Kanto through Kalos): each Gym hands out the HM its badge unlocks in the games, and the
story gates check for the HM (Cut trees, Surf routes, Flash caves, Whirlpool...). Kanto's are all
story gifts, where FireRed hands them out (Cut: the S.S. Anne's captain; Flash: Route 2's aide; Fly:
Route 16's house; Surf: the Safari Zone's Secret House; Strength: the Warden), each used outside
battle only with FireRed's badge (USE_BADGE; Jordan 11-16).

Alola, Galar and Paldea have no HMs; their gates use their own story steps instead."""

# Region -> badge (normalised, see _norm) -> HM item key. Badges without one are left out.
HM_BY_BADGE = {
    "KANTO": {},  # (all story gifts: Cut the S.S. Anne's captain, Fly Route 16's house, Strength the Warden 11-07; Surf the Safari Zone's Secret House 11-16)
    "JOHTO": {
              },   # (Waterfall: an item ball in the Ice Path, HGSS)
    # (Hoenn's Rock Smash, Strength and Fly are story gifts before their badges: Wally's uncle in Mauville,
    # the rival on Route 112 and on Route 119; Jordan, 11-06: one source for each key item in a region)
    "HOENN": {},   # (11-23, Jordan H5: every HM from ORAS's own giver on the maps - Cut the Cutter in Rustboro, Flash Granite
    #              Cave's hiker, Surf Wally's father after Norman, Dive Steven in Mossdeep, Waterfall Wallace's prize)
    "SINNOH": {},   # (11-24: Rock Climb is Platinum's ball on Route 217, not the Icicle Badge's; 11-25, S8: Waterfall is Jasmine's on Sunyshore's beach after Volkner, not the Beacon Badge's)
    # (11-24 cleanup, Platinum's givers: Rock Smash from the Oreburgh Gate hiker after the Coal Badge, Cut from Cynthia in Eterna
    #  after the Forest Badge, Defog lying in the Solaceon Ruins - not the badges, which gave each a second time)
    # (11-24, Sinnoh S5, Jordan: Strength is Platinum's - Riley on Iron Island - not Byron's Mine Badge; Barry waits at the
    #  Canalave Library till you have it)
    # (11-24, Sinnoh S4: Fly is Platinum's - the ball beside Looker in the Galactic Warehouse, after the raid - not Maylene's;
    #  Surf is Platinum's too - Cynthia's grandmother in the Celestic ruins, after the Old Charm - not Fantina's)
    # (11-20, Black 2 / White 2: every HM is a story gift - Cut from Roxie at Virbank's docks, Strength from Hugh in the
    #  Castelia Sewers, Fly from Bianca on Route 5, Surf from Cheren on Route 6, Waterfall from N at Victory Road, Dive from
    #  Hugh in Undella after the League. Until each batch builds its gift, the badge just before stands in; Cut is the
    #  docks event (batch 2). BW's table gave Cheren's Basic Badge Strength.)
    "UNOVA": {},   # (11-24, batch 10a: Waterfall is N's gift at Victory Road's entrance now, like the rest)
    # (11-30, Kalos batch 6: Surf and Fly are X's story gifts - Surf from your rival at Shalour's gate after Korrina's
    #  Mega Lucario, Fly from Sycamore in Coumarine's Seaside Station - not the Rumble and Plant Badges)
    #  (batch 11: Waterfall is Shauna's gift on Route 19's bridge, after the three friends' battles - not the Fairy Badge)
    "KALOS": {},   # (X: Cut is the Parfum Palace garden's ball, not the Bug Badge's - 11-30; 12-01: Strength is Grant's own
    #              gift in Cyllage (xy_strength), used once you hold his Cliff Badge - USE_BADGE - not given again by it)
}

# HMs handed out by the story, used only once a badge allows it (HGSS: Elder Li's Flash works after the Zephyr Badge, the
# charcoal maker's Cut after the Hive Badge; Jordan 11-15: "true to cannon").
USE_BADGE = {"KANTO": {"HM_CUT": "CASCADE", "HM_FLY": "THUNDER", "HM_SURF": "SOUL", "HM_STRENGTH": "RAINBOW", "HM_FLASH": "BOULDER", "HM_ROCK_SMASH": "MARSH", "HM_WATERFALL": "VOLCANO"},   # (FireRed's own; Jordan 11-16)
             "ORRE": {"HM_FLY": "PYRITE"},   # (neither Orre game has Fly; Jordan 11-21: Fly in Orre after the first badge, HM Fly in Pyrite)
             "HOENN": {"HM_CUT": "STONE", "HM_ROCK_SMASH": "DYNAMO", "HM_STRENGTH": "HEAT", "HM_SURF": "BALANCE", "HM_FLY": "FEATHER", "HM_DIVE": "MIND", "HM_WATERFALL": "RAIN"},   # (ORAS's own; Flash is a TM there, no badge. Jordan 11-23, Hoenn H5)
             "SINNOH": {"HM_ROCK_SMASH": "COAL", "HM_CUT": "FOREST", "HM_FLY": "COBBLE", "HM_DEFOG": "FEN", "HM_SURF": "RELIC", "HM_STRENGTH": "MINE", "HM_ROCK_CLIMB": "ICICLE", "HM_WATERFALL": "BEACON"},   # (Platinum's; Jordan 11-24)
             "KALOS": {"HM_STRENGTH": "CLIFF"},   # (Grant: "To use it outside battle you'll need my Gym's Badge"; 12-01)
             "JOHTO": {"HM_FLASH": "ZEPHYR", "HM_CUT": "HIVE", "HM_ROCK_SMASH": "ZEPHYR", "HM_SURF": "FOG", "HM_STRENGTH": "PLAIN", "HM_FLY": "STORM", "HM_WHIRLPOOL": "GLACIER", "HM_WATERFALL": "RISING"}}   # (Surf: the Dance Theater's gentleman, HGSS)   # (Rock Smash: the man on Route 36, after Sudowoodo)


# A region's own key item doing an HM's job on the map (Alola has no HMs - Jordan 11-30, questions/ALOLA.md 9: the Ride
# Pager's rides as key items, each from where USUM gives it: Lana's Lapras Paddle at Brooklet Hill swims the water).
RIDE_ITEMS = {"ALOLA": {"HM_SURF": "LAPRAS_PADDLE"}}
# Rides registered to the Ride Pager by a story flag, doing an HM's job on the map (12-01, ROADMAP_ALOLA 18a): Tauros
# Charge smashes the ride rocks (Hala, after the grand trial), Machamp Shove moves the boulders (Hapu's grandmother).
RIDE_FLAGS = {"ALOLA": {"HM_ROCK_SMASH": "al_ride_tauros", "HM_STRENGTH": "al_ride_machamp"},
              # (X: while you ride Route 9's Rhyhorn or Route 17's Mamoswine, it smashes the rocks in its way; 12-01)
              "KALOS": {"HM_ROCK_SMASH": ("xy_ride_rhyhorn", "xy_ride_mamoswine")},
              # (Hisui, 12-01: Legends: Arceus's rides, each called by the Celestica Flute once its warden gives it - Basculegion
              #  swims (Iscan), Sneasler climbs rock faces (Ingo), Braviary glides - our Fly between the camps (Sabi);
              #  Wyrdeer is the speed on land (dungeon.skating) and Ursaluna's digging comes with batch 2, where Calaba gives it)
              "HISUI": {"HM_SURF": "hi_ride_basculegion", "HM_ROCK_CLIMB": "hi_ride_sneasler", "HM_FLY": "hi_ride_braviary"},
              # (Orange, 12-13 Jordan's card: 5.7's way - Lapras is your surf ride once it joins you on Tangelo; no HM)
              "ORANGE": {"HM_SURF": "orange_got_lapras"},
              # (Galar, 12-06: Sword / Shield have no Surf - the Rotom Bike's water mode, fitted on Route 9 once you see off
              #  the Team Yell grunts holding up the bike doctor; it crosses Circhester Bay to Outer Spikemuth)
              "GALAR": {"HM_SURF": "gl_bike_water"},
              # (Paldea, 12-06: Scarlet / Violet have no HMs - Koraidon / Miraidon learns to climb the steep slopes once
              #  Arven's False Dragon Titan at Casseroya Lake is beaten (Jordan: "the ridable pokemon is able to climb
              #  those later on"); the walk grids mark those slopes "/" on maps with "rock_climb". 12-08, Batch 8: it swims
              #  once the Open Sky Titan (Bombirdier) is beaten, as in the games - Casseroya Lake's islands need it)
              "PALDEA": {"HM_ROCK_CLIMB": "pd_ride_climb", "HM_SURF": "pd_bombirdier"}}
RIDE_WORDS = {"ALOLA": {"HM_ROCK_SMASH": ("A big rock is in the way.", "Tauros Charge could smash it!"),
                        "HM_STRENGTH": ("A huge boulder is in the way.", "Machamp Shove could move it!")},
              "HISUI": {"HM_SURF": ("The water is deep here.", "Basculegion could carry you across!"),
                        "HM_ROCK_CLIMB": ("A sheer rock face.", "Sneasler could climb it!")},
              "GALAR": {"HM_SURF": ("The water is deep here.", "The Rotom Bike's water mode could cross it!")},
              "PALDEA": {"HM_ROCK_CLIMB": ("A steep slope.", "{legend} could climb it!"),
                         "HM_SURF": ("The water is deep here.", "{legend} could swim across!")}}


def ride_words(story, item):
    """This region's own words for what blocks the way (its ride, not the HM), else None."""
    region = str(story.get_current_region()).upper()
    w = RIDE_WORDS.get(region, {}).get(item)
    if w and region == "PALDEA":   # (the version's own dragon: Koraidon in Scarlet, Miraidon in Violet)
        from src.world import paldea_version
        w = tuple(t.format(**paldea_version.words(story)) for t in w)
    return w


# Places where a region's ride does an HM's job whatever its flag says (12-12: Kitakami's water, from the day you come - The
# Teal Mask's ride swims there before its Titan, the ride itself given with the Treasure Hunt, pd_ceremony).
RIDE_PLACES = {"PALDEA": {"HM_SURF": ("pd_ceremony", {
    "KITAKAMI", "KITAKAMI_REVELERS_ROAD", "KITAKAMI_PARADISE_BARRENS", "KITAKAMI_TIMELESS_WOODS", "KITAKAMI_HALL", "MOSSUI_TOWN",
    "APPLE_HILLS", "WISTFUL_FIELDS", "MOSSFELL_CONFLUENCE", "FELLHORN_GORGE", "INFERNAL_PASS", "ONI_MOUNTAIN", "ONI_MOUNTAIN_CAVE",
    "ONIS_MAW", "CHILLING_WATERHEAD", "DREADED_DEN"})}}


def _carried(story, item):
    region = str(story.get_current_region()).upper()
    _flag, _areas = RIDE_PLACES.get(region, {}).get(item, (None, ()))
    if _flag and getattr(story, "current_area_key", None) in _areas and (getattr(story, "story_flags", None) or {}).get(_flag):
        return True
    if region == "PALDEA" and item in ("HM_SURF", "HM_ROCK_CLIMB"):
        from src.world import paldea_synchro   # (synced with your lead in the Terarium: what it can do - 12-15)
        me = paldea_synchro.lead(story)
        if me is not None:
            return paldea_synchro.skill(me, "swim" if item == "HM_SURF" else "climb")
    ride = RIDE_ITEMS.get(region, {}).get(item)
    flag = RIDE_FLAGS.get(region, {}).get(item)
    flags = getattr(story, "story_flags", None) or {}
    return (story.inventory.get(item, 0) > 0 or bool(ride and story.inventory.get(ride, 0) > 0)
            or any(flags.get(f) for f in ((flag,) if isinstance(flag, str) else (flag or ()))))   # (a flag, or any of several)


def usable(story, item):
    """You have it, and (where the games ask for one) the badge that lets you use it outside battle."""
    if not _carried(story, item):
        return False
    need = USE_BADGE.get(str(story.get_current_region()).upper(), {}).get(item)
    return not need or any(_norm(b) == need for b in story.badges.get(str(story.get_current_region()).upper(), []))


# Regions where EVERY map test of an HM asks for its badge too (Kanto, 11-16). Elsewhere the tests that only ever asked
# for the item (Surf on a route, Strength, Rock Smash, Waterfall, Fly) still do, till that region's own pass.
# Johto 11-23 (Jordan, J2 gate check: "Badges for every HM"; HGSS and Crystal both need each HM's badge on the map).
FIELD_STRICT = {"KANTO", "ORRE", "JOHTO", "HOENN", "SINNOH"}   # (Sinnoh 11-24, Jordan: badges as Platinum)   # (Hoenn 11-23, H5: ORAS needs each HM's badge on the map)

# Field moves a region's game uses by the move alone, with no HM item (Orange Islands 5.7: Route L's swimmer teaches Waterfall
# and a Pokemon that knows it climbs Butwal's falls; 11-18). {region: {our HM item: the move}}
FIELD_BY_MOVE = {"ORANGE": {"HM_WATERFALL": "WATERFALL"},
                 "UNOVA": {"HM_FLASH": "FLASH"}, "KALOS": {"HM_FLASH": "FLASH"},
                 # (Orre has no HMs: the fan game's Kaizo House asks for the moves, taught at its door - G7b 12-14)
                 "ORRE": {"HM_CUT": "CUT", "HM_STRENGTH": "STRENGTH", "HM_SURF": "SURF", "HM_WATERFALL": "WATERFALL",
                          "HM_ROCK_SMASH": "ROCK_SMASH", "HM_DIVE": "DIVE"}}   # (Gen 5-6: Flash is a TM; a Pokemon that knows it lights a dark cave)


def by_move(story, item):
    """A Pokemon on your team knows the field move this region's game uses with no HM (FIELD_BY_MOVE)."""
    move = FIELD_BY_MOVE.get(str(story.get_current_region()).upper(), {}).get(item)
    return bool(move) and any(p and move in [str(m).upper().replace("-", "_") for m in (getattr(p, "moves", None) or [])]
                              for p in (story.player_team or []))


def field(story, item):
    """Can it be used on the map here: usable() in a FIELD_STRICT region, else just carried."""
    if item == "HM_ROCK_SMASH" and story.inventory.get("PICKAXE", 0) > 0:   # (Orange 5.7's Pickaxe breaks the same rocks, 11-17)
        return True
    if item == "HM_SURF" and story.story_flags.get("surf_lent_" + str(getattr(story, "current_area_key", "") or "")):
        return True   # (someone there lends you a ride on the water: Orre's Safari Zone, its fisherman's Wailmer - Safari S2, 12-14)
    if item in FIELD_BY_MOVE.get(str(story.get_current_region()).upper(), {}) and any(
            p and FIELD_BY_MOVE[str(story.get_current_region()).upper()][item] in [str(m).upper().replace("-", "_") for m in (getattr(p, "moves", None) or [])]
            for p in (story.player_team or [])):
        return True   # (Orange 5.7 has no HM for it: a Pokemon that knows the move climbs the falls, Route 62's tutor; 11-18)
    if str(story.get_current_region()).upper() in FIELD_STRICT:
        return usable(story, item)
    return _carried(story, item)


def badge_wanted(story, item):
    """The badge still missing for an HM you carry (its name, 'Rainbow'), else None."""
    if story.inventory.get(item, 0) <= 0 or usable(story, item):
        return None
    need = USE_BADGE.get(str(story.get_current_region()).upper(), {}).get(item)
    return need.title() if need else None


# A badge that hands out a second HM (not canon). Johto's Rising Badge also gives Rock Climb, so a Johto
# player can climb Mt. Silver (Jordan, 11-09).
EXTRA_HMS = {"JOHTO": {"RISING": ["HM_ROCK_CLIMB"]}}

ALL_HMS = sorted({hm for table in HM_BY_BADGE.values() for hm in table.values()}
                 | {hm for table in EXTRA_HMS.values() for hms in table.values() for hm in hms})


def _norm(badge):
    """'COAL_BADGE', 'Coal', 'STORMBADGE', 'KNuckle' -> 'COAL', 'STORM', 'KNUCKLE'."""
    b = str(badge).upper().replace("_BADGE", "")
    return b[:-5] if b.endswith("BADGE") and len(b) > 5 else b


def hm_for_badge(region, badge):
    return HM_BY_BADGE.get(str(region).upper(), {}).get(_norm(badge))


def hms_for_badge(region, badge):
    """Every HM a badge hands out (its own, then any extra: the Rising Badge's Rock Climb)."""
    main = hm_for_badge(region, badge)
    return ([main] if main else []) + list(EXTRA_HMS.get(str(region).upper(), {}).get(_norm(badge), []))


def item_name(key):
    """Display name: 'HM_ROCK_SMASH' -> 'HM Rock Smash', other items 'Town Map' style."""
    key = str(key)
    from src.pokemon import tms
    from src.ui import theme
    if tms.is_tm(key) and theme.GAME is not None:  # 'TM24 Snore'
        return tms.label(theme.GAME, key)
    if key.startswith("HM_"):
        return "HM " + key[3:].replace("_", " ").title()
    if key == "Z_RING":
        return "Z-Ring"
    if key in ("N_SOLARIZER", "N_LUNARIZER"):   # (Colress's machines, USUM)
        return "N-" + key[2:].title()
    if key in ("MYSTICTICKET", "WINNERS_TROPHY"):   # (Orange 5.7's spellings, 12-13)
        return {"MYSTICTICKET": "MysticTicket", "WINNERS_TROPHY": "Winner's Trophy"}[key]
    if key in ("PP_UP", "PP_MAX"):
        return "PP " + key[3:].title()
    return key.replace("_", " ").title()


def give_for_badges(story):
    """Give any HM the player's badges have earned (old saves, or badges won before HMs).
    Returns the HMs that were added."""
    added = []
    mine = story.store_regions() if hasattr(story, "store_regions") else None
    for region, earned in (story.badges or {}).items():
        if mine is not None and region not in mine:
            continue  # another region's HMs stay in that region's Bag
        for badge in earned or []:
            for hm in hms_for_badge(region, badge):
                if story.inventory.get(hm, 0) <= 0:
                    story.inventory[hm] = 1
                    added.append(hm)
    return added

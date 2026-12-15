# [REF-0079: Opponent levels]
"""
Levels for everything the player fights.

- Gyms: each region's gyms in their canonical order, with ace levels close to the games.
  The rest of a leader's team sits a few levels below the ace.
- Elite Four and Champion: per-region ladders.
- Wild Pokemon and route trainers: the area's level from assets/data/area_levels.json (the games'
  encounter levels; an area's own `"level"` key overrides it). Before the region's title (Jordan,
  11-15) they keep that canon level until your lead Pokemon has reached the next Leader's ace; then they come
  anywhere from 3 under that ace to 1 over it (ace 25: Lv 22-26); after the title they keep up with the team's average level (11-07), the lowest one
  left out. Gyms, the League and story trainers keep their own.
- Legendaries use fixed levels; Max Raid bosses take their level from the star rank.
"""
import random

from src.pokemon.balance import is_legendary

GYM_ORDER = {
    "KANTO": ["PEWTER_CITY", "CERULEAN_CITY", "VERMILLION_CITY", "CELADON_CITY", "FUCHSIA_CITY",
              "SAFFRON_CITY", "CINNABAR_ISLAND", "VIRIDIAN_CITY"],
    "JOHTO": ["VIOLET_CITY", "AZALEA_TOWN", "GOLDENROD_CITY", "ECRUTEAK_CITY", "CIANWOOD_CITY",
              "OLIVINE_CITY", "MAHOGANY_TOWN", "BLACKTHORN_CITY"],
    "HOENN": ["RUSTBORO_CITY", "DEWFORD_TOWN", "MAUVILLE_CITY", "LAVARIDGE_TOWN", "PETALBURG_CITY",
              "FORTREE_CITY", "MOSSDEEP_CITY", "SOOTOPOLIS_CITY"],
    "SINNOH": ["OREBURGH_CITY", "ETERNA_CITY", "HEARTHOME_CITY", "VEILSTONE_CITY", "PASTORIA_CITY",   # (Platinum's order, Jordan 12-13)
               "CANALAVE_CITY", "SNOWPOINT_CITY", "SUNYSHORE_CITY"],
    # (11-20: Black 2 / White 2's order, Unova becoming walkable from Aspertia; BW's Striaton, Nacrene and Icirrus Gyms
    #  are BW-only now, kept for the post-game chapter Jordan picks: unova_check/DECISIONS.md)
    "UNOVA": ["ASPERTIA_CITY", "VIRBANK_CITY", "CASTELIA_CITY", "NIMBASA_CITY", "DRIFTVEIL_CITY",
              "MISTRALTON_CITY", "OPELUCID_CITY", "HUMILAU_CITY"],
    "KALOS": ["SANTALUNE_CITY", "CYLLAGE_CITY", "SHALOUR_CITY", "COUMARINE_CITY", "LUMIOSE_CENTRICO",
              "LAVERRE_CITY", "ANISTAR_CITY", "SNOWBELLE_CITY"],
    # (Alola: its four kahunas' stamps, where each grand trial is walked - Ilima's trial gives a Z-Crystal, no stamp;
    #  the encyclopedia's Alola card 12-01: Ilima counted as a badge left every cap a step behind)
    "ALOLA": ["IKI_TOWN", "RUINS_OF_LIFE", "MALIE_CITY", "EXEGGUTOR_ISLAND"],
    "GALAR": ["TURFFIELD", "HULBURY", "MOTOSTOKE", "STOW_ON_SIDE", "BALLONLEA", "CIRCHESTER",
              "SPIKEMUTH", "HAMMERLOCKE"],
    # (12-10 final pass: the walked maps - Cortondo's Gym stands in Area Two; the menu-era town keys are gone)
    "PALDEA": ["PALDEA_AREA_TWO", "PALDEA_ARTAZON", "PALDEA_LEVINCIA", "PALDEA_CASCARRAFA", "PALDEA_MEDALI",
               "PALDEA_MONTENEVERA", "PALDEA_ALFORNADA", "PALDEA_GLASEADO"],
    # The Orange Islands (the anime's Orange League): post-game, after the Kanto and Johto titles.
    "ORANGE": ["MIKAN_ISLAND", "NAVEL_ISLAND", "TROVITA_ISLAND", "KUMQUAT_ISLAND"],
    # Orre (story rework 11-24): eight Gyms - Misty, Duking, Blaine & Erika, Pryce, then Jasmine, Norman, Drake, Birch.
    "ORRE": ["PHENAC_CITY", "PYRITE_TOWN", "AGATE_VILLAGE", "SNAGEM_HIDEOUT", "GATEON_PORT", "XD_CIPHER_KEY_LAIR",
             "XD_CITADARK_ISLE", "REALGAM_TOWER"],
}
# Ace level of each gym, then (Elite Four first, last) and the Champion's ace.
# Jordan (10-29): every region uses the CANON levels of its own game, since each region is a fresh
# start (the old League shifts that lined the regions up are gone). Exact per-Pokemon levels live
# in the area data ("levels"); these tables are the aces, used for the story cap and fallbacks:
# Kanto FireRed/LeafGreen, Johto HeartGold/SoulSilver, Hoenn Omega Ruby/Alpha Sapphire, Sinnoh
# Brilliant Diamond/Shining Pearl (Platinum for its Gym order: Fantina 26, Maylene 32, Wake 37 - 12-13; Candice 44, her Platinum team's Froslass as in the area data), Unova Black 2/White 2 (Black/White for what B2W2 doesn't have:
# the Striaton trio, Lenora, Brycen), Kalos X/Y, Alola Ultra Sun/Ultra Moon (Sun/Moon for Hala's
# and Kukui's League battles), Galar Sword/Shield, Paldea Scarlet/Violet. The Orange Islands follow
# Johto: Gyms 1-4 = Johto Gyms 2/4/6/8 (Bugsy, Morty, Jasmine, Clair) and Drake = Lance. Orre keeps its own.
GYM_ACE = {
    "KANTO": [14, 21, 24, 29, 43, 43, 47, 50], "JOHTO": [13, 17, 19, 25, 31, 35, 34, 41],
    "HOENN": [14, 16, 21, 28, 30, 35, 45, 46], "SINNOH": [14, 22, 26, 32, 37, 39, 44, 49],
    "UNOVA": [13, 18, 24, 30, 33, 39, 48, 51], "KALOS": [12, 25, 32, 34, 37, 42, 48, 59],
    "ALOLA": [16, 28, 44, 54], "GALAR": [20, 24, 27, 36, 38, 42, 46, 48],
    "PALDEA": [15, 17, 24, 30, 36, 42, 45, 48],
    "ORANGE": [22, 35, 40, 46],   # (11-17: 5.7's Orange Crew, Cissy 22, Danny 35, Rudy 40, Luana 46)
    "ORRE": [14, 21, 24, 29, 41, 45, 48, 50],   # (11-24: the eight Leaders' aces in orre_area_data.json)
    # Hisui (12-01): star ranks stand in for badges (story.badges["HISUI"] = the ranks reached); the next boss by rank -
    # Volo's Togepi, Kleavor 18, Lilligant 30, Arcanine 36, Electrode 46, Avalugg 56, then Kamado 62 / the Origin forms 65.
    "HISUI": [9, 18, 30, 36, 46, 56, 62, 65, 65, 65],
}
ELITE_FOUR = {"KANTO": (54, 60), "JOHTO": (42, 47), "HOENN": (52, 55), "SINNOH": (57, 63),
              "UNOVA": (58, 58), "KALOS": (65, 65), "ALOLA": (55, 57), "GALAR": (56, 56),
              "PALDEA": (58, 61), "ORRE": (54, 60)}   # (Orre 11-24: Justy 54 ... Vander 60)
# Unova's Champion battle uses Black 2/White 2's Champion levels (Iris, 57-59): Alder's Black/White
# battle only happens after the story.
CHAMPION_ACE = {"KANTO": 63, "JOHTO": 50, "HOENN": 59, "SINNOH": 66, "UNOVA": 59, "KALOS": 68,
                "ALOLA": 58, "GALAR": 65, "PALDEA": 62,
                "ORANGE": 52, "ORRE": 63, "HISUI": 65}   # (Hisui: Origin Dialga / Palkia, the credits = its title)   # (Orange 11-17: 5.7's Drake, Dragonite 52)
# Once Drake is beaten, the Orange Gyms can be battled again; until 11-23 each Gym team was lifted so its ace was Drake's
# made-up rematch ace (Champion + 10). Now (Jordan 11-23, main step M5) they rise by canon_league_boost, as every rematch
# without the games' own team does.
ORANGE_POSTGAME_ACE = CHAMPION_ACE["ORANGE"] + 10   # (no longer used: kept for older imports)
# A League rematch's jump where the games have no rematch team of their own (Jordan 11-23: "the level jumps from 1st battle
# to rematch ... ORAS league looks to be +20"): the average of these games' Elite Four + Champion rematches, each member's
# rematch ace minus first-battle ace, each game counted once (Jordan picked HGSS, ORAS, Platinum, B2W2).
LEAGUE_REMATCH_SOURCES = ("JOHTO", "HOENN", "SINNOH", "UNOVA")
_LEAGUE_BOOST = {}


def canon_league_boost(game):
    """Levels a rematch gains where the games have none (about +17 today), measured once from the loaded League data:
    each source region's League members with a "rematch" team ({"levels"}), rematch ace minus first ace, averaged per
    region, then over the regions."""
    if "b" not in _LEAGUE_BOOST:
        per = {}
        story = getattr(game, "story_manager", None)
        for area, a in (game.loader.area_data.get("STORY_PROGRESSION", {}) or {}).items():
            gy = a.get("gym") if isinstance(a, dict) else None
            if not isinstance(gy, dict):
                continue
            reg = str(story.area_region(area) if story else a.get("region") or "").upper()
            if reg not in LEAGUE_REMATCH_SOURCES:
                continue
            for t in [gy.get("leader")] + list(gy.get("trainers") or []):
                rm = (t or {}).get("rematch") if isinstance(t, dict) else None
                if isinstance(rm, dict) and rm.get("levels") and t.get("levels"):
                    per.setdefault(reg, []).append(max(int(x) for x in rm["levels"]) - max(int(x) for x in t["levels"]))
        vals = [sum(v) / len(v) for v in per.values() if v]
        _LEAGUE_BOOST["b"] = int(round(sum(vals) / len(vals))) if vals else 17
    return _LEAGUE_BOOST["b"]
START_LEVEL = 3

# Legendaries: the box legends and their peers are Lv 70, mythicals and the rest Lv 50.
BOX_LEGENDS = {150, 249, 250, 382, 383, 384, 483, 484, 487, 643, 644, 646, 716, 717, 718, 791, 792, 800,
               888, 889, 890, 898, 1007, 1008, 1024}
MYTHICAL_HIGH = {386: 80, 493: 80, 151: 60, 251: 60, 385: 60}
RAID_LEVELS = {1: 15, 2: 25, 3: 35, 4: 50, 5: 65}

_AREA_LEVELS = {}


def _area_levels(game):
    """assets/data/area_levels.json: wild levels from the real games (PokeAPI encounter data),
    hand-set where there was none (Paldea, story-only areas), towns from their neighbours."""
    key = id(game.loader)
    if key not in _AREA_LEVELS:
        import json
        import os
        path = os.path.join(game.assets.assets_dir, "data", "area_levels.json")
        try:
            with open(path, encoding="utf-8") as f:
                _AREA_LEVELS[key] = json.load(f)
        except OSError:
            _AREA_LEVELS[key] = {}
    return _AREA_LEVELS[key]


def gym_aces(region):
    return GYM_ACE.get(region, [12, 18, 24, 30, 36, 42, 46, 50])


def canon_area_level(game, area_key):
    """The area's own level (its "level" key, else area_levels.json), canon to its region's game."""
    area = game.loader.area_data.get("STORY_PROGRESSION", {}).get(area_key, {})
    from src.world import version_pools as _vp   # (an "early" visit: its own level till the flag - the Slumbering Weald, Galar 12-07)
    _e = _vp.early(getattr(game, "story_manager", None), area)
    if _e and _e.get("level"):
        return int(_e["level"])
    return int(area["level"]) if area.get("level") else int(_area_levels(game).get(area_key, START_LEVEL + 2))


def team_level(game):
    """The player's team's average level, its lowest-levelled Pokemon left out (Eggs don't count);
    0 without a team."""
    story = getattr(game, "story_manager", None)
    levels = sorted(int(p.level) for p in (getattr(story, "player_team", None) or [])
                    if p and not getattr(p, "is_egg", False))
    if len(levels) > 1:
        levels = levels[1:]
    return sum(levels) // len(levels) if levels else 0


CAP_LIFT_BELOW = 3   # (once your lead is at the level cap, enemies come from this many levels under it...
CAP_LIFT_ABOVE = 1   # ...to this many over it: cap 25 -> Lv 22-26)


def lead_level(game):
    """Your lead Pokemon's level (the first in the team that isn't an Egg); 0 without one."""
    story = getattr(game, "story_manager", None)
    lead = next((p for p in (getattr(story, "player_team", None) or []) if p and not getattr(p, "is_egg", False)), None)
    return int(lead.level) if lead else 0


def area_level(game, area_key):
    """The level an area's route trainers (and anything else built on it) are built around (Jordan, 11-15); wild Pokemon
    keep the area's canon level since 11-24 (wild_level). Before the region's title:
    its canon level, unless your lead Pokemon has reached the next Gym's ace (story_ace): then the areas rise to
    CAP_LIFT_BELOW levels under that ace. After the title (the post-game): its canon level, or the player's team level
    (team_level) once the team is ahead of it (Jordan, 11-07: keep up with me)."""
    canon = canon_area_level(game, area_key)
    story = getattr(game, "story_manager", None)
    if story is None:
        return canon
    if not is_postgame(story):
        ace = story_ace(story)   # (the ace, not the Exp. cap's ace + 2: Jordan 11-21)
        return max(canon, ace - CAP_LIFT_BELOW) if lead_level(game) >= ace else canon
    return max(canon, team_level(game))


def capped_band(game, area_key):
    """Before the title, once your lead Pokemon has reached the next ace: the (low, high) levels the area's route
    trainers come at (not wild Pokemon since 11-24: wild_level), ace - CAP_LIFT_BELOW to ace + CAP_LIFT_ABOVE (Jordan, 11-15). None otherwise,
    or where the area's canon level is already above that."""
    story = getattr(game, "story_manager", None)
    if story is None or is_postgame(story):
        return None
    ace = story_ace(story)
    if lead_level(game) < ace or canon_area_level(game, area_key) > ace + CAP_LIFT_ABOVE:
        return None
    return ace - CAP_LIFT_BELOW, ace + CAP_LIFT_ABOVE



def follow_team(game, team_levels):
    """A story trainer's or area boss's data levels, as the games have them (canon since 10-29:
    they're no longer lifted to the player's team)."""
    return [int(lv) for lv in team_levels]


def wild_level(game, area_key):
    """A wild Pokemon's level: the area's own fixed level, as the mainline games have it (Jordan 11-24: no more raising
    wild Pokemon toward your team or the next Gym's ace, before or after the title). Trainers keep their own rules."""
    return max(2, canon_area_level(game, area_key) + random.randint(-2, 1))


def trainer_level(game, area_key, boss=False):
    """Route trainers sit a little above the area; on the first routes (a fresh Lv 5 starter)
    only by 0-1, so Youngster Joey's Rattata isn't a wall."""
    base = area_level(game, area_key)
    if boss:
        return base + 4
    band = capped_band(game, area_key)
    if band:
        return random.randint(*band)
    return base + (random.randint(0, 1) if base < 8 else random.randint(1, 3))


# Jordan's legendary rule:
# - before the region's last Gym badge: the story level cap + LEGEND_OVER_CAP (Hoenn patch 09);
# - from the last Gym badge on (Victory Road, the League) and the whole post-game, including the
#   post-game sub-regions and DLC areas: a flat LEGEND_LEVEL (70). Legendaries are never part of
#   the player-led post-game scaling. This replaces 09's "Champion's ace stands in for the cap".
LEGEND_OVER_CAP = 3
LEGEND_LEVEL = 70


def legendary_level(pid):
    """A legendary or mythical made outside an encounter (trainer teams without levels, a fresh
    Pokemon from the loader): LEGEND_LEVEL. Replaces the old 70/50/80/60 split."""
    return LEGEND_LEVEL


def legendary_encounter_level(game, area_key=None):
    """Level of a legendary met in the wild, as a boss (data levels included), a roamer or a
    gift: cap + 3 before the last Gym badge, LEGEND_LEVEL (70) from then on and post-game."""
    story = game.story_manager
    region = story.get_current_region()
    if is_postgame(story, region) or len(story.badges.get(region, [])) >= len(gym_aces(region)):
        return LEGEND_LEVEL
    return max(5, min(100, int(story_ace(story)) + LEGEND_OVER_CAP))


def boss_level(game, area_key, pid):
    """Area bosses: legendaries per legendary_encounter_level, others a little above the area."""
    if is_legendary(pid):
        return legendary_encounter_level(game, area_key)
    return area_level(game, area_key) + 5


def gym_team_levels(region, area_key, size, role):
    """Levels for a gym/league team, ending on the ace. role: leader, trainer, elite, champion."""
    order = GYM_ORDER.get(region, [])
    if role == "champion":
        ace = CHAMPION_ACE.get(region, 60)
    elif role == "elite":
        ace = ELITE_FOUR.get(region, (50, 55))[0]
    elif area_key in order:
        ace = gym_aces(region)[order.index(area_key)]
        if role == "trainer":
            ace -= 4
    else:
        ace = 30
    return [max(2, ace - (size - 1 - i) * 2) for i in range(size)]


LEVEL_CAP_MODES = ("STORY", "OBEDIENCE", "NONE")
LEVEL_CAP_TEXT = {
    "STORY": ("STORY", "Can't level past the next Gym Leader's ace + 2"),
    "OBEDIENCE": ("OBEDIENCE", "High-level Pokemon may ignore you until you earn badges"),
    "NONE": ("OFF", "Level freely, like the original games"),
}


def cap_mode(story):
    return getattr(story, "level_cap_mode", "STORY")


# Jordan's post-game rule: once a region's Champion is beaten, the cap is player-controlled.
# It is the team's highest level, but never below the lowest level met in that region's League
# rematch. Lowest rematch level per region, as GymLobbyState.challenge_gym builds the rematch
# teams (the games' rematch teams, else the League's levels + 10). The League itself is NOT
# scaled by this cap: rematch levels stay as they are. Only Elite Four and Champion teams count
# (LEAGUE_CLASSES): Galar's Marnie/Hop and Paldea's Nemona are post-game rematches on the cap
# rules. Recomputed for the canon League levels and canon rematches (patch 10): the games' rematch
# teams where they exist (FRLG, HGSS, Platinum, BW post-game, SM title defenses, SV Geeta), else
# the canon first run + 10. Patch 11: Hoenn 56 -> 61 (its League is raised +5; RS has no rematch, so +10 on top).
# 10-26: Hoenn 61 -> 70: ORAS has its own rematch teams (Elite Four 70-75, Steven 77-79; Serebii).
# Patch 12: Alola 63 -> 68 (its title-defense rematch raised +5 like its first run: Elite Four 68, Kukui 70).
# 11-24: Sinnoh 65 -> 66, never below its Champion's first-battle ace (the encyclopedia's check).
LEAGUE_REMATCH_FLOOR = {"KANTO": 63, "JOHTO": 58, "HOENN": 70, "SINNOH": 66, "UNOVA": 71,
                        "KALOS": 73, "ALOLA": 68, "GALAR": 72, "PALDEA": 67,
                        "LUMIOSE": 80}   # (Lumiose City / Legends Z-A, 12-01: its story ends at L's Lv. 80 battle)
# League rosters: only these classes keep the League's own (rematch) levels. Anyone else in a
# League lobby (Galar's Marnie/Hop, Paldea's Nemona) is a post-game rematch on the cap rules.
LEAGUE_CLASSES = ("ELITE_FOUR", "CHAMPION")


def parent_region(story, region=None):
    """The main region a region or sub-region belongs to. Sub-region areas already carry their
    parent's "region" (Sevii: KANTO, Decolore: UNOVA, Sinjoh: SINNOH, the DLC areas:
    GALAR/PALDEA); the Orange Islands and Orre are trips from KANTO and HOENN ("storage_region")."""
    region = str(region or story.get_current_region()).upper()
    return str(story.get_region_start(region).get("storage_region") or region).upper()


def is_postgame(story, region=None):
    """After this region's title or its parent region's (a sub-region or trip such as Sevii,
    Orange, Decolore, Sinjoh, Hisui, Orre and the DLC areas follows its parent), and anywhere
    without Gyms (Orre)."""
    region = str(region or story.get_current_region()).upper()
    return bool(story.is_region_champion(region) or story.is_region_champion(parent_region(story, region))
                or story.get_region_start(region).get("no_badges"))


def postgame_trainers(game, area_key=None):
    """Post-game trainers used to follow the player's cap; since 10-29 every trainer keeps the
    games' levels, before and after the title."""
    return False


def postgame_cap(story, region=None):
    """The player-controlled post-game cap: the party's highest level, floored at the parent
    region's League rematch floor. It moves up with the team (see xp_cap), so a team that
    over-levels meets stronger wild Pokemon and trainers (not legendaries: always 70); the League
    keeps its own."""
    top = max((int(p.level) for p in getattr(story, "player_team", []) if p), default=0)
    floor = LEAGUE_REMATCH_FLOOR.get(parent_region(story, region), 50)
    return max(5, min(100, max(top, floor)))


# Jordan (11-21): the story level cap is the next Leader's ace + CAP_OVER_ACE, in every region. The next Leader comes
# from this region's badges: the next Gym (Alola: Ilima's trial, then each Kahuna; Orange: the Orange Crew; Orre: its eight
# Gyms, GYM_ORDER), and with every badge the Champion (Drake in Orange, Eldes in Orre - R6 11-24). Only the Exp. cap
# gets the + 2: the wild lift, wild legendaries and rematches stay pegged to the ace itself (story_ace).
CAP_OVER_ACE = 2


def story_ace(story):
    """The next Leader's ace in this region (the Champion's after the last Gym), never lower than an earlier Gym's
    (Pryce's ace is below Jasmine's). After the title, the player-controlled post-game cap (postgame_cap)."""
    region = story.get_current_region()
    if is_postgame(story, region):
        return postgame_cap(story, region)
    ladder = story.get_region_start(region).get("level_ladder")
    if ladder:   # (a region with no Gyms whose story climbs anyway - Lumiose City's Legends Z-A, 12-01: REGION_START
        #          "level_ladder" [[flag, ace], ...] in story order; the next step after the last one done is the next "Leader")
        flags = story.story_flags or {}
        done = max((i for i, (f, _a) in enumerate(ladder) if flags.get(f)), default=-1)
        return max(int(a) for _f, a in ladder[:min(done + 2, len(ladder))])
    badges = len(story.badges.get(region, []))
    aces = gym_aces(region)
    if badges < len(aces):
        return max(aces[:badges + 1])
    ace = CHAMPION_ACE.get(region, 60)  # every Gym badge, no title yet: the Champion's ace
    # (a story that runs on past the Champion before the title - Paldea's Area Zero, 12-09: REGION_START "ace_steps"
    #  [[flag, ace], ...]; each step whose flag is set lifts the ace to the next boss's - the AI Professor's 67)
    flags = story.story_flags or {}
    return max([ace] + [int(a) for f, a in story.get_region_start(region).get("ace_steps") or [] if flags.get(f)])


def story_level_cap(story):
    """STORY mode: the next Leader's ace + CAP_OVER_ACE (Brock 14 -> Lv 16; the Champion's ace + 2 after the last
    Gym). After the title, the player-controlled post-game cap (postgame_cap)."""
    if is_postgame(story):
        return postgame_cap(story)
    return min(100, story_ace(story) + CAP_OVER_ACE)


def xp_cap(story):
    """Highest level XP can take a Pokemon to right now (100 when uncapped). Post-game the cap
    is the team's own highest level, so XP is not blocked: the player controls the level and the
    cap follows the team."""
    if cap_mode(story) != "STORY" or is_postgame(story):
        return 100
    return story_level_cap(story)


def obey_level(story):
    """Highest level that always obeys: Lv 20, +10 per badge from the current region, all at 8."""
    if cap_mode(story) != "OBEDIENCE":
        return 100
    if story.get_region_start(story.get_current_region()).get("travel_only"):
        return 100  # travel-only trips: your team already obeys you
    badges = len(story.badges.get(story.get_current_region(), []))
    table = story.get_region_start(story.get_current_region()).get("obey_levels")   # (Hisui: by star rank, as PLA)
    if table:
        return int(table[min(badges, len(table) - 1)])
    return 100 if badges >= 8 else 20 + 10 * badges


def set_wild(game, pokemon, area_key, kind=None):
    """A wild Pokemon's level (see _set_wild); the lead's Hustle / Pressure / Vital Spirit: half the time the top of its
    levels (the highest of several rolls, 12-13: src/pokemon/field_abilities.py)."""
    _set_wild(game, pokemon, area_key, kind)
    if pokemon and not is_legendary(pokemon.id):
        from src.pokemon import field_abilities
        if field_abilities.top_level(game):
            best = pokemon.level
            for _ in range(6):
                _set_wild(game, pokemon, area_key, kind)
                best = max(best, pokemon.level)
            pokemon.level = best
            pokemon.current_hp = pokemon.get_max_hp()
    return pokemon


def _set_wild(game, pokemon, area_key, kind=None):
    """A wild Pokemon's level: legendaries per legendary_encounter_level, the rest suit the area. kind: how it was met
    ("land", "surf", "old" / "good" / "super" rod, "smash"; None: surf on a water tile, else land) for the area's own
    game's slot levels ("wild_levels" {"kinds": ...}: FireRed's, Jordan 12-13)."""
    if pokemon and is_legendary(pokemon.id):
        pokemon.level = legendary_encounter_level(game, area_key)
        pokemon.current_hp = pokemon.get_max_hp()
    elif pokemon:
        pokemon.level = wild_level(game, area_key)
        fixed = _game_levels(game, area_key)
        if fixed:   # (the area's own game's levels for its grass / cave Pokemon: FireRed's Memorial Pillar Hoppip, 6-16)
            pokemon.level = random.randint(*fixed)
        own = _species_levels(game, area_key, pokemon.id)
        if own:   # (one Pokemon's own band there, on land or on the water: Valencia Park's Valencia Gyarados, Jordan 11-24/29)
            pokemon.level = random.randint(*own)
        slot = slot_level(game, area_key, pokemon.id, kind)
        if slot:
            pokemon.level = slot
        if area_key == "JOHTO_SAFARI_ZONE":   # (the Safari area's own slot levels, its objects' too: src/world/johto_safari.py, 12-14)
            slot = __import__("src.world.johto_safari", fromlist=["level"]).level(game, pokemon.id, kind)
            if slot:
                pokemon.level = slot
        pokemon.current_hp = pokemon.get_max_hp()
    return pokemon


def slot_level(game, area_key, pid, kind=None, rng=None):
    """A level from one of the area's own game's slots this Pokemon has for the way it was met (by the slots' odds),
    else None. The area's "wild_levels" {"kinds": {kind: {"<id>": [[lo, hi, odds], ...]}}} (kwild_levels.py)."""
    try:
        area = game.loader.area_data.get("STORY_PROGRESSION", {}).get(area_key) or {}
        kinds = (area.get("wild_levels") or {}).get("kinds")
        if not kinds:
            return None
        if kind is None:
            from src.dungeon import core
            kind = "surf" if core.CURRENT_TILE in (core.SURF, getattr(core, "WATER", None)) else "land"
        bands = (kinds.get(kind) or {}).get(str(pid))
        if not bands:
            return None
        rng = rng or random
        roll = rng.uniform(0, sum(b[2] for b in bands))
        for lo, hi, w in bands:
            roll -= w
            if roll <= 0:
                break
        return rng.randint(int(lo), int(max(lo, hi)))
    except Exception:
        return None


def _game_levels(game, area_key):
    """An area's "wild_levels" {"land": [lo, hi]} (11-17, Jordan: FireRed's own levels where ours stood far off), for
    a wild Pokemon met on land (not while surfing): else None."""
    try:
        area = game.loader.area_data.get("STORY_PROGRESSION", {}).get(area_key) or {}
        from src.dungeon import core
        band = ((area.get("floor_levels") or {}).get(str(core.CURRENT_FLOOR))   # (a floor's own: Dark Cave's Blackthorn side)
                or (area.get("wild_levels") or {}).get("land"))
        if not band:
            return None
        if core.CURRENT_TILE in (core.SURF, getattr(core, "WATER", None)):
            return None
        return int(band[0]), int(band[1])
    except Exception:
        return None


def _species_levels(game, area_key, pid):
    """An area's "wild_levels" {"species": {"<id>": [lo, hi]}}: a Pokemon met there at its own levels, for one
    that would be too young at the area's (Valencia Park, Lv 6-15: Valencia Gyarados at 20-22; Jordan 11-24)."""
    try:
        area = game.loader.area_data.get("STORY_PROGRESSION", {}).get(area_key) or {}
        band = ((area.get("wild_levels") or {}).get("species") or {}).get(str(pid))
        return (int(band[0]), int(band[1])) if band else None
    except Exception:
        return None


def set_team(team, team_levels, exact=False):
    """exact: a trainer's team with levels from the data, legendaries included (Kieran's Ogerpon);
    otherwise legendaries keep their fixed level."""
    for p, lv in zip(team, team_levels):
        if p and (exact or not is_legendary(p.id)):
            p.level = int(lv)
            p.current_hp = p.get_max_hp()
    return team


def trainer_team_levels(game, area_key, size, boss=False):
    """Route trainers: around the area level, building to the last Pokemon."""
    top = trainer_level(game, area_key, boss)
    band = capped_band(game, area_key)
    low = band[0] if band else 2   # (at the cap, the rest of the team stays in the band too)
    return [min(100, max(low, top - (size - 1 - i))) for i in range(size)]   # (never above Lv 100, 11-30)


def elite_levels(region, index, size):
    """The Elite Four get a little tougher one after another (index 0-3)."""
    lo, hi = ELITE_FOUR.get(region, (50, 55))
    ace = lo + round((hi - lo) * min(index, 3) / 3)
    return [max(2, ace - (size - 1 - i) * 2) for i in range(size)]


def gym_role(trainer_class, is_leader):
    if trainer_class == "CHAMPION":
        return "champion"
    if trainer_class == "ELITE_FOUR":
        return "elite"
    return "leader" if is_leader else "trainer"


def orange_postgame_levels(gym_data, team_levels, boost=None):
    """After the Orange title: an Orange Gym's battles again, every Pokemon up by the canon League rematch jump
    (canon_league_boost; Jordan 11-23). boost: that number (gym_lobby passes it); None: the 11-23 measure, 17."""
    boost = 17 if boost is None else int(boost)
    return [min(100, int(lv) + boost) for lv in team_levels]

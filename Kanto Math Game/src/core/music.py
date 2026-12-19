"""Background music by situation: towns, routes, wild/trainer/gym battles, and a victory jingle.

Tracks are found in assets/audio/sounds by name: every file whose name has the kind's word in it
(kanto_wild2.ogg, music_town.wav, kanto_battle1.mp3 for gyms). If the current region has its
own files (johto_town1.ogg) only those are used. New files dropped in are picked up automatically.

Kanto has its own soundtrack (assets/audio/music/kanto, from Pokemon Journeys V18 - Jordan): every town,
route and dungeon plays its own theme, as in the games, and battles use the Kanto battle themes.
The title screen plays the Hall of Fame theme.

The rest of that soundtrack plays everywhere: the Pokemon Center, labs, Mom's house, Professor
Oak, the Game Corner, evolution and the trainer-encounter themes as screen music; and the
fanfares (healed, item, key item, caught, level up, badge, evolved) as jingles that pause the
music, play once and let it carry on where it was. Jingles are cued by the text box lines that
announce those moments ("... grew to Lv 12!"), see line_cue.
"""
import json
import re
import os
import random

import pygame

from src.config import VOLUME, music_volume


# ---- pausing the music without freezing the game (12-12; seen once in 25 runs of kalos_played)
# pygame's music.pause() and music.unpause() wait for the sound lock while still holding Python's own (every other call
# the game makes lets Python go first: pygame-ce 2.5.8, pygame 2.6.1 and 2.1.3 alike). A sound effect ending at that moment
# has the sound lock and waits for Python: both wait for ever. So the effects are held still first (mixer.pause() takes no
# lock), then a call that waits for the sound lock with Python let go (music.get_busy()) sees out any mix under way; from
# there no effect can end, and the music is safe to pause. The effects go on at once, a few thousandths of a second later.
# Nothing else in the game may call pygame.mixer.music.pause / unpause (dev/checks/music_pause_body.py looks).
def _held_still(call, keep):
    pygame.mixer.pause()
    try:
        pygame.mixer.music.get_busy()
        call()
    finally:
        for i in range(pygame.mixer.get_num_channels()):
            if i not in keep:
                pygame.mixer.Channel(i).unpause()


def pause_music(keep=()):
    """Pause the music where it is; the channels in keep (numbers) are left paused with it."""
    _held_still(pygame.mixer.music.pause, keep)


def unpause_music(keep=()):
    """The music on from where it paused, every channel with it but those in keep."""
    _held_still(pygame.mixer.music.unpause, keep)

# kind -> file-name keywords, best first
KINDS = {
    "town": ("town",),
    "route": ("route",),
    "wild": ("wild",),
    "trainer": ("trainer",),
    "gym": ("gym", "battle"),
    "victory": ("victory",),
    "final": ("gym", "battle"),     # Elite Four and Champion (Kanto: the final battle theme)
    "gym_lobby": ("gym",),
    "title": ("town",),
}

# Kanto (assets/audio/music/kanto): the area's own theme, as the games share them out.
KANTO_AREAS = {
    "PALLET_TOWN": "pallet_town", "VIRIDIAN_CITY": "pewter_city", "PEWTER_CITY": "pewter_city",
    "SAFFRON_CITY": "pewter_city", "CERULEAN_CITY": "cerulean_city", "FUCHSIA_CITY": "cerulean_city",
    "VERMILLION_CITY": "vermilion_city", "LAVENDER_TOWN": "lavender_town", "CELADON_CITY": "celadon_city",
    "CINNABAR_ISLAND": "cinnabar_island", "INDIGO_PLATEAU": "pokemon_center", "BILLS_HOUSE": "route_24",
    "SILPH_CITY": "silph_co",
    "POKEMON_LEAGUE_GATE": "route_22", "UNDERGROUND_PATH": "route_11",
    "VIRIDIAN_FOREST": "viridian_forest", "MT_MOON": "mt_moon", "ROCK_TUNNEL": "mt_moon",
    "DIGGLETT_CAVE": "mt_moon", "SEAFOAM_ISLANDS": "mt_moon", "CERULEAN_CAVE": "mt_moon",
    "VICTORY_ROAD": "mt_moon", "CINNABAR_VOLCANO": "pokemon_mansion", "GIANT_VOLCANO": "pokemon_mansion", "KANTO_POKEMON_TOWER": "pokemon_tower",
    "KANTO_SS_ANNE": "ss_anne", "SAFARI_ZONE": "safari_zone", "POWER_PLANT": "rocket_hideout",
}
for _n in (1, 2):
    KANTO_AREAS[f"KANTO_ROUTE_{_n}"] = "route_1"
for _n in range(3, 11):
    KANTO_AREAS[f"KANTO_ROUTE_{_n}"] = "route_3"
for _n in range(11, 16):
    KANTO_AREAS[f"KANTO_ROUTE_{_n}"] = "route_11"
for _n in range(16, 19):
    KANTO_AREAS[f"KANTO_ROUTE_{_n}"] = "route_16"
for _n in range(19, 22):
    KANTO_AREAS[f"KANTO_ROUTE_{_n}"] = "route_19"
for _n in (22, 23, 26, 27, 28):
    KANTO_AREAS[f"KANTO_ROUTE_{_n}"] = "route_22"
for _n in (24, 25):
    KANTO_AREAS[f"KANTO_ROUTE_{_n}"] = "route_24"
KANTO_KINDS = {"wild": "wild_pokemon_battle", "trainer": "trainer_battle", "gym": "gym_battle",
               "final": "final_battle", "gym_lobby": "pokemon_gym", "victory": "victory_trainer"}
# Orre (assets/audio/music/orre, XD's tracks from the Orre 2.1.1 fan game; Jordan 11-20, Q16): each place's theme and Orre's
# battle themes; places XD has no theme for take the nearest one. A trainer battle with a villain plays Cipher's theme.
ORRE_AREAS = {
    "OUTSKIRT_STAND": "outskirt_stand", "PHENAC_CITY": "phenac_city", "PRESTIGE_PRECEPT_CENTER": "pre_gym",
    "PYRITE_TOWN": "pyrite_town", "PYRITE_BUILDING": "pyrite_town", "PYRITE_CAVE": "the_under", "THE_UNDER": "the_under",
    "UNDER_COLOSSEUM": "orre_colosseum", "AGATE_VILLAGE": "agate_village", "RELIC_CAVE": "relic_forest",
    "RELIC_FOREST": "relic_forest", "MT_BATTLE": "mt_battle", "GATEON_PORT": "gateon_port", "POKEMON_HQ_LAB": "gateon_port",
    "KAMINKO_HOUSE": "gateon_port", "SS_LIBRA": "world_map", "XD_ONBS": "onbs", "SNAGEM_HIDEOUT": "snagem_hideout",
    "SHADOW_PKMN_LAB": "cipher_key_lair", "XD_CIPHER_LAB": "cipher_key_lair", "XD_CIPHER_KEY_LAIR": "cipher_key_lair",
    "ORRE_COLOSSEUM": "orre_colosseum", "REALGAM_TOWER": "realgam_tower", "CIPHER_COMMAND": "realgam_tower",
    "DEEP_COLOSSEUM": "orre_colosseum", "XD_CITADARK_ISLE": "citadark_isle", "ORRE_DESERT": "world_map",
    "ORRE_POKE_SPOTS": "poke_spot", "OASIS_POKE_SPOT": "poke_spot", "CAVE_POKE_SPOT": "poke_spot",
}
ORRE_KINDS = {"wild": "wild_battle", "trainer": "trainer_battle", "gym": "colosseum_battle", "final": "evice_battle",
              "victory": "victory", "villain": "cipher_battle", "center": "pokemon_center", "gym_lobby": "orre_colosseum"}
# Screen music from the same soundtrack, in every region.
THEMES = {"center": "pokemon_center", "lab": "oak_lab", "oak": "professor_oak", "home": "home",
          "game_corner": "game_corner", "evolution": "evolution", "enc_male": "male_trainer_appears",
          "enc_female": "female_trainer_appears", "enc_rocket": "team_rocket_appears",
          "enc_rival": "rival_theme", "enc_jessie": "jessie_james"}
# Jingles, cued by the line that announces the moment (first match wins).
JINGLE_CUES = (
    (re.compile(r"received the .*badge", re.I), "earn_gym_badge"),
    (re.compile(r"grew to lv", re.I), "level_up"),
    (re.compile(r"(?<!mega )evolved into", re.I), "congrats_evolve"),  # (Mega Evolution isn't an evolution: no fanfare)
    (re.compile(r"you caught .*!|was caught!", re.I), "pokemon_caught"),
    (re.compile(r"restored your team|team is (fully )?healed|back to full health", re.I), "pokemon_healed"),
    (re.compile(r"received the ", re.I), "key_item"),
    (re.compile(r"\byou (picked|got) \d", re.I), "picked_up_an_item"),
)
# Trainer classes whose encounter is the girls' theme, and the villain teams.
FEMALE_CLASSES = {"LASS", "BEAUTY", "PICNICKER", "AROMA_LADY", "BATTLE_GIRL", "PARASOL_LADY", "SWIMMER_F",
                  "COOLTRAINER_F", "TWINS", "KIMONO_GIRL", "MEDIUM", "CHANNELER", "LADY", "NURSE", "IDOL",
                  "POKEFAN_F", "SCHOOL_KID_F", "PSYCHIC_F", "TUBER_F", "CRUSH_GIRL", "ACE_TRAINER_F",
                  "SKIER", "MAID", "WAITRESS", "DANCER", "ARTIST_F", "VETERAN_F", "SCIENTIST_F",
                  "PICNIKER", "OFFICE_LADY", "PUNK_GIRL", "SCHOOLGIRL", "FESTIVAL_GIRL", "ACTRESS"}  # (+ 11-18)
VILLAIN_WORDS = ("ROCKET", "MAGMA", "AQUA", "GALACTIC", "PLASMA", "FLARE", "SKULL", "MACRO", "YELL", "STAR",
                 "CIPHER", "GRUNT", "ADMIN", "BOSS", "SNAGEM")

_current = None  # the game's MusicManager (for line_cue)
# A region's own soundtrack (11-23, Unova's first): assets/audio/music/<region>/music.json, read once:
#   {"areas": {AREA: track | {SEASON: track}}, "rooms": {"AREA:room": track}, "kinds": {kind: track}}
# tracks are <name>.ogg in that folder; a kind there ("wild", "trainer", "gym", "final", "victory", "center", "villain"...)
# wins over the shared themes. Rooms: a town's room or a route map's room floor (the Center, a Gym, a grotto).
# 12-12 (Paldea, as Scarlet's own tables have it): a place whose track is SILENCE plays nothing (its Elite Four's rooms, the
# lighthouse, Area Zero's lab); "wild_areas" {AREA or "AREA:room": track} - the wild theme by where you are (a province's);
# "flags" {a battle's story flag, or its start ending in "*": track} - one exact story battle's; "trainers" also takes
# "CLASS/Name" and "AREA/Name" before the bare name; "trainer_classes" {CLASS: track}; "trainer_areas" {AREA: track} - the
# trainer theme there; "eyes" {"*": track} - everyone's; "phases" {track: {"next": track, "last": track}} - a Leader's theme as
# their next, then their last Pokemon comes out.
REGION_MUSIC = {}
SILENCE = "(silence)"
WILD_KINDS = ("wild",)


def class_key(cls):
    """A trainer class as the lists above spell it (11-18: the regions' data write "AROMA LADY", "SWIMMER♀",
    "POKÉFAN♂"...): capitals, underscores, a female sign as _F, the male sign dropped."""
    c = str(cls or "").upper().replace("É", "E").replace(" ", "_").replace("♀", "_F").replace("♂", "")
    return c.replace("__", "_").strip("_")


def line_cue(text):
    """A text box line just came up: play its fanfare, if it announces one."""
    if _current is not None:
        _current.cue(text)
EXTS = (".ogg", ".mp3", ".wav")


class MusicManager:
    def __init__(self, game):
        self.game = game
        global _current
        _current = self
        self.kind = None
        self.path = None      # the track playing
        self.jingle_channel = None  # a fanfare playing over the paused music
        self.pending = None   # what to play once the victory jingle ends
        self.hof_until = 0    # (after a Champion win the Hall of Fame theme holds off the area music till then)
        self.layers = []      # [(channel, sound, flag)]: a track's extra parts playing in step with it (layered())
        self.layer_ids = []   # (their channels' numbers)

    def tracks(self, kind, region=None):
        files = getattr(self.game.assets, "sound_map", {})
        names = [f for f in files if f.endswith(EXTS)]
        words = KINDS.get(kind, ())
        matches = [f for f in names if any(w in os.path.splitext(f)[0] for w in words)]
        if region:
            own = [f for f in matches if f.startswith(region.lower() + "_")]
            if own:  # this region's tracks (plus the built-in ones), not other regions'
                return [files[f] for f in matches if f in own or f.startswith("music_")]
        return [files[f] for f in matches]

    def region_table(self, region):
        if region not in REGION_MUSIC:
            path = os.path.join(getattr(self.game.assets, "assets_dir", "") or "", "audio", "music", str(region or "").lower(), "music.json")
            try:
                with open(path, encoding="utf-8") as f:
                    REGION_MUSIC[region] = json.load(f)
            except (OSError, ValueError):
                REGION_MUSIC[region] = {}
        return REGION_MUSIC[region]

    def place_key(self):
        """(area, room): a town's room you're in, or a route map's room floor; room None outdoors."""
        area = getattr(self.game.story_manager, "current_area_key", "")
        st = getattr(self.game, "current_state", None)
        room = getattr(st, "room", None)
        run = getattr(st, "run", None)
        if run is not None and getattr(run, "recipe", None):
            floors = ((run.recipe.get("art") or {}).get("room_floors") or {})
            room = next((n for n, i in floors.items() if i == getattr(run, "index", -1)), None)
        return area, room if isinstance(room, str) else None

    def zone_track(self, table, area):
        """A part of an outdoor map with a track of its own (music.json "zones": {area: [{"track", "rect": [x0, y0, x1, y1]
        (none: the whole map), "flags": ["flag", "not:flag"]}]}), by where you stand; else None. (Paldea 12-15: Cortondo
        inside South Province Area Two, the Crystal Pool, the Festival of Masks)"""
        zones = (table.get("zones") or {}).get(area)
        if not zones:
            return None
        st = getattr(self.game, "current_state", None)
        at = getattr(getattr(st, "run", None), "player", None) or getattr(st, "player", None)
        flags = getattr(self.game.story_manager, "story_flags", None) or {}
        for z in zones:
            if any(bool(flags.get(f[4:])) if f.startswith("not:") else not flags.get(f) for f in z.get("flags") or ()):
                continue
            r = z.get("rect")
            if r is None or (isinstance(at, (tuple, list)) and r[0] <= at[0] <= r[2] and r[1] <= at[1] <= r[3]):
                return z.get("track")
        return None

    def region_track(self, kind, region):
        """The region's own track for this kind of music here (its music.json), or None."""
        table = self.region_table(region) if region else {}
        if not table:
            return None
        if kind in ("town", "route"):
            area, room = self.place_key()
            name = (table.get("rooms") or {}).get(f"{area}:{room}") if room else None
            name = name or (self.zone_track(table, area) if not room else None) or (table.get("areas") or {}).get(area)
            if isinstance(name, dict):
                name = self._pick_variant(name)
            if name == SILENCE:
                return SILENCE
        else:
            name = (table.get("kinds") or {}).get(kind)
            before = getattr(self, "battle_kind", None) or self.kind   # (a battle with its own theme plays as a "scene")
            if kind in WILD_KINDS and table.get("wild_areas"):
                area, room = self.place_key()
                name = table["wild_areas"].get(f"{area}:{room}") or table["wild_areas"].get(area) or name
            elif kind == "trainer" and table.get("trainer_areas"):
                name = table["trainer_areas"].get(self.place_key()[0]) or name
            if kind == "victory" and before == "wild":   # (after a wild battle its own fanfare, where the region has one: B2W2's WIN2)
                name = (table.get("kinds") or {}).get("victory_wild") or name
            elif kind == "victory" and before in ("gym", "final"):   # (after a Gym Leader or the League: its own, Shield's win03)
                name = (table.get("kinds") or {}).get("victory_gym") or name
        path = os.path.join(getattr(self.game.assets, "assets_dir", "") or "", "audio", "music", str(region).lower(), f"{name}.ogg") if name else None
        return path if path and os.path.isfile(path) else None

    def _pick_variant(self, name):
        """A place's music by season (Unova's SPRING / SUMMER...) or by time of day (DAY / EVE / NIGHT, the game's
        clock: Sinnoh's and Hisui's day and night themes), else its first track."""
        try:
            from src.world import seasons
            pick = name.get(seasons.current_season())
        except Exception:
            pick = None
        if not pick:
            try:   # (the game's clock, src/world/game_clock.py: a region's MORNING / LATE_NIGHT / EVENING keys first)
                from src.world import game_clock
                pick = game_clock.music_pick(name, self.game.assets.time_of_day())
            except Exception:
                pick = name.get("DAY")
        return pick or next(iter(name.values()), None)

    def kanto_track(self, kind, region):
        """Kanto's own track for this kind of music here (the area's theme, the battle themes),
        or None. The title screen's Hall of Fame theme plays anywhere."""
        folder = os.path.join(getattr(self.game.assets, "assets_dir", "") or "", "audio", "music", "kanto")
        if not os.path.isdir(folder):
            return None
        if region == "ORRE" and kind not in ("title", "hall_of_fame"):
            return self.orre_track(kind)
        if kind in ("title", "hall_of_fame"):
            name = "hall_of_fame"
        elif kind in THEMES:
            name = THEMES[kind]
        elif region != "KANTO":
            return None
        elif kind in ("town", "route"):
            name = KANTO_AREAS.get(getattr(self.game.story_manager, "current_area_key", ""))
        elif kind == "victory":
            name = "gym_victory" if self.kind in ("gym", "final") else KANTO_KINDS["victory"]
        else:
            name = KANTO_KINDS.get(kind)
        path = os.path.join(folder, f"{name}.mp3") if name else None
        return path if path and os.path.isfile(path) else None

    def orre_track(self, kind):
        """Orre's own track for this kind of music here, or None (the shared screen themes then)."""
        folder = os.path.join(getattr(self.game.assets, "assets_dir", "") or "", "audio", "music", "orre")
        if kind in ("town", "route"):
            name = ORRE_AREAS.get(getattr(self.game.story_manager, "current_area_key", ""))
        else:
            name = ORRE_KINDS.get(kind)
        path = os.path.join(folder, f"{name}.ogg") if name else None
        return path if path and os.path.isfile(path) else None

    @staticmethod
    def _load_play(path, loops, fade_ms=0):
        """Load and play a track. A looping track with a "<name>_intro.ogg" beside it plays that once first, then loops
        itself (12-08, Galar's battle themes: Shield plays each one's intro once, then its loop). fade_ms: faded in."""
        intro = os.path.splitext(path)[0] + "_intro.ogg"
        if loops == -1 and os.path.isfile(intro):
            pygame.mixer.music.load(intro)
            pygame.mixer.music.set_volume(music_volume())
            pygame.mixer.music.play(0, fade_ms=fade_ms)
            pygame.mixer.music.queue(path, "", -1)
            return
        pygame.mixer.music.load(path)
        pygame.mixer.music.set_volume(music_volume())
        pygame.mixer.music.play(loops, fade_ms=fade_ms)

    def foe_out(self, battle):
        """A foe's Pokemon comes out: a theme with "phases" in music.json turns to its "next" piece once a Pokemon of theirs
        is down, and to its "last" for their last one (Scarlet's Gym Leaders: the crowd joins in). Called by battle.py."""
        table = self._table()
        base = getattr(self, "phase_of", None)
        here = os.path.splitext(os.path.basename(self.path or ""))[0]
        if here in (table.get("phases") or {}):
            base = self.phase_of = here
        ph = (table.get("phases") or {}).get(base) or {}
        if not ph or here not in {base, *ph.values()}:
            return
        team = [p for p in (getattr(battle, "opponent_team", None) or []) if p is not None]
        up = sum(1 for p in team if int(getattr(p, "current_hp", 0) or 0) > 0)
        if len(team) < 2 or up >= len(team):
            return
        want = ph.get("last") if up <= 1 else ph.get("next")
        path = os.path.join(os.path.dirname(self.path), f"{want}.ogg") if want else None
        if path and path != self.path and os.path.isfile(path) and pygame.mixer.get_init():
            try:
                self._load_play(path, -1)
                self.path = path
            except Exception as e:
                print(f"Music: couldn't play {path}: {e}")

    def foe_dynamax(self, battle):
        """The foe Dynamaxes: a battle theme with a "<name>_dynamax.ogg" beside it turns to that (Shield: the Gym Leader's
        and the Tournament's themes, the crowd joining in as the last Pokemon grows). Called by battle_gimmicks.dynamax."""
        if not self.path or self.path.endswith("_dynamax.ogg"):
            return
        path = os.path.splitext(self.path)[0] + "_dynamax.ogg"
        if os.path.isfile(path) and pygame.mixer.get_init():
            try:
                self._layers_stop()
                self._load_play(path, -1)
                self.path = path
            except Exception as e:
                print(f"Music: couldn't play {path}: {e}")

    def _table(self):
        """The current region's music.json, or {}."""
        try:
            return self.region_table(self.game.story_manager.get_current_region()) or {}
        except Exception:
            return {}

    def _has_kind(self, kind):
        """The current region's music.json names a track for this kind."""
        try:
            region = self.game.story_manager.get_current_region()
        except Exception:
            return False
        return bool(region and self.region_track(kind, region))

    def _battle_room(self, battle):
        """A battle's track by the walked room it began in: music.json "battle_rooms" {"AREA:room": track}, a room name
        ending in "_" or a number matching by its start ("ISLE_OF_ARMOR_NORTH:darkness" for darkness_1..5)."""
        room = getattr(battle, "from_room", None)
        try:
            region = self.game.story_manager.get_current_region()
            area = self.game.story_manager.current_area_key
        except Exception:
            return None
        table = (self.region_table(region) or {}).get("battle_rooms") if region and room else None
        if not table:
            return None
        name = table.get(f"{area}:{room}") or table.get(f"{area}:{str(room).rstrip('0123456789').rstrip('_')}")
        path = os.path.join(getattr(self.game.assets, "assets_dir", "") or "", "audio", "music", str(region).lower(), f"{name}.ogg") if name else None
        return f"{str(region).lower()}/{name}" if path and os.path.isfile(path) else None

    def play_file(self, name, loop=True):
        """A scene's own track by name (assets/audio/music/<region>/<name>.ogg, e.g. "orre/miror_b")."""
        path = os.path.join(getattr(self.game.assets, "assets_dir", "") or "", "audio", "music", *f"{name}.ogg".split("/"))
        if not pygame.mixer.get_init() or not os.path.isfile(path) or (path == self.path and pygame.mixer.music.get_busy()):
            return
        self.__dict__.pop("_soft", None)   # (a scene's own track: no seamless fade still to come)
        try:
            self._layers_stop()
            self._load_play(path, -1 if loop else 0)
            self.kind, self.path = "scene", path
        except Exception as e:
            print(f"Music: couldn't play {path}: {e}")

    def play(self, kind, force=False):
        """Switch to this kind of music (no restart if the same track is already playing)."""
        if not pygame.mixer.get_init():
            return
        if self.kind == "victory" and kind != "victory" and pygame.mixer.music.get_busy():
            self.pending = kind  # let the jingle finish first
            return
        if self.kind == "hall_of_fame" and kind in ("town", "route") and pygame.time.get_ticks() < self.hof_until:
            self.pending = kind  # (the Hall of Fame theme plays on over the walk to the Hall and the trip home)
            return
        region = None
        try:
            region = self.game.story_manager.get_current_region()
        except Exception:
            pass
        path = self.region_track(kind, region) or self.kanto_track(kind, region)
        if path == SILENCE:
            self.__dict__.pop("_soft", None)
            if self.path != SILENCE or pygame.mixer.music.get_busy():
                self._layers_stop()
                pygame.mixer.music.fadeout(600)
            self.kind, self.path = kind, SILENCE
            return
        if path and path == self.path and pygame.mixer.music.get_busy() and not force:
            if self.__dict__.pop("_soft", None):   # (back where it was going from: up again)
                pygame.mixer.music.set_volume(music_volume())
            return
        soft = self.__dict__.get("_soft")
        if soft and path == soft["path"]:
            return
        if path and kind in ("town", "route") and self.kind in ("town", "route") and pygame.mixer.music.get_busy() \
                and (getattr(self.game, "seamless_step", False) or soft):   # (12-18, Jordan "cut pauses": over a seamless world's
            self._soft = {"path": path, "kind": kind, "region": region, "t0": pygame.time.get_ticks(),   # old edge the place's
                          "from": soft["from"] if soft else pygame.mixer.music.get_volume()}             # music fades down, then
            self.kind = kind                                                                             # the next fades up: update())
            return
        if not path:
            if kind == self.kind and pygame.mixer.music.get_busy() and not force and not self._was_kanto():
                return
            choices = self.tracks(kind, region)
            if not choices:
                return
            path = os.path.join(self.game.assets.sounds_dir, random.choice(choices))
        self.__dict__.pop("_soft", None)   # (any other change: now, and no seamless fade still to come)
        try:
            self._layers_stop()
            self._load_play(path, 0 if kind == "victory" else -1)
            pygame.mixer.music.set_endevent(self._end_event())
            self.kind = kind
            self.path = path
            self._layers_start(region, path)
        except Exception as e:
            print(f"Music: couldn't play {path}: {e}")

    # ---- layered tracks (11-25, Unova's Village Bridge: Black 2 adds a musician's instruments to the place's music as you
    # meet each one). music.json "layers": {"<base track>": [{"file": "<part track>", "flag": "<story flag>"}, ...]}: the
    # base plays as usual; each part (the same length, rendered from the same sequence: kanto_handoff/unova_map_tools/
    # music.py LAYERS) loops on a channel of its own, started with it, heard once its flag is set.
    LAYER_CHANNELS = (14, 15, 13, 12, 11, 10)

    def _layers_start(self, region, path):
        table = self.region_table(region) if region else {}
        parts = (table.get("layers") or {}).get(os.path.splitext(os.path.basename(path))[0]) if table else None
        if not parts:
            return
        if pygame.mixer.get_num_channels() < max(self.LAYER_CHANNELS) + 1:
            pygame.mixer.set_num_channels(max(self.LAYER_CHANNELS) + 1)
        folder = os.path.dirname(path)
        for ch_id, part in zip(self.LAYER_CHANNELS, parts):
            f = os.path.join(folder, str(part.get("file")) + ".ogg")
            if not os.path.isfile(f):
                continue
            try:
                snd = pygame.mixer.Sound(f)
                ch = pygame.mixer.Channel(ch_id)
                ch.play(snd, loops=-1)
                self.layers.append((ch, snd, part.get("flag")))
                self.layer_ids.append(ch_id)
            except Exception as e:
                print(f"Music: couldn't play the part {f}: {e}")
        self._layers_volume()

    def _layers_volume(self):
        flags = getattr(getattr(self.game, "story_manager", None), "story_flags", {}) or {}
        for ch, _snd, flag in self.layers:
            ch.set_volume(music_volume() if (not flag or flags.get(flag)) else 0.0)

    def _layers_stop(self):
        for ch, _snd, _flag in self.layers:
            ch.stop()
        self.layers, self.layer_ids = [], []

    # ---- jingles
    def cue(self, text):
        for pattern, name in JINGLE_CUES:
            if pattern.search(str(text)):
                self.jingle(name)
                return

    def jingle(self, name):
        """Pause the music, play the fanfare once; update() lets the music carry on after it."""
        if not pygame.mixer.get_init():
            return
        path = os.path.join(getattr(self.game.assets, "assets_dir", "") or "", "audio", "music", "kanto", f"{name}.mp3")
        if not os.path.isfile(path):
            return
        try:
            sound = pygame.mixer.Sound(path)
        except Exception as e:
            print(f"Music: couldn't play {path}: {e}")
            return
        if self.jingle_channel and self.jingle_channel.get_busy():
            self.jingle_channel.stop()
        pause_music(keep=self.layer_ids)
        sound.set_volume(music_volume())
        self.jingle_channel = sound.play()
        if self.jingle_channel is None:   # (every channel busy: no fanfare, so nothing to wait for)
            unpause_music()

    def go_away(self):
        """The game left for another app (Android): every sound held where it is."""
        if pygame.mixer.get_init():
            pause_music(keep=range(pygame.mixer.get_num_channels()))

    def come_back(self):
        """Back in the game: all of it on again - but in the middle of a fanfare the music still waits for its end."""
        if not pygame.mixer.get_init():
            return
        if self.jingle_channel is not None and self.jingle_channel.get_busy():
            for i in range(pygame.mixer.get_num_channels()):
                if i not in self.layer_ids:
                    pygame.mixer.Channel(i).unpause()
        else:
            unpause_music()

    HOF_HOLD_MS = 45000

    def hall_of_fame(self):
        """A Champion beaten (any region): the Hall of Fame theme, held for a while over what comes next."""
        self.pending = None
        self.play("hall_of_fame", force=True)
        self.hof_until = pygame.time.get_ticks() + self.HOF_HOLD_MS

    SOFT_OUT, SOFT_IN = 700, 900   # (ms: a seamless step's music, down and then up)

    def _soft_tick(self):
        s = self.__dict__.get("_soft")
        if not s or self.jingle_channel is not None:   # (a fanfare playing: the change waits for it)
            return
        t = pygame.time.get_ticks() - s["t0"]
        if t < self.SOFT_OUT and pygame.mixer.music.get_busy():
            pygame.mixer.music.set_volume(s["from"] * (1.0 - t / float(self.SOFT_OUT)))
            return
        self.__dict__.pop("_soft", None)
        try:
            self._layers_stop()
            self._load_play(s["path"], -1, self.SOFT_IN)
            pygame.mixer.music.set_endevent(self._end_event())
            self.kind, self.path = s["kind"], s["path"]
            self._layers_start(s["region"], s["path"])
        except Exception as e:
            print(f"Music: couldn't play {s['path']}: {e}")

    def update(self):
        """Each frame: once a fanfare ends, the music goes on from where it paused."""
        self._soft_tick()
        if self.kind == "hall_of_fame" and self.pending and pygame.time.get_ticks() >= self.hof_until:
            kind, self.pending = self.pending, None
            self.play(kind)
        if self.jingle_channel is not None and not self.jingle_channel.get_busy():
            self.jingle_channel = None
            unpause_music()   # (its layers with it)
        self._place_tick = getattr(self, "_place_tick", 0) + 1
        if self.layers and self._place_tick % 10 == 0:
            self._layers_volume()   # (a musician met: their part comes in)
        if self.kind in ("town", "route") and self._place_tick % 20 == 0 and self.jingle_channel is None:
            try:   # (a region with its own soundtrack: in or out of a room, or a new season, changes the track)
                region = self.game.story_manager.get_current_region()
            except Exception:
                region = None
            if region and self.region_table(region):
                path = self.region_track(self.kind, region)
                if path and path != self.path:
                    self.play(self.kind)

    def encounter_kind(self, battle):
        """The 'eyes meet' theme for the trainer about to battle (None for leaders and the like)."""
        cls = class_key(getattr(battle, "trainer_class", ""))
        name = str(getattr(battle, "trainer_name", "") or "").upper()
        if cls in ("GYM_LEADER", "ELITE_FOUR", "CHAMPION", "WILD", ""):
            return None
        if "JESSIE" in name or "JAMES" in name:
            return "enc_jessie"
        if cls.startswith("RIVAL") or name == str(getattr(self.game, "rival_name", "")).upper():
            return "enc_rival"
        if any(w in cls for w in VILLAIN_WORDS):
            return "enc_rocket"
        if cls in FEMALE_CLASSES or cls.endswith("_F"):
            return "enc_female"
        return "enc_male"

    def _region_own(self, battle, what):
        """The region's own track for this battle ("<region>/<track>"), from its music.json: "legends" {dex number: track}
        for a wild Pokemon; "trainers" {exact trainer name: track}, then kinds "rival" / "champion" for a trainer battle;
        "eyes" {trainer class: track} for the 'eyes meet' moment. None when the region has none (11-25, Unova)."""
        if battle is None:
            return None
        try:
            region = self.game.story_manager.get_current_region()
        except Exception:
            return None
        table = self.region_table(region) if region else {}
        if not table or not table.get(what) and what != "trainers":
            return None
        name = None
        cls, who = class_key(getattr(battle, "trainer_class", "")), str(getattr(battle, "trainer_name", "") or "")
        if what == "classes":
            name = (table.get("classes") or {}).get(type(battle).__name__)
        elif what == "legends":
            mons = [p for p in (getattr(battle, "opponent_team", None) or []) if p is not None]
            pid = getattr(mons[0], "id", None) if mons else None
            name = (table.get("legends") or {}).get(str(pid)) if pid is not None else None
        elif what == "eyes":   # (11-30: Black 2's class table; "eyes_names" for a trainer whose own line differs - a girl School Kid)
            name = ((table.get("eyes_names") or {}).get(str(getattr(battle, "trainer_name", "") or ""))
                    or (table.get("eyes") or {}).get(cls)
                    or (self.encounter_kind(battle) and (table.get("eyes") or {}).get("*")))
        else:
            kinds = table.get("kinds") or {}
            flag = str(getattr(battle, "victory_flag", "") or "")
            if flag:
                name = next((t for f, t in (table.get("flags") or {}).items()
                             if f == flag or f.endswith("*") and flag.startswith(f[:-1])), None)
            own = table.get("trainers") or {}
            name = name or own.get(f"{cls}/{who}") or own.get(f"{self.place_key()[0]}/{who}") or own.get(who)
            name = name or (table.get("trainer_classes") or {}).get(cls)
            if not name and self.encounter_kind(battle) == "enc_rival":
                name = kinds.get("rival")
            if not name and getattr(battle, "trainer_class", "") == "CHAMPION":
                name = kinds.get("champion")
        if not name:
            return None
        path = os.path.join(getattr(self.game.assets, "assets_dir", "") or "", "audio", "music", str(region).lower(), f"{name}.ogg")
        return f"{str(region).lower()}/{name}" if os.path.isfile(path) else None

    def _was_kanto(self):
        """True while a Kanto area theme plays (leaving it for another kind of place changes it)."""
        return bool(self.path) and os.sep + "kanto" + os.sep in self.path

    def victory(self):
        self.pending = None
        self.play("victory", force=True)

    def on_track_end(self):
        """MUSIC_ENDED_EVENT: after the jingle, go back to the area's music."""
        if self.kind == "victory":
            self.kind = None
            if self.pending:
                kind, self.pending = self.pending, None
                self.play(kind)

    def for_state(self, state):
        """Pick the music for a screen the game just switched to (menus keep what's playing)."""
        from src.states.battle import TrainerBattleState, WildBattleState
        from src.states.overworld import CityState, PlayState, GymLobbyState
        from src.states.menus import MainMenuState
        if isinstance(state, WildBattleState) or isinstance(state, TrainerBattleState):   # (which fanfare its win plays)
            big = getattr(state, "battle_type", "") == "gym" or getattr(state, "trainer_class", "") in ("GYM_LEADER", "ELITE_FOUR", "CHAMPION")
            self.battle_kind = "wild" if isinstance(state, WildBattleState) else "gym" if big else "trainer"
            self.phase_of = None
        if isinstance(state, WildBattleState):
            own = self._region_own(state, "classes") or self._region_own(state, "legends")   # (a battle of its own kind by its
            if own:   #  class first - Galar's fog battle, "classes" {class name: track}, 12-08; then a legend's, "legends" {dex number: track})
                return self.play_file(own)
            kind = "gym" if getattr(state, "is_boss_battle", False) else "wild"
            if kind == "gym" and self._table().get("boss_is_wild"):   # (Scarlet: a standing Pokemon plays the place's own wild theme)
                kind = "wild"
            if getattr(getattr(state, "opponent_pokemon", None), "raid_stage", None) and self._has_kind("raid"):
                kind = "raid"   # (a Max Raid: the region's own raid theme, Galar 12-08)
        elif type(state).__name__ == "TrainerIntroState" and self._orre() and isinstance(getattr(state, "next_state", None), TrainerBattleState):
            return self.for_state(state.next_state)   # (Orre: XD has no "eyes meet" themes; the battle's own track starts)
        elif isinstance(state, TrainerBattleState):
            track = (getattr(state, "battle_options", None) or {}).get("music")
            if track:   # (a battle with its own theme: Willie, Miror B.)
                return self.play_file(track)
            own = self._region_own(state, "trainers") or self._battle_room(state)
            if own:   # (the region's music.json: a trainer's own theme by name, the rival's, the Champion's; Unova 11-25;
                return self.play_file(own)   #  then by the room it began in - Galar's towers and Cup, 12-08)
            big = (state.battle_type == "gym" or getattr(state, "is_boss_battle", False)
                   or state.trainer_class in ("GYM_LEADER", "ELITE_FOUR", "CHAMPION"))
            kind = ("final" if state.trainer_class in ("ELITE_FOUR", "CHAMPION")
                    else "gym" if big else "trainer")
            if kind == "trainer" and self._orre() and any(w in class_key(state.trainer_class) for w in VILLAIN_WORDS + ("PEON",)):
                kind = "villain"   # (Orre: Cipher's and Snagem's battles have their own theme)
        elif isinstance(state, GymLobbyState):
            kind = "gym_lobby"
        elif type(state).__name__ in ("PokeCenterState", "CenterInsideState"):
            kind = "center"
        elif type(state).__name__ == "EvolutionState":
            kind = "evolution"
        elif type(state).__name__ in ("GameCornerState", "SlotsState",
                                      "VoltorbFlipState", "PrizeCounterState", "BlackjackState"):
            kind = "game_corner"
        elif type(state).__name__ == "StarterSelectionState":
            kind = "lab"
        elif type(state).__name__ == "TrainerIntroState":
            own = self._region_own(getattr(state, "next_state", None), "eyes")
            if own:   # (the region's own "eyes meet" theme for this class: music.json "eyes"; Unova 11-25)
                return self.play_file(own)
            kind = self.encounter_kind(getattr(state, "next_state", None))
            if kind is None:
                return
        elif isinstance(state, MainMenuState):
            kind = "title"
        elif isinstance(state, CityState):
            kind = "town"
        elif isinstance(state, PlayState):
            kind = "route"
        elif type(state).__name__ == "CoopWorldState":  # (a co-op guest, back on the map)
            kind = "town" if state.game.loader.area_data.get("STORY_PROGRESSION", {}).get(state.area_key, {}).get("area_type") == "town" else "route"
        else:
            return
        self.play(kind)

    def _orre(self):
        try:
            return self.game.story_manager.get_current_region() == "ORRE"
        except Exception:
            return False

    @staticmethod
    def _end_event():
        from src.config import MUSIC_ENDED_EVENT
        return MUSIC_ENDED_EVENT

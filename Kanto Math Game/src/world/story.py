# [REF-0017: Story Manager]
import random
import re
from src.pokemon.data import Pokemon

_TM_KEY = re.compile(r"^TM\d{3}$")


class Bag(dict):
    """A region's Bag: item -> how many. A TM is one item, never more (Jordan, 11-17: reusable, and a Bag never shows
    more than one, however it was got or merged)."""

    def __init__(self, *a, **k):
        super().__init__()
        self.update(*a, **k)

    def __setitem__(self, key, qty):
        if isinstance(key, str) and _TM_KEY.match(key) and isinstance(qty, (int, float)) and qty > 1:
            qty = 1
        super().__setitem__(key, qty)

    def update(self, *a, **k):
        for key, qty in dict(*a, **k).items():
            self[key] = qty

    def setdefault(self, key, default=None):
        if key not in self:
            self[key] = default
        return self[key]

    def copy(self):
        return Bag(self)



def _kept_size(p):
    """A Pokemon's 0-255 size as it's saved: rolled now if it has none yet (a catch rolls it; an older save's Pokemon gets
    its roll at its next save, then keeps it - Hisui, 12-02)."""
    if getattr(p, "size", None) is None:
        from src.pokemon.data import roll_size
        p.size = roll_size()
    return p.size

class StoryManager:
    """Tracks the player's progress through the story."""

    def __init__(self):
        __import__("src.world.game_clock", fromlist=["bind"]).bind(self)   # (the game's clock reads the region / Moon side)
        # Each region keeps its own party, PC and bag (see "Regional storage" below).
        self.region_stores = {}
        self.linked_regions = set()
        self.active_store = "KANTO"
        self.player_team = []
        self.pc_pokemon = [None] * 300
        self.rival_starter_raw = None
        self.user_rival_starter_raw = None
        self.starting_region = "KANTO"
        # Regions this save has been to (cross-gen evolution gating, src/pokemon/evolution.py).
        self.visited_region_set = set()
        # One rival per region, never repeated within a save: {region: {name, character, starter_id}}
        self.region_rivals = {}
        self.game_started = False
        self.checkpoint = None
        self.current_area_key = "PALLET_TOWN"
        self.last_area_key = None   # (where you came from; a loaded save starts with none: Continue onto a route map, 11-20)
        self.species_evolution_xp = {}
        self.badges = {"KANTO": [], "JOHTO": []}
        self.active_badge_region = "KANTO"
        self.defeated_trainers = {}
        self.story_flags = {self.TM_NUMBERS_FLAG: True, self.TM_NUMBERS_V2_FLAG: True}   # (a new save: today's TM numbers)
        self.current_streak = 0
        self.money = 3000
        self.play_seconds = 0.0  # time played, for the Trainer Card (Game.run adds to it)
        self.trainer_id = random.randint(10000, 99999)  # the Trainer Card's ID No.
        self.catch_counts = {}
        self.inventory = {}
        self.balls_left = 5
        self.poffins = []  # Poffin Case contents: dicts from src.pokemon.poffin.cook
        self.notified_missions = []
        self.initialized = False
        # "AUTO" follows the story; a number locks a level from math_levels.json
        self.math_difficulty = "AUTO"
        self.prefs = {}          # Options (src/core/settings.py)
        self.math_stats = self._blank_math_stats()
        self.feat_counts = {}  # the Quest Book's Feats: {region: {kind: n}} (src/world/feats.py)
        self.level_cap_mode = "STORY"  # STORY, OBEDIENCE or NONE (Options)
        self.last_center = None  # area key of the last Pokemon Center used (whiteouts go there)
        self.autosave = True     # Options: save every time you travel to a new area
        self.exp_share = True    # Options: the whole party earns XP, as in Gen 6+ (Jordan, 10-29)
        self.game_speed = 1      # Options: 2 = twice the frames a second (Jordan, 11-02)
        self.battle_style = "TRADITIONAL"  # Options: or "OVERWORLD" (Jordan, 11-07: trainer battles drawn on the map)
        self.tracked_mission = None  # the Journal mission the route guide points to (None: the first story one)
        self.repel_routes = 0        # routes a Repel still keeps wild Pokemon away on
        self.meal = None             # a meal's power going (src/world/meals.py: Paldea's restaurants, 12-07)
        self.selected_ball = None    # the ball you throw (catching.selected)

    # ---- Regional storage --------------------------------------------------------------
    # Each region has its own party, PC and bag, so a new region starts fresh (key items too).
    # Becoming Champion of a second region links those regions' storage into one; every later
    # title joins it. Sub-regions use their region's storage; the Orange Islands and Orre are regions of
    # their own with their own (a REGION_START "storage_region" would share another's). Money is shared
    # everywhere; Poke Balls live in each region's own Bag.
    LINKED = "LINKED"
    CARRY_ITEMS = {"SS_TICKET", "MYSTIC_TICKET", "AURORA_TICKET", "GS_BALL", "DECOLORE_TICKET"}  # travel tickets go with you between regions' Bags (the far islands' from Lilycove); the GS Ball too, from Ivy in Orange to Kurt in Johto (Journeys, Jordan 11-24)

    @property
    def player_team(self):
        return self._store()["team"]

    @player_team.setter
    def player_team(self, value):
        self._store()["team"] = value

    @property
    def pc_pokemon(self):
        return self._store()["pc"]

    @pc_pokemon.setter
    def pc_pokemon(self, value):
        self._store()["pc"] = value

    @property
    def inventory(self):
        st = self._store()
        if not isinstance(st["bag"], Bag):  # (a Bag made elsewhere, a merge or a co-op copy: one of each TM)
            st["bag"] = Bag(st["bag"])
        return st["bag"]

    @inventory.setter
    def inventory(self, value):
        self._store()["bag"] = Bag(value or {})

    STARTING_BALLS = 5  # a region's Bag starts with these (each region keeps its own count)

    def starting_balls(self, region):
        """The Poke Balls a region's new Bag holds: REGION_START.<region>.starting_balls, else
        STARTING_BALLS (Orre 0: Colosseum's first five are the Outskirt Stand bartender's)."""
        try:
            n = self.get_region_start(region).get("starting_balls") if getattr(self, "game", None) else None
        except Exception:   # (before the loader is attached)
            n = None
        return self.STARTING_BALLS if n is None else int(n)

    @property
    def balls_left(self):
        """Poke Balls live in the Bag (Jordan), so each region's Bag has its own count."""
        return int(self.inventory.get("POKE_BALLS", 0))

    @balls_left.setter
    def balls_left(self, value):
        self.inventory["POKE_BALLS"] = max(0, int(value))

    @property
    def active_store(self):
        """The storage in use: always the current area's region's (or the linked set's), so the
        party, PC and Bag follow the player wherever the game puts them."""
        try:
            return self.store_key(self.get_current_region())
        except Exception:  # before the game and loader are attached
            return self.__dict__.get("_fallback_store", "KANTO")

    @active_store.setter
    def active_store(self, value):
        self.__dict__["_fallback_store"] = value

    def _store(self, key=None):
        stores = self.__dict__.setdefault("region_stores", {})
        key = key or self.active_store
        if key not in stores:
            stores[key] = {"team": [], "pc": [None] * 300, "bag": Bag({"POKE_BALLS": self.starting_balls(key)})}
        return stores[key]

    def storage_region(self, region):
        region = str(region or "KANTO").upper()
        return str(self.get_region_start(region).get("storage_region") or region).upper() if getattr(
            self, "game", None) else region

    def store_key(self, region):
        r = self.storage_region(region)
        return self.LINKED if r in self.linked_regions else r

    def store_regions(self):
        """The regions sharing the storage in use (badges here award key items into this bag)."""
        if self.active_store == self.LINKED:
            return set(self.linked_regions)
        return {self.active_store}

    def use_region_store(self, region):
        self.active_store = self.store_key(region)

    def prepare_travel(self, area_key):
        """Called when travelling to an area. Crossing into another region's storage switches the
        party, PC and bag. The first trip into a region without its starter goes to its professor.
        Returns (area to go to, lines to show)."""
        target_data = self.game.loader.area_data.get("STORY_PROGRESSION", {}).get(area_key, {})
        if (target_data.get("mirage") or {}).get("area") and self.mirage_day():   # (Emerald: on a Mirage day Route 130 is the
            area_key = target_data["mirage"]["area"]                                #  route with Mirage Island in it)
            target_data = self.game.loader.area_data.get("STORY_PROGRESSION", {}).get(area_key, {})
        if target_data.get("border"):  # a border keeps the party and region you arrive with
            self.story_flags["border_region"] = self.get_current_region()
            return area_key, []
        region = self.area_region(area_key)
        key = self.store_key(region)
        if key == self.active_store:
            return area_key, []
        target = self._store(key)
        for item, qty in self.inventory.items():  # your ticket home comes with you
            if item in self.CARRY_ITEMS and qty > 0:
                target["bag"][item] = max(target["bag"].get(item, 0), qty)
        cfg = self.get_region_start(region)
        lines = []
        if (not target["team"] and cfg.get("starters")
                and not self.story_flags.get(f"received_starter_{region.lower()}")):
            start = cfg.get("start_area") or area_key
            town = self.game.loader.area_data.get("STORY_PROGRESSION", {}).get(start, {}).get(
                "route_name", region.title())
            lines = [f"Welcome to {region.title()}! Your Pokemon and Bag stay in the region they're from.",
                     f"The professor in {town} has a new partner waiting for you."]
            area_key = start
            self.story_flags["pending_starter"] = region
            self.story_flags["came_from_region"] = self.get_current_region()
        return area_key, lines

    MIRAGE_NUMBERS = 32   # (Emerald's rule, 12-13: a daily number that matches one of your party's own; 32 numbers, so
    #                        a party of six sees it about one day in six - Emerald's 65536 made it near impossible)

    def mirage_number(self, p):
        """A Pokemon's own fixed number for Mirage Island (Emerald's personality value: here from its species and IVs)."""
        import zlib
        ivs = getattr(p, "ivs", None) or {}
        return zlib.crc32(f"{int(p.id)}:{sorted(ivs.items())}".encode()) % self.MIRAGE_NUMBERS

    def mirage_today(self, day=None):
        """Today's Mirage number: the same all day, each save its own."""
        import datetime, zlib
        day = day or datetime.date.today()
        seed = int(self.story_flags.get("dungeon_seed") or 0)
        return zlib.crc32(f"mirage:{seed}:{day.toordinal()}".encode()) % self.MIRAGE_NUMBERS

    def mirage_day(self, day=None):
        """Is Mirage Island out today? Emerald's rule: today's number matches a Pokemon in your party."""
        want = self.mirage_today(day)
        return any(p is not None and not getattr(p, "is_egg", False) and self.mirage_number(p) == want
                   for p in self.player_team or [])

    def pending_starter(self):
        """The region whose starter the player must pick now (first visit, empty party), or None."""
        region = self.story_flags.get("pending_starter")
        if not region:
            return None
        if (self.story_flags.get(f"received_starter_{region.lower()}") or self.player_team
                or self.starter_in_overworld(region)):
            self.story_flags.pop("pending_starter", None)
            return None
        return region

    def starter_on_route(self, region=None):
        """The route where a region's starter is chosen in the story (Hoenn: Route 101, saving
        Professor Birch from a Poochyena), or None when the professor hands it over in town."""
        return self.get_region_start(region or self.get_current_region()).get("starter_area")

    def starter_in_overworld(self, region=None):
        """True when a region's starter comes from the story, not the starter screen on arrival:
        on a route (Hoenn) or from the professor in town (Kanto: Oak stops you at Route 1, FRLG)."""
        cfg = self.get_region_start(region or self.get_current_region())
        return bool(cfg.get("starter_area") or cfg.get("starter_in_town"))

    def catch_unlocked(self, region=None):
        """False until the region's catch flag is set (Hoenn: Birch's Pokedex, after the first
        rival battle). Regions without one can always catch."""
        flag = self.get_region_start(region or self.get_current_region()).get("catch_flag")
        return not flag or bool(self.story_flags.get(flag))

    def link_champion_regions(self):
        """At a second Champion title, link those regions' PCs and Bags (and each later title's).
        Returns the regions that just joined (empty if nothing changed)."""
        starts = self.game.loader.area_data.get("REGION_START", {})
        champs = {r for r, cfg in starts.items() if not cfg.get("travel_only") and self.is_region_champion(r)}
        new = champs - self.linked_regions
        if len(champs) < 2 or not new:
            return []
        stores = self.region_stores
        current = self.active_store
        sources = ([self.LINKED] if self.LINKED in stores else []) + [r for r in sorted(new) if r in stores]
        team_from = current if current in sources else (self.LINKED if self.LINKED in stores else None)
        merged = {"team": [], "pc": [], "bag": {}}
        key_items = set(self.game.loader.area_data.get("GAME_CONFIG", {}).get("KEY_ITEMS", []))
        for k in sources:
            src = stores.pop(k)
            if k == team_from:
                merged["team"] = list(src["team"])
            else:
                merged["pc"] += [p for p in src["team"] if p]
            merged["pc"] += [p for p in src["pc"] if p]
            for item, qty in src["bag"].items():
                have = merged["bag"].get(item, 0)
                keep_one = item in key_items or item.startswith("HM_") or bool(_TM_KEY.match(item))   # (TMs: one each)
                merged["bag"][item] = max(have, qty) if keep_one else min(self.MAX_ITEMS, have + qty)
        if not merged["team"] and merged["pc"]:
            merged["team"], merged["pc"] = merged["pc"][:6], merged["pc"][6:]
        merged["pc"] += [None] * max(0, 300 - len(merged["pc"]))
        merged["bag"] = Bag(merged["bag"])
        stores[self.LINKED] = merged
        self.linked_regions |= champs
        return sorted(new)

    def caught_in_range(self, lo, hi):
        """How many different species #lo-#hi the player has caught (forms count once)."""
        dex = self.game.data.data.get("pokedex", {}) if getattr(self, "game", None) else {}
        return len({int(v.get("id", 0)) for v in dex.values() if lo <= int(v.get("id", 0)) <= hi})

    UNOWN_FORMS = [chr(c) for c in range(ord("a"), ord("z") + 1)] + ["exclamation", "question"]

    def unown_forms_caught(self):
        """How many of the 28 Unown forms are registered (A-Z, ! and ?)."""
        counts = self.catch_counts
        return sum(1 for f in self.UNOWN_FORMS
                   if counts.get(f"201_{f}", 0) > 0 or (f == "a" and counts.get("201_normal", 0) > 0))

    def unown_forms_owned(self):
        """The Unown forms in this Bag's team and PC (A as "a"), as the Unown Report shows them.
        Linked regions share one PC, so a Johto player's Unown count in Sevii once linked."""
        return {"a" if str(p.form).lower() in ("normal", "a") else str(p.form).lower()
                for p in self.player_team + self.pc_pokemon if p and p.id == 201}

    def unown_goal_met(self, goal):
        """All the forms with you now, or merged into Nown already (the Report's reward)."""
        return bool(self.story_flags.get("unown_merged")) or len(self.unown_forms_owned()) >= goal

    def merge_unown(self):
        """The Unown Report's reward (Jordan, 11-04): with all 28 forms here, one Unown of each
        form merges into one, which then evolves into Nown; any extra Unown stay. The one that
        evolves is the highest-level Unown (from the party when there is one, so the party is
        never left empty), raised to the highest level of the 28. For the other forms, the
        lowest-level one goes (a non-shiny first). Returns (unown, index, "party" or "pc"), or None."""
        if len(self.unown_forms_owned()) < len(self.UNOWN_FORMS):
            return None

        def form_of(p):
            return "a" if str(p.form).lower() in ("normal", "a") else str(p.form).lower()
        team = [p for p in self.player_team if p and p.id == 201]
        boxed = [p for p in self.pc_pokemon if p and p.id == 201]
        keep = max(team or boxed, key=lambda p: p.level)
        merged = [keep]
        for form in self.UNOWN_FORMS:
            if form != form_of(keep):
                merged.append(min((p for p in team + boxed if form_of(p) == form),
                                  key=lambda p: (bool(p.is_shiny), p.level)))
        keep.level = max(p.level for p in merged)
        gone = {id(p) for p in merged if p is not keep}
        self.player_team = [p for p in self.player_team if not (p and id(p) in gone)]
        self.pc_pokemon = [None if (p and id(p) in gone) else p for p in self.pc_pokemon]
        self.story_flags["unown_merged"] = True  # the Report's mission stays done
        for context, mons in (("party", self.player_team), ("pc", self.pc_pokemon)):
            for i, p in enumerate(mons):
                if p is keep:
                    return keep, i, context
        return None

    def ribbon_holder(self, pattern):
        """The first Pokemon of yours (the party, then the PC) with a ribbon matching pattern ("BEAUTY_MASTER", or
        "*_MASTER" for any category), or None."""
        import fnmatch
        for p in list(self.player_team) + list(getattr(self, "pc_pokemon", None) or []):
            if p and any(fnmatch.fnmatch(str(r), pattern) for r in (getattr(p, "ribbons", None) or [])):
                return p
        return None

    def special_condition(self, condition):
        """Conditions shared by town and route menus. None when the condition isn't one of these."""
        if not isinstance(condition, str):
            return None
        if condition == "miror_b_here":   # (Orre: Miror B. is here today with Shadow Pokemon you missed - Poke Spots, and the
            from src.world import miror_radar   #  Pyrite / Realgam Colosseums since G4 12-13; src/world/miror_radar.py)
            return miror_radar.where(self.game) == self.current_area_key
        if condition == "radio_takeover":  # (Johto: Team Rocket holds Goldenrod's Radio Tower - after their Mahogany hideout, till you clear the Tower)
            return (bool(self.story_flags.get("rocket_hq_cleared")) or len(self.badges.get("JOHTO", [])) >= 7) and not self.story_flags.get("radio_tower_cleared")
        if condition.startswith("start_region:"):  # (a game that began in this region, or moved there as home: Johto's HGSS opening plays only then)
            want = condition.split(":", 1)[1].upper()
            return str(getattr(self, "starting_region", "")).upper() == want or bool(self.story_flags.get(f"moved_to_{want.lower()}"))
        if condition.startswith("playing_region:"):  # (the region of this playthrough here - at the League Reception Gate, the one you came from: its guard checks Johto's Badges on a Johto run)
            return self.get_current_region() == condition.split(":", 1)[1].upper()
        if condition.startswith("friend:"):   # (the second rival you picked: "friend:cheren" - Unova's BW rival, 11-20)
            want = condition.split(":", 1)[1].lower()
            reg = self.region_rivals.get(self.get_current_region(), {}) or {}
            return str(reg.get("friend_character") or getattr(self.game, "friend_character", "") or "").lower() == want
        if condition.startswith("season:"):   # (the season, Unova's month-by-month calendar: src/world/seasons.py; Route 20's
            from src.world import seasons as _seasons   #  autumn leaves, its autumn-only Rangers and items, 11-20)
            return _seasons.current_season() in [x.strip().upper() for x in condition.split(":", 1)[1].split(",")]
        if condition.startswith("seen_at_least:"):   # (species seen or caught: Castelia's Pokemon fanatic and his Eviolite, 40; 11-20)
            data = self.game.data.data if getattr(self, "game", None) else {}
            have = {int(x) for x in data.get("seen_pokemon", [])}
            have |= {int(v.get("id", k)) for k, v in (data.get("pokedex") or {}).items() if isinstance(v, dict)}
            return len(have) >= int(condition.split(":", 1)[1])
        if condition.startswith(("dex_seen:", "dex_caught:")):   # (a region's whole Pokedex seen / caught there, mythicals aside:
            kind, region = condition.split(":", 1)                  #  B2W2's Juniper - the Permit, the Oval Charm; 11-29)
            from src.world import feats, medals
            top = 649
            if region.upper().startswith("NATIONAL:"):   # ("dex_caught:NATIONAL:721": X's Game Director - the Shiny Charm,
                region, top = "NATIONAL", int(region.split(":", 1)[1])   #  Diancie / Hoopa / Volcanion aside; 12-14)
            if region.upper() == "NATIONAL":   # (B2W2's National Pokedex: 1-649, caught anywhere - the Shiny Charm)
                want = set(range(1, top + 1)) - medals.MYTHICAL - {719, 720, 721}
                if kind == "dex_caught":
                    return want <= feats._owned_ids(self)
            else:
                want = feats._dex_ids(self, region.upper()) - medals.MYTHICAL
            if kind == "dex_caught":
                return bool(want) and want <= feats.caught_in(self, region.upper())
            data = self.game.data.data if getattr(self, "game", None) else {}
            have = {int(x) for x in data.get("seen_pokemon", [])}
            have |= {int(v.get("id", k)) for k, v in (data.get("pokedex") or {}).items() if isinstance(v, dict)}
            return bool(want) and want <= have
        if condition.startswith("habitat:"):   # (B2W2's Habitat List: every species of that place's wild tables seen or caught -
            area = condition.split(":", 1)[1]   #  the Virbank Complex girl's Great Balls, 11-20)
            return self.habitat_done(area)
        if condition.startswith("weekday:"):  # (the real clock's day: "weekday:tue", "weekday:fri" - HGSS's Week Siblings, Friday's Lapras; Jordan 11-15)
            import datetime
            days = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
            want = [d.strip()[:3].lower() for d in condition.split(":", 1)[1].split(",")]
            return days[datetime.date.today().weekday()] in want
        if condition.startswith("daily_pick:"):  # ("daily_pick:<group>:<of>:<pick>:<i>": today's <pick> of <of>, the same all day - Platinum's
            import datetime, random             #  restaurant: five of its nine diner pairs each day, 11-19)
            _g, of, pick, i = condition.split(":", 1)[1].split(":")
            today = random.Random(f"{_g}@{datetime.date.today().isoformat()}").sample(range(int(of)), int(pick))
            return int(i) in today
        if condition.startswith("time:"):  # (the real clock: "time:night" 8pm-6am, "time:day" otherwise - Platinum's night patrol on Routes 212 and 222, 11-19)
            from src.world import game_clock   # (the game's clock; 12-14: any part of the day too - "time:morning", "time:evening,night")
            return game_clock.time_condition(condition.split(":", 1)[1])
        if condition.startswith("caught_kanto:"):  # (kinds of Kanto Pokemon caught: Route 2's aide wants ten before HM Flash, FireRed)
            return self.kanto_caught_count() >= int(condition.split(":", 1)[1])
        if condition == "mirage_island:today":   # (Hoenn: is Mirage Island out? Pacifidlog's watcher, 12-15)
            return self.mirage_day()
        if condition.startswith("party_has:"):
            pid = int(condition.split(":", 1)[1])
            return any(p and p.id == pid for p in self.player_team)
        if condition.startswith("lead_friend:"):  # (your first Pokemon is this fond of you: FireRed's Water Labyrinth man and his Egg, 11-17)
            lead = next((p for p in self.player_team if p and not getattr(p, "is_egg", False)), None)
            return lead is not None and max(int(getattr(lead, "friendship", 0) or 0), int(getattr(lead, "affection", 0) or 0)) >= int(condition.split(":", 1)[1])
        if condition.startswith("party_only:"):  # the Sinjoh Ruins' Mystri Stage: a lone Arceus
            pid = int(condition.split(":", 1)[1])
            team = [p for p in self.player_team if p]
            return len(team) == 1 and team[0].id == pid
        if condition.startswith("party_type:"):  # (a Pokemon of that type with you: Route 123's Grass lover)
            t = condition.split(":", 1)[1].upper()
            return any(p and t in [str(x).upper() for x in (getattr(p, "types", None) or [])] for p in self.player_team)
        if condition.startswith("has_ribbon:"):  # (a Pokemon of yours, with you or in the PC, has won it: Lilycove Museum's portraits)
            return self.ribbon_holder(condition.split(":", 1)[1]) is not None
        if condition.startswith("party_move:"):  # (a Pokemon with you knows it: Dig, at the Sealed Chamber's wall)
            mv = condition.split(":", 1)[1].upper()
            return any(p and mv in [str(m).upper() for m in (getattr(p, "moves", None) or [])] for p in self.player_team)
        if condition.startswith(("party_first:", "party_last:")):  # (the Sealed Chamber's braille: Wailord first, Relicanth last)
            team = [p for p in self.player_team if p and not getattr(p, "is_egg", False)]
            want = int(condition.split(":", 1)[1])
            return bool(team) and int((team[0] if condition.startswith("party_first:") else team[-1]).id) == want
        if condition == "party_room":  # (room in the party for a gift: Lavaridge's Egg)
            return len([p for p in self.player_team if p]) < 6
        if condition == "all_unown_registered":
            return self.unown_forms_caught() >= len(self.UNOWN_FORMS)
        if condition in ("col_peon_due", "col_fein_due"):   # (Colosseum after the title: a coloured peon still holding a
            from src.world import col_post                    #  Johto starter; Fein at the Outskirt Stand - col_post.py)
            return bool(col_post.peon(self.game)) if condition == "col_peon_due" else col_post.fein_due(self.game)
        if condition == "xd_miror_last_due":  # (XD: Miror B. atop Gateon's lighthouse with the last Shadow, Dragonite - xd_post.py)
            from src.world import xd_post
            return xd_post.last_due(self.game)
        if condition == "orre_all_purified":  # Colosseum's Ho-Oh: every Shadow Pokemon snagged, and each
            # Shadow line purified at least once (Jordan, 10-27: keeping Shadow Pokemon doesn't block it)
            prog = self.game.loader.area_data.get("STORY_PROGRESSION", {})
            fm = self.game.loader.area_data.get("FORM_MAP", {})
            sd = self.game.loader.area_data.get("SHADOW_DATA", {})
            # (12-13, Jordan: Colosseum's 48 only, as in Colosseum - XD's Shadows and Jordan's own don't count)
            pool = [s for a in prog.values() if isinstance(a, dict) for s in a.get("shadow_pool") or []
                    if (sd.get(str(s.get("id"))) or {}).get("game") == "col"]
            lines = {int((fm.get(str(s["id"])) or {}).get("id", 0)) for s in pool}
            return bool(pool) and all(self.story_flags.get(s.get("flag")) for s in pool) and all(
                self.story_flags.get(f"purified_line_{b}") for b in lines)
        if condition == "sinjoh_open":  # a dragon is waiting at the Sinjoh Ruins (see sinjoh_dragons_allowed)
            return self.sinjoh_dragons_received() < self.sinjoh_dragons_allowed()
        if condition.startswith("visited_region:"):  # (Silph Co.'s employee, once you've been to Johto)
            return condition.split(":", 1)[1].upper() in self.visited_regions()
        if condition.startswith("world:"):   # ("world:<module>:<arg>": a region's own condition, src/world/<module>.py condition(story, arg); 11-23)
            import importlib
            _mod, _, _arg = condition[6:].partition(":")
            return bool(importlib.import_module("src.world." + _mod).condition(self, _arg))
        if condition.startswith("unova_version:"):  # Black 2 / White 2 only (src/world/unova_version.py)
            return self.story_flags.get("unova_version") == condition.split(":", 1)[1]
        if condition.startswith("ja_visitor:"):   # (Join Avenue: today's visitor at a spot dreams of that shop kind, 11-21)
            from src.world import join_avenue
            _s, _k = condition.split(":")[1:3]
            return join_avenue.visitor_is(self, int(_s), _k)
        if condition.startswith("legend_back:"):   # (a beaten, uncaught legend is back: Route 4's weekly birds on their day, 11-21)
            from src.states.battle import legend_back
            return legend_back(self.story_flags, condition.split(":", 1)[1])
        if condition.startswith("hoenn_version:"):  # Omega Ruby / Alpha Sapphire only (Marine / Terra Cave)
            return self.story_flags.get("hoenn_version") == condition.split(":", 1)[1]
        return None

    # The Sinjoh Ruins (Jordan, 10-27): the first dragon is free; the Unown open the ruins again for
    # a second (half the Unown forms) and a third (all 28).
    SINJOH_DRAGON_FLAGS = ("sinjoh_dialga", "sinjoh_palkia", "sinjoh_giratina")
    SINJOH_UNOWN_STEPS = (14, 28)

    def sinjoh_dragons_received(self):
        return sum(1 for f in self.SINJOH_DRAGON_FLAGS if self.story_flags.get(f))

    def sinjoh_dragons_allowed(self):
        caught = self.unown_forms_caught()
        return 1 + sum(1 for n in self.SINJOH_UNOWN_STEPS if caught >= n)

    def purify_shadow(self):
        """Orre's Relic Stone: every Shadow Pokemon (a "shadow" form) in the party and PC becomes
        its ordinary species, keeping its level, IVs, moves, friendship and shininess.
        Returns the purified names."""
        form_map = self.game.loader.area_data.get("FORM_MAP", {})
        names = []

        def purified(p):
            m = form_map.get(str(p.id)) or {}
            if m.get("form") != "shadow":
                return p
            if getattr(p, "shadow", None) and p.shadow.get("gauge", 0) > 0:   # (its heart isn't open yet: Q8)
                return p
            self._note_purified(p.id)
            from src.world import shadow as _shadow
            _shadow.purified(p)   # (its own moves back, the gauge gone)
            new = self.change_species(p, int(m["id"]))
            new.friendship = max(new.friendship, 100)  # a purified heart opens up to its trainer
            names.append(new.name.upper())
            return new

        self.player_team = [purified(p) for p in self.player_team]
        self.pc_pokemon = [purified(p) if p else p for p in self.pc_pokemon]
        return names

    def _note_purified(self, form_id):
        """The Relic Stone remembers every Shadow line it has opened (Ho-Oh's condition): the species
        itself, and for an evolved Shadow form the original Shadow species it came from."""
        m = self.game.loader.area_data.get("FORM_MAP", {}).get(str(form_id)) or {}
        for b in [m.get("id")] + list(m.get("origins") or []):
            if b:
                self.story_flags[f"purified_line_{b}"] = True

    def is_shadow(self, p):
        form_map = self.game.loader.area_data.get("FORM_MAP", {})
        return bool(p) and (form_map.get(str(p.id)) or {}).get("form") == "shadow"

    # Shadow Pokemon only the Purify Chamber can open (XD's XD001, Shadow Lugia: Jordan 11-21, batch 8a); form ids
    CHAMBER_ONLY = {9400}

    def chamber_only(self, p):
        return p is not None and getattr(p, "id", None) in self.CHAMBER_ONLY

    def purify_slot(self, i):
        """Purify the Shadow Pokemon in party slot i (the Relic Stone). Returns its new name."""
        new = self.purified_copy(self.player_team[i])
        self.player_team[i] = new
        return new.name.upper()

    def purified_copy(self, p):
        """A Shadow Pokemon purified (the Relic Stone, the Purify Chamber): its ordinary species, its own moves back, the Heart
        Gauge gone. (Before 11-21 the Relic Stone's copy kept the gauge record and SHADOW-RUSH: the record was copied over.)"""
        from src.world import shadow as _shadow
        m = self.game.loader.area_data.get("FORM_MAP", {}).get(str(p.id)) or {}
        self._note_purified(p.id)
        _shadow.purified(p)
        new = self.change_species(p, int(m["id"]))
        new.friendship = max(new.friendship, 100)  # a purified heart opens up to its trainer
        self.game.data.add_pokemon(new)
        return new

    def change_species(self, p, new_id):
        """The same Pokemon as another species or form (purified, a tower evolution): it keeps
        its level, IVs, moves, friendship and shininess, fully healed. Returns the new Pokemon."""
        from src.pokemon.data import Pokemon
        rec = self._pokemon_record(p)
        new = Pokemon(self.game.loader.fetch_specific(int(new_id), is_shiny=rec["shiny"]),
                      self.game.assets, size_mult=2.5)
        self._apply_record(new, dict(rec, hp=new.get_max_hp(), status=None), new.form)
        new.is_shiny = rec["shiny"]
        self.game.data.add_pokemon(new)
        return new

    def evolve_party(self, mapping):
        """Story evolutions ({"891": 8004}: Kubfu at the Tower of Darkness). Returns message lines."""
        lines = []
        for i, p in enumerate(self.player_team):
            target = (mapping or {}).get(str(p.id))
            if target:
                old = p.display_name.upper()
                self.player_team[i] = self.change_species(p, target)
                lines.append(f"{old} evolved into {self.player_team[i].species_name.upper()}!")
                break
        return lines

    def region_caught_count(self, region):
        """Different species of a region's own Pokedex owned (the Hoenn Pokedex's catch missions)."""
        from src.states.systems.pokedex import region_dex
        dex = self.game.data.data.get("pokedex", {}) if getattr(self, "game", None) else {}
        want = set(region_dex(self.get_region_start(region)))
        return len({int(v.get("id", 0)) for v in dex.values() if isinstance(v, dict) and int(v.get("id", 0)) in want})

    @staticmethod
    def mission_flags(mission):
        """A mission's completed flag(s): one flag, or a list that must all be set (a place's legends)."""
        f = mission.get("completed_flag")
        return [] if not f else list(f) if isinstance(f, (list, tuple)) else [f]

    def mission_flag_done(self, mission):
        flags = self.mission_flags(mission)
        return bool(flags) and all(self.mission_flag_met(mission, f) for f in flags)

    def mission_flag_met(self, mission, f):
        """One of a mission's flags set. ("caught": its flags are legends' - one beaten but not caught, its flag set till it's
        back the next day, isn't done yet: Snacksworth's, Paldea 12-12. "num:<flag>:<n>", "in:<flag>:<key>", "has_item:<item>":
        a count reached, a list's entry, an item in the Bag - guide._ok, 12-15.)"""
        if str(f).startswith(("num:", "in:", "has_item:")):
            from src.world.guide import _ok
            return _ok(self, f)
        if str(f).startswith("feat_") and any(f in v for v in (self.story_flags.get("feats_ready") or {}).values()):
            return True   # (a Feat reached, its reward still to collect: Hoenn's Safari page; 12-20)
        return bool(self.story_flags.get(f)) and not (mission.get("caught") and self.story_flags.get(f"legend_rematch_{f}"))

    def kanto_caught_count(self):
        """Different Kanto species caught, #1-150 (Mew waits until all of them are)."""
        dex = self.game.data.data.get("pokedex", {}) if getattr(self, "game", None) else {}
        return len({int(v.get("id", 0)) for v in dex.values() if 1 <= int(v.get("id", 0)) <= 150})

    # Kanto's "Catch 30/60/90/120/150 Pokemon" missions (Jordan, 11-02): Kanto species owned (#1-150 in
    # the Pokedex, however they were got: caught, evolved, given, traded), $5,000 each, paid once.
    CATCH_MILESTONES = (30, 60, 90, 120, 150)
    CATCH_BONUS = 5000  # (was $50,000: far too much. Jordan, 11-10)

    def catch_milestones(self):
        """Pay any milestone reached and not paid yet. Returns the lines to show."""
        lines = []
        from src.world import feats as _feats
        if not _feats.feats(self.game, "KANTO") if getattr(self, "game", None) else True:   # (11-22: Kanto's are its Pokedex Feat now)
            owned = self.kanto_caught_count()
            for n in self.CATCH_MILESTONES:
                flag = f"kanto_catch_{n}"
                if owned >= n and not self.story_flags.get(flag):
                    self.story_flags[flag] = True
                    self.money += self.CATCH_BONUS
                    lines += [f"Milestone: {n} Kanto species owned!", f"You received a ${self.CATCH_BONUS:,} bonus!"]
        # other regions' Pokedex missions ("region_species": n of "dex_region"'s Pokedex: Hoenn's)
        missions = (self.game.loader.area_data.get("JOURNAL_MISSIONS", []) if getattr(self, "game", None) else [])
        counts = {}
        for m in missions:
            n, region, flag = m.get("region_species"), m.get("dex_region"), m.get("completed_flag")
            if not (n and region and flag) or self.story_flags.get(flag) or _feats.feats(self.game, region):   # (its Pokedex Feat now)
                continue
            if region not in counts:
                counts[region] = self.region_caught_count(region)
            if counts[region] >= n:
                self.story_flags[flag] = True
                self.money += self.CATCH_BONUS
                lines += [f"Milestone: {n} {region.title()} Pokemon owned!", f"You received a ${self.CATCH_BONUS:,} bonus!"]
        if getattr(self, "game", None):
            _feats.reach(self)   # the Quest Book's Feats: tiers reached wait in the Journal to be collected (12-20)
        return lines

    MAX_ITEMS = 999  # the most of one item the Bag holds, as in the games

    def has_room(self, key):
        """Does the Bag still take one of this item? (A shop asks before it takes your money, 12-17.)"""
        return self.inventory.get(key, 0) < (1 if _TM_KEY.match(str(key)) else self.MAX_ITEMS)

    def add_item(self, key, qty=1):
        """Put items in the Bag (never past 999; one of each TM). Returns how many actually went in."""
        have = self.inventory.get(key, 0)
        added = max(0, min(qty, (1 if _TM_KEY.match(str(key)) else self.MAX_ITEMS) - have))
        self.inventory[key] = have + added
        return added

    def initialize_new_game(self, config):
        if self.initialized:
            return
        self.money = config.get("STARTING_MONEY", 3000)
        self.balls_left = config.get("STARTING_BALLS", 5)
        self.pc_pokemon = [None] * 300
        self.current_area_key = config.get("STARTING_AREA", "PALLET_TOWN")
        self.story_flags["nugget_bridge_moved"] = True  # (see _migrate_kanto_start)
        self.initialized = True

    def get_victory_outcome(self, battle_type="rival"):
        area_data = self.game.loader.area_data
        if battle_type == "rival":
            event_data = area_data.get("AFTER_STARTER_RIVAL", {})
            return {
                "next_area": event_data.get("next_area", "KANTO_ROUTE_1"),
                "rewards": event_data.get("rewards", {"balls": 5}),
                "message": event_data.get("rewards", {}).get("message", "")
            }

        prog = area_data.get("STORY_PROGRESSION", {})
        current = prog.get(self.current_area_key, {})
        return {
            "next_area": current.get("next_area", "KANTO_ROUTE_1"),
            "rewards": current.get("rewards", {"balls": 3}),
            "message": "",
        }

    def set_checkpoint(self, state_class, **kwargs):
        self.checkpoint = {"state_class": state_class, "kwargs": kwargs}

    def get_current_area_data(self):
        if not hasattr(self, "game") or self.game is None:
            return {}
        area = self.game.loader.area_data.get("STORY_PROGRESSION", {}).get(self.current_area_key, {})
        boss = area.get("area_boss") if isinstance(area, dict) else None
        if isinstance(boss, dict) and boss.get("variants"):   # (a boss that depends on the story: the first variant whose
            pick = next((v for v in boss["variants"] if self._boss_variant_met(v.get("when"))), None)   # "when" holds
            if pick:                                         #  overrides it - Hisui's Dialga or Palkia, by your ally; 12-02)
                merged = dict(boss, **{k: v for k, v in pick.items() if k != "when"})
                merged.pop("variants", None)
                area = dict(area, area_boss=merged)
        return area

    def _boss_variant_met(self, when):
        """An area_boss variant's "when": a flag, "not:flag", a special condition ("world:..."), or a list of them (all)."""
        for c in ([when] if isinstance(when, str) else list(when or [])):
            neg = str(c).startswith("not:")
            c = str(c)[4:] if neg else str(c)
            got = self.special_condition(c) if ":" in c else None
            ok = bool(got) if got is not None else bool(self.story_flags.get(c))
            if ok == neg:
                return False
        return True

    def habitat_done(self, area_key):
        """B2W2's Habitat List filled in for a place: every species in its wild tables (any season, any kind) seen or caught."""
        if not getattr(self, "game", None):
            return False
        area = self.game.loader.area_data.get("STORY_PROGRESSION", {}).get(area_key, {})
        want = set()
        from src.world import wild_tables as _wt
        for season in _wt.tables(area).values():
            for kind in season.values():
                want.update(int(s[0]) for s in kind)
        if not want:
            return False
        data = self.game.data.data
        have = {int(x) for x in data.get("seen_pokemon", [])}
        have |= {int(v.get("id", k)) for k, v in (data.get("pokedex") or {}).items() if isinstance(v, dict)}
        return want <= have

    def get_active_missions(self):
        """Returns a list of missions whose conditions are currently met."""
        all_missions = self.region_missions()
        active = []
        if self.story_flags.get("odd_eggs_given") or self.story_flags.get("visited_JOHTO_ROUTE_34"):   # (the Odd Egg mission: by the calendar)
            from src.world import odd_egg as _odd
            _odd.refresh(self)

        for m in all_missions:
            if self.check_requirements(m.get("condition", {}), region=m.get("region")):
                if self.mission_flag_done(m):
                    continue
                if m.get("completed_badge") and self.has_badge(m["completed_badge"]):
                    continue
                if m.get("unown_forms") and self.unown_goal_met(m["unown_forms"]):
                    continue
                active.append(self._prepare_mission_for_ui(m))

        main_missions = [m for m in active if m["type"] == "MAIN"]
        # Missions tied to the region the player is in come first.
        region = self.get_current_region()
        regional = [m for m in main_missions if m.get("condition", {}).get("required_region") == region]
        main_missions = regional or main_missions
        side_missions = [m for m in active if m["type"] == "SIDE"]
        final_list = []

        if main_missions:
            final_list.append(main_missions[-1])

        final_list.extend(side_missions)
        return final_list

    def region_missions(self):
        """Missions for the region the player is in (Hisui counts as Sinnoh)."""
        region = self.get_current_region()
        from src.world import league_redo
        redo = league_redo.mission(self)
        from src.world import feats as _feats
        moved = bool(_feats.feats(self.game, "KANTO"))   # (Kanto's "Catch 30..." missions: its Pokedex Feat now, 11-22)
        return [m for m in self.game.loader.area_data.get("JOURNAL_MISSIONS", []) + ([redo] if redo else [])
                if (m.get("region") or (m.get("condition") or {}).get("required_region") or region) == region
                and not (moved and m.get("kanto_species"))
                and not (m.get("region_species") and m.get("dex_region") and _feats.feats(self.game, m["dex_region"]))]

    def check_requirements(self, cond, region=None):
        """
        Universal requirement checker. Returns True if all conditions in 'cond' are met.
        Supports: flag, flag_not, visited, visited_not, item, item_not,
        has_pokemon, defeated_area, caught_min, and required_region.
        """
        if not cond:
            return True

        if isinstance(cond, str):
            if cond == "has_8_badges":
                return sum(len(b) for b in self.badges.values()) >= 8
            if cond.startswith("has_8_") and cond.endswith("_badges"):
                region = cond[6:-7].upper()
                return len(self.badges.get(region, [])) >= 8
            if cond.startswith("has_") and cond.endswith("_badge"):
                b_name = cond.split("_")[1].upper()
                if any(b_name in blist for blist in self.badges.values()):
                    return True
                # (12-13: the whole name between has_ and _badge, so a two-word badge - "has_key_lair_badge" - is
                #  KEY_LAIR, not KEY)
                return "_" in cond[4:-6] and self.has_badge(cond[4:-6])
            return self.story_flags.get(cond, False)

        total_badges = sum(len(b_list) for b_list in self.badges.values())
        if region:  # a region's missions count that region's badges
            total_badges = len(self.badges.get(region, []))
        unique_caught = len({v['id'] for v in self.game.data.data.get("pokedex", {}).values() if isinstance(v, dict) and 'id' in v})

        if "required_region" in cond and self.get_current_region() != cond["required_region"]:
            return False
        if "badges_min" in cond and total_badges < cond["badges_min"]:
            return False
        region_badges = len(self.badges.get(cond.get("required_region") or self.get_current_region(), []))
        if "region_badges_min" in cond and region_badges < cond["region_badges_min"]:
            return False
        if "region_badges_less" in cond and region_badges >= cond["region_badges_less"]:
            return False
        if "badges_less" in cond and total_badges >= cond["badges_less"]:
            return False

        if "badge" in cond and not self.has_badge(cond["badge"]):
            return False

        if "flag" in cond:
            flags = cond["flag"] if isinstance(cond["flag"], list) else [cond["flag"]]
            if not all(self.story_flags.get(f) for f in flags):
                return False
        if "flag_not" in cond:
            flags = cond["flag_not"] if isinstance(cond["flag_not"], list) else [cond["flag_not"]]
            if any(self.story_flags.get(f) for f in flags):
                return False

        if cond.get("when"):   # (any of the Journal's own conditions: "world:paldea_snacks:lugia", that treat is yours; 12-12)
            from src.world.guide import _ok
            if not _ok(self, cond["when"]):
                return False

        if "visited" in cond and not self.story_flags.get(f"visited_{cond['visited']}"):
            return False
        if "visited_not" in cond and self.story_flags.get(f"visited_{cond['visited_not']}"):
            return False

        if "item" in cond:
            items = cond["item"] if isinstance(cond["item"], list) else [cond["item"]]
            if not any(self.inventory.get(it, 0) > 0 for it in items):
                return False
        if "item_not" in cond:
            items = cond["item_not"] if isinstance(cond["item_not"], list) else [cond["item_not"]]
            if any(self.inventory.get(it, 0) > 0 for it in items):
                return False

        if "has_pokemon" in cond:
            pids = cond["has_pokemon"] if isinstance(cond["has_pokemon"], list) else [cond["has_pokemon"]]
            owned_ids = {p.id for p in self.player_team if p} | {p.id for p in self.pc_pokemon if p}
            if not any(pid in owned_ids for pid in pids):
                return False

        if "defeated_area" in cond:
            area = cond["defeated_area"]
            a_data = self.game.loader.area_data.get("STORY_PROGRESSION", {}).get(area, {})
            t_pool = a_data.get("trainer_pool", [])
            defeated = self.defeated_trainers.get(area, set())
            if not t_pool or len(defeated) < len(t_pool):
                return False

        if "caught_min" in cond and unique_caught < cond["caught_min"]:
            return False

        if "catch_id" in cond:
            target = str(cond["catch_id"])
            if target == "201":
                actual = sum(1 for k, v in self.catch_counts.items()
                             if (str(k) == "201" or str(k).startswith("201_")) and v > 0)
            else:
                actual = self.catch_counts.get(target, 0)
            if actual < cond.get("catch_count", 1):
                return False

        return True

    def sync_catch_counts(self):
        """
        Scans the player team and PC to ensure all caught species and forms
        are registered in catch_counts and the Pokedex.
        """
        if not hasattr(self, "game") or not self.game.data:
            return

        pokedex = self.game.data.data.get("pokedex", {})

        all_pkmn = self.player_team + [p for p in self.pc_pokemon if p is not None]
        for p in all_pkmn:
            pid_str = str(p.id)

            if pid_str not in pokedex or isinstance(pokedex[pid_str], bool):
                pokedex[pid_str] = {"id": int(p.id), "caught": True}

            if pid_str == "201":
                f_name = "a" if p.form.lower() == "normal" else p.form.lower()
                form_key = f"201_{f_name}"
                if self.catch_counts.get(form_key, 0) == 0:
                    print(f"Sync: Registering Unown form {f_name.upper()} in Report.")
                    self.catch_counts[form_key] = 1
            else:

                if self.catch_counts.get(pid_str, 0) == 0:
                    self.catch_counts[pid_str] = 1

        self.game.data.data["pokedex"] = pokedex


    TITLE_FLAGS = {"LUMIOSE": "za_mm42"}   # (a region whose "title" is its story's end: Legends Z-A's last mission, 12-01)

    @staticmethod
    def champion_flag(region):
        if str(region).upper() in StoryManager.TITLE_FLAGS:
            return StoryManager.TITLE_FLAGS[str(region).upper()]
        return "beat_champion" if region == "KANTO" else f"beat_{region.lower()}_champion"

    def shared_region(self, area_key, region):
        """A region whose areas are another's (REGION_START "shares_areas": {"region", "flag", "areas"}): while its flag is
        set, those areas count as it - Lumiose City (Legends Z-A) on Kalos's walked Lumiose maps (12-01)."""
        starts = (getattr(getattr(self, "game", None), "loader", None) and self.game.loader.area_data.get("REGION_START")) or {}
        for key, cfg in starts.items():
            sh = cfg.get("shares_areas") if isinstance(cfg, dict) else None
            if sh and str(sh.get("region", "")).upper() == region and self.story_flags.get(sh.get("flag"))                     and area_key in (sh.get("areas") or []):
                return str(key).upper()
        return region

    def is_region_champion(self, region):
        return bool(self.story_flags.get(self.champion_flag(region)))

    def enter_region(self, region):
        """Unlock a region's badge case page and Pokédex section the moment the player arrives."""
        if not region:
            return
        self.story_flags[f"unlocked_{region.lower()}_badges"] = True
        self.badges.setdefault(region, [])
        self.visited_region_set.add(region.upper())
        if self.inventory.get("TOWN_MAP", 0) <= 0:  # every region's Town Map from the start (Jordan)
            self.inventory["TOWN_MAP"] = 1

    # Jordan: each region has its own game's rival (sprite: assets/graphics/sprites/trainers/<key>.png). The
    # player picks one where the game had two and names them; the name starts as the canon one.
    # Kalos and Alola also name a second friend ({friend_name}: Shauna, Gladion), and in Unova the
    # friend is whichever of Cheren and Bianca wasn't picked.
    RIVAL_CHOICES = {
        "KANTO": {"options": [("BLUE", "blue")]},
        "JOHTO": {"options": [("SILVER", "silver")]},
        "HOENN": {"options": [("MAY", "may"), ("BRENDAN", "brendan")]},
        "SINNOH": {"options": [("BARRY", "barry")]},
        "UNOVA": {"options": [("HUGH", "hugh")],   # (B2W2's rival, Jordan 11-19; 11-20: BW's rival a second pick, Cheren or Bianca,
                  "friend_options": [("CHEREN", "cheren"), ("BIANCA", "bianca")]},   #  battling you where BW has their battles)
        "KALOS": {"options": [("SERENA", "serena"), ("CALEM", "calem")], "friend": ("SHAUNA", "shauna")},
        "ALOLA": {"options": [("HAU", "hau")], "friend": ("GLADION", "gladion")},
        "GALAR": {"options": [("HOP", "hop")]},
        "PALDEA": {"options": [("NEMONA", "nemona")]},
        "ORANGE": {"options": [("GARY", "blue")]},   # (5.7's Gary is your Kanto rival: SHARED_RIVAL)
        # Legends Z-A (Jordan 12-01): your Team MZ partner, picked at the start - Taunie or Urbain (Z-A gives the other
        # look's; that one is shown first). Their names stay: Z-A's lines say them (kalos.py _mz; kalos_story "za_partner").
        "LUMIOSE": {"options": [("TAUNIE", "sd_taunie"), ("URBAIN", "sd_urbain")], "partner": True,
                    "by_look": {"female": "sd_urbain"}},
    }
    # Regions that share one rival (Jordan 11-17): Orange's "Gary" is whoever you picked as your Kanto rival, and a
    # player who starts in Orange names the rival Kanto then uses. The first one picked is copied to the other.
    SHARED_RIVAL = {"ORANGE": "KANTO", "KANTO": "ORANGE"}

    def rival_options(self, region):
        """(canon name, sprite key) choices for a region's rival; the first is the default, except
        that a rival who looks like the player (May for a May player) moves to the back."""
        cfg = self.RIVAL_CHOICES.get(region.upper(), {})
        opts = list(cfg.get("options", []))
        player = str(getattr(self.game, "player_character", "") or "").lower()
        if cfg.get("by_look"):   # (Z-A: the other look's partner first - Urbain for a girl)
            from src.world.unova_story import female
            first = cfg["by_look"].get("female" if female(self) else "male")
            return sorted(opts, key=lambda o: o[1] != first) if first else opts
        return sorted(opts, key=lambda o: o[1] == player)

    def default_friend(self, region, character):
        """(name, sprite key) of a region's second friend, given the rival's sprite key."""
        picks = self.RIVAL_CHOICES.get(region.upper(), {}).get("friend_options")
        if picks:   # (picked on the rival screen: Unova's BW rival; the first until then)
            return picks[0]
        friend = self.RIVAL_CHOICES.get(region.upper(), {}).get("friend")
        if friend == "other":
            return next(((n, c) for n, c in self.RIVAL_CHOICES[region.upper()]["options"] if c != character),
                        (None, None))
        return friend or (None, None)

    def record_region_rival(self, region, name, character, friend_name=None, chosen=True, friend_character=None):
        """The rival (and second friend) for a region. chosen: the player picked them on the
        rival screen (otherwise the region asks when the player arrives)."""
        region = region.upper()
        fname, fchar = self.default_friend(region, character)
        fchar = friend_character or fchar
        self.region_rivals[region] = {"name": name, "character": character,
                                      "friend_name": friend_name or fname, "friend_character": fchar,
                                      "chosen": chosen,
                                      "starter_id": self.region_rivals.get(region, {}).get("starter_id")}
        return self.region_rivals[region]

    def assign_region_rival(self, region):
        """A region's canon rival until the player picks one (see needs_rival_choice)."""
        region = region.upper()
        if region in self.region_rivals:
            return self.region_rivals[region]
        twin = self.region_rivals.get(self.SHARED_RIVAL.get(region, ""))
        if twin:   # (Orange and Kanto: the same rival, name and look)
            return self.record_region_rival(region, twin["name"], twin["character"], chosen=twin.get("chosen", True))
        opts = self.rival_options(region) or [("RIVAL", "rival")]
        return self.record_region_rival(region, opts[0][0], opts[0][1], chosen=False)

    def needs_rival_choice(self, region=None):
        """True until the player has picked and named this region's rival."""
        region = (region or self.get_current_region()).upper()
        return region in self.RIVAL_CHOICES and not self.region_rivals.get(region, {}).get("chosen")

    def note_rival_starter(self, region=None):
        """Remember the rival's starter for that region (their teams/Champion team use it)."""
        region = (region or self.get_current_region()).upper()
        if self.rival_starter_raw and region in self.region_rivals:
            self.region_rivals[region]["starter_id"] = self.rival_starter_raw.get("id")

    def rival_starter_id(self, region=None, default=4):
        r = self.region_rivals.get((region or self.get_current_region()).upper(), {})
        if r.get("starter_id"):
            return r["starter_id"]
        return self.rival_starter_raw.get("id", default) if self.rival_starter_raw else default

    def sync_rival(self):
        """Point game.rival_name / rival_character at the current region's rival."""
        game = self.game
        start = (self.starting_region or "KANTO").upper()
        if start not in self.region_rivals and getattr(game, "rival_character", None):
            # older saves / the starting region: the rival the player picked at the start
            self.record_region_rival(start, getattr(game, "rival_name", "???"), game.rival_character)
        region = self.get_current_region().upper()
        twin = self.region_rivals.get(self.SHARED_RIVAL.get(region, ""))
        own = self.region_rivals.get(region)
        if twin and twin.get("chosen") and (not own or not own.get("chosen") or own.get("character") == "rival"):
            self.region_rivals.pop(region, None)   # (older Orange saves: the placeholder rival gives way to the Kanto one)
        if region not in self.region_rivals and region in self.RIVAL_CHOICES:
            self.assign_region_rival(region)
        r = self.region_rivals.get(region)
        if r:
            game.rival_name, game.rival_character = r["name"], r["character"]
            fname, fchar = self.default_friend(region, r["character"])
            game.friend_name = r.get("friend_name") or fname or "???"
            game.friend_character = r.get("friend_character") or fchar
            if region != start:
                game.rival_true_name = str(r["name"]).upper()

    @staticmethod
    def heal_for_pc(pokemon):
        """Pokemon stored in the PC are healed, as in the games (full HP, no status)."""
        if pokemon is None or not getattr(pokemon, "id", 0):
            return pokemon  # (an Egg)
        pokemon.current_hp = pokemon.get_max_hp()
        if getattr(pokemon, "status", None):
            pokemon.cure_status()
        pokemon.pp = {}  # (and full PP)
        return pokemon

    def deposit_to_pc(self, pokemon):
        """Put a Pokemon in the first empty PC slot (the PC is 300 slots, None = empty), healed."""
        if getattr(pokemon, "special", None) == "rowdy_pikachu":   # (never in the PC: it goes home to Mom instead)
            pokemon.heal_full()
            self.story_flags["mom_locker"] = [self._pokemon_record(pokemon)]
            return None
        self.heal_for_pc(pokemon)
        slot = next((i for i, p in enumerate(self.pc_pokemon) if p is None), None)
        if slot is None:
            self.pc_pokemon.append(pokemon)
            return len(self.pc_pokemon) - 1
        self.pc_pokemon[slot] = pokemon
        return slot

    # Each region's Pokemon Storage System, by who runs it in the games (Bulbapedia); Galar and
    # Paldea name nobody, so they use the region (Jordan). Sub-regions use their parent's.
    PC_NAMES = {"KANTO": "Bill's PC", "JOHTO": "Bill's PC", "HOENN": "Lanette's PC", "SINNOH": "Bebe's PC",
                "UNOVA": "Amanita's PC", "KALOS": "Cassius's PC", "ALOLA": "Molayne's PC",
                "HISUI": "Pastures"}   # (Legends: Arceus keeps your Pokemon in Jubilife's Pastures)

    def pc_name(self):
        try:
            region = self.storage_region(self.get_current_region())
        except Exception:
            region = "KANTO"
        return self.PC_NAMES.get(region, f"{region.title()} PC")

    FLY_ITEMS = ("HM_FLY", "RIDE_PAGER", "FLYING_TAXI", "LEGEND_FLIGHT")

    def can_fly(self):
        """Fly from the menu: the HM, Alola's Ride Pager (Charizard Glide),
        Galar's Flying Taxi or Paldea's Koraidon / Miraidon (each region's own way, around gym 4)."""
        from src.world import hms
        return any(hms.field(self, k) for k in self.FLY_ITEMS)   # (Kanto: HM Fly with the Thunder Badge, FireRed's rule)

    def visited_regions(self):
        """Every region this save has been in: the starting region, any recorded visit, and
        (for older saves) any region whose badge page was unlocked on arrival."""
        out = {r.upper() for r in self.visited_region_set}
        if self.starting_region:
            out.add(self.starting_region.upper())
        for flag, on in self.story_flags.items():
            if on and flag.startswith("unlocked_") and flag.endswith("_badges"):
                out.add(flag[len("unlocked_"):-len("_badges")].upper())
        out.discard("NATIONAL_DEX")
        return out

    def move_to_region(self, region, message=None):
        """Mom's move after a championship: unlock the region and return the state to switch to. message: the arrival
        line when someone else takes you (Hisui's portal), unless the region has its own departure text."""
        from src.states.overworld import AreaTransitionState
        from src.states.menus import StarterSelectionState
        src = self.get_current_region()
        cfg = self.get_region_start(region)
        for flag in self.get_region_start(src).get("end_flags") or []:   # (leaving a region that lives on another's areas:
            self.story_flags.pop(flag, None)                             #  Lumiose's Z-A mode ends - REGION_START "end_flags")
        self.story_flags.update(cfg.get("start_flags") or {})   # (a region's own mode from the start: REGION_START "start_flags")
        self.story_flags["came_from_region"] = src  # the professor mentions it at the starter screen
        self.use_region_store(region)  # the new home region's own party, PC and Bag
        for _it, _n in (cfg.get("start_items") or {}).items():   # (REGION_START "start_items": what its hero starts with -
            self.inventory[_it] = max(self.inventory.get(_it, 0), int(_n))   #  X's Holo Caster, 12-14)
        self.enter_region(region)
        self.assign_region_rival(region)  # the region's canon rival until the player picks one
        self.active_badge_region = region
        self.story_flags[f"moved_to_{region.lower()}"] = True
        self.current_area_key = cfg.get("start_area", self.current_area_key)
        self.sync_rival()  # the new region's rival now, so its intro names the right one
        _arr = cfg.get("arrive_room")  # ([room or None, x, y]: where a move sets you down on the walked map: Valencia's airport, Orange 11-17)
        if _arr:
            self.game.walk_town_pos = (cfg.get("start_area"), (int(_arr[1]), int(_arr[2])), (0, -1))
            self.game.walk_town_room = (cfg.get("start_area"), _arr[0]) if _arr[0] else None
        if not self.story_flags.get(f"received_starter_{region.lower()}") and not self.starter_in_overworld(region):
            starters = lambda: StarterSelectionState(self.game, starter_ids=cfg.get("starters"), region=region)
            if self.needs_rival_choice(region):  # name the new region's rival before its starter screen
                from src.states.menus import RivalSelectionState
                return RivalSelectionState(self.game, region=region,
                                           on_done=lambda: self.game.change_state(starters()))
            return starters()
        text = self.game.assets.game_text
        for key in (f"{region.lower()}_departure_from_{src.lower()}", f"{src.lower()}_departure_to_{region.lower()}"):
            if key in text:
                lines = text[key]
                message = " ".join(lines) if isinstance(lines, list) else lines
                break
        else:
            town = self.game.loader.area_data["STORY_PROGRESSION"].get(cfg.get("start_area"), {}).get("route_name", region.title())
            message = message or f"Mom found a lovely new home in {town}! Welcome to the {region.title()} region!"
        return AreaTransitionState(self.game, cfg.get("start_area"), initial_message=message.replace("{player_name}", self.game.player_name),
                                   ride=cfg.get("arrive_ride"))   # (a ride scene on the way: the Rocket Blimp to Valencia, Orange 11-17)

    def has_badge(self, name):
        """True if a badge with this name was earned in any region ("COAL", "Coal_Badge"...)."""
        if isinstance(name, (list, tuple)):   # (any of them: a Gym that differs by version - Galar's Stow-on-Side, Circhester; 12-06)
            return any(self.has_badge(n) for n in name)
        from src.world.hms import _norm
        want = _norm(name)
        return any(_norm(b) == want for earned in self.badges.values() for b in earned)

    def get_total_badges(self):
        """Total badges earned across all regions."""
        return sum(len(b) for b in self.badges.values())

    @staticmethod
    def _blank_math_stats():
        return {"right": 0, "wrong": 0, "streak": 0, "best": 0, "quick": 0, "ops": {}, "levels": {}}

    def timer_frames(self, seconds):
        """How long a timed question lasts (Options): off, as it is, or 50% more."""
        from src.config import FPS
        from src.core import settings
        mode = settings.get(self, "math_timer")
        return 10 ** 8 if mode == "OFF" else int(seconds * FPS * (1.5 if mode == "LONG" else 1))

    def note_answer(self, problem, right, quick=False):
        """Every question answered, for Math Stats (none while math is OFF: nothing was asked)."""
        if str(self.math_difficulty).upper() == "OFF":
            return
        s = self.math_stats
        s["right" if right else "wrong"] += 1
        s["streak"] = s["streak"] + 1 if right else 0
        s["best"] = max(s["best"], s["streak"])
        from src.world import feats as _feats
        _feats.note_best(self, "math_streak", s["streak"])
        s["quick"] += 1 if right and quick else 0
        text = str(problem)
        kinds = [k for k, sign in (("add", " + "), ("sub", " - "), ("mul", " x "), ("div", " ÷ ")) if sign in text]
        slot = 0 if right else 1
        for k in kinds:
            s["ops"].setdefault(k, [0, 0])[slot] += 1
        s["levels"].setdefault(str(self.get_math_level()), [0, 0])[slot] += 1

    def get_math_level(self):
        """Difficulty scales with total badges across all regions."""
        total = self.get_total_badges()
        return self.game.math.resolve_level(self.math_difficulty, "GLOBAL", total)


    def pick_evolution_branch(self, entries):
        """For branching evolutions, prefer a branch not yet in the Pokédex so every
        branch is reachable (first Kirlia -> Gardevoir, next -> Gallade); random after."""
        if len(entries) <= 1:
            return entries[0]
        caught = {v.get("id") for v in self.game.data.data.get("pokedex", {}).values() if isinstance(v, dict)}
        for entry in entries:
            name = entry.rsplit("_", 1)[0] if "_" in entry else entry
            if self.game.name_to_id.get(name.upper()) not in caught:
                return entry
        import random
        return random.choice(entries)

    def get_region_starts(self):
        """REGION_START configs as (region, cfg) pairs in story order. A region marked "hidden" (being built: Hisui until
        its pilot plays, 12-01) is left out of every list - the start screen, Mom's move, the Pokedex's sections."""
        starts = self.game.loader.area_data.get("REGION_START", {})
        return sorted(((r, c) for r, c in starts.items() if not c.get("hidden")), key=lambda kv: kv[1].get("order", 99))

    def get_region_start(self, region=None):
        region = (region or self.starting_region).upper()
        return self.game.loader.area_data.get("REGION_START", {}).get(region, {})

    def get_region_gym_badges(self, region):
        """Badge names awarded by a region's gyms, in story order (league excluded)."""
        badges = []
        for area in self.game.loader.area_data.get("STORY_PROGRESSION", {}).values():
            if str(area.get("region") or "").upper() != region:
                continue
            for key in ["gym"] + [k for k in area if k.startswith("gym_")]:   # (a second Gym in one area: Orre's Birch in Realgam, 11-24)
                gym = area.get(key)
                leader = gym.get("leader") if isinstance(gym, dict) else None
                if isinstance(leader, dict) and leader.get("badge_reward") and leader["badge_reward"] not in badges:
                    badges.append(leader["badge_reward"])
        return badges

    def area_region(self, area_key):
        area = self.game.loader.area_data.get("STORY_PROGRESSION", {}).get(area_key, {})
        return self.shared_region(area_key, str(area.get("region") or "KANTO").upper())

    def area_has_center(self, area_key):
        area = self.game.loader.area_data.get("STORY_PROGRESSION", {}).get(area_key, {})
        return any(o.get("action") == "HEAL" for o in area.get("explore_options", []) or [])

    def whiteout_destination(self):
        """(area_key, has_center): the last Pokemon Center used in this region,
        otherwise the region's starting town (home)."""
        region = self.get_current_region()
        prog = self.game.loader.area_data.get("STORY_PROGRESSION", {})
        if (self.last_center in prog and self.area_region(self.last_center) == region
                and self.area_has_center(self.last_center)):
            return self.last_center, True
        home = self.get_region_start(region).get("start_area")
        if home not in prog:
            home = self.get_region_start().get("start_area", "PALLET_TOWN")
        return home, self.area_has_center(home)

    def get_current_region(self):
        """
        Determines the region based on the current area key.
        Future-proofed by checking area data first, then prefix.
        """
        area_data = self.get_current_area_data()
        if area_data.get("border"):  # the League Reception Gate: still the region you came from
            return str(self.story_flags.get("border_region") or area_data.get("region") or "KANTO").upper()
        if area_data.get("region"):
            return self.shared_region(self.current_area_key, str(area_data["region"]).upper())

        if "_" in self.current_area_key:
            prefix = self.current_area_key.split("_")[0]
            if prefix in self.badges:
                return prefix

        return "KANTO"


    def _prepare_mission_for_ui(self, mission):
        """Ensures mission data is compatible with UI rendering logic."""
        m_copy = mission.copy()

        m_copy["text"] = m_copy.get("title", m_copy.get("text", "Unknown Mission"))
        m_copy["desc"] = m_copy.get("description", m_copy.get("desc", "No details available."))
        game = getattr(self, "game", None)
        for token, value in (("{rival_name}", getattr(game, "rival_name", None) or "your rival"),
                             ("{player_name}", getattr(game, "player_name", None) or "you"),
                             ("{friend_name}", getattr(game, "friend_name", None) or "your friend")):
            m_copy["desc"] = m_copy["desc"].replace(token, str(value))
            m_copy["text"] = m_copy["text"].replace(token, str(value))
        from src.world.guide import mission_words   # (a White 2 player's past names its own dragons: Unova-14, 12-01)
        m_copy["desc"] = mission_words(self, mission.get("id"), m_copy["desc"])
        m_copy["text"] = mission_words(self, mission.get("id"), m_copy["text"])
        m_copy["details"] = m_copy["desc"]

        cond = mission.get("condition", {})
        if mission.get("kanto_species"):  # the catch milestones: Kanto species owned so far
            have, goal = min(self.kanto_caught_count(), mission["kanto_species"]), mission["kanto_species"]
            m_copy["desc"] += f"\n(Progress: {have}/{goal})"
            m_copy["details"] = m_copy["desc"]
            m_copy["text"] += f" ({have}/{goal})"
        if mission.get("region_species"):  # a region's Pokedex mission: its species owned so far
            goal = mission["region_species"]
            have = min(self.region_caught_count(mission.get("dex_region") or self.get_current_region()), goal)
            m_copy["desc"] += f"\n(Progress: {have}/{goal})"
            m_copy["details"] = m_copy["desc"]
            m_copy["text"] += f" ({have}/{goal})"
        flags = self.mission_flags(mission)
        if len(flags) > 1:  # a place's legends: how many found
            have = sum(1 for f in flags if self.mission_flag_met(mission, f))
            m_copy["desc"] += f"\n(Progress: {have}/{len(flags)})"
            m_copy["details"] = m_copy["desc"]
            m_copy["text"] += f" ({have}/{len(flags)})"
        if mission.get("unown_forms"):  # the Unown Report's forms (Sevii's Tanoby Ruins)
            goal = mission["unown_forms"]
            have = goal if self.unown_goal_met(goal) else len(self.unown_forms_owned())
            m_copy["desc"] += f"\n(Progress: {have}/{goal})"
            m_copy["details"] = m_copy["desc"]
            m_copy["text"] += f" ({have}/{goal})"
        if "catch_id" in cond:
            target = str(cond["catch_id"])
            req = cond.get("catch_count", 1)
            if target == "201":
                current = sum(1 for k, v in self.catch_counts.items()
                              if (str(k) == "201" or str(k).startswith("201_")) and v > 0)
            else:
                current = self.catch_counts.get(target, 0)

            prog_text = f"\n(Progress: {current}/{req})"
            m_copy["details"] += prog_text
            m_copy["desc"] += prog_text
            m_copy["text"] += f" ({current}/{req})"

        return m_copy


    def get_all_journal_entries(self):
        """Returns all missions categorized by Active or Completed status."""
        all_missions = self.region_missions()
        entries = []

        active_missions = self.get_active_missions()
        active_ids = {act["id"] for act in active_missions}

        for m in all_missions:
            cond = m.get("condition", {})
            if "required_region" in cond and self.get_current_region() != cond["required_region"]:
                continue

            status = "INACTIVE"
            is_completed = False

            if m.get("completed_badge"):  # a Gym mission: done once you hold its badge
                is_completed = self.has_badge(m["completed_badge"])
            elif m.get("unown_forms"):  # done once the Unown Report is full
                is_completed = self.unown_goal_met(m["unown_forms"])
            elif m.get("completed_flag"):
                is_completed = self.mission_flag_done(m)

            elif "visited" in cond and not m.get("completed_flag"):
                has_visited = self.story_flags.get(f"visited_{cond['visited']}", False)
                is_completed = has_visited and m["type"] == "SIDE"

            if is_completed:
                status = "COMPLETED"
            else:
                if m["id"] in active_ids:
                    status = "ACTIVE"

            if status != "INACTIVE":
                m_copy = self._prepare_mission_for_ui(m)
                m_copy["status"] = status
                entries.append(m_copy)

        return entries




    def load_last_checkpoint(self, game):
        if not self.checkpoint:
            game.change_state(game.states["play"])
            return

        state_class = self.checkpoint["state_class"]
        kwargs = self.checkpoint["kwargs"]

        if state_class.__name__ == "PlayState":
            new_state = state_class(game)
            for k, v in kwargs.items():
                setattr(new_state, k, v)
            game.states["play"] = new_state
            game.change_state(new_state)
        else:
            game.change_state(state_class(game, **kwargs))

    def is_trainer_defeated(self, area, index):
        if index in self.defeated_trainers.get(area, set()):
            return True
        try:  # ("gone_flag": gone once that story flag is set: Route 43's Rocket Grunts, after the hideout)
            gone = self.game.loader.area_data["STORY_PROGRESSION"][area]["trainer_pool"][index].get("gone_flag")
        except (AttributeError, KeyError, IndexError, TypeError):
            return False
        return bool(gone and self.story_flags.get(gone))

    def mark_trainer_defeated(self, area, index):
        try:   # (a VS Seeker rematch won: that stage counts; src/world/vs_seeker.py)
            from src.world import vs_seeker
            if getattr(self, "game", None) is not None:
                vs_seeker.on_defeated(self, area, index)
        except Exception:
            pass
        if area not in self.defeated_trainers:
            self.defeated_trainers[area] = set()
        self.defeated_trainers[area].add(index)
        self.story_flags["trainer_wins"] = int(self.story_flags.get("trainer_wins", 0)) + 1   # (every win, rematches too: Galar's Spiritomb, 12-07)
        self.sync_trainer_flags(area)   # (a door that opens once its guards are beaten: the Rocket Hideout's B4F)
        self.story_flags.setdefault("trainers_beaten_on", {}).setdefault(area, {})[str(index)] = self._today()

    @staticmethod
    def _today():
        import datetime
        return datetime.date.today().isoformat()

    NOT_ROUTE_TRAINERS = ("ROCKET", "RIVAL", "GYM_LEADER", "ELITE", "CHAMPION", "BOSS", "COMMANDER", "AETHER", "FLARE", "GALACTIC", "PLASMA",
                          "SKULL", "AQUA", "MAGMA", "SNAGEM", "CIPHER", "TEAM_", "MACRO", "FRONTIER", "SCUZ", "HISUI", "WILD")

    def beaten_today(self, area, index):
        return self.story_flags.get("trainers_beaten_on", {}).get(area, {}).get(str(index)) == self._today()

    def trainer_on_map(self, area, index, info):
        """Is this trainer out on the map? Beaten ones stay beaten; an ordinary route trainer is back the next day (real
        time; Jordan, 11-08). Enemy teams, rivals, gyms and story battles never come back. "when_flags": only once the
        story has got that far (the Space Center's invaders, after the Mind Badge)."""
        def _holds(f):   # (a flag, "badge:X", or one of the story's own conditions: "unova_version:WHITE_2", Route 4's Trainers, 11-21)
            f = str(f)
            if f.startswith("badge:"):
                return self.has_badge(f[6:])
            sp = self.special_condition(f) if ":" in f else None
            return bool(sp) if sp is not None else bool(self.story_flags.get(f))
        if info.get("when_flags") and not all(_holds(f) for f in info["when_flags"]):
            return False
        if info.get("gone_flags") and any(self.story_flags.get(f) for f in info["gone_flags"]):   # (11-19: gone once the story moves on -
            return False                                                                             #  Platinum's grunts at Lake Verity, on Mt. Coronet)
        if not self.is_trainer_defeated(area, index):
            return True
        cls = str(info.get("class", "")).upper()
        special = info.get("is_boss_battle") or info.get("victory_flag") or info.get("villain") or info.get("stays_beaten") \
            or any(w in cls for w in self.NOT_ROUTE_TRAINERS)   # (stays_beaten: Mt. Battle's climb, back only when you start over)
        if not special and self.beaten_today(area, index):   # (beaten today: back only if the VS Seeker called it, 11-18)
            from src.world import vs_seeker
            return vs_seeker.is_ready(self, area, index)
        return not special

    def sync_badges(self):
        """
        Validates badges against gym progress.
        Handles both old format (gym.leader is a dict with badge_reward)
        and new format (gym.leader is a name string, gym.badge is the badge name).
        """
        if not hasattr(self, "game") or not self.game.loader:
            return

        progression = self.game.loader.area_data.get("STORY_PROGRESSION", {})
        for area_key, area_data in progression.items():
            gym = area_data.get("gym")
            if not gym:
                continue
            prog_key = f"gym_progress_{area_key}"
            prog_val = self.story_flags.get(prog_key, 0)
            trainers = gym.get("trainers", [])
            leader = gym.get("leader")

            if leader and prog_val > len(trainers):
                if isinstance(leader, dict):
                    badge = None if leader.get("badge_later") else leader.get("badge_reward")   # (HGSS's Clair: the Dragon Shrine's Elder hands it over, not her win; 11-22)
                else:
                    raw = gym.get("badge", "")
                    badge = (raw.upper().replace(" ", "_").replace("'", "")
                             if raw else None)
                region = area_data.get("region", "KANTO")
                if badge and badge not in self.badges.get(region, []):
                    print(f"Sync: Awarding missing {badge} for {area_key}!")
                    self.badges.setdefault(region, []).append(badge)

            if area_key == "INDIGO_PLATEAU" and prog_val > len(trainers):
                if not self.story_flags.get("beat_champion"):
                    self.story_flags["beat_champion"] = True

        self.sync_key_items()
        self.sync_catch_counts()
        self.sync_story_flags()

    # Story flags that follow from others: set once any of the listed flags is set.
    # sinjoh_rite_done: the Sinjoh rite is over once one of the three gods has been met (beaten or
    # caught), so Cynthia's "Talk to Cynthia" intro (flag_condition "not sinjoh_rite_done") goes away.
    # hideout_b4f_door_open: Giovanni's door on the Rocket Hideout's B4F (FireRed: shut till both guards beside it are
    # beaten); a save that already beat him has it open.
    DERIVED_FLAGS = {"sinjoh_rite_done": ("sinjoh_dialga", "sinjoh_palkia", "sinjoh_giratina"),
                     "hideout_b4f_door_open": ("hideout_giovanni_defeated",)}
    # A flag set once every one of these trainers of an area is beaten (by "spot_name", else "name").
    # wise_trio_beaten: Crystal's Wise Trio on Bellchime Trail (11-22): the way to the Bell Tower opens once all three are beaten
    TRAINER_FLAGS = {"hideout_b4f_door_open": ("ROCKET_HIDEOUT", ("Grunt B4F 2", "Grunt B4F 3")),
                     "wise_trio_beaten": ("BELLCHIME_TRAIL", ("Sage Gaku", "Sage Masa", "Sage Koji")),
                     "kimono_girls_defeated": ("ECRUTEAK_DANCE_THEATER", ("Kimono Girl Zuki", "Kimono Girl Naoko", "Kimono Girl Miki",
                                                                          "Kimono Girl Sayo", "Kimono Girl Kuni"))}
    # (what the last of such a group hands you, said as their battle ends: SoulSilver's Kimono Girls give the Tidal Bell once
    #  all five are beaten, scr_seq_0928_T27R0501; 11-23, found by Johto's post-title playthrough)
    TRAINER_FLAG_GIFTS = {"kimono_girls_defeated": {"items": {"TIDAL_BELL": 1},
                                                    "lines": ["The five Kimono Girls bow together.",
                                                              "Kimono Girls: This bell rings for the guardian of the sea. Please take it.",
                                                              "You received the TIDAL BELL!"]}}

    def finish_trainer_group(self, area, index):
        """The trainer at index in area just beaten: if that leaves every trainer of a TRAINER_FLAGS group beaten, the
        group's gift (TRAINER_FLAG_GIFTS) goes in the Bag now and its lines are returned (else [])."""
        for flag, (where, names) in self.TRAINER_FLAGS.items():
            gift = self.TRAINER_FLAG_GIFTS.get(flag)
            if not gift or where != area or self.story_flags.get(flag) or self.story_flags.get(f"{flag}_gift"):
                continue
            try:
                pool = self.game.loader.area_data["STORY_PROGRESSION"][where]["trainer_pool"]
            except (AttributeError, KeyError, TypeError):
                continue
            idx = [i for i, t in enumerate(pool) if (t.get("spot_name") or t.get("name")) in names]
            if index in idx and len(idx) >= len(names) and all(i == index or self.is_trainer_defeated(where, i) for i in idx):
                for item, n in (gift.get("items") or {}).items():
                    self.inventory[item] = self.inventory.get(item, 0) + n
                self.story_flags[f"{flag}_gift"] = True
                return list(gift.get("lines") or [])
        return []

    def sync_story_flags(self):
        for flag, sources in self.DERIVED_FLAGS.items():
            if not self.story_flags.get(flag) and any(self.story_flags.get(f) for f in sources):
                self.story_flags[flag] = True
        self.sync_trainer_flags()

    def sync_trainer_flags(self, area=None):
        for flag, (where, names) in self.TRAINER_FLAGS.items():
            if self.story_flags.get(flag) or (area and area != where):
                continue
            try:
                pool = self.game.loader.area_data["STORY_PROGRESSION"][where]["trainer_pool"]
            except (AttributeError, KeyError, TypeError):
                continue
            idx = [i for i, t in enumerate(pool) if (t.get("spot_name") or t.get("name")) in names]
            if len(idx) >= len(names) and all(self.is_trainer_defeated(where, i) for i in idx):
                self.story_flags[flag] = True
                gift = self.TRAINER_FLAG_GIFTS.get(flag)
                if gift and not self.story_flags.get(f"{flag}_gift"):   # (not handed over as the battle ended: given now, all the same)
                    for item, n in (gift.get("items") or {}).items():
                        self.inventory[item] = self.inventory.get(item, 0) + n
                    self.story_flags[f"{flag}_gift"] = True

    RETIRED_ITEMS = ("SURF_BOARD", "AIR_BALLOON", "EXP_SHARE")  # (Exp. Share is an Option now: Jordan, 11-16)

    def sync_key_items(self):
        """Ensures players have key items unlocked by their earned badges."""
        if not hasattr(self, "inventory") or self.inventory is None:
            self.inventory = {}
        from src.world import hms
        hms.give_for_badges(self)  # HMs from badges already won
        from src.world import soaring3d
        soaring3d.give_flute(self)  # the Eon Flute, for a save that met its Eon before the flute was in the game
        from src.world import phone
        phone.give_pokegear(self)  # Mom's Pokegear, for a save that left New Bark without it
        self._migrate_tm_numbers()
        for item, qty in list(self.inventory.items()):  # an HM is never used up: one of each
            if str(item).startswith("HM_") and qty > 1:
                self.inventory[item] = 1
        # The Surf Board and Air Balloon were stand-ins for HM Surf and HM Fly (Jordan, 10-26).
        for store in [{"bag": self.inventory}] + list(getattr(self, "region_stores", {}).values()):
            for item in self.RETIRED_ITEMS:
                store["bag"].pop(item, None)

        # region_id → list of (badge_name, item) in order earned
        region_badge_items = {
            "KANTO": [
                ("BOULDER", "TOWN_MAP"),
                ("VOLCANO", "VOLCANO_PASS"),   # (the Bike Voucher, Coin Case and Tri-Pass are given where FireRed gives them:
                ("EARTH", "CERULEAN_CAVE_MAP"),  #  the Fan Club chairman, Celadon's diner, Celio on One Island; Jordan 11-16)
            ],
            "JOHTO": [
                ("ZEPHYR", "JOHTO_MAP"),
                ("PLAIN", "SQUIRT_BOTTLE"),
                ("FOG", "SUPER_ROD"),   # (HGSS gives it in Kanto, on Route 12; Johto's Bag is its own, so Morty's here. The Old Rod: Route 32's fisherman)
                ("FOG", "AMULET_COIN"),      # (Morty's; Chuck gives the Rock Smasher)
                ("STORMBADGE", "ROCK_SMASHER"),
                ("RISING", "MT_SILVER_MAP"),
            ],
            "HOENN": [
                ("STONE_BADGE", "HOENN_MAP"),
                ("KNUCKLE_BADGE", "OLD_ROD"),
                ("HEAT_BADGE", "GO_GOGGLES"),
                # (no Amulet Coin with the Balance Badge: Mom gives it after Norman, as ORAS - Hoenn H2/H5, 11-23)
                # (no Dive Goggles with the Mind Badge: not an ORAS item; Steven's HM Dive is how you dive - 11-24)
                ("RAIN_BADGE", "HOENN_CAVE_MAP"),
            ],
            "SINNOH": [
                ("COAL_BADGE", "SINNOH_MAP"),   # (no rods: Platinum's fishermen give them - the Old Rod in Route 218's Jubilife gate,
                                                #  the Good Rod on Route 209, the Super Rod in the Fight Area; Jordan 12-13)
                ("RELIC_BADGE", "AMULET_COIN"),
                ("MINE_BADGE", "EXPLORER_KIT"),
                ("ICICLE_BADGE", "MEMBER_CARD"),
                ("BEACON_BADGE", "SINNOH_CAVE_MAP"),
            ],
            "UNOVA": [
                ("TRIO_BADGE", "UNOVA_MAP"),
                ("INSECT_BADGE", "OLD_ROD"),
                ("BOLT_BADGE", "SUPER_ROD"),
                ("QUAKE_BADGE", "AMULET_COIN"),
                ("JET_BADGE", "DOWSING_MACHINE"),
                ("FREEZE_BADGE", "PERMIT_CARD"),
                ("LEGEND_BADGE", "UNOVA_CAVE_MAP"),
            ],
            "KALOS": [
                ("BUG_BADGE", "KALOS_MAP"),   # (12-01: the walked maps give the rest as X does - the Old Rod the Ambrette
            ],   # Aquarium's, the Super Rod Route 16's fisherman's, the Amulet Coin the Palace's ball, the TMV Pass Sycamore's,
                 #  the Mega Ring Korrina's; the Holo Caster you start with, as X - REGION_START "start_items", 12-14)
            "ALOLA": [
                ("MELEMELE_STAMP", "ALOLA_MAP"),
                ("AKALA_STAMP", "RIDE_PAGER"),  # Charizard Glide, after Akala's grand trial (Sun/Moon)
                ("ULAULA_STAMP", "AMULET_COIN"),   # (Nanu's grand trial; was misspelt ULAUA, main batch 9)
                ("PONI_STAMP", "Z_RING"),
            ],
            "GALAR": [
                ("GRASS_BADGE", "GALAR_MAP"),
                ("GRASS_BADGE", "FLYING_TAXI"),  # Corviknight taxis run from the start (Sword/Shield)
                ("FIRE_BADGE", "OLD_ROD"),
                ("GHOST_BADGE", "AMULET_COIN"),   # (Shield: Allister, the Ghost Badge)
                ("FIGHTING_BADGE", "AMULET_COIN"),   # (Sword: Bea, the Fighting Badge - the version pick, Jordan 12-06)
                ("FAIRY_BADGE", "ROTOM_BIKE"),
                ("ICE_BADGE", "SUPER_ROD"),   # (Shield: Melony, the Ice Badge)
                ("ROCK_BADGE", "SUPER_ROD"),   # (Sword: Gordie, the Rock Badge)
                ("DARK_BADGE", "CONTRABAND_PASS"),
                ("DRAGON_BADGE", "WYNDON_PASS"),
            ],
            "PALDEA": [
                ("BUG_BADGE", "PALDEA_MAP"),
                ("ELECTRIC_BADGE", "OLD_ROD"),
                ("WATER_BADGE", "AMULET_COIN"),
                ("NORMAL_BADGE", "SUPER_ROD"),
                ("GHOST_BADGE", "TERA_ORB"),
                ("PSYCHIC_BADGE", "AREA_ZERO_PASS"),
                ("ICE_BADGE", "ACADEMY_ACE_CARD"),
            ],
        }

        def bare(name):
            return name[:-6] if name.endswith("_BADGE") else name

        for region, pairs in region_badge_items.items():
            earned = {bare(b) for b in self.badges.get(region, [])}
            if region not in self.store_regions():
                continue  # that region's key items live in its own Bag
            for badge, item in pairs:
                if bare(badge) not in earned:
                    continue
                if self.inventory.get(item, 0) > 0:
                    continue
                print(f"Sync: Awarding {item} for {badge} ({region})!")
                self.inventory[item] = 1
        # Paldea's gyms go in any order: Koraidon / Miraidon learn to fly at the 4th badge (Jordan).
        if ("PALDEA" in self.store_regions() and len(self.badges.get("PALDEA", [])) >= 4
                and self.inventory.get("LEGEND_FLIGHT", 0) <= 0):
            self.inventory["LEGEND_FLIGHT"] = 1
        # (12-14, Paldea gap G3: Scarlet's Flying Taxi works from the start, to any fly point you've been to - here from your
        #  first day at the Academy in Mesagoza; Koraidon / Miraidon still learns to fly at the 4th badge)
        if ("PALDEA" in self.store_regions() and self.story_flags.get("pd_homeroom")
                and self.inventory.get("FLYING_TAXI", 0) <= 0):
            self.inventory["FLYING_TAXI"] = 1
        if ("PALDEA" in self.store_regions() and self.story_flags.get("pd_homeroom")
                and self.inventory.get("ROTOM_PHONE", 0) <= 0):   # (G11 12-15: your phone - its camera and League Card)
            self.inventory["ROTOM_PHONE"] = 1
        if self.story_flags.get("pd_ace_won") and self.inventory.get("SPORTY_CAP", 0) <= 0:   # (won before the cap was in the game: 12-12)
            self.inventory["SPORTY_CAP"] = 1

        if (self.story_flags.get("visited_RUINS_OF_ALPH") and "JOHTO" in self.store_regions()
                and self.inventory.get("UNOWN_REPORT", 0) == 0):
            print("Sync: Awarding missing UNOWN_REPORT!")
            self.inventory["UNOWN_REPORT"] = 1
        if "JOHTO" in self.store_regions() and self.inventory.get("UNOWN_REPORT", 0) > 0:   # (the Journal's "Ruins of Alph" (johto_s1)
            self.story_flags["got_unown_report"] = True                                    #  ends on it; 11-24)

        # The Poke Flute is Mr. Fuji's to give (talk to him in Lavender Town).
        if self.story_flags.get("tower_ghost_defeated") and "KANTO" in self.store_regions():
            if self.inventory.get("SILPH_SCOPE", 0) == 0:
                print("Sync: Awarding missing SILPH_SCOPE!")
                self.inventory["SILPH_SCOPE"] = 1

    def serialize(self):
        from src.world import mystery_dungeon   # (inside the Giant Volcano as a Charmander: your real party is what's saved)
        return mystery_dungeon.save_view(self, self._serialize())

    def _serialize(self):
        self.story_flags["kanto_gifts_v2"] = True   # (written by a game whose key items sit at FireRed's places: _migrate_kanto_start)
        return {
            "current_area_key": self.current_area_key,
            "badges": self.badges,
            "active_badge_region": self.active_badge_region,
            "balls_left": self.balls_left,
            "current_streak": self.current_streak,
            "money": self.money,
            "play_seconds": int(self.play_seconds),
            "trainer_id": self.trainer_id,
            "defeated_trainers": {
                k: list(v) for k, v in self.defeated_trainers.items()
            },
            "story_flags": self.story_flags,
            "catch_counts": self.catch_counts,
            "inventory": self.inventory,
            "poffins": self.poffins,
            "notified_missions": self.notified_missions,
            "feat_counts": self.feat_counts,
            "player_team": [self._pokemon_record(p) for p in self.player_team if p],
            "pc_pokemon": [self._pokemon_record(p) if p else None for p in self.pc_pokemon],
            # Every region's own party, PC and Bag (the keys above are the ones in use).
            "region_stores": {
                k: {"team": [self._pokemon_record(p) for p in st["team"] if p],
                    "pc": [self._pokemon_record(p) if p else None for p in st["pc"]],
                    "bag": st["bag"],
                    "daycare": {"mons": [self._pokemon_record(p) for p in st.get("daycare", {}).get("mons", [])],
                                "steps": st.get("daycare", {}).get("steps", 0),
                                "egg": st.get("daycare", {}).get("egg", False)},
                    "daycare_solo": {"mons": [self._pokemon_record(p) for p in st.get("daycare_solo", {}).get("mons", [])],
                                     "steps": st.get("daycare_solo", {}).get("steps", 0)}}
                for k, st in self.region_stores.items()},
            "linked_regions": sorted(self.linked_regions),
            "active_store": self.active_store,
            "starting_region": self.starting_region,
            "visited_regions": sorted(self.visited_regions()),
            "region_rivals": self.region_rivals,
            "rival_starter_id": (
                self.rival_starter_raw["id"] if self.rival_starter_raw else None
            ),
            "user_rival_starter_id": (
                self.user_rival_starter_raw["id"] if self.user_rival_starter_raw else None
            ),
            "player_name": self.game.player_name,
            "rival_name": getattr(self.game, "rival_name", "BLUE"),
            "rival_true_name": getattr(self.game, "rival_true_name", "BLUE"),
            "math_difficulty": self.math_difficulty,
            "level_cap_mode": self.level_cap_mode,
            "prefs": self.prefs,
            "math_stats": self.math_stats,
            "last_center": self.last_center,
            "autosave": self.autosave,
            "exp_share": self.exp_share,
            "game_speed": self.game_speed,
            "battle_style": self.battle_style,
            "tracked_mission": self.tracked_mission,
            "repel_routes": self.repel_routes, "selected_ball": self.selected_ball, "meal": self.meal,
        }

    @staticmethod
    def _migrate_area_keys(obj, renames={"FUSCHIA_CITY": "FUCHSIA_CITY", "KNuckle": "KNUCKLE",
                                          "ISLE_OF_ARMOR_boss_defeated": "GLIMWOOD_TANGLE_boss_defeated",
                                          "THREE_ISLE_PATH": "THREE_ISLE_PORT",
                                          "MT_MOON_CITY": "MT_MOON", "ROCK_TUNNEL_CITY": "ROCK_TUNNEL"}):  # (Jordan, 11-04; the old
        # menu stops outside Mt. Moon and Rock Tunnel, deleted 11-16: a save left there wakes up in the cave)
        """Rewrite renamed area keys anywhere in an older save (keys, values, flag names)."""
        if isinstance(obj, str):
            for old, new in renames.items():
                obj = obj.replace(old, new)
            return obj
        if isinstance(obj, list):
            return [StoryManager._migrate_area_keys(x) for x in obj]
        if isinstance(obj, dict):
            return {StoryManager._migrate_area_keys(k): StoryManager._migrate_area_keys(v)
                    for k, v in obj.items()}
        return obj

    @staticmethod
    def _pokemon_record(p):   # (see _kept_size below: a Pokemon's size is rolled the first time it's kept)
        # (a Mega / Primal form lasts a battle, or a real-time minute: it's saved as the form it goes back to)
        form = (getattr(p, "_form_state", None) or {}).get("form", p.form)
        return {
            "id": p.id, "form": form, "shiny": p.is_shiny,
            "level": p.level, "xp": p.xp, "friendship": p.friendship, "counters": dict(p.counters),
            "affection": getattr(p, "affection", 0), "everstone": bool(getattr(p, "everstone", False)),
            "ivs": dict(getattr(p, "ivs", {})), "moves": list(getattr(p, "moves", [])),
            "move_pool": list(getattr(p, "move_pool", []) or []),
            "status": getattr(p, "status", None), "sleep_turns": getattr(p, "sleep_turns", 0),
            "hp": p.current_hp, "hp_real": True, "stage": p.stage, "gmax": p.gmax_factor,
            "dlevel": int(getattr(p, "dynamax_level", 0) or 0),   # (its Dynamax Level: Galar G12, 12-15)
            "caught_region": getattr(p, "caught_region", None), "caught_level": getattr(p, "caught_level", None),
            "met_level": __import__("src.world.alola_ribbons", fromlist=["met_level"]).met_level(p),   # (batch 19: recorded from now on)
            "caught_date": getattr(p, "caught_date", None),   # (the day it was caught: "YYYY-MM-DD", None before 11-25)
            "caught_area": getattr(p, "caught_area", None), "size": _kept_size(p),   # (Hisui, 12-02: where caught;
            "alpha": bool(getattr(p, "alpha", False)),                                          #  0-255 size; an alpha)
            "totem": bool(getattr(p, "totem", False)),   # (Totem-sized: Samson Oak's prizes, Alola gap G1)
            "condition": p.condition, "sheen": p.sheen, "ribbons": p.ribbons, "capsule": list(getattr(p, "capsule", None) or []), "evs": dict(getattr(p, "evs", None) or {}),
            "ability_slot": getattr(p, "ability_slot", 0), "mint": getattr(p, "mint", None),
            "nature": __import__("src.pokemon.natures", fromlist=["of"]).of(p),
            "pokerus": getattr(p, "pokerus", None), "gender": getattr(p, "gender", "?"),
            "is_egg": bool(getattr(p, "is_egg", False)), "egg_steps": getattr(p, "egg_steps", 0),
            "tera_type": getattr(p, "tera_type", None), "held_item": getattr(p, "held_item", None),
            "pp": dict(getattr(p, "pp", None) or {}), "pp_ups": dict(getattr(p, "pp_ups", None) or {}),
            "special": getattr(p, "special", None),   # (one of a kind: "rowdy_pikachu", src/pokemon/rowdy.py)
            "nickname": getattr(p, "nickname", None), "traded": bool(getattr(p, "traded", False)),   # (the Name Rater, 11-18)
            "shadow": dict(p.shadow) if getattr(p, "shadow", None) else None,   # (Orre's Heart Gauge: src/world/shadow.py)
            "fused_with": getattr(p, "fused_with", None),   # (Necrozma fused: its partner - src/pokemon/fusion.py)
            "dc_level": getattr(p, "dc_level", None),   # (its level when left at a Day Care where Pokemon grow: the fee, breeding.EXP_REGIONS)
        }

    TEMPORARY_FORMS = ("mega", "mega_x", "mega_y", "mega_z", "primal")

    def _load_pokemon(self, p_data, loader):
        form = p_data.get("form", "normal")
        if form in self.TEMPORARY_FORMS:  # (an older save made mid-battle, Mega Evolved: it's back to normal)
            form = "normal"
        if int(p_data.get("id", 0) or 0) == 676 and form != "normal":   # (a Furfrou's trim grows back after five days, X;
            import datetime                                             #  kalos_story's Friseur Furfrou, Batch 15)
            if int((p_data.get("counters") or {}).get("trim_until", 0) or 0) < datetime.date.today().toordinal():
                form = "normal"
        raw = loader.fetch_specific(p_data["id"], form="normal" if form == "gmax" else form,
                                    is_shiny=p_data.get("shiny", False))
        pokemon = Pokemon(raw, loader.game.assets, size_mult=2.5)
        self._apply_record(pokemon, p_data, form)
        return pokemon

    def _apply_record(self, pokemon, p_data, form):
        pokemon.gmax_factor = p_data.get("gmax", form == "gmax")
        pokemon.dynamax_level = int(p_data.get("dlevel", 0) or 0)
        pokemon.caught_region = p_data.get("caught_region")
        pokemon.caught_level = p_data.get("caught_level")
        pokemon.met_level = p_data.get("met_level")   # (an older save's Pokemon: none until it's next saved)
        pokemon.capsule = list(p_data.get("capsule") or [])   # (its Ball Capsule's Seals: src/world/seals.py, 12-14)
        pokemon.caught_date = p_data.get("caught_date")   # (an older save's Pokemon: none)
        pokemon.caught_area = p_data.get("caught_area")   # (an older save's Pokemon: none)
        if p_data.get("size") is not None:   # (an older save's Pokemon: the size rolled as it loads, then kept)
            pokemon.size = int(p_data["size"])
        pokemon.alpha = bool(p_data.get("alpha", False))
        if p_data.get("totem"):   # (Samson Oak's Totem-sized Pokemon, Alola gap G1: drawn bigger again)
            pokemon.make_totem()
        if p_data.get("pokerus"):   # (Pokerus: {"days", "since"} or "CURED" - src/pokemon/pokerus.py)
            pokemon.pokerus = p_data["pokerus"]
        if p_data.get("mint"):   # (a Mint's nature: items.NATURE_STATS)
            pokemon.mint = p_data["mint"]
        if "ability_slot" in p_data:  # (older saves: the slot rolled when it loads, then kept)
            pokemon.ability_slot = p_data["ability_slot"]
        if p_data.get("gender", "?") != "?":
            pokemon.gender = p_data["gender"]
        if p_data.get("tera_type"):
            pokemon.tera_type = p_data["tera_type"]
        pokemon.held_item = p_data.get("held_item")
        if p_data.get("nickname"):
            pokemon.nickname = p_data["nickname"]
        pokemon.traded = bool(p_data.get("traded"))
        if p_data.get("shadow"):   # (a snagged Shadow Pokemon's Heart Gauge)
            from src.world import shadow as _shadow
            _shadow.from_record(pokemon, p_data["shadow"])
        pokemon.pp = dict(p_data.get("pp") or {})  # (older saves: full PP)
        pokemon.pp_ups = dict(p_data.get("pp_ups") or {})
        pokemon.condition.update(p_data.get("condition", {}))
        pokemon.sheen = p_data.get("sheen", 0)
        pokemon.ribbons = list(p_data.get("ribbons", []))
        if p_data.get("dc_level"):
            pokemon.dc_level = p_data["dc_level"]
        pokemon.evs = dict(p_data.get("evs") or {})
        if "stage" in p_data:
            pokemon.stage = p_data["stage"]
        pokemon.friendship = p_data.get("friendship", 0)
        pokemon.affection = p_data.get("affection", 0)
        pokemon.everstone = bool(p_data.get("everstone", False))
        pokemon.special = p_data.get("special")
        pokemon.fused_with = p_data.get("fused_with")   # (Necrozma fused with Solgaleo / Lunala: src/pokemon/fusion.py)
        pokemon.counters = dict(p_data.get("counters", {}))
        if p_data.get("ivs"):
            pokemon.ivs = dict(p_data["ivs"])
            pokemon.floor_ivs()  # older saves: at least 2 perfect IVs (4 for a legendary)
        from src.pokemon import natures as _natures   # (12-13: a save from before natures - one from its saved genes,
        pokemon.nature = (_natures.norm(p_data.get("nature"))   #  the same every load, kept from the next save on)
                          or _natures.roll(pokemon.id, getattr(pokemon, "ivs", None)))
        pokemon.moves = list(p_data.get("moves", []))
        pokemon.move_pool = list(p_data.get("move_pool", []))  # old saves: rebuilt from the learnset
        pokemon.status = p_data.get("status")
        pokemon.sleep_turns = int(p_data.get("sleep_turns", 2 if pokemon.status == "sleep" else 0))
        old_scale_hp = None
        if "level" in p_data:
            pokemon.level, pokemon.xp = int(p_data["level"]), int(p_data.get("xp", 0))
        else:
            # Saves from before real levels: stage + XP become a matching level.
            xp = p_data.get("xp", p_data.get("wins", 0) * Pokemon.XP_PER_WIN)
            pokemon.level = max(pokemon.level, Pokemon.legacy_level(pokemon.stage, xp))
            pokemon.xp = 0
            old_scale_hp = Pokemon.legacy_hp_scale(pokemon.stage)
        if "hp" in p_data:
            pokemon.current_hp = self._loaded_hp(pokemon, p_data, old_scale_hp)
        if p_data.get("is_egg"):  # an Egg from the Day Care
            from src.pokemon import breeding
            pokemon.current_hp = pokemon.get_max_hp()
            breeding.make_unhatched(self.game, pokemon, int(p_data.get("egg_steps", 0)))

    @staticmethod
    def _loaded_hp(pokemon, p_data, old_scale_hp=None):
        """Keep the same share of HP across save formats."""
        if p_data.get("hp_real") and old_scale_hp is None:
            return min(p_data["hp"], pokemon.get_max_hp())
        if p_data.get("hp_real"):
            return pokemon.get_max_hp() if p_data["hp"] > 0 else 0
        share = min(1.0, max(0.0, p_data["hp"] / (old_scale_hp or 20)))
        return int(share * pokemon.get_max_hp() + 0.5)

    def deserialize(self, data, loader):
        data = self._migrate_area_keys(data)
        self.starting_region = data.get("starting_region", "KANTO")
        self.visited_region_set = {str(r).upper() for r in data.get("visited_regions", [])}
        self.region_rivals = {str(k).upper(): dict(v) for k, v in (data.get("region_rivals") or {}).items()}
        for r in self.region_rivals.values():  # saves from before the rival screen: keep their rivals
            r.setdefault("chosen", True)
        self.current_area_key = data.get("current_area_key", "PALLET_TOWN")
        raw_badges = data.get("badges", [])
        if isinstance(raw_badges, list):
            self.badges = {"KANTO": raw_badges, "JOHTO": []}
        else:
            self.badges = raw_badges

        self.active_badge_region = data.get("active_badge_region", "KANTO")
        self.defeated_trainers = {
            k: set(v) for k, v in data.get("defeated_trainers", {}).items()
        }
        self.story_flags = data.get("story_flags", {})
        self.story_flags.pop("forced_white_out", None)  # stale flag from old saves
        self.current_streak = data.get("current_streak", 0)
        self.money = data.get("money", 3000)
        self.play_seconds = float(data.get("play_seconds", 0))  # (older saves: from now on)
        self.trainer_id = int(data.get("trainer_id") or self.trainer_id)  # (older saves: a new one, kept)
        self.catch_counts = data.get("catch_counts", {})

        self.poffins = list(data.get("poffins", []))
        self.notified_missions = data.get("notified_missions", [])
        self.feat_counts = {r: dict(c) for r, c in (data.get("feat_counts") or {}).items()}  # (older saves: from now on)
        # Older saves have no setting -> AUTO (follows region + badges)
        self.math_difficulty = data.get("math_difficulty", "AUTO")
        self.level_cap_mode = data.get("level_cap_mode", "STORY")
        self.prefs = dict(data.get("prefs", {}))
        self.math_stats = dict(self._blank_math_stats(), **data.get("math_stats", {}))
        self.last_center = data.get("last_center")
        self.autosave = data.get("autosave", True)
        self.exp_share = data.get("exp_share", True)
        self.game_speed = 2 if data.get("game_speed") == 2 else 1
        self.battle_style = "OVERWORLD" if data.get("battle_style") in ("OVERWORLD", "REALTIME") else "TRADITIONAL"
        self.tracked_mission = data.get("tracked_mission")
        self.repel_routes = data.get("repel_routes", 0)
        self.meal = data.get("meal") if isinstance(data.get("meal"), dict) else None
        self.selected_ball = data.get("selected_ball")

        self.region_stores = {}
        self.linked_regions = {str(r).upper() for r in data.get("linked_regions", [])}
        saved = data.get("region_stores")
        if not saved:
            # Saves from before regional storage: everything visited so far shares one storage.
            visited = {self.storage_region(r) for r in self.visited_regions()}
            if len(visited) > 1:
                self.linked_regions = visited
            key = self.store_key(self.get_current_region())
            saved = {key: {"team": data.get("player_team", []), "pc": data.get("pc_pokemon", []),
                           "bag": data.get("inventory", {})}}
        for key, st in saved.items():
            team = [self._load_pokemon(r, loader) for r in st.get("team", []) if r]
            pc_records = st.get("pc", [])
            pc = [None] * max(300, len(pc_records))  # keep anything stored past slot 300
            for i, r in enumerate(pc_records):
                if r:
                    pc[i] = self._load_pokemon(r, loader)
            self.region_stores[key] = {"team": team, "pc": pc, "bag": dict(st.get("bag", {}))}
            dc = st.get("daycare") or {}
            self.region_stores[key]["daycare"] = {
                "mons": [self._load_pokemon(r, loader) for r in dc.get("mons", []) if r],
                "steps": int(dc.get("steps", 0)), "egg": bool(dc.get("egg", False))}
            solo = st.get("daycare_solo") or {}   # (FireRed's Route 5 Day Care: one Pokemon, no Eggs - Jordan 12-13)
            self.region_stores[key]["daycare_solo"] = {
                "mons": [self._load_pokemon(r, loader) for r in solo.get("mons", []) if r], "steps": int(solo.get("steps", 0))}
        # Saves from before Poke Balls moved into the Bag: the one count goes to the Bag in use,
        # every other region's Bag gets the starting few.
        current = self.active_store
        for key, st in self.region_stores.items():
            if "POKE_BALLS" not in st["bag"]:
                st["bag"]["POKE_BALLS"] = (int(data.get("balls_left", 5)) if key == current
                                           else self.starting_balls(key))
        self._store()

        rid = data.get("rival_starter_id")
        if rid:
            self.rival_starter_raw = loader.fetch_specific(rid)

        urid = data.get("user_rival_starter_id")
        if urid:
            self.user_rival_starter_raw = loader.fetch_specific(urid)

        self.game.player_name = data.get("player_name", "TRAINER")
        self.game.rival_name = data.get("rival_name", "BLUE")
        self._migrate_hoenn_start()
        self._migrate_kanto_start()
        self._migrate_sinnoh_start()
        self._migrate_unova_hall_of_fame()
        self._migrate_paldea_hall_of_fame()
        self._migrate_tm_numbers()

    # TMs went to one list in every region on Scarlet/Violet's numbers (Jordan, 11-17). Older saves hold Sword/Shield's
    # TM00-TM99, the story's TM100-TM141 and Hoenn's HTM01...: each becomes the TM with its move, once (an old "TM100"
    # and today's TM100 are different moves, hence the flag), one of each in every Bag.
    # Then (v2, the same day) Legends: Z-A's own TMs moved after the older games' ones: a save made on the first list
    # holds its TM230-TM348 keys ("v1:TM230"... in assets/data/tm_legacy.json), converted by move, once.
    TM_NUMBERS_FLAG = "tm_numbers_sv"
    TM_NUMBERS_V2_FLAG = "tm_numbers_v2"

    def _migrate_tm_numbers(self):
        f = self.story_flags
        if (f.get(self.TM_NUMBERS_FLAG) and f.get(self.TM_NUMBERS_V2_FLAG)) or getattr(self, "game", None) is None:
            return
        from src.pokemon import tms
        first = not f.get(self.TM_NUMBERS_FLAG)  # (keys from before Scarlet/Violet's numbers: straight to today's)
        bags = [st["bag"] for st in self.region_stores.values()]
        bags += [led.get("items") or {} for led in (f.get("coop_ledgers") or {}).values() if isinstance(led, dict)]
        for bag in bags:
            if first:
                olds = [k for k in list(bag) if isinstance(k, str) and (k.startswith("HTM") or k.startswith("TM"))
                        and k[3 if k.startswith("HTM") else 2:].isdigit()]
            else:  # (the first list's TM230 on)
                olds = [k for k in list(bag) if tms.is_tm(k) and int(k[2:]) >= tms.V1_FIRST_CHANGED]
            moved = {}
            for old in olds:
                qty = bag.pop(old)
                new = tms.legacy_key(self.game, old if first else "v1:" + old)
                if new and qty:
                    moved[new] = 1
            bag.update(moved)  # (after: an old key can be another one's new key)
        for key, st in self.region_stores.items():
            st["bag"] = Bag(st["bag"])
        f[self.TM_NUMBERS_FLAG] = f[self.TM_NUMBERS_V2_FLAG] = True

    # The ORAS opening (Birch on Route 101, the rival on Route 103, the Pokedex) came after
    # saves that already have a Hoenn starter: those count it as done.
    HOENN_START_FLAGS = ("hoenn_birch_rescued", "hoenn_birch_thanked", "hoenn_rival_103", "received_pokedex_hoenn")

    def _migrate_hoenn_start(self):
        f = self.story_flags
        if f.get("received_starter_hoenn") and not f.get("hoenn_rescue_started"):
            for flag in self.HOENN_START_FLAGS:
                f[flag] = True
        if self.badges.get("HOENN"):  # past Petalburg: Wally has his Ralts (he waits at the Mauville Gym)
            f["helped_wally"] = True

    def snorlax_awake(self):
        """FRLG has two Snorlax (Route 12 and Route 16): True once both are out of the way."""
        f = self.story_flags
        return bool(f.get("KANTO_ROUTE_12_boss_defeated") and f.get("KANTO_ROUTE_16_boss_defeated"))

    def _migrate_kanto_start(self):
        """The FRLG opening (Oak's Parcel, then the Pokedex) and the Silph Scope from Giovanni came
        after saves that already have a Kanto partner: those count the opening as done, and keep
        a way to the Scope if the Rocket Hideout was cleared before it gave one."""
        f = self.story_flags
        if not f.get("kanto_parcel_era") and (f.get("received_starter_kanto") or f.get("unlocked_national_dex")):
            f["received_pokedex_kanto"] = True
        if f.get("CINNABAR_VOLCANO_boss_defeated"):  # Moltres moved from Cinnabar's volcano to Mt. Ember
            f["MT_EMBER_boss_defeated"] = True
        # Nugget Bridge is a story step (Jordan, 11-03): saves already over it (all seven bridge trainers
        # beaten, the old bridge cleared, or Bill visited) have it done.
        if not f.get("nugget_bridge_cleared") and (len(self.defeated_trainers.get("KANTO_ROUTE_24", set())) >= 7
                                                   or f.get("nugget_bridge_cleared_old") or f.get("visited_BILLS_HOUSE")):
            f["nugget_bridge_cleared"] = True
        if not f.get("nugget_bridge_moved"):  # Nugget Bridge moved from Route 25 to Route 24 (10-26)
            f["nugget_bridge_moved"] = True
            if len(self.defeated_trainers.get("KANTO_ROUTE_25", set())) >= 6:
                f["nugget_bridge_cleared_old"] = True
            self.defeated_trainers.pop("KANTO_ROUTE_25", None)
            if f.get("visited_BILLS_HOUSE"):  # already past the bridge: it stays crossed
                self.defeated_trainers["KANTO_ROUTE_24"] = set(range(7))
            else:
                self.defeated_trainers.pop("KANTO_ROUTE_24", None)
        if f.get("KANTO_ROUTE_11_boss_defeated") or f.get("caught_snorlax"):  # the old single Snorlax
            f["KANTO_ROUTE_12_boss_defeated"] = f["KANTO_ROUTE_16_boss_defeated"] = True
        if (f.get("game_corner_cleared") and not f.get("tower_ghost_defeated")
                and self.inventory.get("SILPH_SCOPE", 0) <= 0 and self.get_current_region() == "KANTO"):
            self.inventory["SILPH_SCOPE"] = 1
        # The Secret Key became the Mansion's basement item ball (FireRed; 11-16): in a save from before, the Burglar who
        # used to hand it over has been beaten. (Saves written since carry kanto_gifts_v2: see _serialize.)
        if not f.get("kanto_gifts_v2") and f.get("got_secret_key"):
            f["mansion_simon_beaten"] = True
        f["kanto_gifts_v2"] = True
        # FireRed's missing Gym trainers joined four Gyms' lists (11-17), and a Gym counts as won once its progress is
        # past its list: a Gym whose badge is already held stays won. The Fighting Dojo's master is a battle now: a save
        # that already has his prize has beaten him.
        try:
            prog = self.game.loader.area_data["STORY_PROGRESSION"]
        except (AttributeError, KeyError, TypeError):
            prog = {}
        for area, badge in (("VIRIDIAN_CITY", "EARTH"), ("VERMILLION_CITY", "THUNDER"), ("CELADON_CITY", "RAINBOW"), ("SAFFRON_CITY", "MARSH")):
            n = len(((prog.get(area) or {}).get("gym") or {}).get("trainers") or [])
            if n and badge in self.badges.get("KANTO", []) and 0 < f.get(f"gym_progress_{area}", 0) <= n:
                f[f"gym_progress_{area}"] = n + 1
        if f.get("dojo_gift_1"):
            f["dojo_master_beaten"] = True

    def _migrate_unova_hall_of_fame(self):
        """A Unova Champion saved before 11-30: Iris's win went straight to the Hall of Fame screen and home, never into the
        Hall room, so b2_hall_of_fame - the post-game's key (the homecoming and the National Pokedex, Iris's rematch,
        Undella's Hugh) - was never set. The Hall of Fame's own record says it happened: set it now."""
        f = self.story_flags
        if f.get("beat_unova_champion") and not f.get("b2_hall_of_fame") and any(
                isinstance(r, dict) and str(r.get("region", "")).upper() == "UNOVA" for r in f.get("hall_of_fame_records") or []):
            f["b2_hall_of_fame"] = True
            f.pop("hall_of_fame_due_UNOVA_POKEMON_LEAGUE", None)

    def _migrate_paldea_hall_of_fame(self):
        """A Paldea Champion saved before 12-12: Geeta put no team in the Hall of Fame. The team you have in Paldea goes in."""
        f = self.story_flags
        if (f.get("pd_champion") or f.get("beat_paldea_champion")) and not any(
                isinstance(r, dict) and str(r.get("region", "")).upper() == "PALDEA" for r in f.get("hall_of_fame_records") or []):
            team = [p for p in (self.region_stores.get(self.store_key("PALDEA")) or {}).get("team") or [] if p and not getattr(p, "is_egg", False)]
            if team:
                from src.states.hall_of_fame import record
                record(self.game, "PALDEA", team)

    def _migrate_sinnoh_start(self):
        """The BDSP opening (Lake Verity's briefcase and the Starly, then Rowan's Pokedex before any
        catching) came after saves that already have a Sinnoh partner: those count it as done."""
        f = self.story_flags
        if f.get("received_starter_sinnoh") and not f.get("sinnoh_starly_driven_off"):
            f["sinnoh_starly_driven_off"] = f["received_pokedex_sinnoh"] = True
        # The Sinjoh Ruins are one place now, as in HGSS (no Snowfields, Pathways or separate Mystri Stage).
        if self.current_area_key in ("SINJOH_SNOWFIELDS", "SINJOH_PATHWAYS", "MYSTRI_STAGE"):
            self.current_area_key = "SINJOH_CABIN"
        # Mt. Silver is one cave of eight floors now, as in HGSS (its side chamber, Moltres's chamber, mountainsides, floors and summit).
        if self.current_area_key in ("MT_SILVER_EXPERT", "MT_SILVER_MOLTRES", "MT_SILVER_LOWER", "MT_SILVER_2F", "MT_SILVER_UPPER",
                                     "MT_SILVER_3F", "MT_SILVER_SUMMIT"):
            self.current_area_key = "MT_SILVER"
        # Old areas nothing leads to any more (Jordan 11-16: deleted): Moomoo's drawn house and barn (the farm is Route 39's rooms),
        # and Hoenn's dropped Secret Islet / Meadow / Shore (back to the route their Soaring landing hangs off).
        # Platinum's Galactic Warehouse and HQ story (11-24) came after saves that already cleared them: those count its steps
        # as done (the Warehouse guards, Looker's Storage Key door, Cyrus and Saturn), and keep the Galactic Key the HQ's doors
        # ask for (in Sinnoh's Bag). Found by sinnoh_played's old-save check.
        if f.get("galactic_warehouse_cleared"):
            for _k in ("sinnoh_warehouse_guards_beaten", "sinnoh_dawn_warehouse_call"):
                f.setdefault(_k, True)
        if f.get("galactic_hq_cleared"):
            for _k in ("sinnoh_storage_door_open", "sinnoh_hq_cyrus_beaten", "sinnoh_hq_saturn_beaten"):
                f.setdefault(_k, True)
            _key = self.store_key("SINNOH")
            for _bag in ((self.region_stores.get(_key) or {}).get("bag"), self.inventory if _key == getattr(self, "active_store", None) else None):
                if isinstance(_bag, dict) and not _bag.get("GALACTIC_KEY"):
                    _bag["GALACTIC_KEY"] = 1
        _gone = {"MOOMOO_HOUSE": "JOHTO_ROUTE_39", "MOOMOO_BARN": "JOHTO_ROUTE_39", "HOENN_SECRET_ISLET": "HOENN_ROUTE_126",
                 "HOENN_SECRET_MEADOW": "HOENN_ROUTE_130", "HOENN_SECRET_SHORE": "HOENN_ROUTE_129"}
        if self.current_area_key in _gone:
            self.current_area_key = _gone[self.current_area_key]

    def get_gym_battle_background(self, area_id, trainer_index=0, is_leader=False):
        """
        Determines the correct battle background for a Gym or League battle.
        Handles both static strings (standard gyms) and lists (Elite 4).
        """
        area_data = self.game.loader.area_data.get("STORY_PROGRESSION", {}).get(area_id, {})
        backgrounds = area_data.get("backgrounds", {})
        # (11-23: the region's own game's Gym / League background first, if its index names one: src/world/battle_bg.py.
        #  A League's rooms are the ones listing a background per trainer; an Elite Four member goes by their place.)
        from src.world import battle_bg as _bbg
        from src.states.overworld.area_transition import is_league as _is_league   # (a League by its trainers - Elite Four or a
        _league = _is_league(area_data.get("gym"))                                  #  Champion - not by its pictures: a Gym town
                                                                                    #  listing several isn't one; Hoenn 11-24)
        _own = _bbg.pick(self.game, area_id, trainer=True, gym=True, leader=is_leader and not _league,
                         elite_index=(trainer_index if _league and not is_leader else None) if _league else None)
        if _own:
            return _own
        
        # ARCHITECT: Check both 'gym' and 'battle' keys for potential lists (used in Leagues)
        for key in ["gym", "battle"]:
            bg_config = backgrounds.get(key)
            if isinstance(bg_config, list):
                if is_leader:
                    return bg_config[-1] if bg_config else None
                else:
                    if 0 <= trainer_index < len(bg_config):
                        return bg_config[trainer_index]
                    else:
                        return bg_config[0]
            elif isinstance(bg_config, str) and key == "gym":
                return bg_config

        if "battle" in backgrounds:
            return backgrounds["battle"]

        return None

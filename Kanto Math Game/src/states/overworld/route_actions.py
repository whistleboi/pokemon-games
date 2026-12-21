"""The route screen's field actions: fishing, headbutt, diving, berries, Shadow Pokemon, and route NPCs."""

import pygame
import random
import os
import datetime
from src.utils import Utils
from src.world import seasons
from src.world import hoenn
from src.world import levels
from src.pokemon import evolution
from src.world import regional_forms
from src.pokemon import forms
from src.pokemon.data import Pokemon
from src.states.overworld.common import _resolve_lines, _run_story_event


class RouteActions:
    """Part of PlayState (route.py): its field actions."""

    def _next_shadow(self):
        """The next Shadow Pokemon in this area's shadow_pool that hasn't been snagged."""
        flags = self.game.story_manager.story_flags
        from src.world import miror_radar   # (one Miror B. has now - a missed one - isn't here any more)
        return next((s for s in self.area_data.get("shadow_pool", []) if not flags.get(s["flag"]) and not s.get("event_only")
                     and not miror_radar.is_with_him(self.game, s["flag"])), None)   # ("event_only": only its own battle has it -
                                                                                     #  Miror B.'s last Shadow Dragonite, 11-21)

    def action_snag_shadow(self, repeat=False):
        """Orre: a Cipher trainer sends out the next Shadow Pokemon; weaken it and snag it. With
        repeat (SNAG AGAIN, once an area is cleared; Jordan, 10-27, not in the games), a straggler
        brings back one of the area's Shadow Pokemon, so you can keep one Shadow and purify another."""
        if repeat:
            _fl = self.game.story_manager.story_flags   # (farming, Jordan 11-24: any Shadow of this place's list - an event_only one too,
            pool = [s for s in self.area_data.get("shadow_pool", []) if not s.get("event_only") or _fl.get(s["flag"])]   # once you've snagged it)
            if pool:
                s = random.choice(pool)
                self.action_challenge_boss({
                    "id": s["id"], "name": s["name"], "no_catch": False, "victory_flag": f"resnag_{s['flag']}",
                    "lines": [f"A Cipher straggler sends out another {s['name']}! A dark aura surrounds it...",
                              "Weaken it, then throw a ball. The Snag Machine will catch it!"],
                    "won": [f"The {s['name']} ran off... it will be back."], "rewards": {"balls": 3}})
                return
        shadow = self._next_shadow()
        if not shadow:
            self.is_progression_paused = True
            self.hide_menu_buttons()
            self.show_dialogue(["There are no more Shadow Pokemon here."], callback=self.show_progression_menu)
            return
        name = shadow["name"]
        left = sum(1 for s in self.area_data.get("shadow_pool", [])
                   if not self.game.story_manager.story_flags.get(s["flag"])) - 1
        self.action_challenge_boss({
            "id": shadow["id"], "name": name, "no_catch": False, "victory_flag": shadow["flag"],
            "lines": [f"{shadow.get('trainer') or 'A Cipher trainer'} sends out a {name}! A dark aura surrounds it...",
                      "Weaken it, then throw a ball. The Snag Machine will catch it!",
                      f"({left} more Shadow Pokemon here after this one.)" if left else "(It's the last one here!)"],
            "won": [f"The {name} ran off... it will be back."], "rewards": {"balls": 5}})

    PETAL_BERRIES = ("CHERI_BERRY", "CHESTO_BERRY", "PECHA_BERRY", "RAWST_BERRY", "ASPEAR_BERRY", "LEPPA_BERRY",
                     "ORAN_BERRY", "PERSIM_BERRY")

    def visit_pretty_petal(self):
        """Route 104's Pretty Petal flower shop (ORAS): the eldest sister tells you how Berries grow, the middle one
        gives you the Wailmer Pail, the youngest a Berry every day (one of eight)."""
        from src.world import berries
        self.is_progression_paused = True
        self.hide_menu_buttons()
        story = self.game.story_manager
        inv, flags = story.inventory, story.story_flags
        lines = ["Welcome to the Pretty Petal Flower Shop!"]
        if not flags.get("got_wailmer_pail"):
            flags["got_wailmer_pail"] = True
            inv["WAILMER_PAIL"] = 1
            lines += ["Eldest sister: Plant a Berry in soft soil and it grows into a tree, stage by stage.",
                      "Eldest sister: Pick the Berries once they're ripe, then plant another!",
                      "Middle sister: Take this! Water a growing plant once at each stage and it bears more Berries.",
                      f"{self.game.player_name} received the WAILMER PAIL!"]
        today = datetime.date.today().isoformat()
        if flags.get("pretty_petal_berry_day") != today:
            flags["pretty_petal_berry_day"] = today
            b = random.choice(self.PETAL_BERRIES)
            inv[b] = inv.get(b, 0) + 1
            lines += ["Youngest sister: Here's today's Berry for you!", f"{self.game.player_name} received {berries.a(berries.name(b)).upper()}!"]
        else:
            lines.append("Youngest sister: I'll have another Berry for you tomorrow!")
        self.show_dialogue(lines, callback=self.show_progression_menu)

    def visit_berry_boy(self):
        """Route 114's rich boy outside Lanette's house (ORAS "A Berry A Day"): one of five Berries, once a day."""
        from src.world import berries
        self.is_progression_paused = True
        self.hide_menu_buttons()
        story = self.game.story_manager
        today = datetime.date.today().isoformat()
        if story.story_flags.get("route114_berry_day") == today:
            lines = ["Berry boy: That's today's Berry! Come back tomorrow for another."]
        else:
            story.story_flags["route114_berry_day"] = today
            b = random.choice(("RAZZ_BERRY", "BLUK_BERRY", "NANAB_BERRY", "WEPEAR_BERRY", "PINAP_BERRY"))
            story.inventory[b] = story.inventory.get(b, 0) + 1
            lines = ["Berry boy: I love Berries, so I collect them! Here, have one.",
                     f"{self.game.player_name} received {berries.a(berries.name(b)).upper()}!"]
        self.show_dialogue(lines, callback=self.show_progression_menu)

    def action_pick_berries(self):
        """Berry trees: once a day per route, pick a few of the berries that grow here."""
        from src.pokemon.poffin import berry_name
        self.is_progression_paused = True
        self.hide_menu_buttons()
        story = self.game.story_manager
        trees = self.area_data.get("berry_trees", [])
        flag = f"berries_picked_{story.current_area_key}"
        today = datetime.date.today().isoformat()
        if not trees:
            lines = ["There are no berry trees here."]
        elif story.story_flags.get(flag) == today:
            lines = ["The berry trees have already been picked today.", "Come back tomorrow!"]
        else:
            story.story_flags[flag] = today
            bonus, season_lines = seasons.berry_bonus(self.game, story.current_area_key)
            picked = {}
            for _ in range(max(1, random.randint(2, 4) + bonus)):
                berry = random.choice(trees)
                picked[berry] = picked.get(berry, 0) + 1
            for berry, n in picked.items():
                story.inventory[berry] = story.inventory.get(berry, 0) + n
            from src.world import feats as _feats
            _feats.note(story, "berry_picks", sum(picked.values()))   # (a Feat: Berries picked from trees; Sinnoh)
            lines = ["You checked the berry trees..."] + season_lines + [
                f"You picked {n} {berry_name(b)}{'s' if n > 1 else ''}!" for b, n in picked.items()]
            lines.append("They went into your BERRY POUCH.")
        self.show_dialogue(lines, callback=self.show_progression_menu)

    def _gift_pokemon(self, pid, lines):
        """Add a gift Pokemon to the party (or the PC when the party is full)."""
        story = self.game.story_manager
        pokemon = Pokemon(self.game.loader.fetch_specific(pid), self.game.assets, size_mult=2.5).max_ivs()
        pokemon.caught_region = story.get_current_region()
        pokemon.caught_area = story.current_area_key   # (Hisui 12-02: where it was caught)
        pokemon.size = __import__("src.pokemon.data", fromlist=["roll_size"]).roll_size()   # (its size, kept from now)
        if len(story.player_team) < 6:
            story.player_team.append(pokemon)
            lines.append(f"{pokemon.name} joined your team!")
        else:
            slot = next((i for i, p in enumerate(story.pc_pokemon) if p is None), None)
            if slot is None:
                story.pc_pokemon.append(pokemon)
            else:
                story.pc_pokemon[slot] = pokemon
            lines.append(f"{pokemon.name} was sent to the PC.")
        self.game.data.mark_seen(pokemon.id)
        self.game.data.add_pokemon(pokemon)

    def _give_item(self, item, lines, qty=1):
        inv = self.game.story_manager.inventory
        inv[item] = inv.get(item, 0) + qty
        lines.append(f"{self.game.player_name} received the {forms.item_label(item).upper()}!")

    def hoenn_event(self, event):
        """Omega Ruby / Alpha Sapphire story beats that happen on routes."""
        self.is_progression_paused = True
        self.hide_menu_buttons()
        story = self.game.story_manager
        flags = story.story_flags
        v = hoenn.info(story) or hoenn.VERSIONS["OMEGA_RUBY"]
        lines = []
        if event == "elders":
            lines += [f"Old man: {v['team']} took the {v['orb']}! Without it, {v['legend']} could run wild...",
                      f"Old woman: Please, take the {v['other_orb']}. Keep it safe from them.",
                      f"Someday the two orbs must be reunited."]
            self._give_item(v["other_orb_item"], lines)
            lines.append("Old man: And this emblem fell from one of their uniforms. It may open a way they keep hidden.")
            self._give_item("MAGMA_EMBLEM", lines)
            flags["got_mt_pyre_orb"] = True
        elif event == "awakening":
            lines += [f"{v['leader']} held up the {v['orb']}. It began to shine...",
                      f"{v['legend']} awoke and underwent Primal Reversion!",
                      f"Primal {v['legend']} burst out of the cavern and flew toward Sootopolis City!",
                      ("The sunlight is extremely harsh all over Hoenn..." if v["crisis_weather"] == "SUN"
                       else "A heavy rain is pouring down all over Hoenn..."),
                      f"Steven: The Cave of Origin! We have to stop {v['legend']}!"]
            flags["seafloor_awakening_seen"] = True   # (as the floor's own scene sets it: the Orb's spot is done - 11-24)
        elif event == "leader_orb":
            lines += [f"{v['leader']}: I was wrong. Primal {v['legend']}'s power was never ours to control.",
                      f"Take the {v['orb']}. You've earned it far more than I have."]
            self._give_item(v["orb_item"], lines)
            lines.append(f"Hold it while {v['legend']} is in your party and it will Primal Revert in battle!")
            flags["got_stolen_orb"] = True
        elif event == "southern_island":
            lines += ["Steven: There you are! Come with me to Southern Island.",
                      f"On Southern Island, {v['eon']} was waiting for you...",
                      f"{v['eon']} wants to come with you!"]
            self._gift_pokemon(v["eon_id"], lines)
            self._give_item(v["eon_stone"], lines)
            lines.append("Steven: And you'll need this to bring out its true power.")
            self._give_item("MEGA_BRACELET", lines)
            lines += ["Steven: With the Mega Bracelet, a Pokemon can Mega Evolve when its Mega Stone is in your Bag!",
                      "Press MEGA in battle - once per battle."]   # (our Mega Evolution reads the Bag, not a held item: forms.player_form, 11-24)
            # (the Eon Flute comes later: Steven, in Sootopolis after the Cave of Origin - ORAS's timing, Jordan 11-23 Hoenn H5)
            flags["got_mega_bracelet"] = True
        elif event == "starter_stone":
            stone = hoenn.starter_stone(self.game)
            lines += ["Steven: Something invisible is blocking the way on this bridge... and at the Fortree Gym too.",
                      "Steven: This Devon Scope shows hidden Pokemon. Take it!"]
            self._give_item("DEVON_SCOPE", lines)
            lines += ["Steven: You and your partner have come so far together.",
                      "This Mega Stone belongs with your starter."]
            self._give_item(stone, lines)
            flags["got_starter_mega_stone"] = True
        elif event == "stone_shop":
            from src.states.systems import PokeMartState
            self.game.change_state(PokeMartState(self.game, self, stock=hoenn.shop_stones(self.game)))
            return
        self.show_dialogue(lines or ["..."], callback=self.show_progression_menu)

    def visit_weather_director(self):
        """Once the Cave of Origin is cleared (Primal Groudon or Kyogre calmed: seasons.DIAL_UNLOCK_FLAG), the Weather Institute hands over the Weather Dial."""
        self.is_progression_paused = True
        self.hide_menu_buttons()
        story = self.game.story_manager
        if not story.story_flags.get(seasons.DIAL_UNLOCK_FLAG):
            lines = ["DIRECTOR: The skies are still too wild to study.", "Come back once they have been calmed."]
        elif story.inventory.get(seasons.WEATHER_DIAL, 0) <= 0:
            story.inventory[seasons.WEATHER_DIAL] = 1
            for rock in seasons.ROCK_WEATHER:
                story.inventory[rock] = story.inventory.get(rock, 0) + 1
            story.story_flags["got_weather_dial"] = True
            lines = ["DIRECTOR: You calmed the super-ancient Pokemon and saved Hoenn's skies!",
                     "Our research has made this possible: the WEATHER DIAL.",
                     f"{self.game.player_name} received the WEATHER DIAL!",
                     "Set a weather rock in it on any outdoor route in a region with weather.",
                     "The rock is used up, and the weather you choose lasts until midnight.",
                     "Clearing the skies is free. Here's one of each rock to get you started!",
                     "Received a DAMP, HEAT, SMOOTH and ICY ROCK!",
                     "Nobody can change the seasons, though. Not even Groudon or Kyogre!"]
        else:
            lines = ["DIRECTOR: How is the WEATHER DIAL working out?",
                     "Weather rocks are sold in marts wherever that weather happens."]
        self.show_dialogue(lines, callback=self.show_progression_menu)

    def open_camp(self):
        from src.states.camp import CampState
        self.is_progression_paused = True
        self.hide_menu_buttons()
        if str(self.game.story_manager.get_current_region()).upper() == "GALAR":   # (Galar G15: Sword / Shield's curry)
            from src.states.galar_camp import GalarCampState
            CampState = GalarCampState   # noqa: N806
        self.game.change_state(CampState(self.game, self))

    def action_heal(self, item):
        """Someone who heals your team where you stand: a Pokemon Center's nurse on a route, a camp, a Breeder with words of
        their own ("lines"). As the towns' nurse (WalkTownState._heal_here)."""
        from src.states.overworld.area_transition import heal_team
        from src.world import feats
        story = self.game.story_manager
        self.is_progression_paused = True
        self.hide_menu_buttons()
        heal_team(self.game)
        feats.note(story, "heals")
        if story.area_has_center(story.current_area_key):   # (a whiteout goes only where a Center is known to be)
            story.last_center = story.current_area_key
        if hasattr(self.game, "music"):
            self.game.music.jingle("pokemon_healed")
        name = str(item.get("text") or "").strip()
        if item.get("lines"):
            lines = list(item["lines"])
        elif "center" in name.lower() or name.lower() == "nurse":
            from src.pokemon import pokerus
            lines = ["Welcome to the Pokémon Center!", "We've restored your team to full health."] + pokerus.nurse_lines(story)
        else:
            lines = ["Your team had a good rest. Everyone is back to full health!"]
        self.show_dialogue(lines, callback=self.show_progression_menu)

    def action_rest_in_cabin(self):
        """REST IN CABIN on a long ride: the whole team is healed, like a Pokemon Center."""
        from src.states.overworld.area_transition import CABIN_REST_LINES, heal_team
        self.is_progression_paused = True
        self.hide_menu_buttons()
        heal_team(self.game)
        self.show_dialogue(list(CABIN_REST_LINES), callback=self.show_progression_menu)

    def story_event(self, key):
        self.is_progression_paused = True
        self.hide_menu_buttons()
        _run_story_event(self, key, lambda c: self._check_route_condition(c, False),
                         lambda lines: self.show_dialogue(lines, callback=self.show_progression_menu))

    def _route_npc_text(self, key, flag=None):
        """Talk to someone here; the option's victory_flag (if any) is set once they're done."""
        self.is_progression_paused = True
        self.hide_menu_buttons()

        def done():
            if flag:
                self.game.story_manager.story_flags[flag] = True
            self.show_progression_menu()

        self.show_dialogue(_resolve_lines(self.game, key), callback=done)

    def visit_director_radio(self):
        self.is_progression_paused = True
        self.hide_menu_buttons()
        inv = self.game.story_manager.inventory
        if inv.get("SILVER_WING", 0) > 0:
            lines = self.game.assets.get_text("director_radio_already", default=["Thank you!"])
        else:
            lines = self.game.assets.get_text("director_radio_intro")
            inv["SILVER_WING"] = 1
            if self.game.assets.heal_sfx: self.game.assets.heal_sfx.play()
        if inv.get("CLEAR_BELL", 0) <= 0:   # (Crystal's Clear Bell, 12-13: the Bell Tower's Suicune comes to its ring)
            inv["CLEAR_BELL"] = 1
            lines = list(lines) + ["Director: And this, too. It's the Clear Bell, an old treasure of the station.",
                                   "Director: They say its ring carries to the Bell Tower... and that Suicune answers it."]
        path = os.path.join(self.game.assets.sprites_dir, "png", "director.png")
        if os.path.exists(path):
            img = pygame.image.load(path).convert_alpha()
            h = int(self.game.height * 0.6); w = int(img.get_width() * (h / img.get_height()))
            self.npc_sprite = pygame.transform.scale(img, (w, h))
        self.show_dialogue(lines, callback=self._end_npc_interaction_playstate)

    def visit_sage_li(self):
        self.is_progression_paused = True
        self.hide_menu_buttons()
        inv = self.game.story_manager.inventory
        # (Jordan 11-15: the Rainbow Wing for anyone who's beaten the sages - since 11-22 the Wise Trio, on Bellchime Trail; no need to have caught the three beasts)
        if inv.get("RAINBOW_WING", 0) > 0:
            lines = ["Sage Li: Seek the summit, chosen one."]
        else:
            lines = ["Sage Li: You have shown us your strength, and your bond with your Pokemon.",
                     "Sage Li: Take this Rainbow Wing. Ho-Oh waits at the top of the Bell Tower for the one who holds it."]
            inv["RAINBOW_WING"] = 1
            self.game.story_manager.story_flags["got_rainbow_wing"] = True   # (the Journal's Wise Trio entry: its last step)
            if self.game.assets.heal_sfx: self.game.assets.heal_sfx.play()

        path = os.path.join(self.game.assets.sprites_dir, "png", "elder.png")
        if not os.path.exists(path): path = os.path.join(self.game.assets.sprites_dir, "png", "oldman.png")
        if os.path.exists(path):
            img = pygame.image.load(path).convert_alpha()
            h = int(self.game.height * 0.6); w = int(img.get_width() * (h / img.get_height()))
            self.npc_sprite = pygame.transform.scale(img, (w, h))
        self.show_dialogue(lines, callback=self._end_npc_interaction_playstate)

    def _end_npc_interaction_playstate(self):
        self.npc_sprite = None
        self.dialogue_box.visible = False
        self.show_progression_menu()

    def action_search_pokemon(self):
        self.is_progression_paused = False
        self.hide_menu_buttons()
        self.input_delay = 30
        self.pending_wild_encounters = 3
        self.trigger_wild_encounter()

    def action_headbutt(self, pool=None, levels=None, line=None):
        """A Pokemon out of a tree: the area's Headbutt table, or pool's ({species: weight}: a honey tree's, Sinnoh 12-13,
        at levels (lo, hi))."""
        self.is_progression_paused = False
        self.hide_menu_buttons()

        self.rounds_completed += 1
        if pool:
            return self._tree_battle(dict(pool), levels)

        pool_name = self.area_data.get("tree_pool")
        if isinstance(pool_name, list):
            pool_name = random.choice(pool_name)

        tree_pool_pct = self.game.loader.area_data.get(pool_name, {})

        if not tree_pool_pct:
            tree_pool_pct = self.game.loader.area_data.get("KANTO_ROUTE_TREE_PERCENTAGES", {})

        if not tree_pool_pct:
            self.show_dialogue(["No Pokémon found in this tree."])
            self.show_progression_menu()
            return

        tree_pool_pct = seasons.adjust_pool(self.game, regional_forms.extend_pool(self.game, tree_pool_pct),
                                            self.game.story_manager.current_area_key)
        return self._tree_battle(tree_pool_pct)

    def _tree_battle(self, tree_pool_pct, band=None):
        p_id_str = __import__("src.pokemon.field_abilities", fromlist=["pick"]).pick(self.game, tree_pool_pct)
        raw = self.game.loader.fetch_specific(int(p_id_str))
        pokemon = Pokemon(raw, self.game.assets, size_mult=3.125)
        levels.set_wild(self.game, pokemon, self.game.story_manager.current_area_key)
        if band:   # (a honey tree's own levels)
            pokemon.level = random.randint(*band)
            pokemon.current_hp = pokemon.get_max_hp()
        if not band:   # (a honey tree's Pokemon isn't a Headbutt find)
            from src.world import feats as _feats
            _feats.note(self.game.story_manager, "finds")   # (a Feat: Pokemon found by Headbutt / Rock Smash)
            _feats.note(self.game.story_manager, "headbutt")   # (Johto counts its Headbutt trees on their own)

        from src.states.battle import WildBattleState
        battle_state = WildBattleState(
            self.game, pokemon, self.game.story_manager.current_area_key
        )
        battle_state.play_state_data = {
            "balls_left": self.balls_left,
            "current_streak": self.current_streak,
            "rounds_completed": self.rounds_completed,
            "pending_wild_encounters": 0,
            "initial_round_active": False
        }
        self.game.change_state(battle_state)

    def action_dive(self):
        self.is_progression_paused = False
        self.hide_menu_buttons()
        self.rounds_completed += 1

        dive_pool = self.game.loader.area_data.get("HOENN_UNDERWATER_POOL_PERCENTAGES", {})
        if not dive_pool:
            self.show_dialogue(["The water is too shallow to dive here."], callback=self.show_progression_menu)
            return

        dive_pool = seasons.adjust_pool(self.game, regional_forms.extend_pool(self.game, dive_pool),
                                        self.game.story_manager.current_area_key)
        p_id_str = __import__("src.pokemon.field_abilities", fromlist=["pick"]).pick(self.game, dive_pool)
        raw = self.game.loader.fetch_specific(int(p_id_str))
        pokemon = Pokemon(raw, self.game.assets, size_mult=3.125)
        levels.set_wild(self.game, pokemon, self.game.story_manager.current_area_key)

        from src.states.battle import WildBattleState
        battle_state = WildBattleState(
            self.game,
            pokemon,
            self.game.story_manager.current_area_key,
            background_image="battle_ocean1.png" # ARCHITECT: Use ocean bg as placeholder for underwater
        )
        battle_state.play_state_data = {
            "balls_left": self.balls_left,
            "current_streak": self.current_streak,
            "rounds_completed": self.rounds_completed,
            "pending_wild_encounters": 0,
            "initial_round_active": False
        }
        self.show_dialogue(["Diving deep into the blue..."], callback=lambda: self.game.change_state(battle_state))

    @staticmethod
    def fishable(game, area_key, area):
        """Can you fish here (11-19): the area says so ("can_fish"), or it has its own rod table from its game
        (<AREA>_<ROD>_PERCENTAGES) - most walked routes never got the old menu's FISH button, so their fish were lost."""
        if (area or {}).get("can_fish"):
            return True
        data = game.loader.area_data
        return any(f"{area_key}_{r}_PERCENTAGES" in data for r in ("OLD_ROD", "GOOD_ROD", "SUPER_ROD"))

    def _fishing_pool(self, rod):
        """This area's own rod pool where the games have one (e.g. KANTO_ROUTE_21_SUPER_ROD_PERCENTAGES,
        from Serebii PokeEarth), else the region's (UNOVA_SUPER_ROD_POOL_PERCENTAGES), else its weaker
        rods' pools, else the Kanto pools that every region used to share."""
        data = self.game.loader.area_data
        region = self.game.story_manager.get_current_region()
        area = self.game.story_manager.current_area_key
        rods = ["SUPER_ROD", "GOOD_ROD", "OLD_ROD"]
        tried = rods[rods.index(rod):]
        from src.world import version_pools as _vp   # (the save's version's own pools: Galar's Sword / Shield, 12-06)
        _ad = (data.get("STORY_PROGRESSION", {}) or {}).get(area) or {}
        if area == "JOHTO_SAFARI_ZONE":   # (each Safari area's own rods, its objects in: src/world/johto_safari.py, 12-14)
            _js = __import__("src.world.johto_safari", fromlist=["pool"]).pool(self.game, rod)
            if _js:
                return _js
        for key in ([f"{area}_{r}_PERCENTAGES" for r in tried] + [f"{region}_{r}_POOL_PERCENTAGES" for r in tried]
                    + [f"{rod}_POOL_PERCENTAGES"]):
            key = _vp.pool_name(self.game.story_manager, _ad, key)
            if data.get(key):
                from src.world import swarms as _swarms   # (a swarm on the line: Violet's Whiscash, SoulSilver; 11-19)
                return _swarms.adjust(self.game, data[key], area, rod.lower())
        return {}

    def _feebas_bite(self, area):
        """Emerald's Feebas tiles (12-13): on a route with "feebas_tiles" ({"one_in": n, "chance": %}) about one water tile
        in n is a Feebas tile, picked by your Trainer ID; casting into one, any rod, Feebas bites `chance`% of the time.
        Feebas lives nowhere else (out of every rod table). The route map leaves the water you cast into in
        game.fish_spot = (area_key, floor index, (x, y))."""
        rule = (area or {}).get("feebas_tiles")
        story = self.game.story_manager
        spot = getattr(self.game, "fish_spot", None)
        if not rule or not spot or spot[0] != story.current_area_key:
            return None
        import zlib
        x, y = spot[2]
        if zlib.crc32(f"{story.trainer_id}:{spot[1]}:{x}:{y}".encode()) % int(rule.get("one_in", 70)):
            return None
        if random.random() * 100 >= rule.get("chance", 50):
            return None
        pokemon = Pokemon(self.game.loader.fetch_specific(349), self.game.assets, size_mult=3.125)
        levels.set_wild(self.game, pokemon, story.current_area_key)
        pokemon.level = levels.wild_level(self.game, story.current_area_key)
        pokemon.current_hp = pokemon.get_max_hp()
        return pokemon

    def _fish_bite(self):
        """What bites here on your best rod: a wild Pokemon at its level, or None (nothing lives in this water).
        Shared by the routes and the walked towns (fishing from a town's shore, 11-17)."""
        from src.world import wild_tables as _wt   # (the place's own game's fishing slots: B2W2 has one rod, the Super Rod;
        _area = (self.game.loader.area_data.get("STORY_PROGRESSION", {}) or {}).get(self.game.story_manager.current_area_key) or {}
        _kind = "fish_ripple" if getattr(self, "_fish_ripple", False) and _wt.has(_area, "fish_ripple") else "fish"   # (rippling water)
        _feebas = RouteActions._feebas_bite(self, _area)   # (as a plain function: the walked towns call _fish_bite with their own self)
        if _feebas is not None:
            return _feebas
        from src.pokemon import field_abilities as _fab   # (a cast can come up empty: 25 / 50 / 75 in 100 by rod, doubled by
        if not _fab.bites(self.game):                    #  the lead's Suction Cups / Sticky Hold - HGSS, 12-13)
            return None
        if _wt.has(_area, _kind):   #  its own levels, whatever rod you hold; 11-20)
            pid, lv = _wt.pick(_area, _kind)
            pokemon = Pokemon(self.game.loader.fetch_specific(pid), self.game.assets, size_mult=3.125)
            pokemon.level = lv
            pokemon.current_hp = pokemon.get_max_hp()
            __import__("src.world.funfest", fromlist=["meet"]).meet(self.game, "fish")   # (the Fishing Competition, 12-13)
            return pokemon
        inv = self.game.story_manager.inventory
        rod = next((r for r in ("SUPER_ROD", "GOOD_ROD") if inv.get(r, 0) > 0), "OLD_ROD")
        from src.world import feebas as _feebas   # (Feebas's four tiles a day: Mt. Coronet's lake, Sinnoh 12-13)
        _fb = _feebas.bite(self, rod)
        if _fb:
            pokemon = Pokemon(self.game.loader.fetch_specific(_fb[0]), self.game.assets, size_mult=3.125)
            pokemon.level = _fb[1]
            pokemon.current_hp = pokemon.get_max_hp()
            return pokemon
        fishing_pool_pct = self._fishing_pool(rod)
        if not fishing_pool_pct:
            return None
        fishing_pool_pct = seasons.adjust_pool(self.game, regional_forms.extend_pool(self.game, fishing_pool_pct),
                                               self.game.story_manager.current_area_key)
        p_id_str = __import__("src.pokemon.field_abilities", fromlist=["pick"]).pick(self.game, fishing_pool_pct)
        # Better rods reach bigger fish (Old Lv 5+, Good 10+, Super 15+), and nothing bites
        # below the level it evolves at.
        area_key = self.game.story_manager.current_area_key
        level = max(levels.wild_level(self.game, area_key), {"OLD_ROD": 5, "GOOD_ROD": 10, "SUPER_ROD": 15}[rod])
        _rod_kind = rod.split("_")[0].lower()   # ("old" / "good" / "super")
        own = levels.slot_level(self.game, area_key, int(p_id_str), _rod_kind)   # (the place's own game's level for that rod's slot:
        if own:                                                                  #  FireRed's, Jordan 12-13)
            level = own
        pid = int(p_id_str) if own else evolution.suited_to_level(self.game, int(p_id_str), level)
        raw = self.game.loader.fetch_specific(pid)
        pokemon = Pokemon(raw, self.game.assets, size_mult=3.125)
        levels.set_wild(self.game, pokemon, area_key, kind=_rod_kind)
        if not levels.is_legendary(pokemon.id):
            pokemon.level = level
            pokemon.current_hp = pokemon.get_max_hp()
        __import__("src.world.funfest", fromlist=["meet"]).meet(self.game, "fish")   # (the Fishing Competition, 12-13)
        return pokemon

    def action_fish(self):
        self.is_progression_paused = False
        self.hide_menu_buttons()

        self.rounds_completed += 1

        pokemon = self._fish_bite()
        if pokemon is not None:
            pokemon._hooked = True   # (on a rod: Galar's Fishing Mark, src/world/galar_marks.py)
        if pokemon is None:
            self.show_dialogue(["Not even a nibble..."])
            self.show_progression_menu()
            return

        self.show_dialogue(["Oh! A bite!"], callback=None)
        from src.world import feats as _feats
        _feats.note(self.game.story_manager, "fish")   # (a Feat: Pokemon fished up)

        bg_file = random.choice(["battle_ocean1.png", "battle_ocean2.png", "battle_ocean3.png"])

        from src.states.battle import WildBattleState
        battle_state = WildBattleState(
            self.game,
            pokemon,
            self.game.story_manager.current_area_key,
            background_image=bg_file
        )
        battle_state.fished = True   # (hooked: the battle intros count it as on the water, src/vfx/canon_intros.py)
        battle_state.play_state_data = {
            "balls_left": self.balls_left,
            "current_streak": self.current_streak,
            "rounds_completed": self.rounds_completed,
            "pending_wild_encounters": 0,
            "initial_round_active": False
        }
        self.game.change_state(battle_state)

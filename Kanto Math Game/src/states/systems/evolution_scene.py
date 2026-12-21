"""The evolution (and Egg hatching) scene. Since UI polish 12 (Jordan 12-20) it plays in 3D where you stand, or in a place that suits
the Pokemon: src/ui/change_show.py draws it, this keeps what happens."""

import pygame
from src.states.base import GameState
from src.ui import change_show, rpg
from src.pokemon.data import Pokemon


# [REF-0041: Evolution Logic]
class EvolutionState(GameState):
    LONG = {"START": 60, "GROW": 80, "FLASH": 14, "REVEAL": 50, "END": 180}   # (frames)

    def __init__(
        self, game, pokemon_to_evolve, evolution_id, team_index, next_form="normal", context="party", return_state=None, consume_catch_count=False,
        choices=None
    ):
        """choices: evolution entries ("SOLGALEO", "LUNALA") when more than one is ready; the player
        picks one on this screen (Jordan: Cosmoem)."""
        super().__init__(game)
        self.consume_catch_count = consume_catch_count
        self.pokemon = pokemon_to_evolve
        self.evolution_id = evolution_id
        self.team_index = team_index
        self.return_state = return_state
        self.context = context
        self.next_form = next_form
        self.phase = "DECISION"
        self.on_line_finish = {}
        self.options_buttons = {}

        self.timer = 0
        self.evolved_pokemon_obj = None
        self.original_name = pokemon_to_evolve.name
        self.is_hatching = (self.original_name == "Mystery Egg") or getattr(pokemon_to_evolve, "is_egg", False)
        if getattr(pokemon_to_evolve, "is_egg", False):  # a Day Care Egg hatching (no YES / NO)
            self.original_name = "Egg"
            self.phase = "START"
            self.timer = 60

        types = [str(t).upper() for t in (getattr(pokemon_to_evolve, "types", None) or [])]
        self.show = change_show.ChangeShow(game, pokemon_to_evolve.image, (255, 226, 150) if self.is_hatching or not types else rpg.type_color(types[0]),
                                           ["FAIRY"] if self.is_hatching else types, hatching=self.is_hatching)
        box = pygame.Rect(24, game.height - 160, game.width - 48, 136)
        btn_w, btn_h = 170, 62
        font = game.assets.fonts["button"]
        self.btn_yes = rpg.RpgButton((box.right - 2 * btn_w - 50, box.centery - btn_h // 2, btn_w, btn_h), "YES", font, self.evolve_yes,
                                     accent=(90, 190, 110), visible=False)
        self.btn_no = rpg.RpgButton((box.right - btn_w - 32, box.centery - btn_h // 2, btn_w, btn_h), "NO", font, self.evolve_no,
                                    accent=(190, 80, 70), visible=False)
        # Branch choice: one button per evolution in place of YES, in a column (two when there are many) down the right side.
        many = len(choices or []) > 6
        self.choice_buttons = []
        for k, entry in enumerate(choices or []):
            base, form = (entry.rsplit("_", 1) + ["normal"])[:2] if "_" in entry else (entry, "normal")
            pid = game.name_to_id.get(base.upper())
            if not pid:
                continue
            label = base.replace("-", " ").upper() + ("" if form == "normal" else f" ({form.title()})")
            row, col = (k // 2, k % 2) if many else (k, 0)
            self.choice_buttons.append(rpg.RpgButton(
                (game.width - (560 if many else 300) + col * 270, 40 + row * 68, 258, 58), label, font,
                lambda p=pid, f=form.lower(): self.choose(p, f), accent=self.show.color, visible=False))
        if len(self.choice_buttons) < 2:
            self.choice_buttons = []

    def choose(self, pid, form):
        self.evolution_id, self.next_form = pid, form
        for btn in self.choice_buttons:
            btn.set_visibility(False)
        self.evolve_yes()

    def evolve_yes(self):
        from src.pokemon.evolution import evolution_options
        for _name, pid, rule in evolution_options(self.game, self.pokemon):   # (Gimmighoul's 999 coins are spent; F9 12-12)
            if rule.get("material") and pid == self.evolution_id:
                from src.world.paldea_lp import add_material
                add_material(self.game.story_manager, rule["material"][0], -rule["material"][1])
        self.phase = "START"
        self.btn_yes.set_visibility(False)
        self.btn_no.set_visibility(False)
        self.timer = 60
        if self.pokemon.cry:
            self.pokemon.cry.play()

    def evolve_no(self):
        self.pokemon.evo_due = False  # asked again at its next level-up
        # Not again this round, or declining would just bring the same question back.
        self.game.evo_declined = getattr(self.game, "evo_declined", set()) | {id(self.pokemon)}
        self._return()

    def start(self):
        self.game.ui_manager.add_element(self.btn_yes)
        self.game.ui_manager.add_element(self.btn_no)
        for btn in self.choice_buttons:
            self.game.ui_manager.add_element(btn)
        if self.phase == "DECISION":
            self.btn_yes.set_visibility(not self.choice_buttons)
            self.btn_no.set_visibility(True)
            for btn in self.choice_buttons:
                btn.set_visibility(True)

    def handle_events(self, events):
        """Once it's over, a tap goes on."""
        if self.phase == "END" and self.timer < self.LONG["END"] - 40 and any(
                e.type in (pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN) for e in events):
            self.timer = 0

    def update(self):
        ready = self.show.update()
        if self.phase == "DECISION" or not ready:
            return

        self.timer -= 1

        if self.phase == "START" and self.timer <= 0:
            self.phase = "GROW"
            self.timer = self.LONG["GROW"]
            self._build_evolved()   # (its shape shows in the light already)

        elif self.phase == "GROW":
            if self.timer <= 0:
                self.phase = "FLASH"
                self.timer = self.LONG["FLASH"]

        elif self.phase == "FLASH":
            if self.timer <= 0:
                self.phase = "REVEAL"
                self.timer = self.LONG["REVEAL"]
                if self.evolved_pokemon_obj and self.evolved_pokemon_obj.cry:
                    self.evolved_pokemon_obj.cry.play()

        elif self.phase == "REVEAL":
            if self.timer <= 0:
                self.phase = "END"
                self.timer = 180  # (long enough to read it, over the fanfare)
                # The congratulations fanfare (Jordan, 11-02: "no song"; it's cued by text box lines,
                # and this screen draws its own).
                music = getattr(self.game, "music", None)
                if music is not None:
                    music.jingle("congrats_evolve")
                if self.evolved_pokemon_obj:
                    if not self.is_hatching:
                        from src.world import feats as _feats
                        _feats.note(self.game.story_manager, "evolved")   # (a Feat: Pokemon evolved)
                    if self.context == "pc":
                        self.game.story_manager.pc_pokemon[self.team_index] = self.evolved_pokemon_obj
                    else:
                        self.game.story_manager.player_team[self.team_index] = self.evolved_pokemon_obj

                    # Damage carries over (a fainted Pokemon stays fainted), like the games.
                    old_max = self.pokemon.get_max_hp()
                    new_max = self.evolved_pokemon_obj.get_max_hp()
                    old_hp = self.pokemon.current_hp
                    self.evolved_pokemon_obj.current_hp = (
                        0 if old_hp <= 0 else max(1, min(new_max, old_hp + new_max - old_max)))
                    if getattr(self.pokemon, "is_egg", False):  # hatched: full of energy, and fond of you
                        self.evolved_pokemon_obj.current_hp = new_max
                        self.evolved_pokemon_obj.friendship = 3
                        self.evolved_pokemon_obj.caught_level = 1
                        from src.world import odd_egg as _odd   # (the Odd Egg: the next one is ready tomorrow)
                        _odd.hatched(self.game.story_manager, self.evolved_pokemon_obj.id)
                        from src.world import shadow as _sh   # (Orre, Jordan 11-24 Q14: a Shadow mother's Egg hatches a Shadow
                        if _sh.is_shadow(self.game, self.evolved_pokemon_obj):   #  baby, its heart shut - a full gauge to open)
                            _sh.make_shadow(self.game, self.evolved_pokemon_obj)
                    self.game.data.add_pokemon(self.evolved_pokemon_obj)
                    self._maybe_shedinja()

                    if self.evolved_pokemon_obj.is_shiny:
                        non_shiny_raw = self.game.loader.fetch_specific(
                            self.evolved_pokemon_obj.id,
                            form=self.evolved_pokemon_obj.form,
                            is_shiny=False
                        )
                        non_shiny_pokemon = Pokemon(non_shiny_raw, self.game.assets, size_mult=0.1)
                        self.game.data.add_pokemon(non_shiny_pokemon)

                    if self.consume_catch_count:
                        current_count = self.game.story_manager.catch_counts.get(self.pokemon.id, 0)
                        if current_count >= 5:
                            self.game.story_manager.catch_counts[self.pokemon.id] = current_count - 5

        elif self.phase == "END" and self.timer <= 0:
            self._return()

    def _build_evolved(self):
        """What it becomes, with all it has earned."""
        evo_id, evo_form = self.evolution_id, self.next_form
        if evo_form == "shadow":   # (Orre: a Shadow evolves into its own Shadow form, e.g. 9602 Shadow Meganium, so the
            fm = self.game.loader.area_data.get("FORM_MAP", {})   # Relic Stone and the Shadow checks know it - Jordan's rule, 11-20)
            fid = next((k for k, v in fm.items() if v.get("form") == "shadow" and int(v.get("id", 0)) == int(evo_id)
                        and k not in (self.game.loader.area_data.get("SHADOW_DATA") or {})), None) \
                or next((k for k, v in fm.items() if v.get("form") == "shadow" and int(v.get("id", 0)) == int(evo_id)), None)
            if fid:
                evo_id, evo_form = int(fid), "normal"
        from src.pokemon import variants
        evo_id = variants.EVOLVES.get(int(getattr(self.pokemon, "id", 0) or 0), evo_id) if evo_form == "normal" else evo_id
        raw_data = self.game.loader.fetch_specific(
            evo_id, form=evo_form,
            is_shiny=self.pokemon.is_shiny
        )
        self.evolved_pokemon_obj = Pokemon(
            raw_data, self.game.assets, size_mult=1.5
        )
        # What the Pokémon has earned stays with it through evolution.
        for attr in ("level", "xp", "friendship", "affection", "everstone", "counters", "condition", "sheen", "ribbons", "title", "capsule",
                     "gmax_factor", "dynamax_level", "caught_region", "ivs", "moves", "move_pool", "status", "ability_slot",
                     "gender", "tera_type", "held_item", "pp", "pp_ups", "nickname", "traded",
                     "shadow", "met_level", "caught_level", "caught_date", "caught_area", "size", "alpha", "totem", "mint", "nature", "pokerus", "evs"):   # (Orre: a Shadow Pokemon evolves still Shadow, its Heart Gauge kept - Jordan's rule, 11-20)
            if hasattr(self.pokemon, attr):
                setattr(self.evolved_pokemon_obj, attr, getattr(self.pokemon, attr))
        if getattr(self.evolved_pokemon_obj, "totem", False):   # (Totem-sized: drawn bigger again - Alola gap G1)
            self.evolved_pokemon_obj.totem = False
            self.evolved_pokemon_obj.make_totem()
        if evo_form == "normal":   # (its born form: a female Lechonk's Oinkologne, a 1-in-100 Dudunsparce, a hatched Tatsugiri - F6)
            self.evolved_pokemon_obj = variants.for_new(self.game, self.evolved_pokemon_obj,
                                                        self.game.story_manager.current_area_key, wild=False)
        self.show.after = change_show.trimmed(self.evolved_pokemon_obj.image)

    def _maybe_shedinja(self):
        """Nincada -> Ninjask also leaves a Shedinja behind (as in the games). It is a new
        Pokemon built from the Nincada (same level, IVs, shininess, home region); it joins the
        party, or goes to the PC when the party is full, and both land in the Pokedex."""
        if self.pokemon.id != 290 or self.evolution_id != 291:
            return
        story = self.game.story_manager
        nincada = self.pokemon
        shiny = bool(getattr(nincada, "is_shiny", False))
        shed = Pokemon(self.game.loader.fetch_specific(292, is_shiny=shiny), self.game.assets, size_mult=2.5)
        shed.is_shiny = shiny
        shed.level = nincada.level
        for attr in ("ivs", "caught_region", "nature"):   # (Shedinja keeps Nincada's nature, as in the games)
            if hasattr(nincada, attr):
                setattr(shed, attr, getattr(nincada, attr))
        shed.current_hp = shed.get_max_hp()
        if len(story.player_team) < 6:
            story.player_team.append(shed)
            self.shedinja_where = "party"
        else:
            story.deposit_to_pc(shed)
            self.shedinja_where = "pc"
        self.game.data.add_pokemon(shed)
        self.shedinja_added = True

    def _return(self):
        pygame.event.clear()
        self.show.release()
        # Several Pokemon can be ready at once (as in the games): evolve the next one first.
        if self.context == "party":
            from src.states.overworld import evolve_ready_party
            back_to = self.return_state or self.game.states.get("play")
            if back_to is not None and evolve_ready_party(self.game, back_to):
                return
        self.game.evo_declined = set()
        if self.return_state:
            if hasattr(self.return_state, "is_resuming"):
                self.return_state.is_resuming = True
            if hasattr(self.return_state, "show_progression_menu"):
                self.return_state.show_progression_menu()
            self.game.change_state(self.return_state)
        else:
            self.game.change_state(self.game.states["play"])

    def draw(self):
        screen, game = self.game.screen, self.game
        self.show.draw(screen, self.phase, self.timer, self.LONG.get(self.phase, 1))
        if self.phase == "FLASH":
            return
        new = self.evolved_pokemon_obj
        if self.phase == "DECISION":
            text = f"What? {self.original_name} is evolving!"
            change_show.words(screen, game, text, room=(400 if not self.choice_buttons else 230))
            game.ui_manager.draw(screen)
            return
        if self.phase in ("START", "GROW") or new is None:
            msg = "Oh? The Egg is hatching..." if self.is_hatching else self._one_line(game.assets.get_text("evolving", name=self.original_name))
            change_show.words(screen, game, msg)
            return
        if self.is_hatching:
            text = f"Congratulations! The Egg hatched into {new.name}!"
        else:
            text = self._one_line(game.assets.get_text("evolved", old_name=self.original_name, new_name=new.name))
        change_show.name_card(screen, game, new, None if self.is_hatching else self.original_name)
        change_show.words(screen, game, text)

    @staticmethod
    def _one_line(text):
        return " ".join(text) if isinstance(text, list) else text

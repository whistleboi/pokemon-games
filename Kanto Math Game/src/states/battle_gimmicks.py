# [REF-0096: Z-Moves and Terastal in battle]
"""The Z-MOVE and TERA buttons (Jordan, 11-03): a mixin for TrainerBattleState. The rules are in
src/pokemon/zpower.py. Each works once per battle, like Mega Evolution.

- Z-MOVE: the Pokemon holds a Z-Crystal; its next damaging move of that type becomes its Z-Move. A species' own
  crystal (Alola batch 19: the Pikanium Z...) turns that species' own move into its own Z-Move (zpower.SPECIES_Z).
- TERA (in Paldea only, for now): the Pokemon becomes its Tera Type until the battle ends.
- Foes: Alola's Kahunas and Captains use a Z-Move; Paldea's Leaders, Elite Four and Champion
  Terastallize their last Pokemon into their Gym's type.
- DYNAMAX (Galar's Power Spots, with the Dynamax Band; Jordan 12-07): three turns of double HP and Max Moves; a Pokemon
  with the Gigantamax Factor Gigantamaxes. The rules and tables are in src/pokemon/dynamax.py. Galar's Gym Leaders and
  Leon Dynamax their last Pokemon."""
import os
import random

import pygame

from src.pokemon import zpower, dynamax, moves as movelib
from src.pokemon import items as itemlib

LEADERS = ("GYM_LEADER", "ELITE_FOUR", "CHAMPION")


class GimmickEffects:
    def _gimmicks(self):
        return self.__dict__.setdefault("_gimmick_state", {"z_used": {}, "tera_used": {}, "z_armed": set()})

    # ------------------------------------------------------------------ Z-Moves
    def _z_moves_for(self, mon):
        """The moves this Pokemon could turn into Z-Moves now (the type of the Z-Crystal it holds)."""
        held = zpower.held_crystal_type(mon)
        own = zpower.species_z(mon)   # (a species' own crystal: its one move)
        return [m for m in movelib.ensure_moves(self.game, mon)
                if (own and str(m).upper() == own[1])
                or (held and (movelib.info(self.game, m).get("power") or 0) > 0
                    and movelib.info(self.game, m).get("type") == held)]

    def z_option(self):
        """True if the Z-MOVE button should show."""
        story = self.game.story_manager
        mon = self.player_pokemon
        if getattr(self, "starter_battle", False) or not mon or not story.inventory.get(zpower.Z_RING):
            return False
        if self._gimmicks()["z_used"].get("player") or id(mon) in self._gimmicks()["z_armed"]:
            return False
        return bool(self._z_moves_for(mon))

    def activate_z(self):
        """Z-MOVE: the next damaging move with a Z-Crystal becomes its Z-Move."""
        if not self.z_option() or self.phase != "MENU":
            return
        self._gimmicks()["z_armed"].add(id(self.player_pokemon))
        self.setup_action_menu()
        self.show_message([f"{self.player_pokemon.display_name.upper()} is surrounded by Z-Power!",
                           "Choose a move: a matching one becomes a Z-Move!"], callback=self.return_to_menu)

    def z_convert(self, attacker, name, d, defender=None):
        """(d, lines): the Z-Move version of the move, if this Pokemon's Z-Power is armed."""
        g = self._gimmicks()
        if id(attacker) not in g["z_armed"]:
            return d, []
        own = zpower.species_z(attacker, name)
        if own:
            return self._species_z(attacker, defender, d, own)
        if not (d.get("power") or 0):
            return d, []
        story_side = attacker is self.player_pokemon
        if story_side and zpower.held_crystal_type(attacker) != d.get("type"):
            return d, []  # (it holds another type's crystal: the move stays as it is)
        g["z_armed"].discard(id(attacker))
        g["z_used"]["player" if story_side else "opponent"] = True
        zname = zpower.Z_MOVE.get(d.get("type"), "Z-Move")
        zd = dict(d, power=zpower.z_power(d.get("power")), accuracy=None, ailment_chance=0, flinch=0, stat_chance=0,
                  stat_changes=[], drain=0, max_hits=None, min_hits=None, _z_name=zname)
        label = self._label(attacker)
        return zd, [f"{label} surrounded itself with its Z-Power!", f"{label} unleashes its full-force Z-Move!",
                    f"{zname.upper()}!"]

    def z_species_armed(self, mon, name):
        """True if this Pokemon's Z-Power is armed and the move is its species' own Z-Move's."""
        return id(mon) in self._gimmicks()["z_armed"] and bool(zpower.species_z(mon, name))

    def _species_z(self, attacker, defender, d, own):
        """A species' own Z-Move (zpower.SPECIES_Z): its fixed power and its own effect."""
        _item, _move, zname, power, cat, fx = own
        g = self._gimmicks()
        g["z_armed"].discard(id(attacker))
        g["z_used"]["player" if attacker is self.player_pokemon else "opponent"] = True
        label = self._label(attacker)
        lines = [f"{label} surrounded itself with its Z-Power!", f"{label} unleashes its full-force Z-Move!",
                 f"{zname.upper()}!"]
        zd = dict(d, power=power, accuracy=None, ailment="none", ailment_chance=0, flinch=0, stat_chance=0,
                  stat_changes=[], drain=0, max_hits=None, min_hits=None, crit_rate=0, _z_name=zname)
        if cat in ("PHYSICAL", "SPECIAL"):
            zd["category"] = cat
        if fx == "evoboost":   # (Extreme Evoboost: no hit - two stages up in each stat)
            zd["_z_done"] = self.change_stages(attacker, [[s, 2] for s in ("ATTACK", "DEFENSE", "SPATK", "SPDEF", "SPEED")])
        elif fx == "paralyze":
            zd.update(ailment="paralysis", ailment_chance=100)
        elif fx == "crit":
            zd["crit_rate"] = 1
        elif fx == "raise_all":   # (Clangorous Soulblaze: the user's stats up after the hit)
            zd.update(category_meta="damage-raise", stat_chance=100,
                      stat_changes=[[s, 1] for s in ("ATTACK", "DEFENSE", "SPATK", "SPDEF", "SPEED")])
        elif fx == "three_quarters":   # (Guardian of Alola: three quarters of the HP the target has left)
            hp = self._hp(defender) if defender is not None else 0
            zd["_fixed"] = max(1, hp * 3 // 4)
        elif fx == "best_side":   # (Light That Burns the Sky: the user's higher attacking stat)
            atk = attacker.get_stat("ATTACK") * self._z_stage_mult(attacker, "ATTACK")
            spa = attacker.get_stat("SPATK") * self._z_stage_mult(attacker, "SPATK")
            zd["category"] = "PHYSICAL" if atk > spa else "SPECIAL"
        zd["_z_fx"] = fx
        return zd, lines

    def _z_stage_mult(self, mon, stat):
        try:
            n = int(self.stages(mon).get(stat, 0) or 0)
        except Exception:
            n = 0
        return (2 + n) / 2 if n >= 0 else 2 / (2 - n)

    def z_after_hit(self, attacker, d):
        """A species' Z-Move's effect on the field after it lands (Genesis Supernova, Splintered Stormshards)."""
        fx = d.get("_z_fx")
        if fx == "psychic_terrain":
            return self.set_terrain("psychic", attacker) if self.terrain() != "psychic" else []
        if fx == "no_terrain" and self.terrain():
            self.field().pop("terrain", None)
            return ["The terrain was shattered!"]
        return []

    def foe_arms_z(self, foe):
        """Alola's Kahunas and Captains use a Z-Move once, with their last Pokemon."""
        if self.game.story_manager.get_current_region() != "ALOLA":
            return
        who = f"{self.trainer_class} {getattr(self, 'trainer_name', '')}"
        if self.trainer_class not in LEADERS and "Kahuna" not in who and "Captain" not in who:
            return
        team = [p for p in (self.opponent_team or []) if p]
        g = self._gimmicks()
        if g["z_used"].get("opponent") or not team or foe is not team[-1]:
            return
        g["z_armed"].add(id(foe))

    # ------------------------------------------------------------------ Terastal
    def tera_option(self):
        story = self.game.story_manager
        mon = self.player_pokemon
        if self.__dict__.get("boss_rules"):   # (Terapagos's shields empty the Tera Orb: F8 12-12)
            from src.world import paldea_bosses
            if not paldea_bosses.tera_ready(self):
                return False
        return bool(mon and not getattr(self, "starter_battle", False) and story.inventory.get(zpower.TERA_ORB)
                    and story.get_current_region() == "PALDEA"  # (Paldea only, for now: Jordan 11-03)
                    and (zpower.orb_charged(story) or self.__dict__.get("boss_rules"))   # (G3 12-14: an empty Orb; Terapagos's fight runs its own)
                    and not self._gimmicks()["tera_used"].get("player") and not getattr(mon, "_tera_types", None)
                    and (not getattr(mon, "_form_state", None) or int(getattr(mon, "id", 0) or 0) == itemlib.TERAPAGOS))   # (Terapagos: Terastal Form, then Stellar)

    def terastallize(self, mon):
        """Turn into its Tera Type for the rest of the battle. Returns the lines."""
        self._gimmicks()["tera_used"][self.side_of(mon)] = True
        if self.side_of(mon) == "player" and not self.__dict__.get("boss_rules"):   # (the Orb empties: a Center or crystal
            self.game.story_manager.story_flags[zpower.ORB_EMPTY] = True          #  charges it - Scarlet's; G3 12-14)
        if int(getattr(mon, "id", 0) or 0) == 1024 or str(getattr(mon, "tera_type", "") or "").upper() == "STELLAR":
            # (Terapagos: always Stellar, keeping its own types; 11-17. And a story Pokemon set to Stellar - the Indigo Disk's
            #  Underdepths: Glimmora, Noivern... 12-10 - the same: its types kept, Terapagos's boost on its moves)
            stellar = []
            if int(getattr(mon, "id", 0) or 0) == itemlib.TERAPAGOS:   # (its Stellar Form: stats, picture - F6 12-12)
                from src.pokemon import forms
                if forms.is_changed(mon):
                    forms.revert_form(mon)
                itemlib.terapagos_form(self.game.assets, mon, "stellar")
                stellar = [f"{self._label(mon)} transformed into its Stellar Form!"]
                if self.ab(mon) == "TERAFORMZERO" and not getattr(mon, "_hp_mult", None) and (self.weather or self.terrain()):
                    self.weather, self.weather_turns = (self.weather, self.weather_turns) if self.weather_primal else (None, 0)   # (Teraform Zero: the weather and the terrain gone - the boss's doesn't work, as in Scarlet)
                    self.field().pop("terrain", None)
                    stellar.append(f"{self._label(mon)}'s Teraform Zero cleared the weather and the terrain!")
            mon._tera_types = list(mon.types or [])
            mon._stellar = True
            return [f"{self._label(mon)} terastallized!", "It became the Stellar type!"] + stellar
        t = zpower.tera_type(mon)
        mon._tera_types = list(mon.types or [])
        mon.types = [t]
        return [f"{self._label(mon)} terastallized!", f"It became the {t.title()} type!"]

    def activate_tera(self):
        if not self.tera_option() or self.phase != "MENU":
            return
        lines = self.terastallize(self.player_pokemon)
        self.setup_action_menu()
        self.show_message(lines, callback=self.return_to_menu)

    def foe_tera_on_entry(self, foe):
        """Paldea's Leaders, Elite Four and Champion: their last Pokemon in their Gym's type. A story trainer's own
        (its team's "tera", common._story_team): that Pokemon in its own Tera Type as it comes out (Nemona's Pawmi)."""
        if self.game.story_manager.get_current_region() != "PALDEA":
            return []
        if getattr(foe, "_story_tera", False) or (getattr(foe, "_wild_tera", False) and self.trainer_class in (None, "", "WILD")):
            if self._gimmicks()["tera_used"].get("opponent") or getattr(foe, "_tera_types", None):
                return []
            foe._wild_tera = False   # (a shimmering wild one: once - G3 12-14; caught, it keeps its Tera Type, not this)
            return self.terastallize(foe)
        if self.trainer_class not in LEADERS:
            return []
        if self._gimmicks()["tera_used"].get("opponent") or getattr(foe, "_tera_types", None):
            return []
        team = [p for p in (self.opponent_team or []) if p]
        if not team or foe is not team[-1]:
            return []
        count = {}
        for p in team:
            for t in p.types or []:
                count[t] = count.get(t, 0) + 1
        foe.tera_type = max(count, key=lambda t: (count[t], t != "NORMAL")) if count else zpower.tera_type(foe)
        return self.terastallize(foe)

    def stab_mult(self, attacker, move_type):
        """1, 1.5 or 2: STAB, counting a Terastallized Pokemon's old types, and 2 when its Tera Type is one
        of them."""
        types = attacker.types or []
        old = getattr(attacker, "_tera_types", None)
        if old and getattr(attacker, "_stellar", False):   # (Stellar: 2x on its own types, 1.2x on any other - once a type,
            used = attacker.__dict__.get("_stellar_used") or {}          #  for that type's first turn; Terapagos every time.
            if int(getattr(attacker, "id", 0) or 0) == itemlib.TERAPAGOS or used.get(move_type, self.turn_count) == self.turn_count:
                return 2.0 if move_type in old else 1.2                  #  F8 12-12)
            return 1.5 if move_type in old else 1.0
        if old:
            if move_type in types and move_type in old:
                return 2.0
            return 1.5 if move_type in types or move_type in old else 1.0
        return 1.5 if move_type in types else 1.0

    # ------------------------------------------------------------------ Dynamax / Gigantamax (src/pokemon/dynamax.py)
    def _dmax(self):
        """side -> {"mon", "start"}: who is Dynamaxed now, from which turn."""
        return self._gimmicks().setdefault("dmax", {})

    def power_spot(self):
        """Galar's Power Spots: a Gym Leader, the Champion Cup and Leon, the Battle Tower, a Max Raid, the Max Lair
        (or a battle that says so: battle option "power_spot")."""
        opts = getattr(self, "battle_options", None) or {}
        if opts.get("power_spot"):
            return True
        if str(self.game.story_manager.get_current_region()).upper() != "GALAR":
            return False
        fac = getattr(self, "facility", None)
        return (self.trainer_class in LEADERS or bool(getattr(self.opponent_pokemon, "raid_stage", None))
                or getattr(self, "frontier", None) in ("gtower", "gtower2")
                or (isinstance(fac, dict) and fac.get("world") == "max_lair"))

    def _can_dynamax(self, mon):
        return bool(mon and not getattr(mon, "_dynamax", None) and not getattr(mon, "_form_state", None)
                    and not getattr(mon, "_tera_types", None) and not getattr(mon, "raid_stage", None)
                    and dynamax.species(mon) not in dynamax.NO_DYNAMAX)

    def _field_mons(self):
        """Everyone out: both sides' two in a Double Battle, else the pair."""
        if "p_slots" in self.__dict__:
            return self.battlers("player") + self.battlers("opponent")
        return [m for m in (self.player_pokemon, self.opponent_pokemon) if m is not None]

    def _dmax_out(self, mon):
        if "p_slots" in self.__dict__:
            return any(m is mon for m in self.p_slots + self.o_slots if m is not None)
        return mon is self.player_pokemon or mon is self.opponent_pokemon

    def dynamax_option(self):
        """True if the DYNAMAX button should show."""
        return bool(not getattr(self, "starter_battle", False) and self._can_dynamax(self.player_pokemon)
                    and self.game.story_manager.inventory.get(dynamax.BAND)
                    and not self._gimmicks().get("dmax_used", {}).get("player") and self.power_spot())

    def dynamax_button(self):
        if not self.dynamax_option():
            return []
        label = "G-MAX" if dynamax.can_gigantamax(self.player_pokemon) else "DYNAMAX"
        return [(label, self.activate_dynamax, (220, 40, 90))]

    def activate_dynamax(self):
        if not self.dynamax_option() or self.phase != "MENU":
            return
        lines = self.dynamax(self.player_pokemon)
        self.setup_action_menu()
        self.show_message(lines, callback=self.return_to_menu)

    def dynamax(self, mon):
        """Dynamax (or Gigantamax) for three turns: double HP, the same share of it. Returns the lines."""
        side = self.side_of(mon)
        self._gimmicks().setdefault("dmax_used", {})[side] = True
        share = self._hp(mon) / max(1, self._max_hp(mon))
        g = dynamax.gmax_entry(mon)
        mon._dynamax = "gmax" if g else "dmax"
        if side != "player":   # (a trainer's or a raid's: Dynamax Level 10 - twice its HP, as before G12)
            mon.__dict__["_dmax_lv_battle"] = dynamax.FOE_LEVEL
        if side == "player":
            from src.world import feats as _feats
            _feats.note(self.game.story_manager, "dynamax")   # (Galar's Feats: Dynamax / Gigantamax used, 12-07)
        elif getattr(self.game, "music", None) is not None:
            self.game.music.foe_dynamax(self)   # (the Leader's last Pokemon grows: the Gym theme's crowd version, Shield 12-08)
        mon._dmax_images = {k: getattr(mon, k, None) for k in ("image", "back_image", "sidebar_image")}
        self._dmax_look(mon, g)
        self._dmax()[side] = {"mon": mon, "start": getattr(self, "turn_count", 0)}
        self._dmax_set_hp(mon, share)
        label = self._label(mon)
        return [f"{label} is drawing in the Dynamax energy!", f"{label} {'Gigantamaxed' if g else 'Dynamaxed'}!"]

    def _dmax_set_hp(self, mon, share):
        """After a change of size: its HP (and the battle's bars) at the same share."""
        new = max(1, round(share * mon.get_max_hp())) if share > 0 else 0
        mon.current_hp = new
        if mon is self.player_pokemon:
            self.player_max_hp, self.player_hp = mon.get_max_hp(), new
        elif mon is self.opponent_pokemon:
            self.opp_max_hp = mon.get_max_hp() * getattr(self, "opp_hp_mult", 1)
            self.opponent_hp = max(1, round(share * self.opp_max_hp)) if share > 0 else 0
            mon.current_hp = self.opponent_hp

    def _dmax_look(self, mon, g):
        """Its G-Max form's sprites (sprites/pokemon/gmax; a back from gmax/back, else its front turned), else its own
        in Dynamax red."""
        folder = getattr(self.game.assets, "gmax_sprites_dir", None)
        front = None
        if g and folder:
            path = os.path.join(folder, dynamax.front_file(mon))
            front = pygame.image.load(path).convert_alpha() if os.path.exists(path) else None
        for attr in ("image", "back_image", "sidebar_image"):
            cur = getattr(mon, attr, None)
            if cur is None:
                continue
            img = None
            if front is not None and attr == "back_image":
                path = os.path.join(folder, "back", f"{g[4]}.png") if g[4] else ""
                img = (pygame.image.load(path).convert_alpha() if path and os.path.exists(path)
                       else pygame.transform.flip(front, True, False))
            elif front is not None:
                img = front
            if img is not None:
                img = pygame.transform.scale(img, cur.get_size())
            else:
                img = cur.copy()
                img.fill((90, 0, 40), special_flags=pygame.BLEND_RGB_ADD)
            setattr(mon, attr, img)

    def dynamax_revert(self, mon, quiet=False):
        """Back to its normal size (three turns up, switched out, fainted). Returns the lines."""
        if not getattr(mon, "_dynamax", None):
            return []
        label = self._label(mon)
        if "p_slots" in self.__dict__:
            pass   # (a Double Battle: each Pokemon's own HP is the truth)
        elif mon is self.player_pokemon:
            mon.current_hp = self.player_hp
        elif mon is self.opponent_pokemon:
            mon.current_hp = self.opponent_hp
        share = mon.current_hp / max(1, self._max_hp(mon)) if mon.current_hp > 0 else 0
        end_dynamax(mon)
        if mon is self.player_pokemon or mon is self.opponent_pokemon:
            self._dmax_set_hp(mon, share)
        for side, e in list(self._dmax().items()):
            if e["mon"] is mon:
                del self._dmax()[side]
        return [] if quiet or mon.current_hp <= 0 else [f"{label} returned to its normal size!"]

    def dynamax_expire(self, quiet=False):
        """Three turns up (or no longer out): back to normal. Returns the lines."""
        lines = []
        for e in list(self._dmax().values()):
            mon = e["mon"]
            out = self._dmax_out(mon)
            if not out or getattr(self, "turn_count", 0) - e["start"] >= dynamax.TURNS:
                lines += self.dynamax_revert(mon, quiet=quiet or not out)
        return lines

    def dynamax_ran_out(self):
        """Quietly back to normal if its turns are up (a turn that ended in a faint skips the end-of-turn lines).
        True if anyone changed back."""
        before = len(self._dmax())
        self.dynamax_expire(quiet=True)
        return len(self._dmax()) < before

    def dynamax_end_of_turn(self):
        return self.dynamax_expire() + self._gmax_chip_tick()

    def _gmax_chip_tick(self):
        """G-Max Vine Lash, Wildfire, Cannonade, Volcalith: a sixth of its HP each turn, four turns, to the side's
        Pokemon not of the move's type."""
        lines, ticked = [], set()
        for mon in self._field_mons():
            s = self.side(mon)
            chip = s.get("gmax_chip")
            if not chip:
                continue
            turns, t, name = chip
            if self._hp(mon) > 0 and t not in (mon.types or []) and self.ab(mon) != "MAGICGUARD":
                full = dynamax.base_hp(mon) if getattr(mon, "_dynamax", None) else self._max_hp(mon)
                self._adjust_hp(mon, -min(self._hp(mon), max(1, full // 6)))
                lines.append(f"{self._label(mon)} is hurt by {dynamax.nice(name)}!")
            if id(s) in ticked:   # (both Pokemon of a side take it; its four turns count once)
                continue
            ticked.add(id(s))
            if turns <= 1:
                s.pop("gmax_chip", None)
            else:
                s["gmax_chip"] = (turns - 1, t, name)
        return lines

    def no_flinch(self, mon):
        return bool(getattr(mon, "_dynamax", None))

    def max_convert(self, attacker, name, d):
        """(d, name): a Dynamax Pokemon's move as its Max Move (its G-Max Move, of that type); a status move becomes
        Max Guard."""
        if not getattr(attacker, "_dynamax", None) or name == movelib.STRUGGLE or d.get("_z_name"):
            return d, name
        if d.get("category") == "STATUS":
            return dict(d, name=dynamax.GUARD, power=0, accuracy=None, target="user", priority=4, ailment="none",
                        ailment_chance=0, stat_changes=[], stat_chance=0, healing=0, drain=0,
                        _max_name="Max Guard"), dynamax.GUARD
        t = d.get("type")
        g = dynamax.gmax_entry(attacker) if attacker._dynamax == "gmax" else None
        if g and g[0] == t:
            mname, fx, power = g[1], ("gmax", g[2]), g[3] or dynamax.max_power(d.get("power"), t)
        else:
            mname, fx = dynamax.MAX_MOVES.get(t, dynamax.MAX_MOVES["NORMAL"])
            power = dynamax.max_power(d.get("power"), t)
        return dict(d, name=mname, power=power, accuracy=None, ailment="none", ailment_chance=0, flinch=0,
                    stat_chance=0, stat_changes=[], drain=0, healing=0, max_hits=None, min_hits=None, crit_rate=0,
                    category_meta="damage", min_turns=None, max_turns=None, _max_name=dynamax.nice(mname),
                    _max_fx=fx), mname

    def max_move_card(self, name, d, mtype, power, effect, chart):
        """The move list while Dynamaxed: (label, type, detail, effect, power) of the Max Move each move becomes."""
        md, mname = self.max_convert(self.player_pokemon, name, dict(d, type=mtype or d.get("type"), power=power))
        label = "G-MAX " + mname[6:].replace("-", " ") if mname.startswith("G-MAX-") else mname.replace("-", " ")
        if mname == dynamax.GUARD:
            return label, "NORMAL", "Protects  First", None, 0
        return label, md.get("type"), f"Pow {md['power']}  Sure hit", effect, md["power"]

    def max_order(self, mon, d):
        """A Dynamax Pokemon's move for the turn order: Max Guard goes first (+4), Max Moves at 0."""
        if not getattr(mon, "_dynamax", None) or d.get("name") == movelib.STRUGGLE:
            return d
        return dict(d, priority=4 if d.get("category") == "STATUS" else 0)

    def max_after_hit(self, attacker, defender, d):
        """A Max Move's effect after it hits: stats, weather, a terrain; a G-Max Move's own."""
        kind, arg = d["_max_fx"]
        up = defender is not attacker and self._hp(defender) > 0
        if kind == "foe":   # (every foe out: both in a Double Battle)
            foes = [m for m in self.opponents_of(attacker) if self._hp(m) > 0] if "p_slots" in self.__dict__ else (
                [defender] if up else [])
            return [ln for m in foes for ln in self.change_stages(m, arg, by_foe=True)]
        if kind == "own":   # (the user and its partner)
            return [ln for m in [attacker] + [a for a in self.allies(attacker) if self._hp(a) > 0]
                    for ln in self.change_stages(m, arg)]
        if kind == "weather":
            if getattr(self, "weather_primal", None) or getattr(self, "weather", None) == arg:
                return []
            self.set_weather(arg)
            self._weather_announced = True
            return [self.WEATHER_TEXT[arg][0]]
        if kind == "terrain":
            return self.set_terrain(arg, attacker) if self.terrain() != arg else []
        return self._gmax_effect(arg, attacker, defender, d, up) if arg else []

    def _gmax_effect(self, fx, a, dfn, d, up):
        al, dl, name = self._label(a), self._label(dfn), d.get("name", "")
        fv = self.vol(dfn)
        if fx == "chip":
            if self.side(dfn).get("gmax_chip"):
                return []
            self.side(dfn)["gmax_chip"] = (4, d.get("type"), name)
            return [f"{self._team_word(dfn).capitalize()} is caught in {dynamax.nice(name)}!"]
        if fx in ("befuddle", "paralysis", "poison", "poison_para"):
            pick = {"befuddle": ("poison", "paralysis", "sleep"), "poison_para": ("poison", "paralysis")}.get(fx, (fx,))
            ail = random.choice(pick)
            if up and self._can_inflict(ail, dfn) and not self.side(dfn).get("safeguard"):
                return [self._inflict(ail, dfn, dl)]
            return []
        if fx in ("confuse", "infatuate", "bind") and up:
            ail = {"confuse": "confusion", "infatuate": "infatuation", "bind": "trap"}[fx]
            return self.ailment_effect(ail, name, a, dfn, al, dl, chance=True) or []
        if fx == "yawn" and up and random.random() < 0.5:
            return self.ailment_effect("yawn", name, a, dfn, al, dl, chance=True) or []
        if fx == "trap" and up and not fv.get("no_escape"):
            fv["no_escape"] = True
            return [f"{dl} can no longer escape!"]
        if fx == "focus" and not self.vol(a).get("focus"):
            self.vol(a)["focus"] = 2
            return [f"{al} is getting pumped!"]
        if fx == "speed2" and up:
            return self.change_stages(dfn, [["SPEED", -2]], by_foe=True)
        if fx == "evasion" and up:
            return self.change_stages(dfn, [["EVASION", -1]], by_foe=True)
        if fx == "veil" and not self.side(a).get("aurora_veil"):
            self.side(a)["aurora_veil"] = 5
            return [f"Aurora Veil made {self._team_word(a)} stronger against attacks!"]
        if fx == "torment" and up and not fv.get("tormented"):
            fv["tormented"] = True
            return [f"{dl} was subjected to torment!"]
        if fx == "replenish" and random.random() < 0.5:
            lost = self._mv()["lost_item"].get(id(a))
            if lost and str(lost).endswith("_BERRY") and not self._item_of(a):
                return self.mv_status("RECYCLE", {}, a, dfn, al, dl) or []
            return []
        if fx == "wind":
            gone = False
            for key in ("reflect", "light_screen", "aurora_veil", "safeguard", "mist"):
                gone = bool(self.side(dfn).pop(key, None)) or gone
            for s in (self.side(a), self.side(dfn)):
                for key in ("spikes", "toxic_spikes", "stealth_rock", "sticky_web", "steelsurge"):
                    gone = bool(s.pop(key, None)) or gone
            if self.terrain():
                self.field().pop("terrain", None)
                gone = True
            return ["The wind blew it all away!"] if gone else []
        if fx == "gravity" and not self.field().get("gravity"):
            self.field()["gravity"] = 5
            return ["Gravity intensified!"]
        if fx in ("rocks", "steel"):
            key = "stealth_rock" if fx == "rocks" else "steelsurge"
            return [] if self.side(dfn).get(key) else self.lay_hazard(key, dfn)
        if fx == "sweetness":
            team = self.game.story_manager.player_team if a is self.player_pokemon else self.opponent_team
            sick = [p for p in team or [] if p and getattr(p, "status", None)]
            for p in sick:
                p.status = None
            return [f"{al}'s team was cured of its conditions!"] if sick else []
        if fx == "finale":
            before = self._hp(a)
            self._adjust_hp(a, max(1, self._max_hp(a) // 6))
            return [f"{al}'s HP was restored."] if self._hp(a) > before else []
        if fx == "depletion" and up:
            last = fv.get("last_move")
            if last:
                from src.pokemon import pp as pplib
                pplib.spend(self.game, dfn, last, 2)
                return [f"It reduced the PP of {dl}'s {str(last).replace('-', ' ').title()}!"]
        return []

    def foe_dynamax_on_entry(self, foe):
        """Galar's Gym Leaders, Champion Cup and Leon Dynamax their last Pokemon, or battle option
        foe_dynamax_slot's (Gigantamax, a species that can),
        as in Sword / Shield; Piers doesn't (Spikemuth has no Power Spot)."""
        opts = getattr(self, "battle_options", None) or {}
        forced = opts.get("foe_dynamax")
        if not forced and (self.trainer_class not in LEADERS or not self.power_spot()
                           or str(self.game.story_manager.get_current_region()).upper() != "GALAR"
                           or "PIERS" in str(getattr(self, "trainer_name", "")).upper()):
            return []
        if self._gimmicks().get("dmax_used", {}).get("opponent") or not self._can_dynamax(foe):
            return []
        team = [p for p in (self.opponent_team or []) if p]
        slot = opts.get("foe_dynamax_slot")   # (the one its game marks: Hop's Corviknight, not his legend)
        pick = team[slot] if team and isinstance(slot, int) and -len(team) <= slot < len(team) else (team or [None])[-1]
        if not team or foe is not pick:
            return []
        if dynamax.species(foe) in dynamax.GMAX or dynamax.species(foe) == dynamax.URSHIFU:
            foe.gmax_factor = True
        return self.dynamax(foe)


def end_battle(mon):
    """After the battle: back to its own types."""
    old = getattr(mon, "_tera_types", None)
    if old is not None:
        mon.types = old
        del mon._tera_types
    mon.__dict__.pop("_stellar", None)
    mon.__dict__.pop("_stellar_used", None)
    end_dynamax(mon)


def end_dynamax(mon):
    """Back to its normal size (its own sprites; the same share of its HP)."""
    if mon.__dict__.get("_dynamax"):
        share = mon.current_hp / max(1, mon.get_max_hp()) if mon.current_hp > 0 else 0
        del mon._dynamax
        mon.current_hp = max(1, round(share * mon.get_max_hp())) if share > 0 else 0
    mon.__dict__.pop("_dynamax", None)
    mon.__dict__.pop("_dmax_lv_battle", None)
    for k, v in (mon.__dict__.pop("_dmax_images", None) or {}).items():
        setattr(mon, k, v)

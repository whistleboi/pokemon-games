"""7-star Tera Raids (Paldea gap G10, 12-15): Scarlet's "Unrivaled" event raids, which came over the internet (Bulbapedia's
Poke Portal News 2022-2025), on one black Tera Raid Crystal of our own in Mesagoza after you become Champion. It brings
this week's boss (the list in order, a new one each Monday), Lv 100, with its own Tera Type, moves, nature, ability and the
moves it uses part way, as Bulbapedia gives them. Each species and Tera Type is caught once per save: caught, the crystal
still brings it for its rewards, but it can't be caught again (as in Scarlet). Caught, it wears the Mightiest Mark
("the Unrivaled": src/world/galar_marks.py).

Ours: the crystal's spot and the weekly turn, the shield and its damage rates (a 6-star's), the HP (Scarlet's multiplier
over 100, the same as our other raids: x25-60 -> x8-20), and the turns (TIME + 6). Rewards: the fixed ones Bulbapedia
lists for everyone and the host, the "first time" ones the first time you win; no Bottle Caps (vendors only); no draws.

    "seven": True on a MAX_RAID crystal (route_encounters.roll_raid / action_max_raid)"""
import datetime

# dex(-Hisui)|name|tera|nature|ability|HP x|first-time TM|moves|acts (@t = time left %, @h = HP %; ~you your boosts wiped,
# ~boss its drops wiped, ~orb your Tera Orb's charge stolen; else a move)
_RAW = """0815|Cinderace|Fighting|Adamant|Libero|30|TM064|High Jump Kick/Pyro Ball/Acrobatics/Iron Head|Bulk Up@t99/Bulk Up@h90/Bulk Up@h75/~boss@h60/~you@t60/Bulk Up@h45
0006|Charizard|Dragon|Modest|Solar Power|25|TM157|Dragon Pulse/Fire Blast/Hurricane/Focus Blast|Overheat@t99/~boss@t98/~you@h70/Tera Blast@h50/Sunny Day@h40/Inferno@h20
0991|Iron Bundle|Ice|Modest|Quark Drive|30|TM052|Freeze-Dry/Hydro Pump/Blizzard/Chilling Water|Snowscape@t99/Aurora Veil@t98/Electric Terrain@h75/~you@h75/Snowscape@t50/~boss@h45
0503-Hisui|Samurott|Water|Adamant|Sharpness|35|TM088|Ceaseless Edge/Razor Shell/X-Scissor/Sacred Sword|Bulldoze@h99/Swords Dance@t99/~you@t87/~you@h65/Focus Energy@h50/~boss@t50
0133|Eevee|Normal|Hardy|Anticipation|50||Double-Edge/Hyper Voice/Bite/Charm|Baby-Doll Eyes@t98/~boss@t95/~orb@t90/~you@h80/~boss@h65/~you@h40
0157-Hisui|Typhlosion|Fire|Modest|Frisk|30|TM107|Infernal Parade/Flamethrower/Will-O-Wisp/Focus Blast|Will-O-Wisp@t99/Sunny Day@t95/~boss@t85/~orb@t80/~you@t60/Sunny Day@t40
0724-Hisui|Decidueye|Grass|Adamant|Scrappy|30|TM159|Triple Arrows/Brave Bird/Shadow Claw/Leaf Blade|~you@t95/Bulk Up@t94/~boss@t81/Swords Dance@t80/Grassy Terrain@t60/Leaf Storm@t59
0150|Mewtwo|Psychic|Modest|Unnerve|50||Psystrike/Aura Sphere/Ice Beam/Calm Mind|Calm Mind@t100/~you@h75/~boss@t75/~boss@h50/Rest@h48/~you@h35
0812|Rillaboom|Normal|Jolly|Grassy Surge|35|TM066|Drum Beating/Acrobatics/Body Slam/Low Kick|Growth@t100/Growth@t80/~you@t80/Boomburst@t79/Bulk Up@t55/~boss@h55
0655|Delphox|Fairy|Timid|Magician|30|TM141|Fire Blast/Psychic/Dazzling Gleam/Will-O-Wisp|Dazzling Gleam@t100/~orb@h85/~boss@t65/Magic Room@h60/~you@h60/Nasty Plot@t50
0652|Chesnaught|Rock|Impish|Bulletproof|35|TM150|Earthquake/Hammer Arm/Stone Edge/Wood Hammer|Iron Defense@t99/~you@t81/Earthquake@h80/Curse@t50/Bulk Up@h50/~you@h49
0818|Inteleon|Ice|Quiet|Sniper|30|TM143|Blizzard/Snipe Shot/Dark Pulse/Tearful Look|Mist@t99/Snowscape@t98/Blizzard@h90/~you@t80/Mist@h50/Snowscape@h49
0157|Typhlosion|Ghost|Mild|Flash Fire|30|TM114|Eruption/Shadow Ball/Play Rough/Earthquake|Sunny Day@h98/~you@t91/Eruption@t89/~boss@h55/Sunny Day@t54/Eruption@t51
0503|Samurott|Bug|Lonely|Shell Armor|35|TM088|Aqua Cutter/Megahorn/Night Slash/Drill Run|Bulldoze@h99/Focus Energy@t99/~you@t87/~you@h65/Swords Dance@h50/~boss@t50
0724|Decidueye|Flying|Brave|Long Reach|30|TM164|Spirit Shackle/Brave Bird/Low Kick/Leaf Blade|~you@t95/Feather Dance@t94/~boss@t81/Swords Dance@t80/Air Cutter@h60/Air Cutter@h60
0025|Pikachu|Water|Quiet|Lightning Rod|50|TM123|Thunder/Surf/Play Rough/Iron Tail|Rain Dance@t99/Surf@t98/~boss@t80/~orb@t80/~boss@h65/~orb@t65
0658|Greninja|Poison|Sassy|Protean|30|TM091|Gunk Shot/Hydro Pump/Ice Beam/Night Slash|Double Team@t99/Toxic Spikes@t99/~you@t85/~boss@h65/Double Team@h50/Double Team@t40
0389|Torterra|Ground|Brave|Shell Armor|35|TM149|Earthquake/Wood Hammer/Smack Down/Earth Power|Shell Smash@t99/~boss@t98/~you@t80/~boss@t70/Shell Smash@t69/Earthquake@h35
0160|Feraligatr|Dark|Adamant|Sheer Force|35|TM108|Crunch/Liquidation/Psychic Fangs/Ice Punch|Swords Dance@t99/~orb@t95/~you@h80/Earthquake@t70/~boss@h65/Dragon Dance@h50
0392|Infernape|Rock|Naughty|Iron Fist|35|TM112|Flare Blitz/Aura Sphere/Tera Blast/Grass Knot|~orb@t95/~you@t90/~boss@t80/Nasty Plot@t79/Swords Dance@h50/Focus Energy@h35
0497|Serperior|Grass|Modest|Contrary|30|TM159|Leaf Storm/Gastro Acid/Dragon Pulse/Iron Tail|Sweet Scent@t99/~you@t85/Breaking Swipe@t84/~orb@t75/~boss@h60/Glare@h40
0727|Incineroar|Dark|Brave|Intimidate|35|TM165|Flare Blitz/Darkest Lariat/Bulk Up/Iron Head|Snarl@t99/Taunt@t95/~you@t90/~orb@h70/~boss@t55/Earthquake@h50
0149|Dragonite|Normal|Brave|Inner Focus|35|TM200|Extreme Speed/Scale Shot/Dragon Dance/Earthquake|Rain Dance@t99/Hurricane@t98/Thunder@h95/~you@t80/~boss@t70/Draco Meteor@h30
0977|Dondozo|Water|Adamant|Unaware|30|TM046|Wave Crash/Order Up/Earthquake/Avalanche|Yawn@t95/~orb@t90/~boss@h70/~you@t70/Curse@h50/Wave Crash@h30
0254|Sceptile|Dragon|Hasty|Unburden|35|TM222|Leaf Blade/Breaking Swipe/Dragon Dance/Thunder Punch|Leaf Storm@t99/Breaking Swipe@h85/~you@t85/~orb@t80/~boss@t65/Earthquake@h30
0500|Emboar|Electric|Brave|Reckless|40|TM147|Flare Blitz/Drain Punch/Wild Charge/Head Smash|~you@t90/~boss@t80/~boss@h55/Bulk Up@h40/Bulk Up@h40/Heat Crash@h20
0260|Swampert|Poison|Relaxed|Damp|30|TM214|Earthquake/Hydro Pump/Sludge Wave/Liquidation|Muddy Water@t99/~orb@t90/~you@t80/~boss@h75/Yawn@t60/Muddy Water@h40
0730|Primarina|Fairy|Modest|Liquid Voice|35|TM122|Moonblast/Sparkling Aria/Sing/Psychic|~orb@t90/~boss@t85/~you@t80/Encore@t79/Surf@h50/~boss@h35
0154|Meganium|Psychic|Impish|Leaf Guard|35|TM071|Seed Bomb/Zen Headbutt/Body Press/Curse|Reflect@t99/Light Screen@t99/~you@t79/~boss@h70/~boss@h40/Bulldoze@h30
0009|Blastoise|Steel|Naive|Rain Dish|30|TM142|Hydro Pump/Flash Cannon/Aura Sphere/Iron Defense|Withdraw@t99/Shell Smash@h75/~boss@t75/~you@t60/~boss@h50/Rain Dance@h49
0003|Venusaur|Ground|Modest|Chlorophyll|30|TM133|Earth Power/Sludge Bomb/Giga Drain/Amnesia|Sunny Day@t99/Growth@t98/Petal Blizzard@t97/~you@t85/~boss@h80/Sunny Day@h50
0395|Empoleon|Ice|Modest|Competitive|30|TM135|Surf/Flash Cannon/Ice Beam/Grass Knot|Snowscape@t99/Blizzard@t98/~you@h80/Iron Defense@h65/~boss@h50/~you@t50
0257|Blaziken|Flying|Adamant|Speed Boost|30|TM164|Blaze Kick/Brave Bird/Earthquake/Low Kick|Swords Dance@t90/~you@h90/Overheat@h79/~boss@h70/Bulk Up@t65/Rock Slide@h50
0784|Kommo-o|Fighting|Naughty|Soundproof|60|TM167|Close Combat/Dragon Claw/Iron Head/Boomburst|Clangorous Soul@t99/~boss@t75/~you@t60/Clanging Scales@h80/Clanging Scales@h55/~boss@h40
0998|Baxcalibur|Ice|Adamant|Thermal Exchange|55|TM088|Glaive Rush/Icicle Crash/Crunch/Earthquake|Swords Dance@t99/~you@t80/~boss@t50/~you@h60/Swords Dance@h45/~you@h40
0233|Porygon2|Normal|Quiet|Analytic|30|TM126|Tri Attack/Psychic/Thunderbolt/Ice Beam|Trick Room@t99/~orb@t90/~boss@t80/~you@t70/Discharge@h65/~boss@h40
0445|Garchomp|Ground|Jolly|Rough Skin|25|TM149|Earthquake/Poison Jab/Liquidation/Fire Fang|Breaking Swipe@t99/~boss@t76/Swords Dance@t75/~you@h60/Swords Dance@t55/~boss@h40
0376|Metagross|Steel|Adamant|Clear Body|25|TM059|Meteor Mash/Zen Headbutt/Earthquake/Thunder Punch|Hone Claws@t99/Iron Defense@t89/Iron Defense@t79/~you@h70/~boss@h60/Light Screen@h40
0373|Salamence|Flying|Quiet|Moxie|30|TM115|Tera Blast/Dragon Pulse/Earthquake/Flamethrower|Heat Wave@t99/~you@t86/~you@t65/Breaking Swipe@t50/~boss@h44/Dragon Dance@h40
0248|Tyranitar|Ghost|Adamant|Sand Stream|30|TM061|Stone Edge/Crunch/Earthquake/Shadow Claw|Focus Energy@t99/~you@t85/~boss@t79/Dragon Dance@t75/Dragon Dance@t65/~boss@h40
0914|Quaquaval|Water|Adamant|Moxie|30|TM164|Aqua Step/Brick Break/Brave Bird/Ice Spinner|Bulk Up@t99/~you@t85/~boss@t75/Rain Dance@t74/~boss@h45/Bulk Up@h40
0911|Skeledirge|Fire|Rash|Unaware|35|TM117|Torch Song/Shadow Ball/Stomping Tantrum/Hyper Voice|Disarming Voice@t99/Flame Charge@t98/~you@t80/Hyper Voice@t79/~boss@h50/Flame Charge@h40
0908|Meowscarada|Grass|Adamant|Protean|35|TM127|Flower Trick/Night Slash/Acrobatics/Play Rough|Hone Claws@t99/~you@t85/Petal Blizzard@t84/~boss@h75/Grassy Terrain@t50/~boss@h40"""
# The fixed rewards, everyone's and the host's (Bulbapedia: nearly the same for each - the boss's stat item varies)
STAT_ITEM = {"Cinderace": "PROTEIN", "Charizard": "CALCIUM", "Iron Bundle": "CALCIUM", "Eevee": "HP_UP", "Mewtwo": "",
             "Rillaboom": "CARBOS", "Chesnaught": "IRON", "Inteleon": "ZINC", "Greninja": "CARBOS", "Torterra": "IRON",
             "Dondozo": "HP_UP", "Sceptile": "CARBOS", "Emboar": "HP_UP", "Swampert": "IRON", "Meganium": "IRON",
             "Blastoise": "CARBOS", "Venusaur": "ZINC", "Porygon2": "CALCIUM", "Garchomp": "CARBOS", "Salamence": "CALCIUM",
             "Skeledirge": "CALCIUM", "Delphox": "CALCIUM", "Primarina": "CALCIUM", "Serperior": "CALCIUM", "Empoleon": "CALCIUM",
             "Pikachu": "CALCIUM"}
ROW = {"shield_hp": 60, "shield_time": 50, "through": 20, "through_tera": 70, "through_other": 30, "fixed": "", "lottery": ""}
MARK = "MIGHTIEST_MARK"   # (a ribbon key: contest.SPECIAL_RIBBONS, its title in galar_marks.RIBBON_TITLES)
FLAG = "pd_seven_caught"   # [ "dex|tera", ... ]
WON = "pd_seven_won"       # [ "dex|tera", ... ] (the first-time rewards)
TURNS_MORE = 6


def _move(name):
    return name.upper().replace(" ", "-").replace("'", "")


def _acts(text):
    out = []
    for a in text.split("/"):
        what, _, when = a.partition("@")
        kind, at = (1 if when[0] == "t" else 2), int(when[1:])
        if what == "~you":
            out.append([kind, 1, at])
        elif what == "~boss":
            out.append([kind, 2, at])
        elif what == "~orb":
            out.append([kind, 4, at])
        else:
            out.append([kind, 3, at, _move(what)])
    return out


def _parse():
    out = []
    for line in _RAW.splitlines():
        dex, name, tera, nature, ability, hp, tm, moves, acts = line.split("|")
        num, _, form = dex.partition("-")
        out.append({"id": int(num), "form": "hisuian" if form == "Hisui" else "normal", "name": name, "tera": tera.upper(),
                    "nature": nature.upper(), "ability": ability.upper().replace(" ", "-"), "hp": int(hp), "tm": tm,
                    "moves": [_move(m) for m in moves.split("/")], "acts": _acts(acts),
                    "key": "%s|%s" % (dex, tera.upper())})
    return out


BOSSES = _parse()


def this_week(today=None):
    """This week's boss: the list in order, a new one each Monday."""
    d = today or datetime.date.today()
    monday = d - datetime.timedelta(days=d.weekday())
    return BOSSES[(monday.toordinal() // 7) % len(BOSSES)]


def caught(story, boss):
    return boss["key"] in (story.story_flags.get(FLAG) or [])


def tera_row(boss):
    """Its row for paldea_raids (the battle reads it as any raid's)."""
    return dict(ROW, id=boss["id"], part="", star=7, moves=list(boss["moves"]), acts=[list(a) for a in boss["acts"]],
                hp=boss["hp"] * 100, seven=boss["key"])


def drops(story, boss, kind):
    """[(item, n)]: the fixed rewards (Bulbapedia's Everyone + Host), and the first-time ones on your first win."""
    shard = f"{kind}_TERA_SHARD"
    out = [("EXP_CANDY_L", 6), ("EXP_CANDY_XL", 4), (shard, 30)]
    stat = STAT_ITEM.get(boss["name"], "PROTEIN")
    if stat:
        out.append((stat, 5))
    if boss["key"] not in (story.story_flags.get(WON) or []):
        story.story_flags[WON] = list(story.story_flags.get(WON) or []) + [boss["key"]]
        out.append(("ABILITY_PATCH", 1))
        if boss["tm"]:
            out.append((boss["tm"], 1))
    return out


def by_key(key):
    return next((b for b in BOSSES if b["key"] == key), None)


def set_ability(game, mon, ability):
    """Its ability by name: the slot of its species that has it (else left as it was)."""
    from src.pokemon import abilities
    want = "".join(c for c in ability.upper() if c.isalpha())
    for slot in (0, 1, abilities.HIDDEN_SLOT):
        if "".join(c for c in str(abilities.key_for(game, mon.id, slot) or "").upper() if c.isalpha()) == want:
            mon.ability_slot = slot
            return True
    if want in abilities.table(game):   # (a form our species table doesn't list - Hisuian Typhlosion's Frisk)
        mon.ability_override = want
        return True
    return False


def dress(game, mon, boss):
    """The boss as it bursts out: its nature and ability (for the battle and the catch)."""
    mon.nature = boss["nature"]
    set_ability(game, mon, boss["ability"])


def on_catch(game, boss_mon, mon):
    """A caught 7-star boss: Lv 100, its nature and ability, the Mightiest Mark worn as its title; caught once."""
    key = (getattr(boss_mon, "tera_row", None) or {}).get("seven")
    b = by_key(key) if key else None
    if b is None:
        return
    story = game.story_manager
    story.story_flags[FLAG] = list(story.story_flags.get(FLAG) or []) + [key]
    mon.level = 100
    dress(game, mon, b)
    mon.ribbons = list(getattr(mon, "ribbons", None) or []) + [MARK]
    mon.title = MARK
    mon.current_hp = mon.get_max_hp()

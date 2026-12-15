"""The Item Printer (Paldea gap G10, 12-15; Bulbapedia's "Item Printer" page, The Indigo Disk). Reese of the Blueberry
Science Club stands by it in the League Club Room: once you've given 200 BP to install it, she runs it for you.

A job turns TM Materials worth 100% into one item off Scarlet's table, and costs BP (5 / 4 / 3 / 3 by the printer's tier).
Run 1, 5 or 10 jobs at once; the materials are picked for you, as Scarlet's X does: the ones you have most of first, never
a Gimmighoul Coin. Upgrades (Reese): Great Ball 200 BP + 25 jobs (the 2x Item Bonus), Ultra Ball 500 BP + 75 jobs (the
Poke Ball Lotto), Master Ball 1,000 BP + 175 jobs + Terapagos caught (Stellar Tera Shards). Each job has a 2% chance to
start an unlocked bonus for the next 10 jobs.

Ours: Bottle Caps never come out (they're only sold by each region's Hyper Training vendor), nor any item our game doesn't
have; the Master Ball tier's "several of one item per job" is left out (final-pass list).

story_flags["pd_printer"] = {"tier": 0-4 (0: not installed), "jobs": n, "bonus": "" / "item" / "ball", "left": n}"""
import random

FLAG = "pd_printer"
TIERS = (("Poke Ball", 0, 0, 5), ("Great Ball", 200, 25, 4), ("Ultra Ball", 500, 75, 3), ("Master Ball", 1000, 175, 3))
INSTALL_BP = 200
BONUS_CHANCE, BONUS_JOBS = 0.02, 10
# The share of one job a material makes, at the Poke Ball tier (Bulbapedia); x1.2 at Great Ball, x1.5 at Ultra and Master.
_RATES = """3=Gimmighoul Coin
6=Magikarp Scales,Kricketot Shell,Scatterbug Powder,Mimikyu Scrap,Sandshrew Claw,Sentret Fur,Spinarak Thread,Volbeat Fluid,Illumise Fluid,Corphish Shell,Doduo Down,Smeargle Paint,Joltik Thread,Minior Shell
9=Psyduck Down,Drowzee Fur,Igglybuff Fluff,Mareep Wool,Hoppip Leaf,Sunkern Leaf,Wingull Feather,Surskit Syrup,Slakoth Fur,Azurill Fur,Barboach Slime,Starly Feather,Shinx Fang,Snover Berries,Petilil Leaf,Deerling Hair,Fletchling Feather,Yungoos Fur,Skwovet Fur,Lechonk Hair,Tarountula Thread,Nymble Claw,Wooper Slime,Ekans Fang,Hoothoot Feather,Poochyena Fang,Ducklett Feather,Morpeko Snack,Tyrogue Sweat,Chinchou Sparks,Snubbull Hair,Minccino Fur,Espurr Fur
12=Venonat Fang,Diglett Dirt,Meowth Fur,Mankey Fur,Growlithe Fur,Slowpoke Claw,Magnemite Screw,Grimer Toxin,Gastly Gas,Voltorb Sparks,Misdreavus Tears,Pineco Husk,Qwilfish Spines,Sneasel Claw,Teddiursa Claw,Houndour Fang,Phanpy Nail,Ralts Dust,Shroomish Spores,Makuhita Sweat,Meditite Sweat,Gulpin Mucus,Numel Lava,Cacnea Needle,Shuppet Scrap,Snorunt Fur,Buizel Fur,Shellos Mucus,Drifloon Gas,Stunky Fur,Bronzor Fragment,Bonsly Tears,Hippopotas Sand,Croagunk Poison,Finneon Scales,Basculin Fang,Sandile Claw,Gothita Eyelash,Foongus Spores,Tynamo Slime,Cubchoo Fur,Pawniard Blade,Rufflet Feather,Litleo Tuft,Flabébé Pollen,Skiddo Leaf,Bergmite Ice,Noibat Fur,Rockruff Rock,Mareanie Spike,Mudbray Mud,Fomantis Leaf,Salandit Gas,Bounsweet Sweat,Sandygast Sand,Chewtle Claw,Arrokuda Scales,Rookidee Feather,Toxel Sparks,Cufant Tarnish,Rolycoly Coal,Silicobra Sand,Snom Thread,Impidimp Hair,Sinistea Chip,Hatenna Dust,Rellor Mud,Greavard Wax,Flittle Down,Wiglett Sand,Smoliv Oil,Capsakid Seed,Tadbulb Mucus,Varoom Fume,Tandemaus Fur,Cetoddle Grease,Squawkabilly Feather,Flamigo Down,Nacli Salt,Shroodle Ink,Fidough Fur,Maschiff Fang,Bramblin Twig,Tinkatink Hair,Slugma Lava,Lotad Leaf,Seedot Stem,Chingling Fragment,Sewaddle Leaf,Phantump Twig,Plusle Fur,Minun Fur
15=Scyther Claw,Tauros Hair,Pichu Fur,Murkrow Bauble,Girafarig Fur,Heracross Claw,Swablu Fluff,Combee Honey,Pachirisu Fur,Cryogonal Ice,Skrelp Kelp,Clauncher Claw,Hawlucha Down,Dedenne Fur,Klefki Key,Crabrawler Shell,Oricorio Feather,Komala Claw,Bruxish Tooth,Pincurchin Spines,Applin Juice,Finizen Mucus,Pawmi Fur,Toedscool Flaps,Cleffa Fur,Bellsprout Vine,Koffing Gas,Grubbin Thread,Cutiefly Powder,Seel Fur,Skarmory Feather
18=Dunsparce Scales,Stantler Hair,Zangoose Claw,Seviper Fang,Alomomola Mucus,Oranguru Fur,Passimian Fur,Falinks Sweat,Indeedee Fur,Stonjourner Stone,Eiscue Down,Cyclizar Scales,Wattrel Feather,Glimmet Crystal,Geodude Fragment,Aipom Hair,Timburr Sweat,Litwick Soot,Cramorant Down,Poltchageist Powder,Cottonee Fluff,Scraggy Sweat,Golett Shard,Inkay Ink,Pikipek Feather,Dewpider Thread
21=Shellder Pearl,Torkoal Coal,Spoink Pearl,Tropius Leaf,Zorua Fur,Goomy Goo,Veluza Fillet,Vulpix Fur,Poliwag Slime,Yanma Spike,Swinub Hair,Feebas Scales,Vullaby Feather,Oddish Leaf,Solosis Gel,Comfey Flower
24=Luvdisc Scales,Riolu Fur,Dondozo Whisker,Charcadet Soot,Munchlax Fang,Gligar Fang,Nosepass Fragment,Duskull Fragment,Mienfoo Claw,Cranidos Spike,Shieldon Claw,Blitzle Mane Hair,Milcery Cream
30=Eevee Fur,Dratini Scales,Larvitar Claw,Sableye Gem,Bagon Scales,Gible Scales,Rotom Sparks,Axew Scales,Deino Scales,Larvesta Fuzz,Dreepy Powder,Orthworm Tarnish,Frigibax Scales,Tatsugiri Scales,Bombirdier Feather,Klawf Claw,Carbink Jewel,Jangmo-o Scales,Tentacool Stinger,Exeggcute Shell,Horsea Ink,Elekid Fur,Trapinch Shell
36=Delibird Parcel,Spiritomb Fragment,Rhyhorn Fang,Lapras Teardrop,Porygon Fragment,Drilbur Claw,Duraludon Tarnish
45=Ditto Goo,Happiny Dust,Magby Hair,Beldum Claw"""
RATE = {name: int(v) for line in _RATES.splitlines() for v, names in [line.split("=", 1)] for name in names.split(",")}
COIN = "Gimmighoul Coin"
# Scarlet's table (Bulbapedia): name, % chance, fewest, most. Stellar Tera Shards only at the Master Ball tier.
_STANDARD = """HP Up:1.0:1-3;Protein:1.0:1-3;Iron:1.0:1-3;Carbos:1.0:1-3;Calcium:1.0:1-3;Zinc:1.0:1-3;PP Up:1.0:1-5;PP Max:0.2:1-3;
Super Potion:1.0:1-5;Hyper Potion:1.0:1-5;Max Potion:1.0:1-5;Full Heal:1.0:1-5;Full Restore:1.0:1-5;Revive:1.0:1-5;Max Revive:1.0:1-5;
Ether:1.0:1-5;Max Ether:1.0:1-5;Elixir:1.0:1-5;Max Elixir:1.0:1-5;Normal Tera Shard:0.9:5-20;Fire Tera Shard:0.9:5-20;
Water Tera Shard:0.9:5-20;Electric Tera Shard:0.9:5-20;Grass Tera Shard:0.9:5-20;Ice Tera Shard:0.9:5-20;Fighting Tera Shard:0.9:5-20;
Poison Tera Shard:0.9:5-20;Ground Tera Shard:0.9:5-20;Flying Tera Shard:0.9:5-20;Psychic Tera Shard:0.9:5-20;Bug Tera Shard:0.9:5-20;
Rock Tera Shard:0.9:5-20;Ghost Tera Shard:0.9:5-20;Dragon Tera Shard:0.9:5-20;Dark Tera Shard:0.9:5-20;Steel Tera Shard:0.9:5-20;
Fairy Tera Shard:0.9:5-20;Stellar Tera Shard:0.5:3-15;Exp. Candy XS:2.0:5-15;Exp. Candy S:1.6:5-15;Exp. Candy M:1.6:5-15;
Exp. Candy L:0.75:3-10;Exp. Candy XL:0.75:1-5;Honey:2.0:5-10;Tiny Mushroom:2.0:5-10;Tiny Bamboo Shoot:2.0:5-10;Pretty Feather:2.0:5-10;
Pearl:1.6:5-10;Stardust:1.6:5-10;Big Bamboo Shoot:1.6:5-10;Big Mushroom:1.6:5-10;Rare Bone:1.6:5-10;Big Pearl:0.75:3-7;Nugget:0.75:3-7;
Star Piece:0.75:3-7;Balm Mushroom:0.75:3-7;Pearl String:0.75:2-5;Comet Shard:0.75:2-5;Big Nugget:1.4:2-5;Ability Capsule:0.3:1-3;
Ability Patch:0.5:1-2;Bottle Cap:0.3:1-3;Gold Bottle Cap:0.6:1-2;Sun Stone:0.5:1-3;Moon Stone:0.5:1-3;Fire Stone:0.5:1-3;
Thunder Stone:0.5:1-3;Water Stone:0.5:1-3;Leaf Stone:0.5:1-3;Shiny Stone:0.5:1-3;Dusk Stone:0.5:1-3;Dawn Stone:0.5:1-3;Ice Stone:0.5:1-3;
Everstone:0.5:1-3;Oval Stone:0.5:1-3;Metal Coat:0.4:1-2;King's Rock:0.5:1-2;Razor Claw:0.5:1-2;Cracked Pot:0.5:1-2;Chipped Pot:0.2:1-2;
Unremarkable Teacup:0.5:1-2;Masterpiece Teacup:0.5:1-2;Prism Scale:0.5:1-2;Razor Fang:0.5:1-2;Reaper Cloth:0.5:1-2;
Strawberry Sweet:0.9:1-2;Love Sweet:0.9:1-2;Berry Sweet:0.9:1-2;Clover Sweet:0.5:1-2;Flower Sweet:0.5:1-2;Star Sweet:0.4:1-2;
Ribbon Sweet:0.4:1-2;Electirizer:0.5:1-2;Magmarizer:0.5:1-2;Protector:0.5:1-2;Dragon Scale:0.5:1-2;Metal Alloy:0.5:1-2;Upgrade:0.5:1-2;
Dubious Disc:0.5:1-2;Silver Powder:0.5:1-2;Soft Sand:0.5:1-2;Hard Stone:0.5:1-2;Miracle Seed:0.5:1-2;Black Glasses:0.5:1-2;
Black Belt:0.5:1-2;Magnet:0.5:1-2;Mystic Water:0.5:1-2;Sharp Beak:0.5:1-2;Poison Barb:0.5:1-2;Never-Melt Ice:0.5:1-2;Spell Tag:0.5:1-2;
Twisted Spoon:0.5:1-2;Charcoal:0.5:1-2;Dragon Fang:0.5:1-2;Silk Scarf:0.5:1-2;Fairy Feather:0.5:1-2;Lucky Egg:0.6:1-2;
Black Sludge:0.5:1-2;Scope Lens:0.5:1-2;Toxic Orb:0.5:1-2;Flame Orb:0.5:1-2;Metronome:0.5:1-2;Air Balloon:0.5:1-2;Leftovers:0.5:1-2;
Light Clay:0.5:1-2;Safety Goggles:0.5:1-2;Heavy-Duty Boots:0.5:1-2;Covert Cloak:0.5:1-2;Loaded Dice:0.5:1-2;Amulet Coin:0.6:1-2;
Focus Band:0.5:1-2"""
# The Poke Ball Lotto (Bulbapedia): ball, % chance, how many.
_LOTTO = """Master Ball:0.75:1;Ultra Ball:2.05:5;Great Ball:12.5:5;Poke Ball:15.0:5;Safari Ball:1.75:1;Net Ball:1.85:5;Dive Ball:1.85:5;
Nest Ball:1.85:5;Repeat Ball:1.85:5;Timer Ball:1.85:5;Luxury Ball:10.0:5;Premier Ball:15.0:5;Dusk Ball:1.85:5;Heal Ball:12.5:5;
Quick Ball:1.85:5;Fast Ball:1.75:1;Level Ball:1.75:1;Lure Ball:1.75:1;Heavy Ball:1.75:1;Love Ball:1.75:1;Friend Ball:1.75:1;
Moon Ball:1.75:1;Sport Ball:1.75:1;Dream Ball:1.75:1;Beast Ball:1.75:1"""
NEVER = {"BOTTLE_CAP", "GOLD_BOTTLE_CAP"}   # (Hyper Training vendors only)


def key_of(name):
    """"Exp. Candy XS" -> EXP_CANDY_XS, "King's Rock" -> KINGS_ROCK, "Never-Melt Ice" -> NEVER_MELT_ICE."""
    return name.upper().replace(".", "").replace("'", "").replace("-", "_").replace(" ", "_").replace("__", "_")


def _table(text):
    out = []
    for part in text.replace("\n", "").split(";"):
        name, pct, n = part.split(":")
        lo, _, hi = n.partition("-")
        out.append((key_of(name), float(pct), int(lo), int(hi or lo)))
    return out


STANDARD, LOTTO = _table(_STANDARD), _table(_LOTTO)


def _known(key):
    from src.pokemon import items
    return key == "POKE_BALL" or bool(items.describe(key))


def standard(tier):
    return [r for r in STANDARD if r[0] not in NEVER and _known(r[0]) and (tier >= 4 or r[0] != "STELLAR_TERA_SHARD")]


def lotto():
    return [r for r in LOTTO if _known(r[0])]


# ------------------------------------------------------------------------------------------- the printer
def kept(story):
    k = story.story_flags.get(FLAG)
    if not isinstance(k, dict):
        k = story.story_flags[FLAG] = {"tier": 0, "jobs": 0, "bonus": "", "left": 0}
    return k


def rate(name, tier):
    p = RATE.get(name)
    if p is None:   # (a material Bulbapedia doesn't list: the common 12%)
        p = 12
    return int(p * (1.0, 1.0, 1.2, 1.5, 1.5)[tier] + 0.5)


def pick_materials(story, jobs, tier):
    """Scarlet's auto-pick: the materials you hold most of first (never a Gimmighoul Coin), enough for `jobs` x 100%.
    -> {material: how many}, or None if you haven't enough."""
    from src.world import paldea_lp
    have = sorted(((n, m) for m, n in paldea_lp.materials(story).items() if m != COIN and n > 0), reverse=True)
    need, used = 100 * jobs, {}
    for n, m in have:
        r = rate(m, tier)
        if r <= 0:
            continue
        take = min(n, -(-need // r))
        used[m] = take
        need -= take * r
        if need <= 0:
            return used
    return None


def cost(tier, jobs):
    return TIERS[max(0, tier - 1)][3] * jobs


def run(story, jobs, rng=random):
    """Prints `jobs` jobs (the materials and BP are taken here). -> ([(item key, how many)], bonus line or "") or a reason (str)."""
    from src.world import battle_points, paldea_lp
    k = kept(story)
    tier = k["tier"]
    if tier <= 0:
        return "not installed"
    used = pick_materials(story, jobs, tier)
    if used is None:
        return "materials"
    bp = cost(tier, jobs)
    if battle_points.bp(story) < bp:
        return "bp"
    battle_points.add_bp(story, -bp)
    for m, n in used.items():
        paldea_lp.add_material(story, m, -n)
    got, said = {}, ""
    for _ in range(jobs):
        if k["left"] > 0 and k["bonus"] == "ball":
            table = lotto()
        else:
            table = standard(tier)
        key, _pct, lo, hi = rng.choices(table, weights=[r[1] for r in table])[0]
        n = rng.randint(lo, hi)
        if k["left"] > 0 and k["bonus"] == "item":
            n *= 2
        got[key] = got.get(key, 0) + n
        if k["left"] > 0:
            k["left"] -= 1
            if not k["left"]:
                k["bonus"] = ""
        elif tier >= 2 and rng.random() < BONUS_CHANCE:
            k["bonus"] = rng.choice(["item", "ball"] if tier >= 3 else ["item"])
            k["left"] = BONUS_JOBS
            said = ("The printer is flashing yellow! The 2x Item Bonus is on for the next 10 jobs!" if k["bonus"] == "item" else
                    "The printer is flashing rainbow colours! The Poke Ball Lotto is on for the next 10 jobs!")
    k["jobs"] += jobs
    for key, n in got.items():
        if key == "POKE_BALL":
            story.balls_left = getattr(story, "balls_left", 0) + n
        else:
            story.add_item(key, n)
    return sorted(got.items()), said


def upgrade_due(story):
    """The next tier's (name, BP) once you've run enough jobs for it, else None."""
    k = kept(story)
    t = k["tier"]
    if t <= 0 or t >= len(TIERS):
        return None
    name, bp, jobs, _c = TIERS[t]
    if k["jobs"] < jobs or (t == 3 and not story.story_flags.get("pd_ud_done")):
        return None
    return name, bp


def _ask(state, title, rows, chose, lines):
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    game = state.game
    _say_then(state, list(lines), lambda: game.change_state(PickListState(game, state, title, rows, chose)))


def event(state, ev, lines, show):
    """Reese at the printer: install it, upgrade it, or run it."""
    from src.world import battle_points
    from src.pokemon import forms
    game = state.game
    story = game.story_manager
    k = kept(story)
    who = "Reese"

    def back(said):
        game.change_state(state)
        show(said)

    if k["tier"] <= 0:
        def install(yes):
            if not yes:
                return back([f"{who}: No rush! The printer will wait."])
            if battle_points.bp(story) < INSTALL_BP:
                return back([f"{who}: Hmm, you've got {battle_points.bp(story)} BP. Come back with {INSTALL_BP}!"])
            battle_points.add_bp(story, -INSTALL_BP)
            k["tier"] = 1
            back([f"{who}: Thanks a ton! One Item Printer, installed!",
                  f"{who}: Give it TM Materials and a few BP, and it prints you something random. Talk to me to use it!"])
        _ask(state, f"GIVE {INSTALL_BP} BP?", [("Yes", True), ("No", False)], install, list(lines or []) + [
            f"{who}: I'm Reese, from the Science Club. I built an Item Printer! It turns TM Materials into items.",
            f"{who}: ...But I need {INSTALL_BP} BP to get it running. Could you chip in?"])
        return True

    up = upgrade_due(story)
    rows = [("Print 1 (%d BP)" % cost(k["tier"], 1), 1), ("Print 5 (%d BP)" % cost(k["tier"], 5), 5),
            ("Print 10 (%d BP)" % cost(k["tier"], 10), 10)]
    if up:
        rows.append(("Upgrade to %s (%d BP)" % up, "up"))

    def chose(v):
        if v is None:
            return back([f"{who}: Come print anytime!"])
        if v == "up":
            name, bp = up
            if battle_points.bp(story) < bp:
                return back([f"{who}: The {name} upgrade needs {bp} BP. You've got {battle_points.bp(story)}."])
            battle_points.add_bp(story, -bp)
            k["tier"] += 1
            perk = {2: "Now it can do the 2x Item Bonus!", 3: "Now it can do the Poke Ball Lotto!",
                    4: "Now it can print Stellar Tera Shards!"}[k["tier"]]
            return back([f"{who}: Upgraded to the {name} model! Each job costs {TIERS[k['tier'] - 1][3]} BP now.", f"{who}: {perk}"])
        out = run(story, v)
        if out == "materials":
            return back([f"{who}: Not enough TM Materials for {v} job{'s' if v > 1 else ''}. Each one needs 100% worth!"])
        if out == "bp":
            return back([f"{who}: That's {cost(k['tier'], v)} BP. You've got {battle_points.bp(story)}."])
        got, bonus = out
        names = [f"{'Poke Ball' if key == 'POKE_BALL' else forms.item_label(key)} x{n}" for key, n in got]
        said = ["Whirr... clunk! The printer printed:"] + [", ".join(names[i:i + 3]) for i in range(0, len(names), 3)]
        back(said + ([bonus] if bonus else []))
    head = "ITEM PRINTER (%s)" % TIERS[k["tier"] - 1][0].upper()
    _ask(state, head, rows, chose, list(lines or []) + [f"{who}: The Item Printer's ready! How many jobs?"
                                                        + (f" ({k['left']} bonus jobs left!)" if k["left"] else "")])
    return True

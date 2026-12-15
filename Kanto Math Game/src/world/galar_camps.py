"""Visiting other Trainers' camps in Galar (canon gap G16, 12-15; Jordan's review 12-15: "an offline version").

Shield's own offline camps (Bulbapedia's "Pokemon Camp", Visiting camps; the names and nicknames are the file's own too -
pokecamp_npccamp): one on each of Routes 3-10, each by its tent where Shield's file stands it (z_r0N_Road_Tent_0, its turn
kept) with its camper in front: ROUTE. Who's there, their key ingredient, the Berries they may add, their Pokemon.
Online in Shield you also find other players' tents about the Wild Area, the Isle of Armor and the Crown Tundra: here
game people camp there instead - WILD_SPOTS' tents, whose camp each is changing daily (ours): the story's people once
you've beaten or met them (HOSTS) and the Gym Challengers of Shield's tournaments, each with their own tournament team
(assets/data/galar_cup.json). As in Shield, the tent is all you see from outside.

In a camp (src/states/galar_camp.py CampVisitState): chat, meet each Pokemon, play together (once a day a camp), and cook
together (once a day a camp): the camp's key ingredient, your Berries (1-10) and each camper's. Exp. is greater with
others (Bulbapedia gives no number: a tenth more each, ours); their Pokemon may give you an item after (no rate given: ours).
Map: town_map["camps"] = [{"who" or "spot", "at": [x, y] (the tent's middle, tiles), "yaw", "model", "by": [x, y], "fire": [dx, dy] (optional)}]; the
tents stand on the live 3D map (props()). Built by dev/builders/town_maps/galar_camps.py.
"""
import datetime
import random as random_mod

CH, OR, PE, CE, AS, LE, PS, RA = ("CHERI_BERRY", "ORAN_BERRY", "PECHA_BERRY", "CHESTO_BERRY", "ASPEAR_BERRY", "LEPPA_BERRY",
                                  "PERSIM_BERRY", "RAWST_BERRY")
_R6, _R7 = [[OR] * 2, [CE] * 2, [PS] * 2], [[PE] * 3, [AS] * 3]
# who: (place, key ingredient, campers [(name, sheet, [Berry choices])], Pokemon [(id, nickname, whose)], chat lines)
ROUTE = {
    "becca": ("Route 3", "PRECOOKED_BURGER", [("Becca", "kx_schoolgirl.png", [[OR], [CH]])],
              [(37, "Pixi", 0), (835, "Corzee", 0), (759, "Stuffers", 0), (43, "Oddball", 0), (831, "Floof", 0), (761, "Bonbon", 0)],
              ["Becca: I'm camping out with my Pokemon! Curry tastes better outdoors.",
               "Becca: Floof's the softest pillow in all of Galar. Don't tell the others I said so!"]),
    "molly": ("Route 4", "PASTA", [("Molly", "kx_backpacker.png", [[LE]]), ("Susan", "kx_preschooler_f.png", [[LE], [CH]])],
              [(868, "Saucery", 0), (743, "Bombee", 0), (280, "Raltsy", 0), (517, "Mumu", 0), (436, "Bronze", 0), (527, "Woo Me", 0),
               (25, "Pikastu", 1)],
              ["Molly: Turffield's just up the hill. I always stop here first, for the view over the farms.",
               "Susan: Pikastu ran off with a whole plate of pasta yesterday! We had to laugh."]),
    "harrison": ("Route 5", "MIXED_MUSHROOMS", [("Harrison", "gl_breeder_m.png", [[CE], [PS]])],
                 [(172, "Chu", 0), (360, "Woah", 0), (406, "Bud", 0), (173, "Cleff", 0), (175, "Eggy", 0), (446, "Munster", 0)],
                 ["Harrison: Raising Pokemon is all about patience. The Nursery up the hill knows that best.",
                  "Harrison: These little ones all hatched on this very route. Munster eats for the lot of them!"]),
    "cam": ("Route 6", "FRIED_FOOD", [("Cam", "kx_backpacker.png", _R6), ("Jervis", "kx_hiker.png", _R6), ("Arvis", "kx_hiker.png", _R6)],
            [(236, "Tyregent", 0), (749, "Mudbeast", 0), (106, "Kickoff", 0), (107, "Knuckles", 0), (237, "Roundhouse", 0),
             (66, "Chokehold", 0), (208, "Cold Steel", 1), (533, "Durr", 2)],
            ["Cam: Train hard, eat hard, sleep hard. That's camp life!",
             "Jervis: Cold Steel won't fit in the tent. We tried. We needed a new tent.",
             "Arvis: Durr carries all our bags up the hill, and then asks for more!"]),
    "renee": ("Route 7", "SALAD_MIX", [("Renee", "gl_madame.png", _R7), ("Isaac", "kx_schoolboy.png", _R7), ("Athena", "kx_schoolgirl.png", _R7)],
              [(2019, "Meowrauder", 0), (2019, "King Cnat", 0), (2019, "Mrrrarald", 0), (2019, "Meo the Red", 0), (2019, "Mragnar", 0),
               (2019, "Mjorn", 0), (2010, "Myalola", 1), (52, "Meow", 2)],
              ["Renee: Six Galarian Meowth, dear, and every one a mighty raider - of my picnic basket.",
               "Isaac: Mine's from Alola! Myalola thinks the snow up ahead is a trick.",
               "Athena: I just called mine Meow. It's a good name!"]),
    "lisa": ("Route 8", "INSTANT_NOODLES", [("Lisa", "kx_lass.png", [[OR] * 3, [CH] * 3]), ("Kay", "gl_dancer_f.png", [[CH] * 3, [PS] * 3]),
                                            ("Sara", "kx_beauty.png", [[OR] * 3, [CH] * 3, [PS] * 3])],
             [(133, "Veevee", 0), (136, "Flame", 0), (134, "Aqua", 0), (135, "Bolt", 0), (197, "Reaper", 0), (196, "Esper", 0),
              (471, "Glacia", 1), (470, "Leaf", 2)],
             ["Lisa: We've got one of nearly everything Eevee can be. Veevee's still making up its mind.",
              "Kay: Glacia can't wait for Circhester. It's all snow from there on!",
              "Sara: Leaf finds the sunny spot in any camp. Pitch your tent where Leaf naps!"]),
    "stephan": ("Route 9", "SPICE_MIX", [("Stephan", "pt_policeman.png", [[OR, PS], [CH, AS], [PS, OR]])],
                [(58, "Growlie", 0), (59, "The Beast", 0), (836, "Hunden", 0), (448, "Brave", 0), (447, "Rio", 0), (576, "Astral", 0)],
                ["Stephan: Off duty, officer's honour! Though this lot never stop patrolling.",
                 "Stephan: Spikemuth's south across the bay. Mind Team Yell down there."]),
    "tristan": ("Route 10", "BRITTLE_BONES", [("Tristan", "kx_hiker.png", [[LE, LE, CH], [LE, LE, RA]])],
                [(870, "Dee", 0), (866, "Rimemaster", 0), (877, "Moar", 0), (865, "Excalibur", 0), (2025, "Lord Weezing", 0),
                 (2021, "Rapidazzle", 0)],
                ["Tristan: A camp in the snow! Nothing beats a hot curry up here.",
                 "Tristan: Next stop Wyndon, and the Champion Cup. Eat up - you'll need it!"]),
}
# The daily tents: spot -> the map it's on (the builder stands them; Shield: anywhere in these three).
PLACES = {"GALAR_ROUTE_3", "GALAR_ROUTE_4", "GALAR_ROUTE_5", "STOW_ON_SIDE", "GALAR_ROUTE_7", "GALAR_ROUTE_8", "GALAR_ROUTE_9",
          "GALAR_ROUTE_10", "WILD_AREA", "WILD_AREA_NORTH", "ISLE_OF_ARMOR", "CROWN_TUNDRA"}   # (the maps with "camps")
WILD_SPOTS = ("rolling", "axewell", "hills", "honor", "tundra")
# The story's people (name, sheet, when - galar_card.unlocked's tokens -, key ingredient, chat lines). Teams: galar_cup.json's, or TEAMS.
HOSTS = [
    ("Sonia", "gl_sonia.png", "", "BREAD", ["Sonia: Field work! Yamper does the digging and I do the writing up.",
                                            "Sonia: Gran says a good researcher never skips lunch. So - curry?"]),
    ("Hop", "gl_hop.png", "b:1", "SAUSAGES", ["Hop: Mate! Fancy finding you out here!", "Hop: Lee never could follow a map to a camp. I had to fetch him every time!"]),
    ("Marnie", "gl_marnie.png", "b:1", "FRIED_FOOD", ["Marnie: Oh, it's you. Pull up a seat. Team Yell don't know I'm here, so keep it down.",
                                                      "Marnie: Morpeko's only this nice before dinner. Best get cookin'."]),
    ("Milo", "gl_milo.png", "B:GRASS", "SALAD_MIX", ["Milo: Everything in this salad's from my own fields, you know.", "Milo: The Wooloo are minding themselves today. I hope."]),
    ("Nessa", "gl_nessa.png", "B:WATER", "COCONUT_MILK", ["Nessa: No cameras, no crowds. Just me, my team and the water.", "Nessa: Drednaw's a softie once it's had its tea."]),
    ("Kabu", "gl_kabu.png", "B:FIRE", "SPICE_MIX", ["Kabu: I was up before dawn for a run. Now we rest. Rest is training too!", "Kabu: A fire must be fed steadily. The same is true of a team."]),
    ("Bea", "gl_bea.png", "B:FIGHTING", "BOILED_EGG", ["Bea: I'm on my day off. I have done only two hundred kicks.", "Bea: ...Are there sweets for after? I only ask on Machamp's behalf."]),
    ("Allister", "gl_allister.png", "B:GHOST", "MIXED_MUSHROOMS", ["Allister: Oh... um... hello... You can stay... if you like...", "Allister: Gengar says... you smell nice... It means the curry..."]),
    ("Opal", "gl_opal.png", "B:FAIRY", "FRESH_CREAM", ["Opal: Sleeping under canvas at eighty-eight, child! It keeps me young.", "Opal: Your tent could do with a touch more pink."]),
    ("Gordie", "gl_gordie.png", "B:ROCK", "PACK_OF_POTATOES", ["Gordie: Solid ground, solid team, solid lunch!", "Gordie: My mum's curry is better. Never tell her I said it."]),
    ("Melony", "gl_melony.png", "B:ICE", "MOOMOO_CHEESE", ["Melony: Come in, come in, you must be frozen! Have you eaten?", "Melony: Lapras gave all the little ones a ride before lunch."]),
    ("Piers", "gl_piers.png", "B:DARK", "INSTANT_NOODLES", ["Piers: Just me, an acoustic and a pot o' noodles. Proper peaceful, this.", "Piers: Obstagoon sings the low parts. You should hear us."]),
    ("Raihan", "gl_raihan.png", "B:DRAGON", "BRITTLE_BONES", ["Raihan: Perfect timing! Get in the photo. Now look surprised!", "Raihan: Sun, sand, rain... Wild Area weather suits my team just fine."]),
    ("Bede", "gl_bede.png", "champ", "FRUIT_BUNCH", ["Bede: I suppose you may sit. Hatterene seems to tolerate you.", "Bede: Miss Opal says camping builds character. Mine was quite built already."]),
    ("Leon", "gl_leon.png", "champ", "SMOKE_POKE_TAIL", ["Leon: Hello, Champion! I was on my way to Wyndon. ...This isn't Wyndon, is it?", "Leon: Charizard does the fire, I do the stirring. We're a champion team!"]),
]
TEAMS = {"Sonia": [835], "Opal": [2025, 303, 468, 869]}
CHALLENGER_F, CHALLENGER_M = "kx_ace_f.png", "kx_ace_m.png"
_CHAL = [("%s: I'm a Gym Challenger too! Well met. Rest your legs a while.", "%s: We train all morning and cook all afternoon."),
         ("%s: You're the one everybody's talking about! Come on in.", "%s: One day we'll meet at Wyndon Stadium. Today, curry!")]
_CHAL_KEYS = ("PASTA", "BREAD", "TIN_OF_BEANS", "SAUSAGES", "PACKAGED_CURRY", "FANCY_APPLE")
BOX_LEGENDS = (888, 889, 890)
MEETING = ("looks full of beans today", "is having a lovely time", "seems very relaxed", "looks rather elegant", "is in a good mood",
           "looks ever so tough", "is as playful as can be", "looks brilliant in this light")
PLAY_FRIEND, PLAY_EXP = 3, 0.05   # (playing: friendship, share of a level - ours; Shield's page gives no numbers)
MATE_EXP = 0.1                    # (each other cook: a tenth more Exp. - ours)
GIFT_CHANCE = 0.1                 # (their Pokemon gives you something after curry - ours)


def today():
    return datetime.date.today().isoformat()


def _team(game, name):
    if name in TEAMS:
        return list(TEAMS[name])
    from src.world import galar_cup
    ts = [t for t in galar_cup.data(game)["trainers"] if t["name"] == name]
    v = str(game.story_manager.story_flags.get("galar_version") or "SHIELD").upper()
    start = game.story_manager.story_flags.get("starter_galar")
    ts = [t for t in ts if t.get("version") in (None, v)] or ts
    ts = [t for t in ts if t.get("starter") in (None, start)] or ts
    return [m["id"] for m in ts[0]["team"] if m["id"] not in BOX_LEGENDS] if ts else []


def _challengers(game):
    from src.world import galar_cup
    out = {}
    for t in galar_cup.data(game)["trainers"]:
        if t.get("class") == "GYM_CHALLENGER":
            out.setdefault(t["name"], str(t.get("sprite") or "").endswith("_f.png"))
    return sorted(out.items())


def daily(game, day=None):
    """{spot: camp} today: who camps at each of the daily tents (the same all day; nobody twice; at least one story person)."""
    from src.world import galar_card
    story = game.story_manager
    day = day or today()
    rng = random_mod.Random("camps:" + day)
    known = [h for h in HOSTS if galar_card.unlocked(story, h[2])]
    rng.shuffle(known)
    chal = _challengers(game)
    rng.shuffle(chal)
    n = min(len(known), 1 + rng.randint(1, 2))
    folk = [dict(name=h[0], sheet=h[1], key=h[3], lines=list(h[4])) for h in known[:n]]
    for name, f in chal[:len(WILD_SPOTS) - n]:
        folk.append(dict(name=name, sheet=CHALLENGER_F if f else CHALLENGER_M, key=rng.choice(_CHAL_KEYS),
                         lines=[s % name for s in rng.choice(_CHAL)]))
    rng.shuffle(folk)
    out = {}
    for spot, p in zip(WILD_SPOTS, folk):
        berries = [[b] * rng.randint(1, 3) for b in rng.sample([CH, OR, PE, CE, AS, LE, PS, RA], 3)]
        out[spot] = {"id": "wild_" + spot, "place": "", "key": p["key"], "campers": [(p["name"], p["sheet"], berries)],
                     "mons": [(i, None, 0) for i in _team(game, p["name"])], "lines": p["lines"]}
    return out


def camp(game, ev, day=None):
    """The camp a map person's event (or a tent's record) names: {id, place, key, campers, mons, lines}, or None."""
    if ev.get("who") in ROUTE:
        place, key, campers, mons, lines = ROUTE[ev["who"]]
        return {"id": ev["who"], "place": place, "key": key, "campers": campers, "mons": mons, "lines": lines}
    return daily(game, day).get(ev.get("spot"))


def host(c):
    return c["campers"][0][0]


def adds(c, mine, rng=random_mod):
    """What each camper adds: [(name, [Berries])] - the choice sharing most with yours ("depend on the Berries the player
    chooses", Bulbapedia; how is not known: ours), a tie at random."""
    out = []
    for name, _sheet, choices in c["campers"]:
        k = [sum(1 for b in ch if b in mine) for ch in choices]
        out.append((name, list(rng.choice([ch for ch, v in zip(choices, k) if v == max(k)]))))
    return out


def mon_name(game, m):
    form = (game.loader.area_data.get("FORM_MAP", {}) or {}).get(str(m[0])) or {}
    sp = str(form.get("name") or game.loader.fetch_specific(int(m[0])).get("name", "")).title()
    return "%s (%s)" % (m[1], sp) if m[1] else sp


def used(story, c, what):
    return story.story_flags.get("gl_visit_%s_%s" % (what, c["id"])) == today()


def mark(story, c, what):
    story.story_flags["gl_visit_%s_%s" % (what, c["id"])] = today()


def play(game):
    """Your team plays with the camp's: friendship and a little Exp. Returns the lines."""
    from src.pokemon import moves as movelib, items
    from src.world import levels
    story = game.story_manager
    cap = levels.xp_cap(story)
    lines = []
    for p in story.player_team:
        if not p or getattr(p, "is_egg", False):
            continue
        items.friend_gain(p, PLAY_FRIEND)
        if p.level < cap:
            old = p.level
            if p.gain_xp(max(1, int(p.xp_to_next * PLAY_EXP)), cap):
                lines.append("%s grew to Lv %d!" % (p.display_name.upper(), p.level))
                lines.extend(movelib.learn_new_moves(game, p, old))
    return lines


def mate_gift(game, c, rng=random_mod):
    """After cooking together: maybe one of their Pokemon gives you something. (name, item) or None."""
    if not c["mons"] or rng.random() >= GIFT_CHANCE:
        return None
    from src.world import galar_curry as gc
    story = game.story_manager
    pool = gc.gift_pool(story.current_area_key)
    keys = sorted(pool)
    item = rng.choices(keys, [pool[k] for k in keys])[0]
    story.add_item(item, 1)
    m = rng.choice(c["mons"])
    return m[1] or mon_name(game, m), item


def visit(state, ev):
    from src.states.galar_camp import CampVisitState
    c = camp(state.game, ev)
    if c is None:
        return
    if hasattr(state, "is_resuming"):
        state.is_resuming = True
    rec = next((r for r in _records(state) if (r.get("who"), r.get("spot")) == (ev.get("who"), ev.get("spot"))), None)
    state.game.change_state(CampVisitState(state.game, state, c, rec))


def event(state_, ev, lines, show):
    """A camper (or a daily tent): would you like to visit? YES: the camp (CampVisitState)."""
    from src.world import galar_jobs
    story = state_.game.story_manager
    c = camp(state_.game, ev)
    if c is None:
        return show(["(The tent's empty. Nobody's about.)"])
    who = host(c)
    if ev.get("spot"):
        hello = ["You've found %s's Pokemon Camp!" % who]
    else:
        hello = [c["lines"][0]]
        if c["id"] == "becca" and not story.story_flags.get("gl_r3_berry"):   # (her Cheri Berry, as before)
            story.story_flags["gl_r3_berry"] = True
            story.add_item(CH, 1)
            hello += ["Becca: Here, I picked too many of these.", "You received a Cheri Berry!"]
    hello.append("Would you like to visit %s's Pokemon Camp?" % who)
    galar_jobs._pick(state_, ("%s'S CAMP" % who).upper(), [("YES", True), ("NO", None)],
                     lambda v: v and visit(state_, ev), hello)
    return True


def _records(state):
    """The map's camps, outdoors on a walked Galar map; else []."""
    key = str(getattr(state, "area_key", "") or "")
    if key not in PLACES or getattr(state, "room", None) or (hasattr(state, "_here_art") and state._here_art().get("indoors")):
        return []
    from src.states.overworld.walk_town import custom
    return (custom(state.game).get(key) or {}).get("camps") or []


def props(state, sc, h):
    """The tents on the map: [(prop, (x, y, z), flip, (yaw, tilt, scale))]."""
    recs = _records(state)
    if not recs:
        return []
    from src.dungeon import live3d
    out = []
    for r in recs:
        p = live3d.prop(state.game, "gl_camp_" + r.get("model", "tent01"))
        if p is not None:
            (x, y), by = r["at"], r["by"]
            hy = h(*by)   # (the scene's own ground under the tent, by the height where you stand)
            hy = min(sc.surfaces(int(round(x)), int(round(y))) or [hy], key=lambda v: abs(v - hy))
            out.append((p, (x + 0.5, hy, sc.wz(x, y) + 0.5), False, (float(r.get("yaw") or 0.0), 0.0, 1.0)))
    return out

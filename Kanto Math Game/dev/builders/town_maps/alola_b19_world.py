# Alola batch 19, the world side (12-01; Jordan via the hub: every left-out item built before Alola closes). Run by
# alola.py near its end, in its own namespace (MAPS, GEO and every helper there). Facts from Bulbapedia's USUM walkthrough
# (parts 5, 7, 9-11, 34) and its place pages, Sun and Moon's parts 29-30 for the UB Task Force; game text in our words.
# The world-side logic is src/world/alola_side.py (wild_flag, buyer, daily_berry, fossil_shop, fossil_restore).
import numpy as _np19

_SIDE19 = "world:alola_side:"


def _opts19(m):
    for o in m.get("people") or []:
        for c in (o if isinstance(o, list) else [o]):
            if isinstance(c, dict):
                yield c


def _roomy(m, x, y, need=8):
    """The open tile nearest (x, y) with `need` of its eight neighbours open too (someone stood there blocks no path);
    else the nearest open tile."""
    rows = m["art"]
    H, W = len(rows), len(rows[0])
    ok = lambda a, b: 0 <= b < H and 0 <= a < W and rows[b][a] in '."s'   # noqa: E731
    cand = [(a, b) for b in range(H) for a in range(W) if ok(a, b)
            and sum(ok(a + i, b + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j) >= need]
    if not cand:
        return _art_near(m, x, y)
    return min(cand, key=lambda t: (abs(t[0] - x) + abs(t[1] - y), t[1], t[0]))


def _mid(m):
    """The middle of a map's open ground."""
    cells = [(a, b) for b, r in enumerate(m["art"]) for a, c in enumerate(r) if c in '."s']
    return sum(a for a, _b in cells) // len(cells), sum(b for _a, b in cells) // len(cells)


def _water_near(m, x, y):
    return min(((a, b) for b, r in enumerate(m["art"]) for a, c in enumerate(r) if c == "o"),
               key=lambda t: (abs(t[0] - x) + abs(t[1] - y), t[1], t[0]))


def _fighter(text, look, flag, cond, hello, battle, after):
    """Someone who battles you once when you talk to them (then their after-line)."""
    return [{"text": text, "action": "EVENT", "_look": look, "condition": list(cond) + ["not:" + flag],
             "event": {"lines": list(hello), "flag": flag, "battle": battle}},
            _say(text, after, _look=look, condition=list(cond) + [flag])]


# ------------------------------------------------------------------------------------------ 1-2. Hau'oli Shopping Mall
# USUM part 5 / the Hau'oli page: by day an Ace Trainer gives five Great Balls for watching the Alola Ride Show through
# (and, after Olivia's grand trial, a Max Potion for sorting out the Bewear costume show's trouble); by night the Janitor
# gives TM48 Round (ours: TM256) once all the trash is picked up - four bits of it about the mall, at night only.
# Antiquities of the Ages' left clerk sells the Red and Blue Orbs too ($10,000 each, as the Sinnoh orbs).
_mall = HAUOLI_CITY["rooms"]["mall"]
_TRASH = ["al_mall_trash_%d" % i for i in range(1, 5)]
for _i, (_tx, _ty) in enumerate(((4, 12), (35, 12), (4, 23), (35, 23))):
    _add_person(_mall, *_roomy(_mall, _tx, _ty, 5), {
        "text": "Trash", "action": "EVENT", "no_tag": True, "_look": "sheet:b2_item_ball.png",
        "condition": ["time:night", "not:" + _TRASH[_i]],
        "event": {"lines": ["(Someone left a wrapper lying on the floor. You pick it up.)"], "flag": _TRASH[_i]}})
_add_person(_mall, *_roomy(_mall, 28, 22), [
    _say("Janitor", "Janitor: Shopping's done for the day. Now it's the mess's turn... I'm off duty till nightfall.",
         _look="sheet:kx_worker_2.png", condition=["time:day"]),
    {"text": "Janitor", "action": "EVENT", "_look": "sheet:kx_worker_2.png",
     "condition": ["time:night", "not:al_mall_round"] + _TRASH,
     "event": {"lines": ["Janitor: You picked up every scrap? The mall's spotless! Take this, with my thanks.",
                         "{player_name} received TM Round!"], "gift_item": {"TM256": 1}, "flag": "al_mall_round"}},
    _say("Janitor", "Janitor: Folks drop wrappers all over the mall at night. If you spot any, pick them up, would you?",
         _look="sheet:kx_worker_2.png", condition=["time:night", "not:al_mall_round"]),
    _say("Janitor", "Janitor: Thanks to you the floor's clean enough to eat malasadas off!", _look="sheet:kx_worker_2.png",
         condition=["time:night", "al_mall_round"])])
_add_person(_mall, *_roomy(_mall, 10, 22), [
    {"text": "Ace Trainer", "action": "EVENT", "_look": "sheet:kx_ace_f.png", "condition": ["time:day", "not:al_mall_rideshow"],
     "event": {"lines": ["(The Alola Ride Show is on! Tauros charges, Lapras glides, Charizard swoops over the crowd...)",
                         "Ace Trainer: You watched the whole show? A true fan! Here - for your own Poke Rides.",
                         "{player_name} received five Great Balls!"],
               "gift_item": {"GREAT_BALL": 5}, "flag": "al_mall_rideshow"}},
    {"text": "Ace Trainer", "action": "EVENT", "_look": "sheet:kx_ace_f.png",
     "condition": ["time:day", "al_mall_rideshow", AKALA_DONE, "not:al_mall_bewear"],
     "event": {"lines": ["(Today's costume show stars a Bewear... which hugs everyone a bit too hard. You calm it down.)",
                         "Ace Trainer: Phew, thank you! That Bewear suit gets carried away. Take this for your trouble.",
                         "{player_name} received a Max Potion!"],
               "gift_item": {"MAX_POTION": 1}, "flag": "al_mall_bewear"}},
    _say("Ace Trainer", "Ace Trainer: The Ride Show runs every day. Come back in daylight!", _look="sheet:kx_ace_f.png",
         condition=["time:night"]),
    _say("Ace Trainer", "Ace Trainer: Poke Rides are the best part of living in Alola!", _look="sheet:kx_ace_f.png",
         condition=["time:day", "al_mall_rideshow"])])
for _c in _opts19(_mall):
    if _c.get("text") == "Antiques":
        _c["event"]["stock"] = list(_c["event"]["stock"]) + ["RED_ORB", "BLUE_ORB"]


# ---------------------------------------------------------------------------------------------------- 3. Paniola Town
# USUM part 7: the Breeder's Miltank at the stand west of Kiawe's house - a free Moomoo Milk once a day; the old man by
# the Center buys one item a day for $5,000 (which item: Bulbapedia only says Poke Balls, healing items and valuables -
# the list below is ours), then he's gone till tomorrow.
_add_person(PANIOLA_TOWN, *_art_near(PANIOLA_TOWN, 7, 14), {
    "text": "Miltank", "action": "EVENT", "_look": "mon:241", "no_tag": True,
    "event": {"lines": ["Miltank: Mooo! (It gives a contented moo.)",
                        "Breeder: My Miltank likes you! Here's a bottle of today's milk.",
                        "{player_name} received a Moomoo Milk!"],
              "daily": True, "flag": "al_paniola_milk", "gift_item": {"MOOMOO_MILK": 1},
              "done": ["Breeder: That's all the milk for today. Come back tomorrow!"]}})
_add_person(PANIOLA_TOWN, *_art_near(PANIOLA_TOWN, 9, 15), _say(
    "Pokemon Breeder", "Breeder: Talk to my Miltank once a day - she'll share a bottle of Moomoo Milk!",
    _look="sheet:kx_breeder_m.png"))
_add_person(PANIOLA_TOWN, *_art_near(PANIOLA_TOWN, 31, 13), {
    "text": "Old man", "action": "EVENT", "_look": "sheet:kx_gentleman.png", "condition": [_SIDE19 + "buyer_here"],
    "event": {"lines": ["Old man: You there, young Trainer! I'm hunting for something today."], "world": "alola_side",
              "buyer": {"key": "al_paniola_buyer", "price": 5000,
                        "items": ["GREAT_BALL", "ULTRA_BALL", "QUICK_BALL", "DUSK_BALL", "NEST_BALL", "HYPER_POTION",
                                  "MAX_POTION", "FULL_HEAL", "REVIVE", "ELIXIR", "PEARL", "STARDUST", "TINY_MUSHROOM"]}}})


# ---------------------------------------------------------------------------------------------------- 4. Royal Avenue
# USUM part 9 / the Royal Avenue page. Room 143 (door 308) is the Malasada Shop (the same layout as Hau'oli's), room 155
# (door 304, next to it) the Pokemon Fan Club, USUM's own.
_mala = ROYAL_AVENUE["rooms"]["house_143"]
_add_person(_mala, *_art_near(_mala, 8, 4), [
    {"text": "Mala", "action": "EVENT", "_look": "sheet:kx_waitress.png", "condition": ["has_item:MOOMOO_MILK", "not:al_mala_swap"],
     "event": {"lines": ["Mala: Is that Moomoo Milk? It makes the fluffiest dough! Swap you for a Big Malasada?",
                         "{player_name} handed over the Moomoo Milk."],
               "take_item": {"MOOMOO_MILK": 1}, "gift_item": {"BIG_MALASADA": 1}, "flag": "al_mala_swap"}},
    _say("Mala", "Mala: Bring me a bottle of Moomoo Milk sometime - I'll make it worth your while!", _look="sheet:kx_waitress.png",
         condition=["not:al_mala_swap"]),
    _say("Mala", "Mala: That milk made a perfect batch. Malasadas are life!", _look="sheet:kx_waitress.png",
         condition=["al_mala_swap"])])
_add_person(_mala, *_art_near(_mala, 10, 4), {
    "text": "Malasada counter", "action": "EVENT", "_look": "sheet:kx_waitress.png",
    "event": {"lines": ["Attendant: Big Malasadas, fresh from the fryer! One heals any status problem."],
              "stock": ["BIG_MALASADA"]}})
_fan = ROYAL_AVENUE["rooms"]["house_155"]
_add_person(_fan, *_art_near(_fan, 8, 3), [
    _say("Fan Club Chairman", "Chairman: Welcome to the Pokemon Fan Club! Your lead Pokemon adores you - it shows! "
         "Have its picture taken at the Photo Club in Hau'oli City!", _look="sheet:b2_c44.png", condition=["lead_friend:255"]),
    _say("Fan Club Chairman", "Chairman: Welcome to the Pokemon Fan Club! Spend more time with your lead Pokemon - when it "
         "loves you with all its heart, come and show me!", _look="sheet:b2_c44.png", condition=["not:lead_friend:255"])])

# Outside: Youngster Kenway (after the trip to Ultra Megalopolis: Lycanroc Lv. 48, a Dawn Stone); the man down the well
# in front of the Malasada Shop (an Iron, if you own up to a Protein); the Black Belt with Tigrudo the Incineroar (a
# Power Belt, if you carry TM62 Acrobatics - ours TM014) and the one with Macho 'Mon the Machamp (TM08 Bulk Up - ours
# TM064 - for a Coba Berry, after Tigrudo's).
_add_person(ROYAL_AVENUE, *_roomy(ROYAL_AVENUE, 12, 45), _fighter(
    "Youngster Kenway", "sheet:kx_youngster.png", "al_ra_kenway", [ALTAR_RITE],
    ["Kenway: You've been through an Ultra Wormhole? Then you're the one to test my partner!"],
    _fight("Youngster Kenway", "YOUNGSTER", "sm_youngster_gen7.png", [745], [48],
           {745: ["ROCK-SLIDE", "CRUNCH", "ACCELEROCK", "STONE-EDGE"]}, "Kenway: Wow... Here, a Dawn Stone. I found it, but "
           "you'll put it to better use!", balls=2, rewards={"balls": 2, "DAWN_STONE": 1}),
    "Kenway: Lycanroc and I will catch up with you someday."))
_add_person(ROYAL_AVENUE, *_art_near(ROYAL_AVENUE, 45, 43), [
    {"text": "Man in the well", "action": "EVENT", "_look": "sheet:kx_man.png", "condition": ["has_item:PROTEIN", "not:al_ra_well"],
     "event": {"lines": ["Man in the well: Ow... Somebody dropped a Protein down here. Was it you?",
                         "(You own up to it.)",
                         "Man in the well: Honest, huh? I like that. Have an Iron to go with it.",
                         "{player_name} received an Iron!"], "gift_item": {"IRON": 1}, "flag": "al_ra_well"}},
    _say("Man in the well", "Man in the well: Hello up there! Lose anything down a well lately?", _look="sheet:kx_man.png",
         condition=["not:al_ra_well"]),
    _say("Man in the well", "Man in the well: It's cool down here. Nice and quiet.", _look="sheet:kx_man.png",
         condition=["al_ra_well"])])
_add_person(ROYAL_AVENUE, *_roomy(ROYAL_AVENUE, 54, 44), [
    {"text": "Black Belt", "action": "EVENT", "_look": "sheet:kx_blackbelt.png", "condition": ["has_item:TM014", "not:al_ra_tigrudo"],
     "event": {"lines": ["Black Belt: Tigrudo's been aching to learn Acrobatics... and you carry that TM! Seeing it is "
                         "enough to fire him up. Take this belt - it's helped us train.",
                         "{player_name} received a Power Belt!"], "gift_item": {"POWER_BELT": 1}, "flag": "al_ra_tigrudo"}},
    _say("Black Belt", "Black Belt: My Incineroar, Tigrudo, dreams of flying through the air. If only we had TM Acrobatics...",
         _look="sheet:kx_blackbelt.png", condition=["not:al_ra_tigrudo"]),
    _say("Black Belt", "Black Belt: Tigrudo and I train every day by the Battle Royal Dome!", _look="sheet:kx_blackbelt.png",
         condition=["al_ra_tigrudo"])])
_add_person(ROYAL_AVENUE, *_roomy(ROYAL_AVENUE, 55, 44), _say(
    "Tigrudo", "Tigrudo: Grrrao! (The Incineroar flexes proudly.)", _look="mon:727", no_tag=True))
_add_person(ROYAL_AVENUE, *_roomy(ROYAL_AVENUE, 50, 46), [
    {"text": "Black Belt", "action": "EVENT", "_look": "sheet:kx_blackbelt.png",
     "condition": ["al_ra_tigrudo", "has_item:COBA_BERRY", "not:al_ra_bulkup"],
     "event": {"lines": ["Black Belt: A Coba Berry! Macho 'Mon needs it against Flying types. Trade you a TM for it!",
                         "{player_name} handed over the Coba Berry.", "{player_name} received TM Bulk Up!"],
               "take_item": {"COBA_BERRY": 1}, "gift_item": {"TM064": 1}, "flag": "al_ra_bulkup"}},
    _say("Black Belt", "Black Belt: You helped my friend with Tigrudo? Then help me too - Macho 'Mon needs a Coba Berry.",
         _look="sheet:kx_blackbelt.png", condition=["al_ra_tigrudo", "not:al_ra_bulkup"]),
    _say("Black Belt", "Black Belt: Macho 'Mon and I lift weights all day. Four arms means double reps!",
         _look="sheet:kx_blackbelt.png", condition=["not:al_ra_tigrudo"]),
    _say("Black Belt", "Black Belt: Macho 'Mon's ready for any bird now. Thanks, friend!", _look="sheet:kx_blackbelt.png",
         condition=["al_ra_bulkup"])])

# The Thrifty Megamart (its Hypno costume's TM Rest is already in alola.py): the shopkeeper's free Berry once a day; the
# boy's Drifloon (the Lemonade, if you saw off the Route 6 grunts: al_r6_grunt - our Route 6 rescue); Kagetora.
_mm = ROYAL_AVENUE["rooms"]["megamart"]
_add_person(_mm, *_art_near(_mm, 7, 5), {
    "text": "Shopkeeper", "action": "EVENT", "_look": "sheet:kx_clerk.png",
    "event": {"lines": ["Shopkeeper: Free sample! One Berry a day, on the house."], "world": "alola_side",
              "daily_berry": {"key": "al_megamart_berry", "berries": ["RAWST_BERRY", "ORAN_BERRY", "BLUK_BERRY",
                                                                      "SITRUS_BERRY", "MAGO_BERRY", "PINAP_BERRY", "TAMATO_BERRY"]}}})
_add_person(_mm, *_art_near(_mm, 22, 11), _say("Boy", "Boy: This Drifloon was getting picked on by Team Skull, out on "
                                                       "Route 6. It lives with me now!", _look="sheet:kx_youngster.png"))
_add_person(_mm, *_art_near(_mm, 23, 11), [
    {"text": "Drifloon", "action": "EVENT", "_look": "mon:425", "no_tag": True, "condition": ["al_r6_grunt", "not:al_mm_lemonade"],
     "event": {"lines": ["Drifloon: Fuwa fuwa! (It remembers you from Route 6! It drops a Lemonade in your hands.)",
                         "{player_name} received a Lemonade!"], "gift_item": {"LEMONADE": 1}, "flag": "al_mm_lemonade"}},
    _say("Drifloon", "Drifloon: Fuwaaa... (It bobs happily.)", _look="mon:425", no_tag=True)])

# Kagetora and the Eevee Users (USUM part 34): after you're Champion, Kagetora by the far-left counter sends you after the
# other eight Eevee Users he never beat thirty years ago (none of them is about before he does); beat all eight, then him
# (Eevee Lv. 57), for the Eevium Z.
_EEVEE = [("Vaporeon User Polly", "f", 134, 55, ["HAZE", "MUDDY-WATER", "LAST-RESORT", "HYDRO-PUMP"], "polly",
           "the Trainers' School"),
          ("Flareon User Chad", "m", 136, 55, ["SMOG", "LAVA-PLUME", "LAST-RESORT", "FLARE-BLITZ"], "chad",
           "the Tide Song Hotel"),
          ("Jolteon User Jane", "f", 135, 55, ["THUNDER-WAVE", "DISCHARGE", "LAST-RESORT", "THUNDER"], "jane",
           "Malie City's Community Center"),
          ("Espeon User Ishaan", "m", 196, 55, ["MORNING-SUN", "LAST-RESORT", "POWER-SWAP", "PSYCHIC"], "ishaan",
           "the Geothermal Power Plant"),
          ("Umbreon User Braiden", "m", 197, 55, ["MOONLIGHT", "MEAN-LOOK", "LAST-RESORT", "GUARD-SWAP"], "braiden",
           "Hau'oli Cemetery"),
          ("Glaceon User Rea", "f", 471, 55, ["MIRROR-COAT", "HAIL", "LAST-RESORT", "BLIZZARD"], "rea", "Iki Town"),
          ("Leafeon User Linnea", "f", 470, 55, ["SYNTHESIS", "SUNNY-DAY", "LAST-RESORT", "LEAF-BLADE"], "linnea",
           "Hano Beach"),
          ("Sylveon User Kira", "f", 700, 54, ["LIGHT-SCREEN", "MOONBLAST", "LAST-RESORT", "PSYCH-UP"], "kira",
           "Seafolk Village's Steelix boat")]
_EEVEE_FLAGS = ["al_eevee_" + e[5] for e in _EEVEE]
_KAGE = "sheet:g5_alola_veteran_m.png"   # (Jordan 12-09: the Eevee Users wear their own trainer classes - Kagetora a Veteran: Alola's own Gen 5 one, 12-10)
_EEVEE_LOOK = {"polly": "b2_c45", "rea": "b2_c45", "jane": "b2_c45",   # (Madames: Black 2's Socialite, the same class)
               "linnea": "pt_swimmerw",   # (a Swimmer: Platinum's, in the sea off the beach - alola_open.py)
               "kira": "b2_c154", "braiden": "b2_c44", "chad": "b2_c69", "ishaan": "b2_c69"}   # (Preschooler, Gentleman, Janitors)
_add_person(_mm, *_art_near(_mm, 5, 10), [
    _say("Veteran", "Veteran: Hmph. Come back when you're Alola's Champion, and maybe I'll have something to say.",
         _look=_KAGE, condition=["not:" + ALOLA_CHAMP]),
    {"text": "Kagetora", "action": "EVENT", "_look": _KAGE, "condition": [ALOLA_CHAMP, "not:al_eevee_met"],
     "event": {"lines": ["Kagetora: The Champion, eh? Then hear an old man out. I'm Kagetora - thirty years ago I was one of "
                         "nine Eevee Users, and I never beat the other eight.",
                         "Kagetora: They're scattered round Alola now: " + ", ".join(e[6] for e in _EEVEE) + ".",
                         "Kagetora: Beat every one of them for me. Then come back, and we'll settle it."],
               "flag": "al_eevee_met"}},
    {"text": "Kagetora", "action": "EVENT", "_look": _KAGE, "condition": ["al_eevee_met", "not:al_eevee_kagetora"] + _EEVEE_FLAGS,
     "event": {"lines": ["Kagetora: All eight! Then the last Eevee User left is me. My Eevee never evolved - it never needed to!"],
               "flag": "al_eevee_kagetora",
               "battle": _fight("Eevee User Kagetora", "VETERAN", "sm_veteran_gen7.png", [133], [57],
                                {133: ["BATON-PASS", "DOUBLE-EDGE", "LAST-RESORT", "TRUMP-CARD"]},
                                "Kagetora: Thirty years, and it's finally over. Take the Eevium Z - Eevee's own power.",
                                balls=5, is_boss_battle=True, rewards={"balls": 5, "EEVIUM_Z": 1})}},
    _say("Kagetora", "Kagetora: Some Eevee Users are still out there - the Trainers' School, the Tide Song Hotel, Malie's "
         "Community Center, the power plant, the cemetery, Iki Town, Hano Beach, Seafolk's Steelix boat.", _look=_KAGE,
         condition=["al_eevee_met", "not:al_eevee_kagetora"]),
    _say("Kagetora", "Kagetora: Eevee and I can rest easy now. Thank you, Champion.", _look=_KAGE,
         condition=["al_eevee_kagetora"])])
_EEVEE_AT = [HAUOLI_OUTSKIRTS["rooms"]["school"], HEAHEA_CITY["rooms"]["hotel"], MALIE_CITY["rooms"]["community"],
             BLUSH_MOUNTAIN["rooms"]["plant"], HAUOLI_CEMETERY, IKI_TOWN, HANO_BEACH, SEAFOLK_VILLAGE["rooms"]["steelix"]]
for (_nm, _sx, _sid, _lv, _mv, _key, _where), _em in zip(_EEVEE, _EEVEE_AT):   # (not _place: alola.py's helper)
    _look = "sheet:%s.png" % _EEVEE_LOOK[_key]
    _add_person(_em, *_roomy(_em, *_mid(_em)), _fighter(
        _nm, _look, "al_eevee_" + _key, ["al_eevee_met"],
        ["%s: Kagetora sent you? Ha! Then show me what an Eevee User's rival is made of!" % _nm.split()[-1]],
        _fight(_nm, "EEVEE_USER", "sm_acetrainer%s_gen7.png" % ("f" if _sx == "f" else ""), [_sid], [_lv], {_sid: _mv},
               "%s: You're the real thing. Tell Kagetora he chose well." % _nm.split()[-1], balls=3),
        "%s: Go on - Kagetora's waiting at the Thrifty Megamart." % _nm.split()[-1]))


# ------------------------------------------------------------------------------- 5. Konikoni City, Route 9's Ditto Five
# The TM stall across from the apparel shop (USUM: Venoshock, Aerial Ace, Low Sweep, Steel Wing, Bulldoze - our TM045,
# TM027, TM039, TM239, TM028). Olivia's jewelry shop: a woman sells the evolution stones, one behind her the Fossils (one
# of each, $7,000; Ultra Sun's five or Ultra Moon's five by the side you picked).
_add_person(KONIKONI_CITY, *_roomy(KONIKONI_CITY, 37, 56, 6), {
    "text": "TM stall", "action": "EVENT", "_look": "sheet:kx_man_1.png",
    "event": {"lines": ["Stall keeper: Technical Machines! Teach your Pokemon a new trick."],
              "stock": ["TM045", "TM027", "TM039", "TM239", "TM028"]}})
_ol = KONIKONI_CITY["rooms"]["olivia"]
_add_person(_ol, *_art_near(_ol, 4, 9), {
    "text": "Stone seller", "action": "EVENT", "_look": "sheet:kx_woman.png",
    "event": {"lines": ["Clerk: Evolution stones, polished by Olivia herself! Some Pokemon evolve when they touch one."],
              "stock": ["FIRE_STONE", "THUNDER_STONE", "WATER_STONE", "LEAF_STONE"]}})
_add_person(_ol, *_art_near(_ol, 3, 6), {
    "text": "Fossil seller", "action": "EVENT", "_look": "sheet:kx_woman_1.png",
    "event": {"lines": ["Clerk: Fossils, dug from Akala's rock! One of each per customer, I'm afraid."], "world": "alola_side",
              "fossil_shop": {"key": "al_konikoni_fossil", "price": 7000,
                              "sun": ["SKULL_FOSSIL", "COVER_FOSSIL", "HELIX_FOSSIL", "CLAW_FOSSIL", "JAW_FOSSIL"],
                              "moon": ["PLUME_FOSSIL", "ARMOR_FOSSIL", "DOME_FOSSIL", "ROOT_FOSSIL", "SAIL_FOSSIL"]}}})

# The Ditto Five (USUM part 11 / Route 9 and Konikoni pages): the officer at the back of Route 9's police station is a
# Ditto (Lv. 29); beat or catch it and the desk officer pays its reward and asks for help with the rest, each turning up
# in Konikoni only once the last one's reward is collected: the herb seller by the Photo Club (door 309), the chef in the
# restaurant's kitchen, a masseuse by the incense stall, and "Olivia" at the far end looking out to sea (Lighthouse
# Point). Rewards $12,000 / $16,000 / $20,000 / $24,000 / $28,000 ($100,000 in all), and a Focus Band for all five.
_DITTO_PAY = [12000, 16000, 20000, 24000, 28000]
_DITTO_NATURE = ["BOLD", "JOLLY", "ADAMANT", "MODEST", "TIMID"]


def _ditto(n, text, look, said):
    return [{"text": text, "action": "EVENT", "_look": look,
             "condition": (["al_ditto_%d_paid" % (n - 1)] if n > 1 else []) + ["not:al_ditto_%d" % n],
             "event": {"lines": said + ["(It's a Ditto in disguise!)"], "world": "alola_side",
                       "wild_flag": {"id": 132, "level": 29, "flag": "al_ditto_%d" % n, "nature": _DITTO_NATURE[n - 1]}}}]


_pol = ALOLA_ROUTE_9["rooms"]["police"]
_add_person(_pol, *_art_near(_pol, 7, 3), _ditto(1, "Police Officer", "sheet:hg_policeman.png",
                                                 ["Police Officer: ...Dit-to? I mean - halt! Er..."]))
_add_person(_pol, *_art_near(_pol, 7, 10), [
    {"text": "Police Officer", "action": "EVENT", "_look": "sheet:hg_policeman.png",
     "condition": ["al_ditto_%d" % n, "not:al_ditto_%d_paid" % n],
     "event": {"lines": (["Officer: That was no officer - that was a Ditto! One of the Ditto Five, a gang of disguise "
                          "artists. Here's the reward for it.", "{player_name} received $%s!" % format(_DITTO_PAY[0], ","),
                          "Officer: The other four are hiding in Konikoni City. Help me round them up?"] if n == 1 else
                         ["Officer: Another of the Ditto Five caught! Here's your reward.",
                          "{player_name} received $%s!" % format(_DITTO_PAY[n - 1], ",")] +
                         (["Officer: That's all five! Alola's a safer place. Please, take this too.",
                           "{player_name} received a Focus Band!"] if n == 5 else
                          ["Officer: There's still more of them in Konikoni. Keep your eyes peeled!"])),
               "gift_item": dict({"money": _DITTO_PAY[n - 1]}, **({"FOCUS_BAND": 1} if n == 5 else {})),
               "flag": "al_ditto_%d_paid" % n}}
    for n in range(1, 6)] + [
    _say("Police Officer", "Officer: Something's off about my partner in the back... Hmm.", _look="sheet:hg_policeman.png",
         condition=["not:al_ditto_1"]),
    _say("Police Officer", "Officer: The Ditto Five are hiding in Konikoni City. Anyone there could be one!",
         _look="sheet:hg_policeman.png", condition=["al_ditto_1_paid", "not:al_ditto_5_paid"]),
    _say("Police Officer", "Officer: Thanks to you, the Ditto Five are no more!", _look="sheet:hg_policeman.png",
         condition=["al_ditto_5_paid"])])
_add_person(KONIKONI_CITY, *_art_near(KONIKONI_CITY, 31, 35), _ditto(
    2, "Herb seller", "sheet:kx_hiker.png", ["Herb seller: Herbs... very bitter herbs... dit- er, want some?"]))
_kr = KONIKONI_CITY["rooms"]["restaurant"]
_add_person(_kr, *_art_near(_kr, 12, 4), _ditto(3, "Chef", "sheet:kx_man_2.png", ["Chef: Order up! ...Ditto?"]))
_add_person(KONIKONI_CITY, *_art_near(KONIKONI_CITY, 32, 56), _ditto(
    4, "Masseuse", "sheet:hg_dancer.png", ["Masseuse: A massage? Relax... relax... dittooo..."]))
_add_person(KONIKONI_CITY, *_art_near(KONIKONI_CITY, 31, 7), _ditto(
    5, "Olivia?", _OLIVIA, ["Olivia?: Ah, the sea... so... blue... (Olivia doesn't usually look this... squishy.)"]))


# ------------------------------------------------------------------------- 6. Route 8's Fossil Restoration Center
# USUM part 10: the Breeder there restores any of the ten Fossils, at Lv. 15.
for _c in _opts19(ALOLA_ROUTE_8["rooms"]["fossil"]):
    if _c.get("text") == "Pokemon Breeder":
        _c["event"] = {"lines": ["Breeder: Welcome to the Fossil Restoration Center!"], "world": "alola_side",
                       "fossil_restore": {"level": 15}}
        _c["_look"] = "sheet:kx_breeder_m.png"


# --------------------------------------------------------------------------------- 7. Black Belt Greg, Diglett's Tunnel
# USUM part 11: after the Skull grunts and the tunnel's other trainers, in the west branch: Hariyama Lv. 23 (holding the
# Fightinium Z), a Max Revive for beating him. (Bulbapedia's tunnel page lists him and the Max Revive under Sun and Moon;
# its USUM walkthrough has him in Ultra Sun and Ultra Moon too - built.)
_add_person(DIGLETTS_TUNNEL, *_roomy(DIGLETTS_TUNNEL, 24, 35, 6), _fighter(
    "Black Belt Greg", "sheet:kx_blackbelt.png", "al_tunnel_greg",
    ["al_tunnel_grunts", _SIDE19 + "cleared:DIGLETTS_TUNNEL"],
    ["Greg: You beat every worker in this tunnel? Then you're worth my time. Hariyama, let's go!"],
    _fight("Black Belt Greg", "BLACK_BELT", "sm_blackbelt_gen7.png", [297], [23],
           {297: ["ARM-THRUST", "VITAL-THROW", "FAKE-OUT", "KNOCK-OFF"]}, "Greg: Strong! Here - a Max Revive, for the road.",
           balls=2, held=["FIGHTINIUM_Z"], rewards={"balls": 2, "MAX_REVIVE": 1}),
    "Greg: Diglett dig these tunnels, and I train in them. Good honest work."))
_add_person(DIGLETTS_TUNNEL, *_roomy(DIGLETTS_TUNNEL, 22, 35, 6), _say(
    "Black Belt", "Black Belt: My master Greg only battles Trainers who've beaten everyone else in the tunnel.",
    _look="sheet:kx_blackbelt.png", condition=["not:" + _SIDE19 + "cleared:DIGLETTS_TUNNEL"]))


# ------------------------------------------------------------------- 8. Nanu's last briefing, Seafolk's restaurant
# Sun and Moon part 29: after UB-04, Nanu tells the story of ten years ago in the Route 13 motel and goes ahead to the
# floating restaurant in Seafolk Village; there he battles you and Looker briefs the last mission (UB-05 Guzzlord). After
# it's caught, Anabel is back and Looker sends you on to Aether Paradise from the restaurant. The motel keeps the story
# part; once the Task Force has moved on to Seafolk nobody's left in it (Sun and Moon part 30: the motel's empty after
# UB-04's talk - no note). Then, the mission done, Looker rests in the Route 2 motel on Melemele, where he tells you of
# the shining black thing he saw in the sky (Sun and Moon's Looker episode: it flew toward Ten Carat Hill - in USUM
# Necrozma waits in Mount Lanakila's crater, so he saw it head for the mountain), and Anabel goes off to the Battle Tree.
_m13 = ALOLA_ROUTE_13["rooms"]["motel_249"]
_moved, _gone = [], []
for _o in _m13["people"]:
    for _i, _c in enumerate(_o if isinstance(_o, list) else [_o]):
        _ev = _c.get("event") or {}
        if _ev.get("flag") == "al_ub5":
            _moved.append(dict(_c, event=dict(_ev, lines=[
                "Nanu: You came. Good. The last one's the toughest of the lot - let's see if you can handle it.",
                "Looker: UB-05, Glutton - Guzzlord. Nanu is leading it into Resolution Cave, past Poni Meadow! Beast Balls, "
                "as always."])))
            _new = _say("Nanu", "Nanu: Ten years ago, three of us came after one of these things. Only two walked away... "
                        "The last one's been seen on Poni. I'll be at the floating restaurant in Seafolk Village.",
                        _look=_NANU, condition=list(_c["condition"]))
            if isinstance(_o, list):
                _o[_i] = _new
        elif "al_ub5" in (_c.get("condition") or []) and _c.get("text") == "Looker":
            _gone.append((_o, _c))
assert len(_moved) == 2 and len(_gone) == 2, "batch 19: the Route 13 motel's al_ub5 briefs / Looker not found"
for _o, _c in _gone:
    _o.remove(_c)
_sfr = SEAFOLK_VILLAGE["rooms"]["restaurant"]
_add_person(_sfr, *_art_near(_sfr, 15, 9), _moved + [
    _say("Looker", "Looker: Guzzlord waits in Resolution Cave's inner chamber. The last mission, Champion!", _look=_LOOKER,
         condition=["al_ub5", "not:" + _OWN(799)]),
    _say("Looker", "Looker: Every Ultra Beast caught! Anabel and I report to Wicke - meet us at Aether Paradise, "
         "Secret Lab B.", _look=_LOOKER, condition=["al_ub5", _OWN(799), "not:al_ub_done"])])
_add_person(_sfr, *_art_near(_sfr, 13, 9), _say(
    "Anabel", "Anabel: Looker sent me the wrong way on purpose, didn't he? ...Never mind. Thank you - every last one of them "
    "is safe.", _look=_ANABEL, condition=["al_ub5", _OWN(799), "not:al_ub_done"]))
for _c in _opts19(ALOLA_ROUTE_2["rooms"]["motel_2f"]):   # (Anabel's Route 2 word: only till the Task Force moves on)
    if _c.get("text") == "Anabel" and "al_ub2" in (_c.get("condition") or []) and not (_c.get("event") or {}).get("flag"):
        _c["condition"] = list(_c["condition"]) + ["not:al_ub3"]
_m2 = ALOLA_ROUTE_2["rooms"]["motel_2f"]
_add_person(_m2, *_art_near(_m2, 3, 5), _say(
    "Looker", "Looker: Ah, the Champion! I'm resting here before my next job. But that night I saw something black, "
    "shining, flying over Ula'ula toward Mount Lanakila... Not an Ultra Beast, they say. Hmm.", _look=_LOOKER,
    condition=["al_ub_done"]))


# ------------------------------------------------------------------------------------------- 9. water and beaches
# The sea off Route 7, Route 8's south-west corner and Hano Beach: the file's walk grids stop at the shore, but the 3D
# scenes hold the sea's surface (their floor heights, A_<key>.npz "bdhc", at sea level) - opened as surf water ("o"),
# joined to the shore, so the Lapras Paddle reaches the swimmers out on it as USUM has them. Any item of the file's that
# now lies on that water is placed (a ball out on the sea, a hidden one on the seabed).
def _open_sea(m, key, top, prefix, islands=None):
    b = _np19.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets", "3d", "alola",
                                "A_%s.npz" % key))["bdhc"][..., 0]
    rows = [list(r) for r in m["art"]]
    H, W = len(rows), len(rows[0])
    sea = {(x, y) for y in range(H) for x in range(W) if rows[y][x] == "c" and _np19.isfinite(b[y][x]) and b[y][x] <= top}
    seen = {t for t in sea if any(0 <= t[0] + dx < W and 0 <= t[1] + dy < H and rows[t[1] + dy][t[0] + dx] in '."so'
                                  for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    stack = list(seen)
    while stack:
        x, y = stack.pop()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q in sea and q not in seen:
                seen.add(q)
                stack.append(q)
    for x, y in seen:
        rows[y][x] = "o"
    if islands:   # (sand islands out in the sea, a little above it, touching only the new sea: walked on, as USUM's)
        land = {(x, y) for y in range(H) for x in range(W) if rows[y][x] == "c" and _np19.isfinite(b[y][x])
                and top < b[y][x] <= islands}
        done = set()
        for t in sorted(land):
            if t in done:
                continue
            comp, stack = {t}, [t]
            while stack:
                x, y = stack.pop()
                for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if q in land and q not in comp:
                        comp.add(q)
                        stack.append(q)
            done |= comp
            near = {(x + dx, y + dy) for x, y in comp for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))} - comp
            if any(q in seen for q in near) and all(q in seen or not (0 <= q[0] < W and 0 <= q[1] < H)
                                                    or rows[q[1]][q[0]] in "co" for q in near):
                for x, y in comp:
                    rows[y][x] = "s"
                seen |= comp
    m["art"] = ["".join(r) for r in rows]
    balls = {(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"}
    for it in GEO[key].get("items") or []:
        x, y = it["x"], it["y"]
        if (x, y) not in seen or not it.get("name"):
            continue
        k = _item_key(it["name"])
        if it["hidden"]:
            m.setdefault("hidden", {})["%d,%d" % (x, y)] = "POKE_BALLS" if k == "balls" else k
            continue
        if any(abs(a - x) + abs(c - y) <= 2 for a, c in balls):
            continue
        flag = "al_item_%s_%d" % (prefix, it["flag"])
        _add_person(m, x, y, {"text": "Poke Ball", "action": "EVENT", "no_tag": True, "flag_condition": "not " + flag,
                              "event": {"lines": ["You found %s!" % ("a Poke Ball" if k == "balls" else it["name"])],
                                        "gift_item": {k: 1}, "flag": flag}})
    return len(seen)


_open_sea(ALOLA_ROUTE_7, "ALOLA_ROUTE_7", 0.15, "route7")
_open_sea(ALOLA_ROUTE_8, "ALOLA_ROUTE_8", 0.2, "route8")
_open_sea(HANO_BEACH, "HANO_BEACH", -0.15, "hano_beach")
_shut(HANO_BEACH, _rect(0, 0, 4, 56))   # (the resort's side of the seam stays shut, as alola.py has it)


def _swimmer(m, at, name, cls, sprite, sheet, team, levels, flag, won, after, double=False):
    x, y = _water_near(m, *at)
    b = {"name": name, "class": cls, "sprite": sprite, "team": list(team), "levels": list(levels), "rewards": {"balls": 1},
         "dialogue": {"player_won": [won]}}
    if double:
        b["double"] = True
    _add_person(m, x, y, _fighter(name, "sheet:" + sheet, flag, [], ["%s: Out here on the waves? Let's battle!" % name.split()[-1]],
                                  b, after))


# Route 7 (USUM: four swimmers out on the sea east of the beach, reached on the Lapras Paddle).
for _at, _nm, _sheet, _spr, _tm, _lv, _won, _after in (
        ((30, 6), "Swimmer Casey", "kx_swimmer_m.png", "sm_swimmer_gen7.png", [283], [18], "Casey: Sunk!",
         "Casey: Surskit skates on the water. I swim in it. We make a team!"),
        ((32, 16), "Swimmer Dakota", "kx_swimmer_m.png", "sm_swimmer_gen7.png", [550, 54], [18, 18], "Dakota: Washed out!",
         "Dakota: The current here pulls north. Swim with it, not against it."),
        ((28, 28), "Swimmer Tiare", "kx_swimmer_f.png", "sm_swimmerf_gen7.png", [594], [19], "Tiare: Ooh, you're good!",
         "Tiare: Alomomola heals its friends in the water. Lovely, right?"),
        ((27, 40), "Swimmer Vanessa", "kx_swimmer_f.png", "sm_swimmerf_gen7.png", [90], [18], "Vanessa: Clammed up...",
         "Vanessa: Shellder's shell is harder than it looks!")):
    _swimmer(ALOLA_ROUTE_7, _at, _nm, "SWIMMER", _spr, _sheet, _tm, _lv, "al_r7_" + _nm.split()[-1].lower(), _won, _after)
# Route 8's Karate Family Samuel and Guy (a double battle: Machop Lv. 19 and 21) out in the south-west corner's water.
_swimmer(ALOLA_ROUTE_8, (2, 65), "Karate Family Samuel & Guy", "KARATE_FAMILY", "sm_blackbelt_gen7.png", "kx_blackbelt.png",
         [66, 66], [19, 21], "al_r8_karate", "Guy: Dad! We lost!", "Samuel: Training in the surf builds strong legs!",
         double=True)


# Hano Beach (USUM: all six of its trainers are reached with the Lapras Paddle): the swimmers move out onto the water.
def _move_spots(m, key, wanted):
    rows = [list(r) for r in m["art"]]
    g = GEO[key]["rows"]
    moves = dict(m.get("moves") or {})
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c == "X":
                rows[y][x] = g[y][x]
                moves.pop("%d,%d" % (x, y), None)
    m["art"] = ["".join(r) for r in rows]
    have = []
    for at, name, face in wanted:
        x, y = _water_near(m, *at)
        rows[y][x] = "X"
        m["art"] = ["".join(r) for r in rows]
        moves["%d,%d" % (x, y)] = {"m": "face", "d": face, "s": 3}
        have.append((y, x, name))
    m["trainer_spots"] = [n for _y, _x, n in sorted(have)]
    m["moves"] = moves


_move_spots(HANO_BEACH, "HANO_BEACH", [((14, 53), "Swimmer Chelsea", "u"), ((30, 52), "Swimmer Roddy", "u"),
                                       ((62, 6), "Swimmer Laura", "l"), ((56, 28), "Swimmer Lawrence", "l"),
                                       ((50, 41), "Black Belt Ross", "l"), ((44, 47), "Swimmer Alicia", "u")])

# Kala'e Bay (USUM: the bay, its islands and the beach in its south-west all reached with the Lapras Paddle): its sea
# opened the same way, its sand islands walked; the Prism Scale on the south-west beach's pool (7, 111) out on the water.
_open_sea(KALAE_BAY, "KALAE_BAY", -12.5, "kalae_bay", islands=-11.3)
_kp = next(it for it in GEO["KALAE_BAY"]["items"] if it["name"] == "Prism Scale")
("_%d\"" % _kp["flag"]) in json.dumps(KALAE_BAY["people"]) or _add_person(KALAE_BAY, _kp["x"], _kp["y"], {   # (on the beach: _items has it, 12-17)
    "text": "Poke Ball", "action": "EVENT", "no_tag": True, "flag_condition": "not al_item_kalae_bay_%d" % _kp["flag"],
    "event": {"lines": ["You found Prism Scale!"], "gift_item": {"PRISM_SCALE": 1}, "flag": "al_item_kalae_bay_%d" % _kp["flag"]}})


# ------------------------------------------------------------------------------ 10. the Hau'oli Outskirts' beach grass
# USUM: the grass by the beach has its own Pokemon - Wingull 50%, Inkay 30%, Slowpoke 20%, Lv. 4-7 (Bulbapedia's Route 1
# page) - not the outskirts' other grass. walk_town's _grass_wild reads a town map's "wild_patches" (Alola only uses it).
def _grass_patch(m, x0, x1, y0, y1):
    return [[x, y] for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if m["art"][y][x] == '"']


HAUOLI_OUTSKIRTS["wild_patches"] = [{"tiles": _grass_patch(HAUOLI_OUTSKIRTS, 100, 116, 40, 60),
                                     "pool": {"278": 50, "686": 30, "79": 20}, "levels": [4, 7]}]


# ------------------------------------------------------------------------------------- 11. Poni Wilds' three Berry piles
# Bulbapedia's Poni Wilds page (Sun, Moon, Ultra Sun and Ultra Moon alike): a pile of Berries under each of its three
# Berry trees, a random Berry from the tree's own list each day (the big pile's first Berry fixed: Salac / Petaya /
# Liechi), a Crabrawler hiding in it (Lv. 41-44). The north-east tree's list has the Coba Berry Royal Avenue's Black Belt
# wants for TM Bulk Up. Where the trees stand: the area map (sources/alola/Poni_Wilds_SM.png) scaled onto the file's grid.
for _key, _at, _first, _list in (
        ("al_poni_pile_nw", (14, 13), "SALAC_BERRY", ["CHILAN_BERRY", "CHARTI_BERRY", "CHOPLE_BERRY", "COLBUR_BERRY",
                                                     "OCCA_BERRY", "SHUCA_BERRY"]),
        ("al_poni_pile_n", (28, 31), "PETAYA_BERRY", ["PASSHO_BERRY", "ROSELI_BERRY", "BABIRI_BERRY", "YACHE_BERRY",
                                                     "PAYAPA_BERRY", "WACAN_BERRY"]),
        ("al_poni_pile_ne", (55, 37), "LIECHI_BERRY", ["RINDO_BERRY", "COBA_BERRY", "KASIB_BERRY", "HABAN_BERRY",
                                                      "KEBIA_BERRY", "TANGA_BERRY"])):
    _add_person(PONI_WILDS, *_art_near(PONI_WILDS, *_at), {
        "text": "Berry pile", "action": "EVENT", "_look": "unseen", "no_tag": True,
        "event": {"world": "alola_side", "berry_pile": {"key": _key, "crab": [739, 41, 44], "first": _first, "berries": _list},
                  "lines": ["(A pile of Berries lies under the Berry tree.)"]}})

# (12-01, walk:alola: the gate to Poni Grove - barred till you're Champion on the map - named as a gated way out too, so the
#  reach walk sees it as the map does)
MAPS["PONI_BREAKER_COAST"].setdefault("gated_exits", {})["PONI_GROVE"] = ["beat_alola_champion"]

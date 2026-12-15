# Alola's gap batches (the 12-14 audit: kanto_handoff/ALOLA_GAPS_12-14.md, Jordan's answers in GAP_DECISIONS_1213.md; plan
# in ROADMAP_ALOLA.md "Gap batches"). Run by alola.py at its end, in its own namespace (MAPS, GEO and every helper there),
# after the batch 19 parts. The rules live in src/world/alola_gaps.py. Facts from Bulbapedia; game text in our words.

_GAPS = "alola_gaps"

# ---------------------------------------------------------------- G1: Mr. Hyper (USUM: Hau'oli's Shopping Mall, after the title)
_add_person(HAUOLI_CITY["rooms"]["mall"], *_art_near(HAUOLI_CITY["rooms"]["mall"], 14, 23), [
    {"text": "Mr. Hyper", "action": "EVENT", "_look": "sheet:kx_man_1.png", "condition": [ALOLA_CHAMP],
     "event": {"world": _GAPS, "hyper": True}},
    _say("Mr. Hyper", "Mr. Hyper: I am Mr. Hyper! Become Champion, then come back for some HYPER training!",
         _look="sheet:kx_man_1.png", condition=["not:" + ALOLA_CHAMP])])

# ---------------------------------------------------------------- G1: Samson Oak's prizes are Totem-sized (USUM)
for _o in HEAHEA_BEACH["people"]:
    for _c in (_o if isinstance(_o, list) else [_o]):
        _e = _c.get("event") if isinstance(_c, dict) else None
        if _c.get("text") == "Samson Oak" and _e and _e.get("gift_pokemon"):
            _c["event"] = {"lines": _e["lines"], "world": _GAPS, "flag": _e["flag"],
                           "totem_gift": {"id": _e["gift_pokemon"], "level": _e.get("gift_level", 30)}}

# ---------------------------------------------------------------- G1: Looker's reward, $1,000,000 (Sun / Moon part 30)
for _o in AETHER_PARADISE["rooms"]["lab_b"]["people"]:
    for _c in (_o if isinstance(_o, list) else [_o]):
        _e = _c.get("event") if isinstance(_c, dict) else None
        if _c.get("text") == "Wicke" and _e and _e.get("flag") == "al_ub_done":
            _e["lines"] = [ln for ln in _e["lines"] if "received" not in ln] + ["Anabel: Looker said to say... thanks for everything."]
            _e["gift_item"] = {"money": 1000000, "BEAST_BALL": 10}

# ---------------------------------------------------------------- G1: the Alola Photo Club (Hau'oli City, zones 75 / 76)
# Door 305 opens on the club's lobby (Ultra Moon zone 75: its receptionist, person 1, and a member, person 2); the lobby's
# back door (302) leads to the studio (zone 76), where the photographer takes your photo (src/states/photo_club.py).
HAUOLI_CITY["rooms"].update({
    "photo": _room("HAUOLI_ROOM_75", {
        1: _say("Receptionist", "Receptionist: Welcome to the Alola Photo Club! The studio's through the back - say cheese!"),
        2: _say("Member", "Member: A photo with your Pokemon on a beach backdrop... that's the Alola way!")}, 13,
        {302: "photo_studio"}),
    "photo_studio": _room("HAUOLI_ROOM_76", {}, None, {301: "photo"}),
})
_px, _py = _open_door(HAUOLI_CITY, "HAUOLI_CITY", 305, "house", "photo")
_rooms_out(HAUOLI_CITY, {"photo": (_px, _py)})
_st = HAUOLI_CITY["rooms"]["photo_studio"]
_add_person(_st, *_art_near(_st, 8, 6), {"text": "Photographer", "action": "EVENT", "_look": "sheet:kx_tourist_m.png",
                                         "event": {"world": _GAPS, "photo": True}})

# ---------------------------------------------------------------- G2: the Battle Royal Dome's ranks (USUM)
# The lobby's counter (Ultra Moon's): the third receptionist from the left enters you (src/world/alola_gaps.py
# royal_rank) once the story's practice round is done; the first, second and fourth trade BP (battle_points usum_royal_*).
_dome = ROYAL_AVENUE["rooms"]["dome"]
for _i, _o in enumerate(_dome["people"]):
    if isinstance(_o, dict) and _o.get("text") == "Clerk":
        _dome["people"][_i] = [dict(_o, text="Receptionist", condition=[B5_ROYAL], event={"world": _GAPS, "royal_rank": True}),
                               dict(_o, condition=["not:" + B5_ROYAL])]
for (_x, _y), (_shop, _name) in {(15, 3): ("usum_royal_1", "Exchange: stat items"),
                                 (16, 3): ("usum_royal_2", "Exchange: Power items"),
                                 (19, 3): ("usum_royal_4", "Exchange: held items")}.items():
    _add_person(_dome, *_art_near(_dome, _x, _y), {"text": _name, "action": "BP_SHOP", "shop": _shop,
                                                   "_look": "sheet:kx_lady.png", "condition": [B5_ROYAL]})

# ---------------------------------------------------------------- G9 b: Totems fight beside their allies (USUM)
# Every Totem battle with an ally (the trials, the SM rematches, the Totem Stickers' ones) is two-on-one: battle option
# "many" (S10, src/states/battle_many.py) - the Totem calls its ally onto the field beside it on turn one, knocking out
# the Totem wins and its allies leave. A "totem" with no ally (an aura alone: Ultra Necrozma, the Island Kahunas'
# Z-powered partners) stays a one-on-one battle.
def _g9_totems(node):
    n = 0
    if isinstance(node, dict):
        t = node.get("totem")
        if isinstance(t, dict) and (t.get("ally") or t.get("ally2")) and "team" in node:
            node["battle_options"] = dict(node.get("battle_options") or {}, many=True)
            n += 1
        if isinstance(t, dict) and "team" in node and str(node.get("name", "")).startswith("Totem "):
            node["totem_size"] = [True]   # (Jordan 12-14: the Totem drawn Totem-sized, as Samson Oak's prizes are)
        for v in node.values():
            n += _g9_totems(v)
    elif isinstance(node, list):
        for v in node:
            n += _g9_totems(v)
    return n


_G9_TOTEMS = _g9_totems(MAPS)

# ---------------------------------------------------------------- G10: Poke Pelago, and Mohn (USUM)
# Mohn meets you on Route 7 once Kiawe's trial is done and tells you about Poke Pelago: the MENU's POKE PELAGO opens
# (src/world/pelago.py, the screen src/states/pelago.py). After you beat Gladion in a title defense (al_title_won_1),
# Mohn visits Aether Paradise and meets Lusamine, who sees he remembers nothing of her, nor of his past - and lets him go.
# Mohn walks as a stand-in sheet till his own is drawn (asked of the sprites lane).
_MOHN = "sheet:kx_man_2.png"
_add_person(ALOLA_ROUTE_7, *_art_near(ALOLA_ROUTE_7, 9, 20), [
    {"text": "Mohn", "action": "EVENT", "_look": _MOHN, "condition": [KIAWE_DONE, "not:al_pelago_open"],
     "event": {"world": "pelago", "open": True,
               "lines": ["???: Ho there! You're the one doing the island challenge, eh? The name's Mohn.",
                         "Mohn: I look after a few islands out at sea - Poke Pelago. Pokemon from your Boxes can go there to play.",
                         "Mohn: Come visit any time, from your MENU. Here, some beans to get you started!"]}},
    _say("Mohn", "Mohn: Your Pokemon are having a fine time out at Poke Pelago!", _look=_MOHN,
         condition=["al_pelago_open", "not:al_title_won_1"])])
_ent = AETHER_PARADISE["rooms"]["entrance"]
_add_person(_ent, *_art_near(_ent, 60, 15), [
    {"text": "Mohn", "action": "EVENT", "_look": _MOHN, "condition": ["al_title_won_1", "not:al_mohn_aether"],
     "event": {"flag": "al_mohn_aether",
               "lines": ["Mohn: So this is Aether Paradise! Pokemon living free and safe - it's a lot like my Poke Pelago.",
                         "Lusamine: ...Have you been here before?",
                         "Mohn: Me? No, never! I'd remember a place like this. ...Well, maybe. I don't remember much, to tell the truth.",
                         "Mohn: Even so, I'm happy. Pokemon left alone in a Box deserve somewhere to rest, don't you think?",
                         "Lusamine: ...Yes. I believe they do. Take care of them - and of yourself.",
                         "(Lusamine watches him go, and says nothing more.)"]}},
    ])
_add_person(_ent, *_art_near(_ent, 62, 15), _say("Lusamine", "Lusamine: ...", _look="sheet:al_lusamine.png",
                                                 condition=["al_title_won_1", "not:al_mohn_aether"]))

# ---------------------------------------------------------------- G11: Festival Plaza (SM / USUM; Jordan: walkable 3D)
# Ultra Moon's own plaza (its model pack a/1/2/2: the castle, the cobbled ring, the seven shops round it): scene and walk
# grid by kanto_handoff/alola_rom_tools/smplaza.py (alola_geo.json FESTIVAL_PLAZA, assets/3d/alola/FESTIVAL_PLAZA.npz).
# Reached from the MENU once Lillie has shown you Route 1's Pokemon Center; the rules are src/world/festival_plaza.py.
import math   # noqa: E402
_FP = "festival_plaza"
FESTIVAL_PLAZA = town("FESTIVAL_PLAZA", {}, {}, {})
FESTIVAL_PLAZA["landings"] = [list(GEO["FESTIVAL_PLAZA"]["start"])]   # (no way out on foot: the MENU flies you in and out)
FESTIVAL_PLAZA["roofs"]["_picture"]["when"] = [{"flag": "al_plaza_rr_look", "f": "sm_ground/FESTIVAL_PLAZA_RR.png"}]   # (Episode RR's
# castle - Ultra Moon's jf_shiro_rr: smplaza.py --rr - from the takeover on, till Sophocles changes it back)
FESTIVAL_PLAZA["scenes"] = [{"trigger": "enter", "condition": ["not:al_plaza_met", "not:al_plaza_rr"], "flag": "al_plaza_met", "cast": [],
                             "call": ["Sophocles: Hey, welcome! This is Festival Plaza - and I'm the owner, Sophocles.",
                                      "Sophocles: People come from all over to visit. Help them out, and they'll pay you in Festival Coins!",
                                      "Sophocles: Spend your FC at the shops round the ring. Earn enough, and your Plaza Rank goes up.",
                                      "Sophocles: Each new rank, come see me at the castle steps - I'll have something for you!"]}]
_add_person(FESTIVAL_PLAZA, *_art_near(FESTIVAL_PLAZA, 20, 26), {
    "text": "Sophocles", "action": "EVENT", "_look": "sheet:al_sophocles.png", "event": {"world": _FP, "sophocles": True}})
_FP_KEEPERS = {"lottery": "kx_clerk.png", "haunted": "kx_veteran_m.png", "bouncy": "kx_youngster.png", "food": "hg_middlewoman1.png",
               "goody": "kx_lady.png", "fortune": "kx_veteran_f.png"}   # (no Dye House: Jordan 12-14, no clothes to dye)
for _k, (_x, _y) in GEO["FESTIVAL_PLAZA"]["keepers"].items():
    _add_person(FESTIVAL_PLAZA, *_art_near(FESTIVAL_PLAZA, _x, _y), {
        "text": "Shopkeeper", "action": "EVENT", "_look": "sheet:" + _FP_KEEPERS[_k], "event": {"world": _FP, "shop": _k},
        "condition": ["not:al_plaza_rr"]})
_FP_GUESTS = [("Tourist Alana", "kx_tourist_m.png"), ("Leilani", "kx_lass.png"), ("Keoni", "kx_backpacker.png"),
              ("Malia", "kx_ace_f.png"), ("Kai", "kx_rising_star_m.png"), ("Nalu", "kx_swimmer_m.png"),
              ("Iolana", "hg_dancer.png"), ("Makoa", "kx_blackbelt.png"), ("Pua", "kx_breeder_m.png"), ("Ikaika", "kx_ace_m.png")]
for _i, (_n, _sh) in enumerate(_FP_GUESTS):   # (round the ring's middle, 14.5 tiles out, between the shops)
    _a = math.radians(18 + 36 * _i)
    _add_person(FESTIVAL_PLAZA, *_art_near(FESTIVAL_PLAZA, int(20 + 14.5 * math.sin(_a)), int(20 + 14.5 * math.cos(_a))), {
        "text": _n, "action": "EVENT", "_look": "sheet:" + _sh, "event": {"world": _FP, "guest": _i, "name": _n},
        "condition": ["al_plaza_met", "not:al_plaza_rr"]})

# ---- G11 c (Tip G2): the Battle Agency's desk at the castle gate (src/world/battle_agency.py), and Episode RR's prologue -
# Sophocles at your door after the title, the plaza in Team Rainbow Rocket's hands, a Grunt beaten at the Agency with rentals
# (Bulbapedia's Episode RR and Battle Agency pages). Lillie's call to Aether waits till it's done, as in USUM.
_add_person(FESTIVAL_PLAZA, *_art_near(FESTIVAL_PLAZA, 19, 26), [
    {"text": "Battle Agency", "action": "EVENT", "_look": "sheet:kx_clerk.png", "condition": ["not:al_plaza_rr"],
     "event": {"world": _FP, "agency": True}},
    {"text": "Team Rainbow Rocket Grunt", "action": "EVENT", "_look": _ROCKET_M, "condition": ["al_plaza_rr"],
     "event": {"world": _FP, "rr_grunt": True}}])
for (_x, _y), _l, _lk in (((16, 32), "Grunt: This castle belongs to Team Rainbow Rocket now!", _ROCKET_F),
                          ((24, 32), "Grunt: Your Pokemon won't listen to you in here. Ha!", _ROCKET_M)):
    _add_person(FESTIVAL_PLAZA, *_art_near(FESTIVAL_PLAZA, _x, _y),
                _say("Team Rainbow Rocket Grunt", _l, _look=_lk, condition=["al_plaza_rr"]))
FESTIVAL_PLAZA["scenes"].append({"trigger": "enter", "condition": ["al_plaza_rr", "not:al_rr_plaza_seen"], "flag": "al_rr_plaza_seen",
                                 "cast": [], "call": [
    "Sophocles: The castle... it's covered in screens! Every one has a big rainbow R on it!",
    "Grunt: This plaza's ours now - Team Rainbow Rocket's! And nobody can use their own Pokemon here any more.",
    "Sophocles: They've patched my plaza! Even my admin account's been downgraded...",
    "Grunt: Not that rental Pokemon would help you. The Battle Agency's only good for... oops.",
    "Sophocles: The Agency! I can still switch that on. Battle them with rentals while I take my plaza back!"]})
MAPS["FESTIVAL_PLAZA"] = FESTIVAL_PLAZA
for _sc in HAUOLI_OUTSKIRTS["rooms"]["center"].get("scenes", []):   # (Lillie's Center tour: where the game opens the plaza)
    if _sc.get("flag") == "sm_center_tour" and not any("Festival Plaza" in _l for _l in _sc["call"]):
        _sc["call"].insert(2, "Lillie: Oh, and the Rotom Dex can take you to Festival Plaza now - it's in your MENU. Lots of people visit!")


# Episode RR's start (USUM): Sophocles first - the plaza's taken - then Lillie (alola.py batch 15) once he's thanked you.
_hh_rr = HAUOLI_OUTSKIRTS["rooms"]["home"]
for _o in _hh_rr["people"]:
    for _c in (_o if isinstance(_o, list) else [_o]):
        if isinstance(_c, dict) and (_c.get("event") or {}).get("flag") == RR_START and "al_rr_plaza" not in _c["condition"]:
            _c["condition"].append("al_rr_plaza")
_add_person(_hh_rr, *_art_near(_hh_rr, 10, 12), {
    "text": "Sophocles", "action": "EVENT", "_look": "sheet:al_sophocles.png",
    "condition": [ALOLA_CHAMP, "not:al_rr_plaza", "not:al_plaza_rr"], "event": {"world": _FP, "rr_start": True}})

# The Battle Agency moved to Festival Plaza: Royal Avenue's old counter goes (batch 16a).
_ns = sorted((b, a) for b, r in enumerate(ROYAL_AVENUE["art"]) for a, c in enumerate(r) if c == "N")
for _k, _o in enumerate(list(ROYAL_AVENUE["people"])):
    if isinstance(_o, dict) and _o.get("facility") == "agency":
        _y, _x = _ns[_k]
        ROYAL_AVENUE["art"][_y] = ROYAL_AVENUE["art"][_y][:_x] + "." + ROYAL_AVENUE["art"][_y][_x + 1:]
        del ROYAL_AVENUE["people"][_k]
        break

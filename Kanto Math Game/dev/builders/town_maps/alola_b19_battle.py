# Alola batch 19, the battle side (12-01): its map people and changes, run at the end of alola.py in alola.py's namespace
# (its helpers and MAPS). The rules live in src: species Z-Moves (src/pokemon/zpower.py SPECIES_Z), Lycanroc's forms
# (src/pokemon/evolution.py), the ribbons (src/world/alola_ribbons.py), the Tree's Super courses and Rada
# (src/world/frontier.py SUPER, src/world/battle_tree.py).


def _b19_opts(m):
    """Every option of every person on a map (a person is one option or a list of them)."""
    return [c for o in m["people"] for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


def _b19_free(m, x, y, ok='."s'):
    """The nearest open tile of a built map's art to (x, y) - not a person already there."""
    rows = m["art"]
    return min(((a, b) for b, r in enumerate(rows) for a, c in enumerate(r) if c in ok),
               key=lambda t: (abs(t[0] - x) + abs(t[1] - y), t[1], t[0]))


# ---- the Footprint Ribbon: the Hano Grand Resort's Pokemon Breeder (lobby) - a lead Pokemon 30 levels past where you met
_b19_breeder = [c for c in _b19_opts(HANO_GRAND_RESORT["rooms"]["lobby"]) if c.get("text") == "Pokemon Breeder"]
for _c in _b19_breeder:
    _c["event"] = {"lines": ["Breeder: Let me see your lead Pokemon... has it grown thirty levels since you met it?"],
                   "world": "alola_ribbons", "breeder": True}

# ---- the Best Friends Ribbon: the girl in Malie City's community center (USUM: its sitting area), for a lead Pokemon
# that loves you as much as it can (the most affection, or friendship)
_b19_cc = MALIE_CITY["rooms"]["community"]
_add_person(_b19_cc, *_b19_free(_b19_cc, 16, 11), {
    "text": "Girl", "action": "EVENT", "_look": "sheet:hg_girl2.png",
    "event": {"lines": ["Girl: I can tell how close a Pokemon is to its Trainer. Let me see your lead Pokemon!"],
              "world": "alola_ribbons", "best_friends": True}})

# ---- Olivia's Lycanroc is Midnight Form (Ultra Moon's trainers 90 and 153: form 1), her grand trial and the Elite Four
_b19_done = set()


def _b19_midnight(o):
    if isinstance(o, dict):
        if id(o) in _b19_done:
            return
        _b19_done.add(id(o))
        if "Olivia" in str(o.get("name") or "") and isinstance(o.get("team"), list) and 745 in o["team"]:
            o["team"] = [7044 if s == 745 else s for s in o["team"]]
            mv = o.get("movesets") or {}
            if "745" in mv:
                mv["7044"] = mv.pop("745")
        for v in list(o.values()):
            _b19_midnight(v)
    elif isinstance(o, list):
        for v in o:
            _b19_midnight(v)


_b19_midnight(MAPS)

# ---- Pokemon Breeder Rada, the Battle Tree's Multi Battle partner, beside the Multi counter (the counter's pick list
# names her first: src/world/battle_tree.py RADA)
_add_person(BATTLE_TREE, *_b19_free(BATTLE_TREE, 18, 12), [
    _say("Pokemon Breeder Rada", "Rada: I'm Rada, the Tree's own Multi Battle partner. Pick me at the counter - my Barbaracle and "
         "Hawlucha are raring to go!", _look="sheet:kx_breeder_f.png", condition=["al_tree_met"])])

# ---- the species Z-Crystals nobody gave yet (12-01, the walkthrough's gaps; Bulbapedia's USUM parts 7, 18, 22 and its
# Tide Song Hotel / Plains Grotto pages): the Tide Song Hotel's 3F Gentleman (the first room left of the lift: door 303)
# shares his rare crystals with a Trainer who shows him the Pokemon - Snorlium Z (Snorlax), Mewnium Z (Mew), Marshadium Z
# (Marshadow); the Veteran in the Steelix ship's cabin (Seafolk Village), the Aloraichium Z for an Alolan Raichu; the
# Kommonium Z on the pedestal in the middle of the Plains Grotto; the Mimikium Z, dropped at night by a Mimikyu you follow
# about the Thrifty Megamart's back room, after Nanu's grand trial.
_B19_HAS = "world:alola_side:has_mon:"
_b19_gent = HEAHEA_CITY["rooms"]["hotel_128"]
_add_person(_b19_gent, *_b19_free(_b19_gent, 4, 7), [
    {"text": "Gentleman", "action": "EVENT", "_look": "sheet:kx_gentleman.png", "condition": [_B19_HAS + str(_sid), "not:" + _fl],
     "event": {"lines": ["Gentleman: My word - a %s! I collect rare Z-Crystals, and this one belongs with it." % _nm,
                         "{player_name} received the %s!" % _zn], "gift_item": {_zc: 1}, "flag": _fl}}
    for _sid, _nm, _zc, _zn, _fl in ((143, "Snorlax", "SNORLIUM_Z", "Snorlium Z", "al_hotel_snorlium"),
                                     (151, "Mew", "MEWNIUM_Z", "Mewnium Z", "al_hotel_mewnium"),
                                     (802, "Marshadow", "MARSHADIUM_Z", "Marshadium Z", "al_hotel_marshadium"))] + [
    _say("Gentleman", "Gentleman: I collect Z-Crystals made for one Pokemon alone. Show me a Snorlax, a Mew or a Marshadow, "
         "and I'll share the right one.", _look="sheet:kx_gentleman.png")])
_b19_steelix = SEAFOLK_VILLAGE["rooms"]["steelix"]
_add_person(_b19_steelix, *_b19_free(_b19_steelix, 12, 6), [
    {"text": "Veteran", "action": "EVENT", "_look": "sheet:kx_veteran_f.png",
     "condition": [_B19_HAS + "26:alolan", "not:al_seafolk_aloraichium"],
     "event": {"lines": ["Veteran: An Alolan Raichu, surfing on its own tail! It's earned this crystal.",
                         "{player_name} received the Aloraichium Z!"], "gift_item": {"ALORAICHIUM_Z": 1},
               "flag": "al_seafolk_aloraichium"}},
    _say("Veteran", "Veteran: Raichu here ride their tails like surfboards. Show me one, and I've a crystal for it.",
         _look="sheet:kx_veteran_f.png", condition=["not:al_seafolk_aloraichium"]),
    _say("Veteran", "Veteran: Stoked Sparksurfer! Ride that wave, you two.", _look="sheet:kx_veteran_f.png",
         condition=["al_seafolk_aloraichium"])])
_b19_grotto = PONI_PLAINS["rooms"]["grotto"]
_add_person(_b19_grotto, *_b19_free(_b19_grotto, 20, 14), {
    "text": "Poke Ball", "action": "EVENT", "no_tag": True, "flag_condition": "not al_grotto_kommonium",
    "event": {"lines": ["(Something glints on the pedestal in the middle of the cave.)", "You found the Kommonium Z!"],
              "gift_item": {"KOMMONIUM_Z": 1}, "flag": "al_grotto_kommonium"}})
_b19_back = THRIFTY_MEGAMART["rooms"]["back_room"]
_add_person(_b19_back, *_b19_free(_b19_back, 2, 2), [
    {"text": "Mimikyu", "action": "EVENT", "_look": "mon:778", "no_tag": True,
     "condition": [NANU_DONE, "time:night", "not:al_mega_mimikium"],
     "event": {"lines": ["(A Mimikyu shuffles out from behind the shelves... You follow it all round the store.)",
                         "(Back where it started, it drops something and slips away into the dark.)",
                         "You found the Mimikium Z!"], "gift_item": {"MIMIKIUM_Z": 1}, "flag": "al_mega_mimikium"}}])

# ---- Dusk Lycanroc: USUM's Own Tempo Rockruff was a Mystery Gift (Nov. 2017 - Jan. 2018), picked up from the
# deliveryman in any Pokemon Center - Lv. 10, holding a Focus Band, Tackle / Bite / Happy Hour and Fire Fang (Ultra Sun)
# or Thunder Fang (Ultra Moon) (Serebii's event list; Bulbapedia's USUM page). The gift waits in every Alola Center
# (once); evolved from 5 to 6 PM it's Dusk Form (src/pokemon/evolution.py).
_B19_ROCKRUFF = "al_gift_rockruff"


def _b19_delivery():
    out = [{"text": "Deliveryman", "action": "EVENT", "_look": "sheet:hg_delivery.png", "condition": [_side, "not:" + _B19_ROCKRUFF],
            "event": {"lines": ["Deliveryman: A Mystery Gift for you! A special Rockruff - one with the Own Tempo Ability.",
                                "Deliveryman: They say it evolves into a rare form, if it's around sunset."],
                      "gift_pokemon": 7006, "gift_level": 10, "gift_held": "FOCUS_BAND",
                      "gift_moves": {"moves": _mv, "else": _mv}, "flag": _B19_ROCKRUFF}}
           for _side, _mv in ((SIDE_SUN, ["TACKLE", "BITE", "HAPPY-HOUR", "FIRE-FANG"]),
                              (_SIDE_MOON, ["TACKLE", "BITE", "HAPPY-HOUR", "THUNDER-FANG"]))]
    return out + [_say("Deliveryman", "Deliveryman: No more gifts for you today. Check back with us sometime!",
                       _look="sheet:hg_delivery.png", condition=[_B19_ROCKRUFF])]


_b19_centers = []
for _mk, _m in list(MAPS.items()):
    for _r in [_m] + list((_m.get("rooms") or {}).values()):
        if isinstance(_r, dict) and any(c.get("action") == "HEAL" and c.get("text") == "Nurse" for c in _b19_opts(_r)) and id(_r) not in _b19_centers:
            _b19_centers.append(id(_r))
            _nx, _ny = next((a, b) for b, row in enumerate(_r["art"]) for a, c in enumerate(row) if c == "N")
            _add_person(_r, *_b19_free(_r, _nx + 3, _ny + 2), _b19_delivery())
assert len(_b19_centers) >= 10, "batch 19: Alola's Pokemon Centers not found (%d)" % len(_b19_centers)

# ---- Colress's N-Solarizer and N-Lunarizer (USUM part 27: in Mount Lanakila's crater, once Necrozma is caught, with the
# Ultranecrozium Z): Necrozma fused with Solgaleo / Lunala from the Bag (src/pokemon/fusion.py). A save that met him
# before this gets the machines on its next word with him.
_b19_col = None
for _o in MOUNT_LANAKILA["people"]:
    for _c in (_o if isinstance(_o, list) else [_o]):
        if isinstance(_c, dict) and (_c.get("event") or {}).get("flag") == "al_colress_crater":
            _b19_col = (_o, _c)
assert _b19_col and isinstance(_b19_col[0], list), "batch 19: Colress in the crater not found"
_b19_col[1]["event"]["gift_item"] = {"ULTRANECROZIUM_Z": 1, "N_SOLARIZER": 1, "N_LUNARIZER": 1}
_b19_col[1]["event"]["lines"] = _b19_col[1]["event"]["lines"][:2] + [
    "{player_name} received the Ultranecrozium Z, the N-Solarizer and the N-Lunarizer!"]
_b19_col[1]["event"]["also_flags"] = ["al_colress_nfuse"]
_b19_col[0].insert(_b19_col[0].index(_b19_col[1]) + 1, {
    "text": "Colress", "action": "EVENT", "condition": ["al_colress_crater", "not:al_colress_nfuse"],
    "event": {"lines": ["Colress: Ah, I nearly forgot my machines! The N-Solarizer and N-Lunarizer - use one on Necrozma, with "
                        "Solgaleo or Lunala in your party.", "{player_name} received the N-Solarizer and the N-Lunarizer!"],
              "gift_item": {"N_SOLARIZER": 1, "N_LUNARIZER": 1}, "flag": "al_colress_nfuse"}})

# Alola batch 20, the Battle Tree's lobby (12-10, Jordan: "do all as one batch"; Bulbapedia's Battle Tree page): run at
# the end of alola.py in its namespace, after alola_b19_battle.py (its _b19_free). The rules and the Tree's own Trainers
# live in src/world/battle_tree.py (assets/data/alola_tree.json, from Ultra Moon); the shops in src/world/battle_points.py.

_B20_MET = ["al_tree_met"]


def _b20_put(x, y, opt):
    _add_person(BATTLE_TREE, *_b19_free(BATTLE_TREE, x, y), [opt])


# ---- the Exchange Service Corner's three attendants (left: evolution items; middle: held items; right: Mega Stones)
_b20_put(11, 9, {"text": "Battle Tree: evolution items", "action": "BP_SHOP", "shop": "usum_tree_left",
                 "_look": "sheet:kx_clerk.png", "condition": _B20_MET})
_b20_put(12, 9, {"text": "Battle Tree: held items", "action": "BP_SHOP", "shop": "usum_tree_middle",
                 "_look": "sheet:kx_clerk.png", "condition": _B20_MET})
_b20_put(13, 9, {"text": "Battle Tree: Mega Stones", "action": "BP_SHOP", "shop": "usum_tree_right",
                 "_look": "sheet:kx_clerk.png", "condition": _B20_MET})
# ---- the Move Tutor at the corner (Ultra Sun / Ultra Moon only; our tutors sell their TMs - for BP here)
_b20_put(14, 10, {"text": "Move Tutor", "action": "EVENT", "_look": "sheet:kx_veteran_m.png", "condition": _B20_MET,
                  "event": {"lines": ["Tutor: Moves for Battle Points! Pick one."],
                            "tutor": {"choices": ["LIQUIDATION", "GASTRO-ACID", "FOUL-PLAY", "SUPER-FANG", "OUTRAGE",
                                                  "SKY-ATTACK", "THROAT-CHOP", "STOMPING-TANTRUM", "SKILL-SWAP",
                                                  "EARTH-POWER", "GUNK-SHOT", "DUAL-CHOP", "DRAIN-PUNCH", "HEAT-WAVE",
                                                  "HYPER-VOICE", "SUPERPOWER", "KNOCK-OFF", "DRAGON-PULSE"],
                                      "price": "tm", "bp": 12,
                                      "bp_costs": {"LIQUIDATION": 16, "GASTRO-ACID": 8, "FOUL-PLAY": 12, "SUPER-FANG": 12,
                                                   "OUTRAGE": 16, "SKY-ATTACK": 16, "THROAT-CHOP": 16,
                                                   "STOMPING-TANTRUM": 12, "SKILL-SWAP": 8, "EARTH-POWER": 12,
                                                   "GUNK-SHOT": 16, "DUAL-CHOP": 12, "DRAIN-PUNCH": 8, "HEAT-WAVE": 12,
                                                   "HYPER-VOICE": 12, "SUPERPOWER": 16, "KNOCK-OFF": 12,
                                                   "DRAGON-PULSE": 12}}}})
# ---- the receptionist's streak prizes (Moomoo Milk ... Starf Berry), the lobby's Pokemon Center Lady (a heal, then the PC), the IV judge
_b20_put(20, 15, {"text": "Streak prizes", "action": "EVENT", "_look": "sheet:al_nurse.png", "condition": _B20_MET,
                  "event": {"world": "battle_tree", "prizes": True,
                            "lines": ["Receptionist: Win streaks earn prizes! Let me see your best one..."]}})
_b20_put(16, 15, {"text": "Pokemon Center Lady", "action": "EVENT", "_look": "sheet:al_nurse.png",
                  "event": {"world": "battle_tree", "pc": True,
                            "lines": ["Pokemon Center Lady: I'll heal your Pokemon... There you go! The PC is right here too."]}})
_b20_put(13, 13, {"text": "Ace Trainer", "action": "EVENT", "_look": "sheet:kx_ace_m.png", "condition": _B20_MET,
                  "event": {"world": "battle_tree", "judge": True}})

# ---- Lillie in Kukui's lab after Episode RR: she'll be your Multi Battle partner at the Tree (USUM)
_b20_lab = HAUOLI_OUTSKIRTS["rooms"]["lab"]
_add_person(_b20_lab, *_b19_free(_b20_lab, 6, 14), [
    {"text": "Lillie", "action": "EVENT", "_look": "sheet:al_lillie.png", "condition": ["al_rr_end", "not:al_tree_lillie"],
     "event": {"world": "battle_tree", "lillie": True,
               "lines": ["Lillie: You were amazing against Team Rainbow Rocket... I want to get stronger too.",
                         "Lillie: The Battle Tree's Multi Battles - may I be your partner there? I'll do my best!",
                         "(Lillie can now be picked as your partner at the Battle Tree's Multi Battle counter.)"]}},
    _say("Lillie", "Lillie: See you at the Battle Tree! I'll be ready whenever you pick me.", _look="sheet:al_lillie.png",
         condition=["al_tree_lillie"])])

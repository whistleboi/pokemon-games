"""Galar 12-08: the people Shield's v1.3.2 update added that didn't walk yet (galar_geo.json's spots; Galar session's
list). exec'd in galar.py's namespace after galar_tundra.py, so the helpers and looks there (and KLARA / AVERY from
galar_isle.py, GST_OPEN from galar_tundra.py) are in reach. The words are ours, after Shield's own scenes:
- Wedgehurst Station (rigel_other_jizen_0020 / 0030): the rival student is at the ticket gate with their own Armor Pass
  when the Slowpoke turns up, and praises the catch before boarding - Klara on Sword, Avery on Shield.
- Sonia's lab (z_t0201_i0101), after the post-game story: Sordward and Shielbert doing their volunteer work, their old
  helper back at the lab, and Hop (once the Star Tournament's on) talking it up.
- Wyndon Stadium's lobby (z_pl0101), once the Star Tournament's open: the Leaders, Piers, Marnie, Bede and the brothers
  (its sponsors) standing at the file's spots; Bea / Gordie on Sword, Allister / Melony on Shield.
- The Battle Tower (z_bt0101): a regular climbing the ranks.
- The tower's TM seller (z_bt0101_SHOP_WAZA_04, 12-08): Bulbapedia's Battle Tower (Galar) page (Jordan's save) - ten TMs
  for money, price for price. (The page's left attendant, the Mints for BP, stays out: no Nature swaps here.)
"""


def _join(m, x, y, opts):
    """opts at (x, y): onto the person already standing there (their options are never on at the same time), else _add."""
    opts = opts if isinstance(opts, list) else [opts]
    if m["art"][y][x] == "N":
        ns = sorted((b, a) for b, r in enumerate(m["art"]) for a, c in enumerate(r) if c == "N")
        i = ns.index((y, x))
        cur = m["people"][i]
        m["people"][i] = (cur if isinstance(cur, list) else [cur]) + opts
    else:
        _add(m, x, y, opts)


def _rival(sword_line, shield_line, cond):
    return _both(_say("Klara", sword_line, _look=KLARA, condition=list(cond)),
                 _say("Avery", shield_line, _look=AVERY, condition=list(cond)))


# Wedgehurst Station: the file's rival at the gate (7,2) then (7,3); our ticket man has (7,2), so the rival stands by him.
_join(WH["rooms"]["station"], 8, 3, _rival(
    "Klara: Course I've got an Armor Pass! ...Ooh, a Galarian Slowpoke! Isn't it the cutest?",
    "Avery: Naturally, I hold an Armor Pass. ...A Galarian Slowpoke, blocking the gate. How elegant.",
    ["gl_registered", "not:gl_ioa_slowpoke"]) + _rival(
    "Klara: Wow, nice catch! I'm off to the Isle of Armor for some training. See ya around!",
    "Avery: A most elegant catch. I am bound for the Isle of Armor. Perhaps we shall meet again.",
    ["gl_ioa_slowpoke", "not:gl_ioa_arrived"]))

# Sonia's lab, after the post-game story (the brothers' volunteer work; their old helper back at the lab).
_lab = WH["rooms"]["lab"]
_join(_lab, 11, 17, _say("Sordward", "Sordward: We sweep floors for Professor Sonia now. To make amends, you understand.",
                         _look=SORDWARD, condition=["gl_pg_hop_final"]))
_join(_lab, 10, 17, _say("Shielbert", "Shielbert: Humble work, brother! Most humbling! ...Mind the bucket.",
                         _look=SHIELBERT, condition=["gl_pg_hop_final"]))
_join(_lab, 12, 14, _say("Assistant", "Assistant: Hello again, Champion. I'm sorry for my part in the brothers' scheme."
                         " Sonia let me come back - I'll really help this time!", _look=ASSISTANT,
                         condition=["gl_pg_hop_final"]))
_join(_lab, 17, 8, _say("Hop", "Hop: That Star Tournament's a brilliant idea of Lee's! Studies first... but I might just"
                        " enter.", _look=HOP, condition=list(GST_OPEN)))

# Wyndon Stadium's lobby, once the Star Tournament's open.
for _x, _y, _o in (
        (5, 10, _say("Milo", "Milo: Battling in pairs! Fancy teaming up one day? I'll bring the Grass types.", _look=MILO)),
        (20, 12, _say("Nessa", "Nessa: Double battles have a rhythm all their own. I love it.", _look=NESSA)),
        (5, 4, _say("Kabu", "Kabu: A new tournament, even at my age. The fire's still burning!", _look=KABU)),
        (8, 4, _both(_say("Bea", "Bea: Two on two. My training covers that too.", _look=BEA),
                     _say("Allister", "Allister: ...Pairs aren't so scary. Gengar likes them.", _look=ALLISTER))),
        (28, 5, _both(_say("Gordie", "Gordie: Mum's not entering. Thank goodness.", _look=GORDIE),
                      _say("Melony", "Melony: Gordie's entered too. I'll go easy on him... perhaps.", _look=MELONY))),
        (22, 3, _say("Piers", "Piers: Doubles, eh. Marnie dragged me along. ...Fine.", _look=PIERS)),
        (21, 3, _say("Marnie", "Marnie: Piers says he's only here for me. He's been practising for weeks.", _look=MARNIE)),
        (11, 5, _say("Bede", "Bede: A tournament of champions. And you. I shall win, naturally.", _look=BEDE)),
        (27, 4, _say("Sordward", "Sordward: We sponsor the tournament now! Every penny well spent.", _look=SORDWARD)),
        (27, 5, _say("Shielbert", "Shielbert: Quite right, brother! Royalty gives back!", _look=SHIELBERT))):
    for _p in (_o if isinstance(_o, list) else [_o]):
        _p["condition"] = list(GST_OPEN) + list(_p.get("condition") or [])
    _join(WY["rooms"]["stadium"], _x, _y, _o)

# The tower's TM seller at the file's spot (League Staff, a woman: the Kalos stand-in till her sheet).
_join(WY["rooms"]["battle_tower"], 35, 15, {"text": "Battle Tower: TMs", "action": "SHOP", "_look": "sheet:kx_worker_1.png",
                                            "stock": ["TM111$100000", "TM260$100000", "TM258$100000", "TM245$100000",
                                                      "TM043$100000", "TM237$100000", "TM092$100000", "TM161$50000",
                                                      "TM253$50000", "TM254$50000"]})
# The Battle Tower: a regular at the file's spot.
_join(WY["rooms"]["battle_tower"], 24, 5, _say("Trainer", "Trainer: Win, win, lose, win... My rank keeps climbing. Slowly!",
                       _look=STAND_INS["tr0151_00_middleM"], no_tag=True))

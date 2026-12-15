# Galar's camp people (G15 batch 2, 12-15 - Bulbapedia's "Ingredients Seller", "Curry"; their rules:
# src/world/galar_curry.py). Run by galar.py (exec, sharing its helpers) after the Watt Traders.
#   The three Ingredients Sellers stand where Shield's file has its hikers there (z_wr0102_YAMAOTOKO - Rolling Fields,
#     across from the Meetup Spot; z_wr0134_YAMAOTOKO - Hammerlocke Hills, by the city's door; z_wr0201_YAMAOTOKO_0 - the
#     Fields of Honor, by the farm in front of the Master Dojo): the Wild Area's chat hikers on those spots become them.
#   The Camping King: the file's z_wr0105_CAMP_KING at East Lake Axewell (tr0065_00_buffer3 in the file - no sheet yet: the muscled man stand-in).
#   The Master Dojo's refrigerator: in the kitchen corner (a spot, nothing drawn) - Honey's 100,000 W fills it.
def _swap(m, x, y, opt):
    """Whoever the map stands at (x, y) becomes opt (else opt is added there)."""
    ns = sorted((b, a) for b, r in enumerate(m["art"]) for a, c in enumerate(r) if c == "N")
    if (y, x) in ns:
        m["people"][ns.index((y, x))] = opt
    else:
        _add(m, x, y, opt)


_SELL = {"text": "Ingredients Seller", "action": "EVENT", "_look": STAND_INS["tr0049_00_wondervogel"]}
_swap(WA, 160, 201, dict(_SELL, event={"world": "galar_curry", "who": "rolling"}))
_swap(WN, 183, 37, dict(_SELL, event={"world": "galar_curry", "who": "hills"}))
_add(IS, 187, 24, dict(_SELL, event={"world": "galar_curry", "who": "honor"}))
_add(WA, 146, 90, {"text": "Camping King", "action": "EVENT", "_look": STAND_INS["tr0155_00_muscle"],
                   "event": {"world": "galar_curry", "who": "king"}})
_add(_dj, 43, 10, {"text": "Refrigerator", "action": "EVENT", "draw": "none", "no_tag": True,
                   "event": {"world": "galar_curry", "who": "fridge"}})

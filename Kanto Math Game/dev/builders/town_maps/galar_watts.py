# Galar's Watt Traders (G11 batch 1, 12-15 - Bulbapedia's "Watt Trader"; their shop: src/world/galar_watts.py). Run by
# galar.py (exec, sharing its helpers) after the Isle and the Tundra are built.
#   The Wild Area's seven, in League staff's look, each beside its spot's Pokemon Breeder as in the games (Meetup Spot,
#     East Lake Axewell, Giant's Seat, Bridge Field, Hammerlocke Hills, Giant's Cap; Dappled Grove has no breeder in the
#     file: the middle of its part of the map).
#   The Fields of Honor's: the file's Dojo student shop (z_wr0201_MONKASEI_M_SHOP) in front of the Master Dojo.
#   Snowslide Slope's: the file's hiker there (z_wr0306_YAMAOTOKO).
_WT_LINE = ["Watt Trader: Hello there! I'm your Watt Trader! Spend your Watts on something nice!"]
for _m, _x, _y, _key in ((WA, 158, 246, "meetup"), (WA, 135, 87, "axewell"), (WA, 30, 188, "dappled"),
                         (WA, 295, 201, "seat"), (WN, 120, 232, "bridge"), (WN, 166, 66, "hills"), (WN, 106, 152, "cap")):
    _add(_m, _x, _y, {"text": "Watt Trader", "action": "EVENT", "_look": STAND_INS["tr0024_00_leagueStaffM"],
                      "event": {"world": "galar_watts", "trader": _key, "lines": list(_WT_LINE)}})
_add(IS, 185, 19, {"text": "Watt Trader", "action": "EVENT", "_look": STUDENT_M,
                   "event": {"world": "galar_watts", "trader": "honor",
                             "lines": ["Watt Trader: Wotcher! I'm your Watt Trader! You want to get something?"]}})
_add(CTN, 252, 201, {"text": "Watt Trader", "action": "EVENT", "_look": STAND_INS["tr0049_00_wondervogel"],
                     "event": {"world": "galar_watts", "trader": "snowslide"}})
# The Bike Lady by the Master Dojo (G11 batch 2, 12-15; the file's z_wr0201_SUB_012_WORKER_F - a worker's look, no sheet
# yet: the middle-aged woman's stand-in): Sparkling White / Glistening Black for a Rotom Bike with Water Mode
# (src/world/galar_bike.py).
_add(IS, 169, 19, {"text": "Bike Lady", "action": "EVENT", "_look": STAND_INS["tr0152_00_middleF"],
                   "event": {"world": "galar_bike", "lines": ["Bike Lady: What a lovely Rotom Bike! Fancy a new look for it?"]}})

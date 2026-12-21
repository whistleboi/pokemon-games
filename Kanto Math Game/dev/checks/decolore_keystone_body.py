# The Decolore Islands after the tournament (12-21, Jordan: "Add Meloetta and have Alexa give a Key Stone. Have the search for the Keystone
# as a part of the story", then "only allow the Houndoom to Mega in the islands ... a unique Keystone that only works for the Houndoom one,
# A Primitive version"): the three chapters and their people, Meloetta's battle, wild Houndour, and the Old Key Stone's rule - it wakes
# only the Houndoominite, only on the islands, and never stands in for a Kalos Key Stone.
#   bash dev/checks/run.sh decolore_keystone
import json
from types import SimpleNamespace as NS
from src.pokemon import forms
from src.pokemon.items import STORY_TEXT

D = json.load(open("assets/data/decolore_area_data.json", encoding="utf-8"))
T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
T = T.get("maps", T)
fails = 0


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


def people(key):
    m = T[key]
    spots = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    return {s: (q if isinstance(q, list) else [q]) for s, q in zip(spots, m["people"])}


print("The search, in the Journal")
ms = {m["id"]: m for m in D["JOURNAL_MISSIONS"]}
chain = [("decolore_m38", "dc_pa_done", "dc_ks_log"), ("decolore_m39", "dc_ks_log", "dc_ks_stone"), ("decolore_m40", "dc_ks_stone", "dc_ks_done")]
for mid, start, done in chain:
    m = ms.get(mid)
    check(m and m["type"] == "MAIN" and m["condition"]["flag"] == start and m["completed_flag"] == done and m["steps"][-1]["done"] == done,
          f"{mid} {m and m['title']}: after {start}, ends with {done}")

print("Its people")
de, pa = people("DESERTED_ISLAND"), people("PALADIN_ISLAND")
alexa = [o for o in pa.get((48, 81), []) if o.get("text") == "Alexa"]
ask = next((o for o in alexa if "dc_ks_ask" == (o.get("event") or {}).get("flag")), None)
check(ask and (ask["event"].get("travel") == "DESERTED_ISLAND"), "Alexa on Paladin's pier tells you what the stone is, and takes you to the deserted island")
ship = next((o for o in de.get((43, 87), []) if (o.get("event") or {}).get("flag") == "dc_ks_log"), None)
check(ship and "dc_ks_ask" in ship["condition"], "the old ship's log has the page that stuck: once Alexa has asked")
statue = next((o for o in de.get((41, 40), []) if (o.get("event") or {}).get("quiz_flag") == "dc_ks_sing"), None)
check(statue and "dc_ks_log" in statue["condition"] and statue["event"].get("must_be_right"), "the stone Mismagius: the captain's song, to the right line")
boss = next((o for o in de.get((46, 30), []) if o.get("action") == "BOSS"), None)
b = (boss or {}).get("boss") or {}
check(b.get("id") == 648 and b.get("victory_flag") == "decolore_meloetta" and "dc_ks_sing" in boss["condition"],
      f"Meloetta above the star: Lv.{b.get('level')}, after the song")
stone = next((o for o in de.get((46, 30), []) if (o.get("event") or {}).get("flag") == "dc_ks_stone"), None)
check(stone and "decolore_meloetta" in stone["condition"], "the little grey stone, once Meloetta's battle is over (won or caught)")
gift = next((o for o in de.get((47, 90), []) if (o.get("event") or {}).get("flag") == "dc_ks_done"), None)
check(gift and gift["event"].get("gift_item") == {"OLD_KEY_STONE": 1} and "dc_ks_stone" in gift["condition"], "Alexa sets it on her camera strap: the Old Key Stone")
check(D["DECOLORE_PALADIN_FIELDS_PERCENTAGES"].get("228", 0) > 0, "wild Houndour in Paladin's fields (somebody to hold the Houndoominite)")
check("OLD_KEY_STONE" in STORY_TEXT, "the Old Key Stone says what it does in the Bag")

print("The Old Key Stone's rule")
A = g.assets
hd = NS(id=229, form="normal", meta_id=None)
zard = NS(id=6, form="normal", meta_id=None)
old = {"OLD_KEY_STONE": 1, "HOUNDOOMINITE": 1, "CHARIZARDITE_X": 1}
mega = lambda mon, inv, place: [f["form"] for f in forms.player_forms(A, mon, inv, False, place)]
check(mega(hd, old, "DECOLORE") == ["mega"], f"Houndoom Mega Evolves on the islands: {mega(hd, old, 'DECOLORE')}")
check(mega(hd, old, "") == [] and mega(hd, old, "KALOS") == [], "...and nowhere else (Unova's mainland, Kalos)")
check(mega(zard, old, "DECOLORE") == [], "no other Mega Stone answers it, even on the islands (Charizardite X)")
check(mega(hd, {"HOUNDOOMINITE": 1}, "DECOLORE") == [], "no Key Stone at all: no Mega")
check(mega(zard, {"MEGA_RING": 1, "CHARIZARDITE_X": 1}, "") != [], "a real Key Stone still works everywhere, as before")
check("OLD_KEY_STONE" not in forms.KEY_STONES, "it isn't one of the Key Stones Kalos and Orre look for (no early Mega story)")
print(f"##### {fails} failures")

"""python dev/builders/unova_shops.py : each Unova Poke Mart's second clerk (the specialty counter) as the area's "extra_stock"
(src/states/systems/mart.py _extra_stock), today Black 2 / White 2's and two years ago Black / White's (11-30).

The lists are Bulbapedia's city pages ("Lower cashier", read from the wikitext with each item's game note), cross-checked
against Black 2's own shop lists (a block of 0xFFFF-ended item lists in the ROM at 0x10e25300: Castelia's Heal / Net / Nest
Ball, Mistralton's TM07 / 11 / 18 / 37, Icirrus's Dusk / Timer / Quick Ball, the League's eight balls... all there; the block
holds both games' lists end to end, so which list is which town is taken from the pages). Mail is left out (the game has no
mail). TMs are Gen 5's numbers, turned into ours by their move (tms.json). The upper counter is mart.py's own, by badges."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(os.path.dirname(HERE))
P = os.path.join(GAME, "assets", "data", "unova_area_data.json")
TM5 = {4: "CALM-MIND", 7: "HAIL", 8: "BULK-UP", 11: "SUNNY-DAY", 14: "BLIZZARD", 16: "LIGHT-SCREEN", 18: "RAIN-DANCE",
       20: "SAFEGUARD", 21: "FRUSTRATION", 25: "THUNDER", 27: "RETURN", 33: "REFLECT", 37: "SANDSTORM", 38: "FIRE-BLAST",
       73: "THUNDER-WAVE", 74: "GYRO-BALL"}
B2 = {   # (today: Black 2 / White 2)
    "VIRBANK_CITY": ["HEAL_BALL", "NET_BALL"],
    "CASTELIA_CITY": ["HEAL_BALL", "NET_BALL", "NEST_BALL"],
    "NIMBASA_CITY": ["TM73", "TM74", "TM16", "TM33"],
    "DRIFTVEIL_CITY": ["NET_BALL", "NEST_BALL", "DUSK_BALL"],
    "MISTRALTON_CITY": ["TM07", "TM11", "TM18", "TM37"],
    "ICIRRUS_CITY": ["DUSK_BALL", "TIMER_BALL", "QUICK_BALL"],
    "OPELUCID_CITY": ["DUSK_BALL", "TIMER_BALL", "QUICK_BALL"],
    "LENTIMAS_TOWN": ["POKE_BALLS", "GREAT_BALL", "ULTRA_BALL", "POTION", "SUPER_POTION", "HYPER_POTION", "MAX_POTION", "FULL_RESTORE",
                      "REVIVE", "ANTIDOTE", "PARALYZE_HEAL", "AWAKENING", "BURN_HEAL", "ICE_HEAL", "FULL_HEAL", "ESCAPE_ROPE", "REPEL",
                      "SUPER_REPEL", "MAX_REPEL"],
    "UNDELLA_TOWN": ["LUXURY_BALL", "DIVE_BALL"],
    "LACUNOSA_TOWN": ["TM14", "TM25", "TM38"],
    "HUMILAU_CITY": ["LUXURY_BALL", "DIVE_BALL", "NET_BALL"],
    "ACCUMULA_TOWN": ["REPEAT_BALL", "NEST_BALL", "QUICK_BALL"],
    "STRIATON_CITY": ["TM04", "TM08"],
    "UNOVA_POKEMON_LEAGUE": ["HEAL_BALL", "NET_BALL", "NEST_BALL", "QUICK_BALL", "DUSK_BALL", "TIMER_BALL", "REPEAT_BALL", "LUXURY_BALL"],
}
W1 = {   # (two years ago: Black / White)
    "PAST_STRIATON_CITY": ["HEAL_BALL"],
    "PAST_NACRENE_CITY": ["HEAL_BALL", "NET_BALL"],
    "PAST_CASTELIA_CITY": ["HEAL_BALL", "NET_BALL", "NEST_BALL"],
    "PAST_NIMBASA_CITY": ["TM21", "TM27", "TM73", "TM74", "TM16", "TM20", "TM33"],
    "PAST_DRIFTVEIL_CITY": ["NET_BALL", "NEST_BALL", "DUSK_BALL"],
    "PAST_MISTRALTON_CITY": ["TM07", "TM11", "TM18", "TM37"],
    "PAST_ICIRRUS_CITY": ["TM14", "TM25", "TM38"],
    "PAST_OPELUCID_CITY": ["DUSK_BALL", "TIMER_BALL", "QUICK_BALL"],
    "PAST_UNDELLA_TOWN": ["LUXURY_BALL", "DIVE_BALL"],
    "PAST_POKEMON_LEAGUE": ["HEAL_BALL", "NET_BALL", "NEST_BALL", "QUICK_BALL", "DUSK_BALL", "TIMER_BALL", "REPEAT_BALL", "LUXURY_BALL"],
}


def ours(item, tms):
    m = re.match(r"TM(\d+)$", item)
    if not m:
        return item
    move = TM5[int(m.group(1))]
    key = next((k for k, v in tms.items() if str((v.get("move") if isinstance(v, dict) else v) or "").upper().replace("_", "-") == move), None)
    if key is None:
        raise SystemExit(f"no TM of ours teaches {move}")
    return key


def main():
    tms = json.load(open(os.path.join(GAME, "assets", "data", "tms.json"), encoding="utf-8"))
    raw = open(P, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in raw[:2000] else "\n"
    data = json.loads(raw)
    prog = data["STORY_PROGRESSION"]
    for area, items in {**B2, **W1}.items():
        if area not in prog:
            print("no area", area)
            continue
        prog[area]["extra_stock"] = [{"item": ours(i, tms)} for i in items]
    text = json.dumps(data, indent=2, ensure_ascii=False) if "--rewrite" in sys.argv else None
    if text is None:   # (the file's layout kept: each area's block rewritten in place, as unova_trainers.py does)
        text = raw
        for area in [a for a in {**B2, **W1} if a in prog]:
            a = prog[area]
            block = json.dumps(a, indent=2, ensure_ascii=False).replace("\n", nl + "    ")
            start = text.index('%s    "%s": {' % (nl, area))
            i = start + len(nl) + 4 + len('"%s": ' % area)
            depth, k, ins = 0, i, False
            while True:
                c = text[k]
                if ins:
                    if c == "\\":
                        k += 2
                        continue
                    if c == '"':
                        ins = False
                elif c == '"':
                    ins = True
                elif c == "{":
                    depth += 1
                elif c == "}":
                    depth -= 1
                    if depth == 0:
                        break
                k += 1
            text = text[:i] + block + text[k + 1:]
    assert json.loads(text)["STORY_PROGRESSION"] == prog
    open(P, "w", encoding="utf-8", newline="").write(text)
    print("wrote", len(B2) + len(W1), "Marts' second counters")


if __name__ == "__main__":
    main()

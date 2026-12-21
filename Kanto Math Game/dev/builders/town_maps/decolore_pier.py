"""Castelia's Prime Pier, where the Decolore cruise starts (D2, 12-20): Porter of the Decolore Queen, and the "Holo Caster News"
assistant whose free VIP tickets are for the wrong boat. In a file of its own because unova.py puts them on the pier and
decolore.py copies rooms of unova.py's."""
CREW, STEWARD = "sheet:g5_rita.png", "sheet:b2_c71.png"   # (CREW: until the Sprites lane's red and black recolour)
LURED, PASS = "dc_ferry_lured", "dc_ticket"


def _say(text, *lines, **kw):
    return dict({"text": text, "action": "EVENT", "event": {"lines": list(lines)}}, **kw)


PIER = [
    (11, 14, [_say("Porter", "Porter: The Decolore Queen only sails for Trainers who've beaten the Champion.", _look=STEWARD, condition=["not:beat_unova_champion"]),
              _say("Porter ", "Porter: The Decolore Queen sails for the Decolore Islands today! May I see your ticket?",
                   "Porter: No ticket? Oh dear, we're all booked up. Though I heard someone down the pier is giving some away...",
                   _look=STEWARD, condition=["beat_unova_champion", "not:" + PASS]),
              {"text": "Porter  ", "action": "EVENT", "condition": ["beat_unova_champion", PASS], "_look": STEWARD, "event": {
                  "lines": ["Porter: A first-class ticket! Welcome, welcome. All aboard the Decolore Queen!"], "heal": True, "travel": "DECOLORE_FERRY"}}]),
    (18, 17, {"text": "Show assistant", "action": "EVENT", "_look": CREW, "condition": ["beat_unova_champion", "not:" + PASS], "event": {
        "lines": ["Assistant: Looking for the Decolore Queen? It's your lucky day! Holo Caster News is giving away VIP tickets!",
                  "Assistant: And the VIP boat is boarding right now. No, not that one. The... cosy one, round the back. Hurry, hurry!"],
        "flag": LURED, "travel": "DECOLORE_OLD_FERRY", "land_floor": [1, 7, 6]}})]

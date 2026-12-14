"""The Spiky-eared Pichu (HeartGold / SoulSilver; Johto gaps 12-14; our form id 2060, FORM_MAP in johto_area_data).

As SoulSilver's D36R0101 script: walk up to Ilex Forest's shrine with a Pichu leading (the game wants its event
Pikachu-coloured Pichu; ours: any Pichu) and the Spiky-eared Pichu comes out from behind it, plays with yours, and an old man
comes by ("This must be the Pichu that has lived in this forest for some time..."). She joins you: Lv 30, female, Naughty,
Static, Helping Hand / Volt Tackle / Swagger / Pain Split, never Shiny - and she never evolves (src/pokemon/evolution.py).
With six already, the old man asks you to make room at a Center and come back: the scene plays again.
The scene is the map's own (dev/builders/town_maps/johto.py ILEX_FOREST "scenes"); it ends with story event
"spiky_pichu_join" ({"world": "spiky_pichu"})."""

FORM_ID = 2060
GOT = "johto_spiky_pichu"
SEEN = "spiky_pichu_seen"   # (the shrine scene's own flag: cleared when your team was full, so it plays again)
MOVES = ["HELPING-HAND", "VOLT-TACKLE", "SWAGGER", "PAIN-SPLIT"]


def event(state, ev, lines, show):
    from src.world import story_events
    game = state.game
    story = game.story_manager
    flags = story.story_flags
    if flags.get(GOT):
        show(["Old man: Being with friends should make it happy. Take good care of it."])
        return
    if len([p for p in story.player_team if p]) >= 6:
        flags.pop(SEEN, None)
        show(["Old man: You are carrying a lot of Pokemon. Why don't you store one of them at the Pokemon Center?",
              "Old man: I will take care of it in the mean time."])
        return
    story_events.gift_pokemon(game, FORM_ID, 30, None, 0, True)
    mon = story.player_team[-1]
    mon.moves = list(MOVES)
    mon.pp = {}
    mon.nature = "NAUGHTY"
    mon.gender = "F"
    mon.level = 30
    mon.current_hp = mon.get_max_hp()
    flags[GOT] = True
    show(["Old man: Oh, here it is! Young Pokemon Trainer, I will give you this Poke Ball. I used to use them when I was younger.",
          "{player_name} put the Spiky-eared Pichu in the Poke Ball!",
          "It seems that Spiky-eared Pichu wants to stay in your Poke Ball.",
          "The Spiky-eared Pichu joined your team!",
          "Old man: Being with friends should make it happy. Take good care of it."])

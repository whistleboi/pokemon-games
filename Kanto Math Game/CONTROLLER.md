# Playing with a controller

A Switch Pro Controller or a pair of Joy-Cons works over USB or Bluetooth. Nothing to install: plug it in (or pair it in
Windows' Bluetooth settings) before or while the game runs. Other pads work too, by the letters on their buttons.

The buttons follow Pokemon Scarlet and Violet's default controls.

| Button | Walking | Menus | Battle |
|---|---|---|---|
| Left stick, D-pad | Walk | Move the cursor (hold to go on) | Move the cursor |
| Left stick pressed in | Dash, till you let the stick go | | |
| Right stick | Turn the camera (Kalos, Alola, Galar, Hisui, Paldea); elsewhere a pointer | Pointer (A taps) | Pointer |
| Right stick pressed in | The camera's distance, in the same regions (the mouse wheel on a computer) | | |
| A | Talk, look, pick up | Confirm | Confirm |
| B | Koraidon / Miraidon's jump in Paldea (at a steep face: climbs; again in the air: glides, once it can); turbo on the Rotom Bike | Back; moves text on | Back; moves text on |
| X | Menu | Close the menu; letters, at a name box | The Bag; the next Ball when catching |
| Y | Map | Closes the map | |
| - | Pokedex | Closes the Pokedex | |
| + | Run or ride till pressed again (Paldea: on or off Koraidon / Miraidon, R on a keyboard) | | |
| L | Camera back behind you | Page or tab back | |
| R | Let's Go: your Pokemon out, or back | Page or tab on | Tera, Mega, Z-Move or Dynamax |
| ZR | The guide arrow: the way to the Journal's next stop (Q on a keyboard) | | |
| ZL (hold) | The buttons beside the map (and the little book, when the Journal has something new), and a list of the controls | | |

Minigames: A is the action, the stick steers, Y / X / A (and B) are the answers from left to right, + leaves.

Typing: X opens the letters. A types, B deletes, Y is a space, L swaps big and small, + is done.

Sources, read 12-15: gamepedia.jp/pokemon-sv/archives/7099 and shortcutposters.com/games/pokemon-scarlet-violet. R for
Terastallizing is from guides found by search. Ours, as those games have nothing like it: the pointer, L / R for pages, the D-pad
walking, ZL's buttons (there it locks on), the minigame answers. ZR throws a Ball there; here it
sends the guide arrow.

How it works: src/core/pad.py. A new screen that moves its own cursor with the arrows goes in OWN_ARROWS (src/ui/keyboard.py).

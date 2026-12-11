# Paldea walk-and-look pass (final pass F5, plan 2; triage A36-A41)

One map group per sitting: the live-3D play camera at each spot (4 turns), the walk grid round it, and these findings. Fixes come after, each as its own step with its own commit and checks. Nothing is fixed during a sitting.

Shots and scripts: the shared notes folder, `paldea2_look_pass/g<N>/` (the 12. Paldea session's notes).

## Group 1: Mesagoza and the south (paldea-2, 12-11)

Looked at: Mesagoza's two gates from both sides (A36), the Cabo Poco / Area One East seam (A36), and the leftover cut scraps (A41). A19's fountains and doors wait for F13's scenes, so they are not in this sitting.

### Findings

**G1-1. Mesagoza's gate tiles stand at 0 m (A36, must fix).**
- The tiles `_gate_gap` opens (Batch 2) were shut when the scene was prebaked. They keep a walk height of 0 m, while the street beside them is at 59.5 m (West) or about the same (East).
- In play, crossing a gate drops the player under the city: the camera is under the ground and the view is blank white (shots `gate_west_y*`, `gate_east_y*`).
- Open tiles at 0 m next to ground more than 5 m higher:

| Map | Such tiles | Open tiles at 0 m |
| --- | --- | --- |
| Mesagoza West | 40 | 72 |
| Mesagoza East | 27 | 162 |
| Mesagoza Plaza | 12 | |
| Academy | 3 | |
| Levincia (group 5's edge) | 20 | |

- Area Three's side of the east gate is fine (re-imported in F5 plan 1).
- Fix idea: give each opened tile the height of the open ground it joins, or re-prebake after the gates open. Then scan every Paldea map for open tiles at 0 m beside high ground.

**G1-2. The opening can be walked round (A36, must fix).**
- Cabo Poco's land exits (Route 1, and the 25-tile seam to Area One East) have no bar. The opening's scenes fire on small 7x7 zones: Clavell outside the house, the starters by the second house, Nemona's battle, the send-off.
- After Clavell's scene, a player can walk round the starter zone and leave by Route 1 or Area One East with no Pokémon (a walk test from the house door: 41 Route 1 tiles and 34 Area One East tiles reached). The engine doesn't stop you leaving a map with an empty party.
- In Scarlet you leave Cabo Poco only after the starter, Nemona's battle and the send-off.
- Fix idea: bar Cabo Poco's two land exits until the send-off (`pd_sendoff`), with a line from Mom or Nemona. Do the same on Route 1 / Area One East's side if a seam lets you round it.

**G1-3. Strips no map owns: 2 trainers and 18 item balls left out (A41, must fix).**
- Batch 2's "built maps grow" step (each built map takes its outline's leftover strip) was never done.
- 4,739 walkable 4 m cells (about 76,000 m²) lie in no map's outline and no map's open tiles (`own_now.png`, magenta). The content builder drops whatever stands there.
- The strips:

| Strip | 4 m cells | Was meant for | Left out |
| --- | --- | --- | --- |
| West of Los Platos / Area One North (x 2150-2330, n 1074-1482) | 1,761 | Area One North / Area One Road | Trainers area01_trainer_sch_infant_m and area01_trainer_mountain; balls: Exp. Candy XS, Antidote, Net Ball, Poké Ball x2, Potion x2, Super Potion, Revive, Ether, Heal Ball; TM032, TM041, TM087 |
| Cabo Poco's beaches and cliff foot (x 2234-2526, n 634-806) | 670 | Cabo Poco | Rare Candy x2 |
| Mesagoza's north edge, a_w02 (x 2334-2450, n 1998-2022) | 181 | Academy | TM128 |
| By Poco Path (x 2398-2406, n 922-950) | 16 | Poco Path | nothing |
| The crater's outer rim: north of Area Three (2650-2990, 1826-2062), north of Area Two (1718-1854, 2242-2366), Area Three's east edge (2978-2998, 2070-2398), plus 69 cells at 2138-2170 / 2122-2158 | 2,146 | Area Three, Mesagoza East, Area Two | TM076 (itemball_rare_area15_39, 3000, 2106) |

- a_d02 is fully owned (Area Two / Area Four). Nothing lost there.
- Fix idea: grow each built map over its strip (Batch 2's list), re-import those maps, rerun paldea_content, and check that the 20 return. For the crater rim, check in Scarlet whether it is walkable ground or the rim's cliff, before growing a map over it.

### Fixes (paldea-2, 12-11; Paldea's go-ahead)
**G1-1, done.** Gate tiles take the open-gate level.
- paldea_import's new prebake_map: after the prebake, a tile the built map opens (shut in the cut: the gate gaps) or a door tile that reads 0 m beside higher open ground takes the height of that ground, spread in from it. `--rebake NAME...` re-bakes a map's scene without re-exporting.
- Raised: Mesagoza West 72 tiles, Mesagoza East 170, the Plaza 12 (its doors), the Academy 3, Levincia 20.
- The rescan finds no 0 m gate tile left. The heights match the street beside them (Mesagoza's gates 59.5 m, its doors 69-71 m, the Academy door 82.8 m, Levincia 21.5 m).
- Looked in the game at all five: the views now show the street and the city, not a blank under the city (notes folder `paldea2_look_pass/g1_fixes/sheet.png`).
- Two 0 m tiles remain, outside Mesagoza: South Six (78,62) and South Sea 2 (43,69). Both are ground at the foot of a cliff, and are left alone.

**G1-2, done.** Cabo Poco bars its two ways out until you have a Pokémon (`received_starter_paldea`), as in Scarlet.
- Towards Poco Path (33 tiles): Nemona stops you.
- Towards Area One East (25 tiles): Nemona's mum stops you.

**G1-3, done.** The built maps grow into their strips (paldea_import GROW: each map takes the leftover strip within a box, land only, never another map's outline, city or built tiles).
- Cabo Poco +2,038 open tiles, Poco Path +200, Area Two +1,914, East One +1,808; Area Three, Area Four and West One North re-cut whole.
- Back in: trainers area01_trainer_sch_infant_m and area01_trainer_mountain; 16 balls (13 in Area Four's west strip, Cabo Poco's two Rare Candies, TM076 on East One's rim).
- TM128 (itemball_rare_area02_6), 16 m north of the Academy's grid, is placed on the Academy's nearest open tile (paldea_content BALL_ON). It is on the verify list.
- journal_rules: 0 fails (no Feat TM clash).

### Looked at, fine
- Mesagoza's gates from outside: Area Two's side (the bridge road and gatepost) and Area Three's side (the canyon road and the city wall) read right (`sheet_gates.png`).
- The Cabo Poco / Area One East seam is a sandy beach path between cliffs, which reads right from both sides (`sheet_seam_strip.png`).
- The west strip seen from Area One Road and Area One North: grass, paths and trees, plainly walkable ground. This bears out G1-3.

### Not looked at this sitting
- A19's two plaza fountains and five doors (F13 adds the streaming scenes first).

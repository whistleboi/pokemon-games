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

## Group 2: the bases' fences (paldea-2, 12-11)

Looked at: the five Team Star bases (A36). For each base: its gates (4 turns), and the three longest edge runs where another map's open ground lies within 4 tiles outside, more than 12 tiles from a gate (looking out, and 45 degrees either side). Shots: `paldea2_look_pass/g2/sheet_<base>.png`. Measure: `fence.py`.

Each base joins its area only through its seam tiles at the gates; every other edge tile is shut on both sides (the cut's `_gates_only` rule).

| Base | Gate seam | Edge tiles with open ground just outside, away from gates | The 3 longest runs |
| --- | --- | --- | --- |
| Segin | West One North, 31 tiles | 324 | 35, 30, 22 |
| Schedar | East One, 53 tiles | 229 | 23, 22, 20 |
| Navi | Tagtree 9 tiles, Glaseado 10 tiles | 220 | 51, 36, 31 |
| Ruchbah | North Three, 17 tiles | 445 | 79, 71, 54 |
| Caph | North Two, 15 tiles | 65 | 16, 15, 11 |

### Findings

**G2-1. Away from the gates, most edges are an unseen line on open ground (A36, needs a decision).**
- Every gate shows Scarlet's own barricade panels and banners, as expected.
- Elsewhere, the line stands on:
  - a real cliff or pit: Segin run 0, Schedar runs 0-2, Caph run 1. These read right.
  - Scarlet's own low wooden fence: Navi run 1, Ruchbah run 2, and part of Caph's south edge. These read right.
  - open grass with nothing to stop you: Segin run 1 (186,6), Navi run 0 (73,10) and run 2 (159,95), Ruchbah run 0 (131,39), Caph runs 0 and 2 (140,132; 125,134). Here you walk into nothing.
  - a road that runs on out of the base: Ruchbah run 1 (31,20). This one is the worst.
- Choices:
  - (a) Keep the bases shut except at their gates, and put a fence or barricade prop along the open stretches.
  - (b) Open each base's open-ground edges to its area once its boss is beaten, keeping only the gates and real cliffs shut beforehand.
  - (c) Open them from the start, as an open-world area (the raid only needs the gate).
  - Scarlet's own behaviour should decide this. In the game, the base raid happens inside a closed arena. Check how far the bases are walkable from outside outside the raid.

**G2-2. Navi has a second way in, from Glaseado (A36, check).**
- A 10-tile seam at (27-36, 1-10) onto Glaseado. Earlier notes name only the Tagtree gate.
- The shots show a rock gully with grass, and no barricade. Check in Scarlet whether this is a real path into the base; if not, shut it.

### Fixes (paldea-2, 12-11; Jordan: "Barricades, as in game")
**G2-1, done.** Scarlet's own base barricade (objects_un_base_barricade04, 6.3 m wide, the one the file stands at the gates and in the dan_<type>_streaming_m scenes) now stands along every open stretch of the five bases' edges.
- An open stretch: a base tile beside a shut tile, more than 12 tiles from a gate, with another map's open ground within 4 tiles straight out, and no more than 2.5 m up or down in between (cliffs and pits stay bare).
- 363 panels, one every 6 m along each stretch, turned along it: Segin 93, Schedar 58, Navi 70, Ruchbah 121 (across its road too), Caph 21. Tool: paldea_rom_tools/base_fences.py writes base_fences.json; svscene.placements() adds them as scene "pd_base_fence".
- The walk grid is unchanged: the panels stand on tiles that were already shut. The gates are as they were.
- Re-exported: the five base scenes, and the scenes beside them (Artazon, North Two, East Three, Tagtree, North Three, Area Three, East One, West One North), so the barricades also show from outside.
- Looked in the game from inside each base (`paldea2_look_pass/g2_fixes/sheet_<base>.png`): continuous barricades on the open runs, Ruchbah's road closed, cliff runs bare.

**G2-2, kept.** Navi's 10-tile seam onto Glaseado (27-36, 1-10) is open ground in Scarlet's terrain: 138-140 m across it, no steeper than the slopes inside the base, and the file places nothing there (no wall, rock or invisible-wall object). So it stays a second way in, as the game's terrain has it. It is on the verify list, because the file's only base exit event is the Tagtree gate.

### Looked at, fine
- All six gates: barricades, banners and the boss's area read right from inside.
- Cliff and fence stretches listed above.

### Not looked at this sitting
- The bases from outside (the area's side of each edge).
- The raid arenas and the boss's stage (the story suites cover them).

## Group 3: the caves (paldea-2, 12-11)

Looked at: Dalizapa, Alfornada Cavern, Oni Mountain's cave, Oni's Maw and the Dreaded Den (A37). For each: every way out from both sides (4 turns), the spot farthest from every way out, the map's own cave fog (as the game draws it), and whether every way out joins every other on the walk grid. Shots: `paldea2_look_pass/g3/sheet_<cave>.png` (one row per spot: deep, then each "from_<area>", then each "mouth_<area>"). Script: `zz_look6_body.py`.

| Cave | Open tiles | Walk pieces | All ways out joined? |
| --- | --- | --- | --- |
| Dalizapa | 34,705 | 1 | yes (Glaseado, Medali, West Three, Zapapico) |
| Alfornada Cavern | 24,463 | 21 (main 23,499) | yes, but 964 tiles are cut off |
| Oni Mountain's cave | 737 | 1 | yes (Infernal Pass, Oni's Maw, Oni Mountain) |
| Oni's Maw | 673 | 16 (largest 504) | **no** |
| Dreaded Den | 19 | 1 | yes (its one way out) |

### Findings

**G3-1. Oni's Maw does not join through (A37, must fix).**
- Its way in from Oni Mountain (2 tiles) is in a 504-tile pocket. Its 65-tile seam onto Oni Mountain's cave is in a separate 86-tile pocket around (65,35). Nothing joins them: no climb tile, ledge or warp.
- The rest of the map is 14 more pockets (64 tiles at (129,17), and smaller). Of 191x132 tiles only 673 are open, so the cut keeps only thin strips of a large cavern.
- In Scarlet the Maw is one walkable cavern. Re-cut it so the two ways in join and the cavern floor is walkable as one.

**G3-2. Alfornada Cavern: 964 floor tiles cut off (A37, "its floor"; must fix).**
- The three ways out (Alfornada, South Six, West One South) all join. But 20 pockets don't join the main floor.
- The largest, 693 tiles at x 193-212 / y 183-199, is walled off by one straight column of shut tiles at x=192 running down rows 183-199. That looks like a cut seam (an outline or crop line), not rock. The others are 168 tiles at (28,110), 47 at (171,224), and smaller.
- The map's climb slopes ("/" with rock_climb) don't join them either.

**G3-3. Grey grid blocks deep in Alfornada Cavern (A37, look).**
- At the spot farthest from every way out, (191,210), the view is untextured grey blocks with a grid on them. They look like stand-in or collision boxes the export drew as models.
- Find their model names and leave them out of the scene.

**G3-4. See-through walls inside every cave but Dalizapa (A37, look).**
- Oni's Maw, Oni Mountain's cave, the Dreaded Den and Alfornada's mouths show large jagged holes in the rock (the fog colour through missing faces) and bits of the outside (grass, sky) through them.
- The cave export keeps only faces near the walked floor (CAVE_HEAD 8 m) and drops downward-facing ones (CAVE_ROOF). In these tight caves that also drops walls and ceilings right beside you.
- Oni Mountain's cave at its Infernal Pass mouth also shows a flat untextured beige plane.

**G3-5. Dalizapa's dark sky over Medali and Zapapico (A37, minor).**
- Dalizapa is one piece, and its walls and floor read right inside.
- Its seams onto Medali and Zapapico lie out in the open towns, so for the last stretch you walk in the town under the cave's dark fog sky. From the town's own map the sky is normal.
- Either end the cave's seams at the tunnel mouths, or let the cave's fog fade out past its walls.

### Fixes (paldea-2, 12-11; Paldea's go-ahead: "fix all five so the caves match Scarlet")
Shots after: `paldea2_look_pass/g3_fixes/sheet_<cave>.png` (same spots as the findings).

| Cave | Open tiles | Walk pieces (warps counted) | All ways out joined? |
| --- | --- | --- | --- |
| Alfornada Cavern | 21,581 | 1 (21,551) + scraps of 9 tiles or less | yes, all four (South Six's low mouth by its passage's link pads) |
| Oni's Maw | 2,420 | 13, every one with a mouth onto Oni Mountain's crater | yes: 2,414 reached from Oni Mountain |
| Oni Mountain's cave | 737 | 1 | yes |
| Dreaded Den | 19 | 1 | yes |
| Dalizapa | 34,705 | 1 | yes |

- **G3-1, done.** Oni's Maw's open-air crater (1,522 tiles) is Oni Mountain's map, and its story is there: the Dreaded Den's mouth, Kieran's battle and 5 balls. The Maw's floor around it was cut into pockets with no way out, and 1,105 tiles of it were shut.
  - Now every pocket of 10+ tiles gets up to 4 mouths onto the crater ground it meets: within 2 cells and 1 m of height, the best in each 20 m patch, 6 tiles apart (paldea.py `_pocket_mouths`).
  - Only floor the game walks on; no wall opened. The Maw and the crater are walked as one, as in Scarlet.
  - Open tiles 673 -> 2,420. All of them but 6 are reached from Oni Mountain, and the Maw's 4 balls/people are all in reach.
- **G3-2, done, and the finding was wrong.** The "floor" east of x=192 was not Alfornada Cavern.
  - It was the Indigo Disk Terarium's sea planes (`objects_un_dlc2_sea01_n` / `_e`, 149.5 m, 70+ m under the cave floor). The x=192 "cut column" is the 1-tile seam between those two planes.
  - The cause: in Paldea's own mapset the model index let every DLC scene through except the `ter_` terrain ones (svblockout.paldea_own). So the Terarium's cave, sea, water, cube city, Center and benches (39 pieces) were read here as cave floor and drawn. Kitakami's and the Terarium's own scenes are now left out of Paldea's maps.
  - Alfornada Cavern re-cut: 3,629 tiles gone, 628 joined in. Of the cut: 1,618 on the sea planes, 1,857 on the Terarium's other planes and its a_su203 cave model (100-160 m), and 154 at cave-floor height that the old joins had opened to reach them.
  - Scarlet's real floor is all one piece: Alfornada, South Six's upper mouth and West One South join on foot.
  - South Six's low mouth (17,154) opens into a passage at 163-187 m that climbs east under the cavern's 228-290 m upper floor and comes out at the foot of the wall onto its 207 m floor (x=104, y 159-165). This was traced on Scarlet's own floor faces.
  - One walk layer can't hold both levels, so the passage is a pair of walk_town link pads, (38,160) <-> (104,162): step onto one end and you come out at the other. paldea_story_10's walker now follows link pads too.
  - Before, it joined only across the sea planes.
- **G3-3, done.** The grey grid blocks were the Terarium's cube city and Center machines (same cause). They're gone with the filter.
- **G3-4, done.**
  - The black shards in Kitakami's cave walls were the caves' `covermesh` parts: all-black opaque caps the game shows over a cave from outside. They're left out of cave scenes, drawing only.
  - A wall's faces now take the height of the walked floor within 6 m (CAVE_WALL), not the height map's. Downward faces are left out only over the walkway and past the walls' reach.
  - The beige plane at the Infernal Pass mouth was the cave's pool: Kitakami's water is shader water with no picture. Untextured water/sea/lake/river materials are now drawn as the export's water.
  - Re-exported: Alfornada Cavern, Oni's Maw, Oni Mountain's cave, the Dreaded Den.
  - What shows through now is the outdoors past each mouth, and the Maw's open crater.
- **G3-5, done, by the fog rather than by moving the seams.**
  - Dalizapa's map holds the passage and also its snowy slopes at both ends, down to Medali and Zapapico: 22,361 tiles no other map has. Moving the seams to the mouths would mean new outdoor maps.
  - Instead the cave's fog now holds only over the tunnel's own tiles. On the slopes and at the town seams you have the outdoors' own sky (walk_town `_fog_here`, map key `fog_tiles`; only Dalizapa has one).

### Looked at, fine
- Every way out reads right from the outside map (Glaseado, Medali, West Three, Zapapico, Alfornada, South Six, West One South, Infernal Pass, Oni Mountain).
- Dalizapa's inside: dark rock walls, the fog reads as cave darkness.
- Oni Mountain's cave from Oni Mountain: a proper tunnel.

### Not looked at this sitting
- Kitakami's other cave mouths on its outdoor maps (Timeless Woods, Fellhorn Gorge): only Oni Mountain's were covered here.
- Wild encounters, items and people inside the caves (the story suites cover the story ones).


## Group 4: water and rides (paldea-2, 12-11)

Looked at (A38): every Paldea and Kitakami map's people, balls and land ways out, reached three ways from the map's land ways in: on foot, with the swim (the ride swims after the Open Sky Titan, `pd_bombirdier`), and with the climb (it climbs "/" faces after the Spicy Herb, `pd_ride_climb`). The build's own reach rules were used (doors, rooms, link pads and counters all count), with deep water "o" and "/" faces taken out for "on foot". Plus shots of the shores, Kitakami's rivers, and South Six's re-cut coast. Also done first, on Paldea's word: the leftovers from group 3 (re-export the 5 Paldea scenes with leaked DLC pieces, re-cut them; Kitakami's outdoor scenes re-exported for their water). Shots in the notes folder, paldea2_look_pass/g4.

### Findings
- **Nothing story-gated is reached early, and nothing is out of reach.** Every land way out on every map is reached on foot. All people and balls are reached one way or another.
- **Swim only (after Bombirdier):** Casseroya Lake's islands: the False Dragon Titan (Arven and the Tatsugiri), the League Rep at Watchtower No. 2, trainers Yaiza, Oscar and Aimar, 2 Stakes, 73 balls and 3 raid crystals. All of that is on the lake's islands in Scarlet too (the Casseroya Lake page: Oscar takes Arven to "a small island" for the Titan; the Rep's TM is at Watchtower No. 2). South Six (new, see the re-cut): student Alan and 2 balls on the beaches under the west cliffs, and 1 raid crystal.
- **Climb only (after the herb):** balls only, 1-6 a map (Area Three, Caph base 6, Dalizapa, Glaseado, North One with a raid crystal, Route 1, Tagtree, West One North, South Six 2, and the Kitakami maps); 2 Stakes (West One North, West One South), and Walking Wake in Area Zero's depths (after the Champion, when the ride climbs anyway).
- **Kitakami needs neither** for anything but balls: every person, way out and story spot is on foot. The Teal Mask can be played before either Titan, so this matters. Its rivers are fords: the shallow beds walk, only the pools and lakes are deep.
- **The South Six re-cut** (the Terarium leak, group 3's leftover): 3,007 tiles of the old map stood on Terarium ground, 28-221 m up over what is sea in Scarlet. They are sea now. That moved three things.
  - The low Alfornada Cavern mouth stood on that ground, 30 m out to sea. Scarlet's mouth (its cave_entrance_trigger at 161 m) is a ledge on the sea cliff. The ledge opens, with "/" faces up to it from the water.
  - A 122 m ledge west of the north low mouth, 2 balls on it, was walked to over the leak. It is reached by a 2-tile climb from the 34 m shore.
  - The Terarium's Pokémon Center and Shop counters (157 m) stood on South Six as a Center with a nurse and a clerk. They are gone; the import's point reader dropped the DLC's own points too.
- **Water colour:** Kitakami's rivers, lakes and falls are blue water now (they were beige). The orange along Kitakami's banks (Wistful Fields, Mossfell Confluence, Fellhorn Gorge, Timeless Woods) is the ground's own colour, not water; it was there before the re-export. To check against Scarlet: see the verify list.

### Fixes (paldea-2, 12-11)
| What | How |
| --- | --- |
| DLC pieces on 5 Paldea scenes | Re-exported: Area Four, Alfornada, South Six, South Sea 1, South Sea 2. Area Four's and Alfornada's grids came out the same. |
| South Six and the South Seas' grids | Re-cut, but only the tiles whose ground came from the leak take the new cut (South Six 26,359; South Sea 1 4,204; South Sea 2 1). Water those bring in next to ground over 3 m up is a cliff face (16 tiles). |
| The Terarium's Center on South Six | paldea_import.story_points drops Kitakami/Terarium scenes' points (the same rule as the models). |
| South Six's low cavern mouth | Moved to (91,162) on the 161 m ledge; the ledge opens and its cliff to the sea is "/" (paldea.py `_s6_ledge`). Swim + climb, as in Scarlet. |
| South Six's 122 m ball ledge | Its cliff from the shore, (88,107)-(89,107), is "/". |
| Kitakami's water | The 12 outdoor scenes re-exported (scenes only; their grids are the same). |

### Looked at, fine
- Casseroya's shores and islands from the water: blue lake, grey rock islands.
- The sea along South Six, Area Four and South Sea 2: blue, the cliffs and beaches meet it.
- Kitakami: Infernal Pass's lake and river, Oni Mountain's pools, Wistful Fields' lake, Mossfell's shallow river.

### Not looked at this sitting
- Riding over the water and up the faces in the game (the reach was worked out on the walk grids; the story suites ride where the story needs it).
- Glides: the game has none; everything Scarlet reaches by gliding is reached on foot or by a climb here.

## Group 5: the look list (paldea-2, 12-11)

Looked at (A39), on the game's own screen from part 18's save (Paldea finished): Cascarrafa's waterfalls, Levincia's edges, Kitakami Wilds, the League roof, Area Zero's way signs on the route walker, the lift room, the four shrine doors and rooms, the Terarium's escalator door and Savanna terrace, and each shop kind in Levincia, Cascarrafa and Mesagoza. Shops also checked against each shop's saved Bulbapedia page. Sheets in the notes folder, paldea2_look_pass/g5.

### Findings
1. **Cascarrafa's waterfalls don't draw.** Scarlet's falls down the town's tiers (22 pieces, rows 22-81, round the two waterwheel lifts at (92,52) and (56,68)) are particle effects (`effect/field/enviroment/area10/area10_waterfall_*.ptcl`), not models, so the export has nothing to draw. The walls and channels stand dry. A stand-in would be needed (a water sheet per fall, or a scrolling texture).
2. **Shops against Bulbapedia:**
   - "Gastronome En Famille" is misspelt: Scarlet's is **Gastronomie en Famille**. Its towns match (Levincia, Cascarrafa, Medali, Alfornada).
   - Chansey Supply, Delibird Presents, Go-For-Broke Grill, Jade Palace Garden, Seabreeze Café, Seafood Fresco and Aquiesta match town for town.
   - Missing against the pages: **Mesagoza** has no Artisan Bakery, Barato's, Every Wich Way or Sure Cans, and has 5 Seabreeze Café doors. **Artazon** has no Every Wich Way. **Cortondo** and **Porto Marinada** have no shop rooms; the pages list Artisan Bakery and Every Wich Way there, and Sure Cans in Porto Marinada. To be checked against the file's doors: a page's "Locations" text can over-list, and some may be cosmetic shops we shut on purpose.
   - **Checked in the G5 fixes (12-11):** this line was wrong for Mesagoza. Its shops are spread over the Plaza, West, East and Academy maps, and all of them are there, including 9 Seabreeze Cafés as the page says. Three East doors wait for F13. Artazon's sandwich room is now Every Wich Way. Cortondo's shops are on West Province (Area Two). Porto Marinada has no shop doors in the file.
3. **Area Zero's signs overlap at the landing:** arriving on the Upper Field, the "Area Zero (Depths)" and "West Province (Area Three)" signs draw over each other. The Lower Field / Depths signs sit at the middle of each level's scattered drop and climb spots, as noted before.
4. **The lift room reads "West Province (Area Three)"** (it's a room of West Three), and its way up to Area Zero is signed "Stairs". Scarlet's is the Zero Gate's lift.
5. **Kitakami Wilds looks bare:** open orange ground with rocks, no forest. The 20,861 tiles with no ground (the map's shut middle) weren't on screen from any walked tile. The orange is the same ground colour as on the river banks (verify list).
6. **The shrine doors have no door model:** each is a cliff tile with its label and marker, no Scarlet shrine door in the scene. Inside, each shrine is a flat 2D cave room, not a 3D scene.

### Looked at, fine
- Levincia: the north-west hills draw (brown hill and grass up to the city's edge), the west beach meets the boardwalk, and the city's floors join the terrain without gaps.
- The League roof: the court's shape, the white parapets read as walls, and the way down at the south-west tip is marked. Geeta stays with her "Congratulations again, Champion" line (as built).
- Area Zero on the route walker: the levels draw, and each drop and climb spot carries its level's sign. The Zero Lab door is signed.
- The lift room: arriving down puts you by the lift, and the way out is marked.
- The Terarium: the Academy hall's south end shows the escalators; the plaza's door by the Center; the Savanna terrace (grey walls 82-89 m) stands apart from the plaza floor, with no ramp (as noted).
- Shops: the three shared rooms (shop, sandwich, eatery) draw right with their clerk, the same in every town.

### Not looked at this sitting
- Riding Cascarrafa's waterwheel lifts (whether they're walkable lifts in our map).
- Every one of the ~100 shop rooms one by one (one per kind per town shot; titles checked by data).

## Group 6: performance (paldea-2, 12-11)

Measured (A40) from part 18's save (Paldea finished), with the Journal tracking its mission. Each map was entered, then walked for 240 frames (turning when blocked), each frame updated, drawn and shown. Machine: RTX 5060 Ti. "Real window" is the game's own window. "Slow PC" is the portable copy's Mesa drawing on the CPU (llvmpipe). "Phone" is the flat view with no live 3D. Script and logs: the paldea-2 notes folder, paldea2_look_pass/g6 (perf.py, not in the repo). The numbers are below.

| Map | Real window: first entry | fps, guide off | fps, guide on (95% frame) | Slow PC fps | Memory added |
|---|---|---|---|---|---|
| Casseroya (868 x 696) | 5.1-6.6 s (2.4 s again) | 57 | **5 (1.5 s)** | 14 | 1.0 GB |
| North One (628 x 690) | 2.6 s (0.7 s again) | 65 | 31 (116 ms) | - | 0.65 GB |
| Area Two (514 x 512) | 2.7-3.0 s | 64 | **8 (354 ms)** | 14 | 0.62 GB |
| Area Three (592 x 440) | 2.3-2.6 s | 59 | 35 (25 ms) | - | 0.55 GB |
| Glaseado's north (954 x 642) | 3.5 s | 73 | 53 (49 ms) | - | 0.8 GB |
| Wistful Fields (390 x 672) | 2.8 s | 104 | 108 | - | 0.75 GB |
| Mesagoza | 1.5 s | 160 | 160 | 30 | 0.26 GB |

### Findings
1. **The phone, and any PC without live 3D, crash on every big Paldea map.** With no live 3D, walk_town draws the whole map's flat picture. A map over 300 tiles a side builds one picture of gigabytes (Casseroya would be about 28,000 x 22,000 px), and pygame segfaults as Casseroya is entered. paldea_flat_draw passes only because it tests the route walker (DungeonState), which draws a window of the picture. Paldea's maps are played in walk_town, which has no windowed flat drawing. 40 Paldea maps are past 300 tiles a side.
2. **A sea with a scene hole goes flat, even with a working graphics card.** 11 maps have open tiles with no floor in their scene: East Sea 1 (19), North Seas 1-4 (18, 9, 16, 10), West Sea 1 (28), South Sea 1 (5,930), South Sea 2 (10,595), South Sea 3 (16), South Sea 4 (7) and Torchlit Labyrinth (6). On the real window, South Sea 2 drew flat (no 3D, +2 GB) and **East Sea 1 crashed the game** (the same segfault as finding 1). The holes are water tiles at the scene's edge or gaps in the sea sheet. South Seas 1-2's holes cover most of their east (their scenes are the 12-09 export; a fresh export gives fewer parts, see the group 5 fixes).
3. **The Journal guide freezes big maps.** Off the guide's last path, each route search takes about 2 s on Casseroya and about 0.35 s on Area Two. It runs every 6 tiles or every 5 s, so Casseroya drops to 5 fps with 1.5 s freezes. Off the guide, the same map draws at 57 fps. (The 12-07 note had 350 ms in Area Three; Casseroya's lake and shore make it six times worse.)
4. **Scenes are never let go.** live3d._SCENES keeps every scene for the rest of the session: 0.25-1 GB a big Paldea map. Eight maps took the game from 0.6 GB to 5.2 GB, and it only grows. A phone would run out within a few maps, and a PC with 8 GB soon after.
5. **Slow PC (Mesa on the CPU):** 14 fps on Casseroya and Area Two, 30 in Mesagoza, on a fast desktop CPU. A slower CPU will be lower. Playable but rough.

### Fixes (paldea-2, 12-11; Paldea's go-ahead: "Go ahead with all four")
1. **The flat view is windowed** (walk_town._map_part, as DungeonState._floor_part). A map over 300 tiles a side draws a window of its picture round the view, 12 tiles to spare, redrawn when the view leaves it. Flat with no 3D: Casseroya, East Sea 1, Area Two and Glaseado's north enter in 0.2-0.7 s and draw at 190-290 fps with under 120 MB each. paldea_flat_draw now also enters Casseroya and East Sea 1 in walk_town, flat.
2. **No scene holes anywhere.** The seas' sheet gaps under water tiles are patched with the sheet's own colour at its height (kanto_handoff/paldea_rom_tools/sea_patch.py, run on every sea export): East Sea 1 8, North Seas 5/4/7/5, West Sea 1 16, South Sea 1 5,930, South Sea 2 10,594, South Sea 3 8, South Sea 4 1. The seas' edge crossings (edge_to tiles, which the game counts as walked and the first scan missed) are patched too: South Sea 1 109, South Sea 2 46, East Sea 2 1. Alfornada Cavern's one edge tile with no floor is shut. The land tiles left over are shut by _shut_holes, which now counts water too, as Scarlet has land or cliff there. Torchlit's 6 were stray water tiles set into its walls (shut on every side, out of reach), so they are shut. paldea_flat_draw checks that every Paldea, Kitakami and Terarium scene (85) has floor under each walked tile and edge crossing. The seas now draw in live 3D at about 60 fps (South Sea 2 had 0 before).
3. **The guide stopgap.** Past 600 tiles a side, the search runs every 16 tiles or 20 s, and at once when a story flag or the picked mission changes. Two more causes turned up and are fixed:
   - The flag hash in the F4 memo's key counted `_shadow_steps`, a step counter that goes up every step, so every step searched again. "_" flags (step counters, chatter) are left out of both keys.
   - The on-path and off-path answers threw each other away; the last four answers are now kept by key.
   - Casseroya: 5 fps (1.5 s freezes) before, now 42 fps, with one 1.5 s search on arrival. Area Two (514 tiles, under the line): 8 to 25 fps, still 0.28 s every 6 tiles. Area Three: 35 to 50 fps.
4. **Scenes let go.** live3d keeps the scenes of the last 3 areas (a room's scene goes with its map's area, so a door doesn't reload). Older scenes are released on the card (Scene.release). The same eight maps now peak at 3.4 GB and drop back to 2.3 GB, where before it was 5.2 GB and climbing. Going back to an area that was let go loads it again (Casseroya 3.8-6.2 s).

### Looked at, fine
- Real-window drawing with live 3D: 57-104 fps on every big map with the guide off, and 160 fps in Mesagoza. No frame over 50 ms.
- First entry 1.5-6.6 s (Casseroya slowest), about 0.7-2.4 s on a second entry.
- Mesa's renderer was checked: llvmpipe (Mesa 26.3.1), the portable copy's opengl32.dll.

### Not looked at this sitting
- A real phone: no Android device here. The phone result comes from the flat view (finding 1), which is what a phone without moderngl draws.
- Flat frame times on big maps: none could be measured, because the flat view crashes first (finding 1).

## F5 close-out (paldea-2, 12-12)

F5 is done. Both plans are in main:
- **Plan 1 (A17, the cliff shells):** West One North, West One South, Areas Three to Five and West Two were re-cut with svgrid's shell rule, and every sea tile stays sea. Mesagoza's east gate and the Titan nests are re-checked (ac43bdb98; see SKIPPED "batch 5").
- **Plan 2 (A36-A41, the walk-and-look pass):** all six groups were looked at and their fixes are in:
  - 1, Mesagoza and the south;
  - 2, the bases' fences;
  - 3, the caves;
  - 4, water and rides;
  - 5, the look list: falls, shops, Area Zero's signs, Kitakami's trees, shrine doors;
  - 6, performance: windowed flat view, no scene holes, the guide stopgap, 3 areas of scenes. Group 6 is in main as 821a9d255.

Still open, each on SKIPPED_TO_VERIFY for the region's final pass (nothing signed off as skipped until then):
- each group's "Not looked at this sitting" list above;
- a real phone;
- Area Two's guide search, which waits for the Journal lane's distance field;
- the stand-ins: Cascarrafa's falls, the sea patches and the shrine rooms;
- the co-op scene cache.

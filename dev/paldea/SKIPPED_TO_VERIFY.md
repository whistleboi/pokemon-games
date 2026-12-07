# Paldea: skipped or stood in, to verify at the end of the region

Jordan (12-07): "Note anything skipped for the end of the region to verify. Nothing is fully signed off as skipped until the final pass."
Each line says what was skipped, where, and why. paldea-2 adds lines with every report.

## Batch 1 content (31e19f30f)
- Bottle Cap item ball, Mesagoza Plaza 50,33: there is no Bottle Cap item in our game.
- Gimmighoul Coin x15 item ball, Mesagoza East 94,184: there are no Gimmighoul Coins in our game.
- Hidden spots with no Area One draw table (riverside, town, lake):
  - Area One North 31,0; 58,3; 87,0; 145,6; 86,8.
  - Area One Road 2,61; 83,87; 108,87.
- Hidden spot at Cabo Poco 184,27 (area 24 ocean): it has no draw table. The pilot's maps got no hidden items in 31e19f30f; this is checked again in step A3.
- Hidden items are found once. In Scarlet each spot re-rolls every day.
- Trainer prize money uses the engine's class rate. The file's own rates (8-23) are kept in paldea_content.json; using them needs an engine change.
- Trainer sight: none, as in Scarlet, where you talk to a trainer to battle. The file's popup line at 4.5 m isn't shown.
- Stand-in art:
  - Trainer walking sheets: kx_youngster, kx_schoolgirl, kx_school_girl_t, kx_worker_1, kx_hiker, hg_delivery.
  - Battle sprites: exdy_youngster, exdy_schoolgirl, preschooler_f, janitor, hiker, exdy_worker. There is no courier sprite.
  - The League Rep uses kx_clerk.
- Team Star grunt battle portraits (star_grunt_f/m.png): none. Scarlet has no 2D portraits. Getting them needs a source OK (Showdown Gen 9 download, or a render of the 3D model).
- Stand-in walking sheets (Jordan 12-07: keep): grunts kx_punk_f/m, Jacq kx_scientist_m.
- Oinkologne: the female form isn't separate in our game, so both forms' weights are on 916.
- Poco Path lighthouse music: Scarlet plays none there (SOUTH_NO_BGM), but ours falls back to the path's track.
- The Academy's lively track resolves to the same stems as Mesagoza's c01.
- Area One's east field: not cut (a later batch). SOUTH_PROVINCE_AREA_1, the menu-era key, is left alone.

## Pilot close-out (A)
- Nemona's house: four floor tiles by the side walls (1,2 / 2,2 / 3,2 / 28,2) are shut. The scene has no floor under them, and that made the whole house draw flat.
- Lighthouse ladder middle: still the stand-in, which repeats the lighthouse model's own textured ladder run. The template now reads. Its model (objects_un_temporary_ladder_500_01) is an untextured white 5 m piece, placed only at the foot and the top. Scarlet's file has nothing between them, because the climb is a camera scene there.
- Inlet Grotto wild: the file has no spawn area of its own for the grotto (it's part of Area One). Its pool is the area-1 species of biomes 12/13 (Houndour 60, Pawmi 5). Reading 12/13 as the cave's biomes is my guess: the file's biome numbers have no names.
- Poco Path wild: the whole Area One table. Scarlet spawns by the biome under you, and Poco Path's own biome mix isn't read.
- The menu-era pools PALDEA_ROUTE_1_PERCENTAGES and INLET_GROTTO_PERCENTAGES are left in the file, unused by the walked maps.
- Cabo Poco's pilot balls stand on Scarlet's event_hidden_item spots. In Scarlet those 32 spots (Cabo Poco 19, Poco Path 11, Inlet Grotto 2) are respawning draws. Only the pilot's 4 story balls are placed on them.

## Batch 2 block-out (B, proposal only)
- Cuts redrawn 12-07 (Jordan: every walkable tile assigned; one map per file area). Area Three's south-east corner is now in AREA_THREE, and Area One's east field is AREA_ONE_EAST (Batch 2). Notes: paldea2/batch2/BATCH2_CUTS_V2.md and coverage_south.png. To check at the end:
  - 18 stray 4 m cells at outline seams have no map (about 290 m²).
  - a_d02, a small unnamed area in a_w05, is given to Batch 3 unless it turns out to be a den.
  - The coverage's "walkable" is terrain only (land, slope at most 0.9). Models (buildings, rocks) aren't counted.
  - The built maps grow by their own outline leftovers (a_w01 / a_w02 strips) when Batch 2 exports. Until then those strips are unowned in the game.
- Whole-area map sizes, measured off-game only (scene load, frames, covers and walk_heights): AREA_TWO enters in about 6.8 s against Mesagoza Plaza's 2.0 s. Still to measure:
  - the real walk in the game, after the OK;
  - the game's 512x512 grid setup;
  - a slow PC (Mesa).
- The olive-roll course: Jordan 12-07 chose a walkable push puzzle (engine card by region-paldea). The course is in tiles in the notes (paldea2/batch2/OLIVE_COURSE.md). Guesses to check:
  - The block walls open when their trainer is beaten.
  - The north basket is decoration.
  - The two extra olive spots (28,44 / 57,48) have no known use.
  - Whether the lone Smoliv and Tarountula stand or wander.
  - The outer low net (net01) is left out; the invisible walls stand in for it.
- Cortondo insides (Jordan 12-07): Katy's Gym lobby, plus the four houses on one shared inside, each with its own people. The sandwich shop is an outdoor counter, because there are no picnics.
- a_w23_i01 (inside of the Mesagoza gates): not planned. Still to check whether the story needs it.
- Hidden items, areas 4 and 8 (read 12-07): tables exist only for area 4 prairie (1006) and riverside (1007), and area 8 rocky_area (1017). Only 77 of the 167 spots in the cuts get a draw. These have no table and are skipped:
  - area 4 olive groves (45) and town (23);
  - area 4 rocky_area;
  - area 8 prairie;
  - edge spots from areas 1, 7 and 15.
  - Area 1 flower_field (1002) has a table but it is empty.
- Wild: the old "version 12/20" read was a layout offset, not a version. The real flags say Pikachu and Growlithe are in both games. Gulpin in area 8 is Violet-only, so it is left out of a Scarlet-based pool.
- Mario (area15 Businessman, Lv 23-24): placed where the file stands him, Stony Cliff tile 133,32, facing south.

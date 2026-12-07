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
- Area Three's south-east part (about 3000-3300 / 1560-1700): not cut. It's off the path to Klawf.
- Area One's east field: still not cut. It isn't on the way to either gate.
- The olive-roll course (Katy's Gym test) is a minigame. It needs an engine card; until then it has no stand-in.
- Cortondo houses a_t03_i01-04 and the sandwich shop: no rooms planned yet. The houses share one model.
- a_w23_i01 (inside of the Mesagoza gates): not planned. Still to check whether the story needs it.
- Hidden-item tables for areas 4 and 8: not read yet. They must be read from hiddenItemBiomeTable before export.
- Wild version marks: Pikachu in area 4 is marked version 20, and everything else is marked 12, including Scarlet-only Growlithe. Check this before the wild tables go in.
- Mario (area15 trainer, Lv 23-24) stands inside the Stony Cliff box. Decide whether he belongs to that map or a later batch.

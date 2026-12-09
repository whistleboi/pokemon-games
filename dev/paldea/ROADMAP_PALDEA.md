# Paldea roadmap

Status (12-06): **PLAN AGREED, nothing built yet.** Jordan (12-06, via the hub): "get going on a branch for Paldea" with his
own Pokemon Scarlet files. Paldea goes from menu style to **walkable from Jordan's own Scarlet file**, the way Galar
went (ROADMAP_GALAR.md): step 0 tools, a pilot, batches in story order, close-out. Jordan answered
`questions/PALDEA.md` 1-10 on 12-06 (below).
Branch: `region/paldea` (fast-forwarded to main 84e057f7e on 12-06; the research branch's work was already in main).
Copy of this file + the questions on region/paldea in `dev/paldea/` (this folder is the live copy).
Source (12-06, `C:\Users\Dad\Desktop\pokemon switch rom\`): Scarlet base **v1.0.0 .xci** + update **v4.0.0 .nsp**
(holds both DLCs: Kitakami and Blueberry / the Terarium); the DLC 1 .nsp is **a licence only** (keyfile.dat). Keys:
Ryujinx's, Jordan's own Switch. Tools: `kanto_handoff/paldea_rom_tools` (README, LISTING.md).

## Agreed (Jordan 12-06 by cards, questions/PALDEA.md 1-10)
- 1 **Galar's camera**: the behind-you camera (THIRD) on routes, caves and the open field; towns, cities and rooms keep
  the camera south of you looking north. 2 **2 m a tile outdoors, 1 m in rooms and Gyms** (measurement picture of Cabo
  Poco before the pilot). 3 **Cut by the file's own areas**: each town / city its own map, each province area its own
  map, big areas split along their outlines into pieces about 300 tiles a side, maps meeting edge to edge with scenery
  past the edge. 4 **The Koraidon ride**: mount anywhere outdoors; dash from the start, swim / high jump / glide / climb
  come back after the Titans and gate places as in Scarlet.
- 5 Built: **Terastallization** (Gym, League, Titan, raid battles) and **Tera Raid crystals on the map** (today's raid
  table). Not for now: Let's Go auto-battles, picnics / sandwiches. 6 **Main game first; the DLC (Kitakami, Blueberry,
  the epilogue) after it as D1-D5.**
- 7 **Both versions' stories, picked at the start like other regions** - for the characters and the story (Scarlet:
  Professor Sada, Koraidon, Naranja Academy; Violet: Professor Turo, Miraidon, Uva Academy, from walkthroughs - there is
  no Violet file). **Each version can complete the full dex in one playthrough** (the other version's exclusives
  reachable in-game). Walkthroughs Jordan saved (12-06) in `sources\paldea`: Bulbapedia's SV walkthrough Parts 1-15 and
  ~90 IGN pages (every area, Gym, Titan, Team Star crew, the Elite Four, the Way Home, Version Differences and
  Exclusives, TM locations, trainer battle locations, Koraidon / Miraidon's abilities, the DLC chapters); more on
  request. 8 **The Paldea Pokedex, 400**; Kitakami's 200 and Blueberry's 243 with the DLC batches.
- 9 **Everything** (three paths, the Way Home, the post-game); Paldea has its own start at Cabo Poco, own team and
  storage; the menu-era Paldea is retired once the walked one replaces it. 10 **A helper (paldea-2)** on the step 0
  tools and exports one batch ahead (region/paldea-ahead), this session builds the game side; Jordan gathers walking
  sheets, exact names come from the file first, stand-ins only until close.

## Menu-era Paldea (kept until the walked region replaces it)
- REGION_START.PALDEA, own starters + opening (10-18); dex audit 120/120; unpicked starters at 6% pre-League (10-23);
  title -> Cabo Poco check (11-17). Data: `assets/paldea_area_data.json`.
- Agreed differences (keep): Carmine and Kieran are one-off Kitakami trainers, never the region's rival (10-21).
- Old open items, now answered by the file as the batches come: equal-weight wild pools and level-cap wild levels
  (-> the file's tables, 0f), the Indigo Disk's teams from memory (-> trdata), Kitakami / Terarium links and Inlet
  Grotto (-> the walked maps), stand-in sprites (-> People).

## What Scarlet's file holds (step 0 found, 12-06; details in paldea_rom_tools/README.md)
- **One open world on 500 m terrain tiles**: Paldea 10 x 10 (5 x 5 km), Kitakami 4 x 4, the Terarium 4 x 4. Each tile:
  a 513 x 513 height grid (`.trhf`, read: heights 0-687 m), splat textures, tree instance lists, Havok collision.
  The same shape as Legends: Arceus's lands, so Hisui's ground export + walk grid (`plaexport3d`, `plagrid`) are the
  pattern, not Galar's floor collision. Height picture: `paldea_rom_tools/previews/paldea_height.png`.
- **Named areas with outlines** (Shield had none): 27 main areas (South Province Areas 1-6, West 1-3, East 1-3, North
  1-3, Asado Desert, Tagtree Thicket, Glaseado Mountain, Casseroya Lake, the Great Crater, Mesagoza, the League, four
  seas), towns and cities as sub-areas (Cabo Poco, Poco Path, Los Platos, Mesagoza + the Academy, Cortondo, Artazon,
  Levincia, Cascarrafa, Porto Marinada, Medali, Zapapico, Montenevera, Alfornada, Socarrat Trail, five Team Star bases),
  100 rooms, 53 caves / dungeons; Kitakami 11 areas + 19 sub-areas + 30 caves; the Indigo Disk 4 biomes + 21 plazas /
  sub-areas + 9 Blueberry Academy rooms + 32 caves. Area outlines: `resident_area_collision_0.trscn`.
- Content: wild species tables (449 / 252 / 254 rows, by biome and area), 756 trainers, 1,117 fixed encounters,
  hidden-item tables, scenes for people / trainers / items / doors and the story chapters.
- Size: Paldea is ~25 km2. At 2 m a tile one province area is roughly 250-500 tiles a side - bigger than Galar's Wild
  Area halves (306 x 259), so big areas are cut further (questions 3).

## Step 0. Tools (`kanto_handoff/paldea_rom_tools/`; carried from hisui_rom_tools + galar_rom_tools, imported)
- [x] 0a `svfs.py` (XCI + update), `svpak.py` (TRPFD / TRPFS / TRPAK + Oodle), `svnames.py` (names back on the hashes),
  `svtext.py`, `svlist.py` -> LISTING.md (every area with its English name, the tile grids, the tables).
- [x] 0c (first half) `svterrain.py`: tile heights decoded, orientation checked on the land, overview pictures.
- [ ] 0b models: Trinity trmdl / trmsh / trmbf / trmtr (Hisui's `trinity.py` + SV's schema version), BNTX at 256 px;
  check a sign's texture for the flip first.
- [ ] 0c (second half) the area outline scene -> cut boxes + a block-out picture per batch; the walk grid from heights
  + placed models + the cell class byte (plagrid's method); measurement picture at the picked tile size.
- [ ] 0d `svscene.py`: `.trscn` people (with story stages), trainers, items, hidden items, doors / map changes,
  Tera Raid crystals, the Titans' spots, Gym courses.
- [ ] 0e `svexport3d.py` -> `assets/sv_3d/<name>.npz` (compact live3d, 256 px pictures, a 60-tile ring for the low
  camera) + `paldea_import.py` -> `dev/builders/town_maps/paldea_geo.json`.
- [ ] 0f `svcontent.py`: DevID -> species, wild tables per area (biome weights, levels), trainers + teams, items.
- [ ] 0g `svmusic.py` (Wwise, plamusic's way). 0h `svpeople.py` -> `paldea_check/PEOPLE_LOOKS.md`.
- [ ] Suites `paldea_tools`, `paldea_live3d` - agreed with region-checks first (lean, skip without the cache).

## Engine / main cards (shared; on main first)
- `scene_of` "sv_3d/" + loader (as "sw_3d/"); REGION_START.PALDEA rewired to the walked Cabo Poco; the menu-era Paldea
  retired once replaced.
- Picked (questions 4, 5): **Terastallization** in battle, **Tera Raid crystals on the map** (the menu-era raid table
  moves onto the field), **the Koraidon / Miraidon ride** with its Titan-unlocked moves; **the version pick at the start**
  (Scarlet / Violet characters and story, questions 7).

## Pilot plan (game side, from Bulbapedia's SV walkthrough Parts 1-2 in sources\paldea; 12-06)
paldea-2 sends the Cabo Poco measurement picture + the pilot block-outs first (Jordan's OK by card), then exports;
**OK'd 12-06** (cards): CABO_POCO 187x80, POCO_PATH 192x99, INLET_GROTTO 87x91, LOS_PLATOS 87x69 at 2 m, cut by the file's
outlines (overlaps: Cabo Poco > Inlet Grotto > Los Platos > Poco Path), rooms a_t01_i01 / a_t01_i02 / a_w01_i01 at 1 m, +
AREA_ONE_ROAD 170x140 (grotto to Los Platos only; the rest of Area One in batch 1). Pictures: notes paldea_pilot/.
this session builds the story on them. Story steps, in order (S = Scarlet, V = Violet):
1. **Version pick** at a new Paldea game, before the opening (`src/world/paldea_version.py` + a pick screen in
   `src/states/paldea.py`, the same shape as kalos_version / alola_version, hooked where menus.py and town.py ask the
   others). Then Clavell's welcome and the dragon flying out of the crater (S red Koraidon / V purple Miraidon). The
   Academy's name follows the pick (S Naranja / V Uva), the professor too (S Sada / V Turo).
2. **Your house** (a_t01_i01): wake at the desk upstairs; Mum and her Skwovet downstairs; Clavell arrives with the
   enrolment papers; back up for the bag and hat; outside, Clavell's three partners; Mum's Rotom Phone. Cabo Poco's
   items: Poke Ball behind the big tree, Potion behind the house, Antidote past the garden, Poke Ball north of the white
   stairway. The three partners follow you down the hill.
3. **Nemona's house** (a_t01_i02 + its garden): the partners run ahead; pick Sprigatito / Fuecoco / Quaxly; Nemona takes
   the one weak to yours (as Galar's Hop); **battle 1 on the beach** (Lv 5); Nemona adds the Pokedex; Mum's send-off
   (money, the Sandwich, 5 Potions).
4. **Poco Path**: Nemona's 5 Poke Balls, the forced Lechonk catch, 10 more balls, free catching (the file's wild table),
   meet at the lighthouse.
5. **The cry**: the broken rope fence -> the fall to the beach (scene), two Houndour scared off, the weak dragon, Mum's
   Sandwich; **Inlet Grotto** (a_d01): follow the dragon, its rock smashes, the Houndour packs, the **Houndoom (Lv 40)**
   scripted battle (your partner retreats; the dragon steps in), the dragon carries you up the cliff to Nemona.
6. Nemona's number + **TM032 Swift**; **the lighthouse** (a_w01_i01): Arven, the dragon's name, its Poke Ball, Arven runs
   north; the lighthouse top looking at Mesagoza.
7. **Los Platos**: the outdoor Center / Mart / TM Machine counters, Nemona's 5,000 LP + TM materials (LP as money until
   LP exist), the Sugar-N-Ice cart as scenery (meal powers not picked). Los Platos's north and west roads shut until
   batch 1 (the road to Mesagoza, Nemona's battle 2 at the south gate and **the Tera Orb** there, the League
   representative's four trainers for TM082).
Engine already there (12-06): Terastallization (src/pokemon/zpower.py: the Tera Orb today comes on reaching Paldea - for
the walked region it moves to Nemona's gift at Mesagoza's gate, a main card), the battle's TERA button, Tera Shards.
Not there: Tera Raid crystals (Galar's dens use the MAX_RAID table; Paldea has no raid table yet -> paldea-2 reads the
file's raid tables in 0f), the version pick for Paldea, the Koraidon / Miraidon ride (Systems' shared rides).

## Pilot state (12-06)
Built and walked: the version pick, the whole opening Cabo Poco -> Los Platos (dev/checks/paldea_story, 30 checks, 0
fails); the lighthouse climbed in sight (cut-away front, src/world/ladder_climb.py); the camera turns N/E/S/W; your
house uses Scarlet's own room camera (cam_t01_i01_01; the other rooms keep the shared one: Scarlet's room-to-camera
table is in its code, unread). Main cards sent: 2609471ff, 390710f6b, 31d101603, a638d891a, 118b5ff7d.
Not done yet (close before batch 1 is built):
- Journal chapter: DONE (journal/paldea-1 98eb496cf merged 12-06: paldea_m1-m4, arc "A New Home", Feats). Send
  batch 1's flags to region-journal for m5 on. Set pd_ruin_legends_caught when the four Ruinous legends are built.
- Nemona's house has no live 3D scene (draws flat).
- The ladder's middle is a stand-in (a template object paldea-2 can't read).
- Music, wild tables, trainers and hidden items on the walked maps: check against the file.
- Batch 1 places WALKED (12-07, region/paldea 9681471ef, checks 0 fails): Jordan OK'd by cards - same cuts, LOD1 like
  the pilot, story rooms only, east field later; Mesagoza's walk grid from the city's 148 col files (buried terrain
  dropped) + 3 fixes (gate arch opened, only the great stairs as stairs, roofs/cliff cut off). New maps:
  PALDEA_AREA_ONE_NORTH, PALDEA_MESAGOZA (bridge/gate/plaza/stairs), _WEST, _EAST, PALDEA_ACADEMY + 7 rooms
  (entrance, homeroom=class1a, director=office01, dorm=dorm01, cafeteria, store, schoolyard; joined by a map board).
  Centers = Scarlet's outdoor counters (nurse + clerk). Walked bridge -> Academy; shots in notes paldea2_mesagoza/.
  The plaza's rainbow band is Scarlet's own mosaic (c01square01_12), not a bug. Block-out notes: paldea2/batch1/.
- Batch 1 BUILT (12-07, region/paldea 11989cd9c, checks 0 fails): story 15a89ae91 (Nemona's 2nd battle with Terastal at
  the South Center, her welcome, Team Star + Penny + the Tera Orb on the great stairs, the Academy day: hall, Homeroom,
  Staff Room/Geeta, Cafeteria/Arven, Cassiopeia, the Director's call, dorm rest; the Treasure Hunt; flag
  pd_treasure_hunt; suite paldea_story_2), Journal m5-m8 (journal/paldea-2 32deabff4), content 31e19f30f (7
  trainers, the League rep TM082, 64 items, 17 hidden items, Area One North's wild, Paldea's music).
  Stand-in sheets (Jordan 12-07: keep, noted in questions/PALDEA.md): Team Star grunts kx_punk_f/m, Jacq
  kx_scientist_m. Area One's east field -> a later batch; SOUTH_PROVINCE_AREA_1 (menu-era key) left alone.

- Pilot close-out (12-07, paldea-2 1bf45bbe6): Nemona's house in live 3D; the ladder keeps its textured stand-in (the
  file's only ladder model is a white placeholder at the foot and top - Scarlet's climb is a camera scene); the pilot
  maps checked against the file (world balls, hidden items, Scarlet's Area One wild table). Pilot list CLOSED.

## Skipped or stood in: verify at the region's end (Jordan 12-07)
"Note anything skipped for the end of the region to verify. Nothing is fully signed off as skipped until the final
pass." The list: dev/paldea/SKIPPED_TO_VERIFY.md (paldea-2 adds lines with every report; region-paldea keeps it
in the repo). Walk it line by line before Paldea closes.

## The batches (Scarlet's story order; each closes its "not done yet" list before the next)
Each batch: places walked (block-out OK'd first), story, trainers / items / hidden items / wild there, its Gym walkable
with its test, Team Star base with its 30-Pokemon rush, Titan with its den, music, Journal chapter (lane "journal"
card), checks, encyclopedia notes. The three paths run in the game's suggested level order, as Scarlet's walkthroughs
give it; a later batch never needs a place built after it. Area names are the file's own.
- **Pilot - Cabo Poco, Poco Path, Inlet Grotto, Los Platos:** your house (Mum, Director Clavell), Nemona's house and the
  starter pick (Sprigatito / Fuecoco / Quaxly), the first Nemona battle, the lighthouse, Arven, the fall to the beach,
  Koraidon in Inlet Grotto, Poco Path's catching lesson, Los Platos's Center. Block-out first, then build.
  **Places (Pilot, story order):** CABO_POCO, PALDEA_ROUTE_1 (Poco Path), INLET_GROTTO, LOS_PLATOS. **Left out:** see
  SKIPPED_TO_VERIFY "Pilot close-out".
- **Batch 1 - South Province (Area One), Mesagoza, Naranja Academy:** the road to Mesagoza, Nemona at the gate, Team
  Star at the Academy steps (Penny), the Academy (entrance, classroom, Clavell, Jacq, dorm, the cafeteria), the Treasure
  Hunt opening and Nemona's battle at the entrance plaza; Mesagoza's shops and Center.
  **Places (Batch 1):** PALDEA_AREA_ONE_ROAD, PALDEA_AREA_ONE_NORTH, PALDEA_MESAGOZA (+ _WEST, _EAST), PALDEA_ACADEMY.
  **Left out:** SKIPPED_TO_VERIFY "Batch 1 content".
- **Batch 2 - Cortondo (Katy, Bug), Stony Cliff Titan (Klawf):** South Province Areas Two and Three, the olive-roll
  Gym test, Arven and the Herba Mystica (Koraidon's first move back).
  **BUILT 12-07** (paldea-2 256d27567 + region-paldea cacda4c2a, be09ef168): Areas Two (Cortondo inside), Three and One East,
  the load fix 9aaaad293 (on main 05341b54d), the olive course as a push puzzle, Katy, Nemona on the court, Klawf with
  Arven; paldea_story_3. The ride's Dash isn't in yet (skip list).
  **Places (Batch 2):** PALDEA_AREA_TWO (Cortondo inside), PALDEA_AREA_THREE, PALDEA_AREA_ONE_EAST. Gym: Katy. Titan:
  Klawf. **Left out:** the ride's Dash; sandwich making; SKIPPED_TO_VERIFY "Batch 2" sections.
- **Batch 3 - Artazon (Brassius, Grass), Team Star Dark Crew (Giacomo), Open Sky Titan (Bombirdier):** South Province
  Areas Four and Five, Artazon's Sunflora hunt, West Province Area One, the Segin base, the Open Sky den.
  **Jordan 12-07 (block-out, paldea2/batch3):** WEST_ONE split in two on a cliff band (whole: ~12 s entry); AREA_THREE
  re-cut so Artazon is whole; SEGIN_BASE its own map (gates as seams); Star Barrage (timed auto-battle) and the
  Sunflora that follow you built as engine pieces now (main cards), not stand-ins.
  **BUILT 12-07** (paldea-2 1f2ee6a20 + region-paldea 60a003e5e, 7529ed2cd, 467d6abcb and the story commit): Artazon,
  the Segin base, Areas Four and Five, West One in two; the Sunflora hunt (ten found, a line behind you), Brassius on
  the court, the Star Barrage (30 at Lv10-15, ten minutes), Giacomo and the Starmobile, Bombirdier twice with Arven;
  paldea_story_4. Swim after Bombirdier isn't in yet (skip list).
  **Places (Batch 3):** PALDEA_AREA_FOUR, PALDEA_ARTAZON, PALDEA_AREA_FIVE, PALDEA_WEST_ONE_SOUTH, PALDEA_WEST_ONE_NORTH,
  PALDEA_SEGIN_BASE. Gym: Brassius. Base: Giacomo (Dark). Titan: Bombirdier. **Left out:** swimming after Bombirdier;
  the den room; SKIPPED_TO_VERIFY "Batch 3" sections.
- **Batch 4 - Levincia (Iono, Electric), Team Star Fire Crew (Mela), Lurking Steel Titan (Orthworm):** East Province
  Areas One-Three, Iono's hide-and-seek stream, the Schedar base, Zapapico, the Lurking Steel den.
  **Built 12-07 (region/paldea):** PALDEA_EAST_ONE, PALDEA_LEVINCIA, PALDEA_EAST_TWO, PALDEA_SCHEDAR_BASE, PALDEA_EAST_THREE,
  PALDEA_ZAPAPICO. Gym: Iono (her stream test, Mr. Walksabout; Nemona's third-Gym battle first, 12-08). Base: Mela
  (Fire). Titan: Orthworm. **Left out:** the boat in the stream's round 3; Orthworm's chase; Chic Kebab;
  SKIPPED_TO_VERIFY "Batch 4" sections.
- **Batch 5 - Cascarrafa (Kofu, Water), Porto Marinada, Team Star Poison Crew (Atticus), Quaking Earth Titan:**
  Asado Desert, West Province Area Two, the market errand and the auction, Tagtree Thicket's Navi base, Scarlet's
  Great Tusk.
  **Jordan 12-07 (block-out, paldea2/batch5):** WEST_ONE_NORTH re-cut without Cascarrafa (the whole city, both
  Centers, one map); PORTO_MARINADA grown to take its Center and the lighthouse knoll; EAST_THREE re-cut without the
  Navi base, the base gated like Schedar's (Tagtree's 257 route cells stay in EAST_THREE); all six maps whole.
  **Built 12-07 (region/paldea):** maps merged (paldea-2); Kofu's test (wallet, Hugo, the auction as a bidding sum),
  Kofu on the court (Water Badge, TM022); the Navi base (Youssef, the Star Barrage from the file, Atticus, the Starmobile,
  TM102); the Quaking Earth Titan by side (Great Tusk / Iron Treads, Lv45 twice); Cascarrafa's Delibird shelf (six new
  held items). Checks: paldea_story_6 (maps, Kofu) and paldea_story_7 (Navi base, Titan).
  **Places (Batch 5):** PALDEA_ASADO_DESERT, PALDEA_WEST_TWO, PALDEA_CASCARRAFA, PALDEA_PORTO_MARINADA, PALDEA_TAGTREE,
  PALDEA_NAVI_BASE. Gym: Kofu. Base: Atticus (Poison). Titan: Great Tusk / Iron Treads by side. **Left out:** Kofu's
  second road spot and court crowd; Clive's healing and the drink machines; the TM machine upgrade and Penny's
  materials; SKIPPED_TO_VERIFY "Batch 5" sections.
- **Batch 6 - Medali (Larry, Normal), Montenevera (Ryme, Ghost), Glaseado Mountain's south side:** West Province Area
  Three, the secret menu test, Dalizapa Passage, the double-battle rap.
  **Jordan 12-08 (block-out, paldea2/batch6):** one GLASEADO map (a_w17 + a_w19's south-east piece: the road to
  Montenevera and the summit, the Batch 8 Gym shut); DALIZAPA = the two mouths plus the tunnel (cave-floor mode, its
  Center inside); TAGTREE re-exported to north 3624; Glaseado's hidden spots from area 19's snowfield table.
  **Built 12-08 (region/paldea):** maps merged (paldea-2 a5a69bf70, with the cliff-shell fix); Larry's secret-menu test
  (students, four clues, the waiter's four-part order) and Larry (Normal Badge, TM025); Nemona with Geeta (TM171 x5);
  Jacq's Lucky Egg; Ryme's three Double Battles and Ryme (Ghost Badge, TM114). Checks: paldea_story_8 (maps) and
  paldea_story_9 (story).
  **Places (Batch 6):** PALDEA_WEST_THREE, PALDEA_MEDALI, PALDEA_GLASEADO, PALDEA_DALIZAPA, PALDEA_MONTENEVERA. Gyms:
  Larry, Ryme (with the crowd). **Left out:** Nemona's seventh-Gym battle; Montenevera's other lobby and stage people
  and Ryme's concert scene; Geeta gives one TM171, not five; SKIPPED_TO_VERIFY "Batch 6" sections.
- **Batch 7 - Team Star Fairy (Ortega) and Fighting (Eri) Crews, Alfornada (Tulip, Psychic):** North Province Areas
  Two and Three (the Ruchbah and Caph bases), South Province Area Six, Alfornada Cavern, the emotion test.
  **Jordan 12-08 (block-out, paldea2/batch7):** one map per file area, all whole; North Two is a_w22's land only;
  GLASEADO_NORTH (the rest of a_w19) built now, since North Three is only reached through it (Batch 8's things inside it
  shut); Alfornada Cavern is one cave map, the DLC caves and Groudon shut.
  **Built 12-08 (paldea-2, region/paldea-ahead):** the eight maps with Centers, Tulip's Gym lobby, Alfornada's four open
  shops, trainers, balls, hidden items, wild pools and music; the Cavern's four mouths joined by hand. Nemona's seventh-Gym
  battle (Max Potion x3); Tulip's Emotional Spectrum Practice as a pick-list (Dendra's two halves, Emily, Rafael) and
  Tulip (Psychic Badge, TM120); the Ruchbah and Caph bases (the file's Star Barrages, Ortega / Eri, their Starmobiles,
  TM079 / TM167, Cassiopeia's LP). Checks: paldea_story_10 (maps), _11 (Alfornada) and _12 (bases).
  **Places (Batch 7):** PALDEA_SOUTH_SIX, PALDEA_ALFORNADA, PALDEA_ALFORNADA_CAVERN, PALDEA_GLASEADO_NORTH,
  PALDEA_NORTH_THREE, PALDEA_RUCHBAH_BASE, PALDEA_NORTH_TWO, PALDEA_CAPH_BASE. Gym: Tulip. Bases: Ortega (Fairy), Eri
  (Fighting). **Left out:** the Cavern's entrance passages (mouths join straight in); the live pose test and its timer;
  the bosses' flashbacks; the finale gathering; SKIPPED_TO_VERIFY "Batch 7" sections.
- **Batch 8 - Glaseado Gym (Grusha, Ice), False Dragon Titan (Dondozo + Tatsugiri):** the ski-slope test, Casseroya
  Lake and Socarrat Trail, North Province Area One.
  **Built 12-08 (paldea-2, region/paldea-ahead):** three maps, one per file area, all whole: Casseroya Lake (the rest of
  a_w18, the lake now real water, Surf between the islands), Socarrat Trail, North Province Area One (with its Center);
  Grusha's Gym lobby; trainers, balls, hidden items, wild pools (Casseroya's own Surf table) and music. Grusha's Snow
  Slope Run as a 90-second clock from the staff to the goal (Never-Melt Ice the first time), Grusha on his court (Ice
  Badge, TM124); Nemona has no eighth-Gym battle in Scarlet, so she watches, then she and Geeta send you to the League.
  The False Dragon: Dondozo, Dondozo with the Titan's aura and Arven, the Tatsugiri; the Spicy Herba Mystica opens
  climbing (pd_ride_climb); the ride swims after Bombirdier (pd_bombirdier). Checks: paldea_story_13 (maps), _14 (the
  slope run), _15 (Grusha) and _16 (the False Dragon).
  **Places (Batch 8):** PALDEA_SOCARRAT_TRAIL, PALDEA_CASSEROYA, PALDEA_NORTH_ONE. Gym: Grusha. Titan: Dondozo and
  Tatsugiri. **Left out:** the slope's flag gates, preview and post-game courses; Arven's lake call and the chase between
  the islands; SKIPPED_TO_VERIFY "Batch 8" sections.
- **Batch 9 - The three finales:** Victory Road (the Pokemon League's interview, Rika, Poppy, Larry, Hassel, Geeta; then
  Nemona's Champion battle), Path of Legends (Arven and Mabosstiff at the lighthouse), Starfall Street (Cassiopeia is
  Penny; Clavell's confession, Penny's battle).
  **To set (12-08, the Journal):** paldea_side_01 ends on path_of_legends_complete and paldea_side_02 on
  starfall_street_complete; no step sets either yet. Set them in the last Titan's ending and the Team Star boss's.
  **Built 12-08 (paldea-2, region/paldea-ahead):** the League's hill (a_w03 whole, from Area Two, its Center), Rika's
  interview room, the Elite Test hall and the roof as a map of its own (Jordan 12-08). Rika's five-question pick-list
  interview (wrong = start again), the Elite Four in turn, Geeta on the roof (pd_champion; beat_paldea_champion, the region-finished flag, waits for Batch 10's ending), Nemona's challenge
  at the front and her battle in Mesagoza's plaza. Arven at the lighthouse sets path_of_legends_complete; Clive/Clavell
  at the Academy, Penny in the schoolyard, the office, TM169 on the stairs set starfall_street_complete. Checks:
  paldea_story_17 (all of it, one part: region-checks 12-08).
  **Places (Batch 9):** PALDEA_LEAGUE (rooms lobby, elite), PALDEA_LEAGUE_ROOF. **Left out:** night time, flashbacks,
  the dorm return, Arven's lab message; SKIPPED_TO_VERIFY "Batch 9" sections.
- **Batch 10 - The Way Home:** Zero Gate, Area Zero's descent (Research Stations No. 1-4 with Nemona, Arven, Penny), the
  Zero Lab, the AI Professor (Sada), the second Koraidon battle, the ending. **Built 12-08 (paldea-2, batch10 notes):**
  Area Zero cut from its own room (a_w23_field) by its collision (paldea_rom_tools/svzero.py, svgrid.field_grid) into
  three level maps (Jordan 12-08), Bulbapedia's names: the Upper Field (landing, Station 1), the Lower Field (Stations 2
  and 3, down to the cloud layer) and the Depths (Station 4, the Zero Lab's door). Drop spots (one way down off a
  ledge) and climb spots (back up, on the ride) join them; paldea.py's _zero_reach walks the three as one from the
  landing and shuts what it can't reach. The Zero Gate's observatory added to West Three's rim (its lobby, Arven; the
  lift room; out to the landing). The Zero Lab its own map (the hall; the time machine room by its lift). Story:
  pd_zero_gate, pd_zero_landing, the three Paradox Pokemon outside Stations 1-3 (pd_zero_st1-3_mon), a lock in each
  station (pd_zero_lock1-4; the beds heal), the lab door's Paradox Pokemon (pd_zero_lab_open), the AI Professor's talk
  (pd_zero_lab_talk) and battle (pd_ai_sada), the other Koraidon (pd_zero_koraidon), Arven takes you home to the
  Director's office (pd_zero_home), Clavell's Master Ball sets beat_paldea_champion: Paldea done. Checks:
  paldea_story_18. **Places (Batch 10):** PALDEA_AREA_ZERO_UPPER, _LOWER, _DEPTHS (rooms station1-4), PALDEA_ZERO_LAB
  (room deep); West Three's rooms zero_gate, zero_lift. **Left out:** SKIPPED_TO_VERIFY "Batch 10".
- **Batch 11 - Post-game:** the Academy Ace Tournament, Gym Leader rematches, the Treasures of Ruin's stakes and shrines,
  the four seas and their islands, Area Zero's Paradox Pokemon open, remaining Tera Raids.
- **DLC batches** (the update holds them; questions 6): **D1-D2 The Teal Mask** (Kitakami: Mossui Town, Kitakami Road,
  Apple Hills, Reveler's Road, Loyalty Plaza, Kitakami Hall, Oni Mountain, Crystal Pool, Wistful Fields, Mossfell
  Confluence, Fellhorn Gorge, Paradise Barrens, Kitakami Wilds, Timeless Woods; Carmine, Kieran, Ogerpon, the Loyal
  Three, the festival); **D3-D4 The Indigo Disk** (Blueberry Academy's 9 rooms, the Terarium's Central Plaza and four
  biomes, Chargestone Cavern, Torchlit Labyrinth, the BB Elite Four Crispin / Amarys / Lacey / Drayton, Kieran as
  Champion, Briar, Area Zero Underdepths and Terapagos); **D5 the epilogue** (Mochi Mayhem in Kitakami, Pecharunt).

## People (fan 2D walking sheets; Jordan supplies or picks)
In `sources\paldea`: zender1752's SV overworld sprites (credit zender1752). Revival's Paldea Pokemon sprites (ask
before use). Exact names and who stands where come from the file (0h) before Jordan is asked for sheets.
Need, at least: the player (Florian / Juliana), Nemona, Arven, Penny, Clavell, Mum, Jacq, the 8 Gym Leaders, Team
Star bosses + grunts, the Elite Four, Geeta, the AI Professor, Center nurse / Mart clerk; DLC: Carmine, Kieran, Briar,
the BB Elite Four.

## Region Checklist (artifact 61uNN8boZjeTBwRSFLyDyB): how Paldea will meet each row
Battle backgrounds from the field behind you (SV has few stages); portraits from Showdown's Gen 9 set; own music
(Wwise); live 3D from Scarlet's models; Centers / Marts are SV's outdoor counters (one builder); walkable Gyms with their
tests; the Journal; story gates; canon checker vs the file; playthrough stretches from saves; post-title events; League
rematches = the Ace Tournament (no level scaling); Hall of Fame; outbreaks are SV's own mass outbreaks; Game Corner n/a;
battle facility with BP = Blueberry's BP (DLC) or n/a.

## Lessons carried over (ROADMAP_GALAR, ROADMAP_HISUI, memory)
- Block-out pictures (top view + the file's named areas + our cuts) shown to Jordan before each area is built.
- Every walkable patch belongs to some map (Jordan 12-07: "all walkable area ... assigned to an area. They dont need
  to be rectangles"): maps may follow the file's outlines; each block-out adds a coverage picture (uncovered walkable
  in red, each red patch named with its batch).
- Fewer, bigger maps (Jordan 12-07: "Size limits arent hard limits. I would rather have polished smooth gameplay
  rather than more map transitions"): one map per file area where it runs smoothly; split only on measured fps / load.
- Live 3D: check every place from many angles under the low camera; a 60-tile ring of scenery; no edge holes.
- Textures can decode flipped (Trinity's V runs up): check a known texture first.
- Only compact scenes are committed. Pictures 256 px; ground from the game's own splat layers (Hisui's terrain parts).
- Check a place in the walker the game hands out (`PlayState(g)`); door arrivals land at the room's way out.
- Lean checks: the batch's suite + paldea_tools / paldea_live3d + `run_par.sh quick` when shared code changed;
  playthrough stretches from saves; no long runs unless asked. New suites agreed with region-checks first (about 8 in
  all, never one per batch).
- Merge into main only through `kanto_handoff/merge_main.sh`; each green tip to the hub. Journal steps to region-journal
  as lane "journal" cards. Questions to Jordan as cards, recommendation first.
- Close only when every place is walkable, the checklist column is all yes / n/a, the Journal and the encyclopedia
  walkthrough are complete.

## Open questions for Jordan
None open: `questions/PALDEA.md` 1-10 answered 12-06 (Agreed, above).

## Risks (honest)
- **Size.** 25 km2 of open world is the biggest region yet; every batch is a large map set. The cut (questions 3) and
  the scene size budget decide how it feels and how big the download gets.
- **Ground.** No designer walk grid and the Havok collision is unread: walls come from heights + placed models, as
  Hisui's did; ledges don't exist in SV and are designed where needed.
- **Textures** are 1024-4096 px and meshes dense: shrunk to 256 px and thinned, phone-safe.
- **Sprites**: most of SV's cast has no fan walking sheet yet.

## Parked / out of scope (questions 5, 12-06)
- Picnics / sandwiches, Let's Go auto-battles, the Academy's classes as lessons, the Synchro Machine, online Union Circle.

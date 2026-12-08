# Galar: questions for Jordan (branch region/galar, from 12-03)

Plan: `ROADMAP_GALAR.md`. Each: what it's about, the choices with the recommended one first, what waits on it.
Asked as cards by the hub; answers go in the roadmap's "Agreed" list. Carried over from Hisui without asking (say if
not): live 3D + 2D fan sprites, camera B, follower 2 back, scale-never-stretch, cuts by named places, playthrough
stretches from saves, PT_MARKERS per mission, lean checks, merge_main.sh only.

1. **Keys for Shield.** Use Ryujinx's prod.keys / title.keys (your own Switch, as Hisui) to unpack your Pokemon Shield
   NSP. (a) **Yes, same keys (rec)** (b) No. Waits: everything.
2. **Isle of Armor / Crown Tundra.** The two DLC files on your Desktop are 150 KB licences: the DLC maps live in
   Shield's **update** (v1.3.2), which isn't on disk. (a) **Main game first; you dump the Shield update from your own
   Switch later and the DLC becomes batches 10-11 (rec)** (b) Dump the update now, plan DLC in from the start
   (c) No DLC. Waits: batches 10-11 only.
3. **Sword vs Shield.** We only have Shield. (a) **Shield as the base; Sword's exclusives (Bea, Gordie, Sword-only
   species) added from pkNX / walkthroughs so both sets are in (rec, like Kalos X + Y)** (b) Shield only.
4. **Where Galar sits.** (a) **Own start at a new game (Postwick), own team and storage; the menu-era Galar retired once
   the walked one replaces it (rec, like Hisui / Kalos)** (b) Also reachable from another region's post-game.
5. **Scope.** (a) **Everything: story to Leon, post-game (Sordward / Shielbert, the legend), Champion Tournament,
   Battle Tower (rec)** (b) Story to Leon only.
6. **SwSh mechanics (multi-pick).** (a) **Dynamax / Gigantamax in Gym, League and raid battles (rec)** (b) **Max Raid
   dens on the Wild Area map, using today's MAX_RAID table (rec)** (c) **Rotom Bike ride (rec)** (d) Wild Area weather
   changing the wild Pokemon (rec) (e) Camp / curry (f) Watts + Digging Duo.
7. **Tile size.** (a) **2 m a tile outdoors, 1 m in rooms and Gyms, as Hisui (rec; step 0 measures Postwick and shows a
   picture before the pilot)** (b) 1 m everywhere (towns at true size, Wild Area very big).
8. **Cutting the Wild Area.** It is one huge area in the file. (a) **By its named zones (Rolling Fields, Dappled Grove,
   ... Lake of Outrage), joined edge to edge (rec)** (b) Square chunks.
9. **Dex.** (a) **The Galar Pokedex, 400 (every species in one playthrough; Sword-only ones by in-game trade / the
   Sword list) (rec)** (b) Keep today's 96. Isle of Armor 211 / Crown Tundra 210 come with question 2.
10. **Helper.** (a) **Start Galar with a helper (galar-2) on step 0 tools now, this session builds the pilot's game side
    (rec, as Hisui)** (b) One session only.
11. **Sprites.** Fan sheets in sources\galar cover the player, Hop, Leon, Marnie, Bea, Nessa, Sonia, Klara, Rose,
    Oleana and 13 trainer classes; ~25 named people still need one (Magnolia, Bede, Milo, Kabu, Allister, Opal, Melony,
    Gordie, Piers, Raihan, Team Yell, Sordward, Shielbert...). (a) **You gather sheets; we list exact names from the
    file first; stand-ins only until close (rec)** (b) We recolour bases where none exist.

## Batch 11, the Crown Tundra (Jordan's cards, 12-07)
- **Opens:** Like the Isle. The train runs after the Motostoke sign-up. Low levels before the Champion, Lv 60+ after.
- **Max Lair:** "I want the run with the path map and ai partners and swapping as in the game, with the helpers on
  different paths. multiple dynamax battles solo with random mons would be tough." So the full Dynamax Adventure
  (galar-2 builds it, hook {"world": "max_lair", "desk": True}).
- **Galarian Star Tournament:** yes, simple. Pick a partner, three doubles, rematch for BP.
- **Galarian birds:** "they travel in a path around their areas like in the games. they can be battled and if defeated
  they respawn until caught." Walking legends on a route, a battle on touch, back until caught.
- **Swords of Justice footprints:** condensed to 20 each (from the game's 50).
- **Spiritomb:** 32 trainers beaten (look at the tombstone, beat 32, look again).

"""Paldea's Pokedexes (Jordan's pick 8a: the Paldea Pokedex, 400; Kitakami's 200 with the DLC; Blueberry's with D3-D4).

Writes REGION_START.PALDEA in assets/data/paldea_area_data.json:
- dex_list: Scarlet/Violet's Paldea Pokedex (400, in its own order), then the Kitakami Pokedex's species it lacks,
  in Kitakami order - one list, as Kalos keeps its Central, Coastal and Mountain dexes (the Pokedex screen and the
  dex count read it).
- kitakami_dex: the Kitakami Pokedex (200, in its own order) - Perrin's 150 (src/world/paldea_dex.py).
- blueberry_dex: the Blueberry Pokedex (243, in its own order; the Indigo Disk). dex_list ends with the species it has
  that the other two lack, in Blueberry order.
dex_range stays (evolution.native_region reads it). The lists are Serebii's Paldea, Kitakami and Blueberry Pokedex pages.
    python dev/builders/paldea_dex.py
"""
import json
import os
import re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")

PALDEA = """Sprigatito|Floragato|Meowscarada|Fuecoco|Crocalor|Skeledirge|Quaxly|Quaxwell|Quaquaval|Lechonk|Oinkologne|
Tarountula|Spidops|Nymble|Lokix|Hoppip|Skiploom|Jumpluff|Fletchling|Fletchinder|Talonflame|Pawmi|Pawmo|Pawmot|Houndour|
Houndoom|Yungoos|Gumshoos|Skwovet|Greedent|Sunkern|Sunflora|Kricketot|Kricketune|Scatterbug|Spewpa|Vivillon|Combee|
Vespiquen|Rookidee|Corvisquire|Corviknight|Happiny|Chansey|Blissey|Azurill|Marill|Azumarill|Surskit|Masquerain|Buizel|
Floatzel|Wooper|Clodsire|Psyduck|Golduck|Chewtle|Drednaw|Igglybuff|Jigglypuff|Wigglytuff|Ralts|Kirlia|Gardevoir|Gallade|
Drowzee|Hypno|Gastly|Haunter|Gengar|Tandemaus|Maushold|Pichu|Pikachu|Raichu|Fidough|Dachsbun|Slakoth|Vigoroth|Slaking|
Bounsweet|Steenee|Tsareena|Smoliv|Dolliv|Arboliva|Bonsly|Sudowoodo|Rockruff|Lycanroc|Rolycoly|Carkol|Coalossal|Shinx|
Luxio|Luxray|Starly|Staravia|Staraptor|Oricorio|Mareep|Flaaffy|Ampharos|Petilil|Lilligant|Shroomish|Breloom|Applin|
Flapple|Appletun|Spoink|Grumpig|Squawkabilly|Misdreavus|Mismagius|Makuhita|Hariyama|Crabrawler|Crabominable|Salandit|
Salazzle|Phanpy|Donphan|Cufant|Copperajah|Gible|Gabite|Garchomp|Nacli|Naclstack|Garganacl|Wingull|Pelipper|Magikarp|
Gyarados|Arrokuda|Barraskewda|Basculin|Gulpin|Swalot|Meowth|Persian|Drifloon|Drifblim|Flabebe|Floette|Florges|Diglett|
Dugtrio|Torkoal|Numel|Camerupt|Bronzor|Bronzong|Axew|Fraxure|Haxorus|Mankey|Primeape|Annihilape|Meditite|Medicham|Riolu|
Lucario|Charcadet|Armarouge|Ceruledge|Barboach|Whiscash|Tadbulb|Bellibolt|Goomy|Sliggoo|Goodra|Croagunk|Toxicroak|Wattrel|
Kilowattrel|Eevee|Vaporeon|Jolteon|Flareon|Espeon|Umbreon|Leafeon|Glaceon|Sylveon|Dunsparce|Dudunsparce|Deerling|
Sawsbuck|Girafarig|Farigiraf|Grimer|Muk|Maschiff|Mabosstiff|Toxel|Toxtricity|Dedenne|Pachirisu|Shroodle|Grafaiai|
Stantler|Foongus|Amoonguss|Voltorb|Electrode|Magnemite|Magneton|Magnezone|Ditto|Growlithe|Arcanine|Teddiursa|Ursaring|
Zangoose|Seviper|Swablu|Altaria|Skiddo|Gogoat|Tauros|Litleo|Pyroar|Stunky|Skuntank|Zorua|Zoroark|Sneasel|Weavile|
Murkrow|Honchkrow|Gothita|Gothorita|Gothitelle|Sinistea|Polteageist|Mimikyu|Klefki|Indeedee|Bramblin|Brambleghast|
Toedscool|Toedscruel|Tropius|Fomantis|Lurantis|Klawf|Capsakid|Scovillain|Cacnea|Cacturne|Rellor|Rabsca|Venonat|Venomoth|
Pineco|Forretress|Scyther|Scizor|Heracross|Flittle|Espathra|Hippopotas|Hippowdon|Sandile|Krokorok|Krookodile|Silicobra|
Sandaconda|Mudbray|Mudsdale|Larvesta|Volcarona|Bagon|Shelgon|Salamence|Tinkatink|Tinkatuff|Tinkaton|Hatenna|Hattrem|
Hatterene|Impidimp|Morgrem|Grimmsnarl|Wiglett|Wugtrio|Bombirdier|Finizen|Palafin|Varoom|Revavroom|Cyclizar|Orthworm|
Sableye|Shuppet|Banette|Falinks|Hawlucha|Spiritomb|Noibat|Noivern|Dreepy|Drakloak|Dragapult|Glimmet|Glimmora|Rotom|
Greavard|Houndstone|Oranguru|Passimian|Komala|Larvitar|Pupitar|Tyranitar|Stonjourner|Eiscue|Pincurchin|Sandygast|
Palossand|Slowpoke|Slowbro|Slowking|Shellos|Gastrodon|Shellder|Cloyster|Qwilfish|Luvdisc|Finneon|Lumineon|Bruxish|
Alomomola|Skrelp|Dragalge|Clauncher|Clawitzer|Tynamo|Eelektrik|Eelektross|Mareanie|Toxapex|Flamigo|Dratini|Dragonair|
Dragonite|Snom|Frosmoth|Snover|Abomasnow|Delibird|Cubchoo|Beartic|Snorunt|Glalie|Froslass|Cryogonal|Cetoddle|Cetitan|
Bergmite|Avalugg|Rufflet|Braviary|Pawniard|Bisharp|Kingambit|Deino|Zweilous|Hydreigon|Veluza|Dondozo|Tatsugiri|Great Tusk|
Scream Tail|Brute Bonnet|Flutter Mane|Slither Wing|Sandy Shocks|Iron Treads|Iron Bundle|Iron Hands|Iron Jugulis|Iron Moth|
Iron Thorns|Frigibax|Arctibax|Baxcalibur|Gimmighoul|Gholdengo|Wo-Chien|Chien-Pao|Ting-Lu|Chi-Yu|Roaring Moon|Iron Valiant|
Koraidon|Miraidon"""

KITAKAMI = """Spinarak|Ariados|Yanma|Yanmega|Wooper|Quagsire|Poochyena|Mightyena|Volbeat|Illumise|Corphish|Crawdaunt|
Sewaddle|Swadloon|Leavanny|Cutiefly|Ribombee|Ekans|Arbok|Pichu|Pikachu|Raichu|Bellsprout|Weepinbell|Victreebel|Sentret|
Furret|Starly|Staravia|Staraptor|Fomantis|Lurantis|Applin|Flapple|Appletun|Dipplin|Vulpix|Ninetales|Poliwag|Poliwhirl|
Poliwrath|Politoed|Magikarp|Gyarados|Hoothoot|Noctowl|Aipom|Ambipom|Heracross|Swinub|Piloswine|Mamoswine|Stantler|Seedot|
Nuzleaf|Shiftry|Ralts|Kirlia|Gardevoir|Gallade|Kricketot|Kricketune|Pachirisu|Riolu|Lucario|Petilil|Lilligant|Phantump|
Trevenant|Rockruff|Lycanroc|Skwovet|Greedent|Toedscool|Toedscruel|Poltchageist|Sinistcha|Growlithe|Arcanine|Geodude|
Graveler|Golem|Bonsly|Sudowoodo|Timburr|Gurdurr|Conkeldurr|Noibat|Noivern|Arrokuda|Barraskewda|Hatenna|Hattrem|Hatterene|
Morpeko|Orthworm|Tandemaus|Maushold|Mankey|Primeape|Annihilape|Munchlax|Snorlax|Lotad|Lombre|Ludicolo|Nosepass|Probopass|
Shinx|Luxio|Luxray|Grubbin|Charjabug|Vikavolt|Oricorio|Sandshrew|Sandslash|Gastly|Haunter|Gengar|Gligar|Gliscor|Houndour|
Houndoom|Spoink|Grumpig|Vullaby|Mandibuzz|Mudbray|Mudsdale|Jangmo-o|Hakamo-o|Kommo-o|Bombirdier|Koffing|Weezing|Mienfoo|
Mienshao|Duskull|Dusclops|Dusknoir|Chingling|Chimecho|Slugma|Magcargo|Litwick|Lampent|Chandelure|Surskit|Masquerain|Cleffa|
Clefairy|Clefable|Bronzor|Bronzong|Glimmet|Glimmora|Feebas|Milotic|Dunsparce|Dudunsparce|Barboach|Whiscash|Gible|Gabite|
Garchomp|Carbink|Salandit|Salazzle|Sneasel|Weavile|Snorunt|Glalie|Froslass|Tynamo|Eelektrik|Eelektross|Goomy|Sliggoo|
Goodra|Ducklett|Swanna|Chewtle|Drednaw|Cramorant|Pawniard|Bisharp|Kingambit|Mimikyu|Impidimp|Morgrem|Grimmsnarl|Indeedee|
Basculin|Basculegion|Ursaluna|Okidogi|Munkidori|Fezandipiti|Ogerpon"""

BLUEBERRY = """Doduo|Dodrio|Exeggcute|Exeggutor|Rhyhorn|Rhydon|Rhyperior|Venonat|Venomoth|Elekid|Electabuzz|Electivire|Magby|Magmar|
Magmortar|Happiny|Chansey|Blissey|Scyther|Scizor|Kleavor|Tauros|Blitzle|Zebstrika|Girafarig|Farigiraf|Sandile|Krokorok|
Krookodile|Rellor|Rabsca|Rufflet|Braviary|Vullaby|Mandibuzz|Litleo|Pyroar|Deerling|Sawsbuck|Smeargle|Rotom|Milcery|
Alcremie|Trapinch|Vibrava|Flygon|Pikipek|Trumbeak|Toucannon|Tentacool|Tentacruel|Horsea|Seadra|Kingdra|Bruxish|Cottonee|
Whimsicott|Comfey|Slakoth|Vigoroth|Slaking|Oddish|Gloom|Vileplume|Bellossom|Diglett|Dugtrio|Grimer|Muk|Zangoose|Seviper|
Crabrawler|Crabominable|Oricorio|Slowpoke|Slowbro|Slowking|Chinchou|Lanturn|Inkay|Malamar|Luvdisc|Finneon|Lumineon|
Alomomola|Torkoal|Fletchling|Fletchinder|Talonflame|Dewpider|Araquanid|Tyrogue|Hitmonlee|Hitmonchan|Hitmontop|Geodude|
Graveler|Golem|Drilbur|Excadrill|Gothita|Gothorita|Gothitelle|Espurr|Meowstic|Minior|Cranidos|Rampardos|Shieldon|
Bastiodon|Minccino|Cinccino|Skarmory|Swablu|Altaria|Magnemite|Magneton|Magnezone|Plusle|Minun|Scraggy|Scrafty|Golett|
Golurk|Numel|Camerupt|Sinistea|Polteageist|Porygon|Porygon2|Porygon-Z|Joltik|Galvantula|Tynamo|Eelektrik|Eelektross|
Beldum|Metang|Metagross|Axew|Fraxure|Haxorus|Seel|Dewgong|Lapras|Qwilfish|Overqwil|Solosis|Duosion|Reuniclus|Snubbull|
Granbull|Cubchoo|Beartic|Sandshrew|Sandslash|Vulpix|Ninetales|Snover|Abomasnow|Duraludon|Archaludon|Hydrapple|Bulbasaur|
Ivysaur|Venusaur|Charmander|Charmeleon|Charizard|Squirtle|Wartortle|Blastoise|Chikorita|Bayleef|Meganium|Cyndaquil|
Quilava|Typhlosion|Totodile|Croconaw|Feraligatr|Treecko|Grovyle|Sceptile|Torchic|Combusken|Blaziken|Mudkip|Marshtomp|
Swampert|Turtwig|Grotle|Torterra|Chimchar|Monferno|Infernape|Piplup|Prinplup|Empoleon|Snivy|Servine|Serperior|Tepig|
Pignite|Emboar|Oshawott|Dewott|Samurott|Chespin|Quilladin|Chesnaught|Fennekin|Braixen|Delphox|Froakie|Frogadier|
Greninja|Rowlet|Dartrix|Decidueye|Litten|Torracat|Incineroar|Popplio|Brionne|Primarina|Grookey|Thwackey|Rillaboom|
Scorbunny|Raboot|Cinderace|Sobble|Drizzile|Inteleon|Gouging Fire|Raging Bolt|Iron Crown|Iron Boulder|Terapagos|
Walking Wake|Iron Leaves|Pecharunt"""


def _ids(text, by_name):
    out = []
    for n in text.replace("\n", "").split("|"):
        key = re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")
        pid = by_name.get(key) or min((i for nm, i in by_name.items() if nm.startswith(key + "-") and i <= 1025), default=None)
        if pid is None:   # (pokemon_names.json names some species by their first form: oinkologne-male, lycanroc-midday)
            raise SystemExit(f"no species called {n!r} ({key})")
        out.append(pid)
    return out


def main():
    names = json.load(open(os.path.join(ROOT, "assets", "data", "pokemon_names.json"), encoding="utf-8"))
    by_name = {v: int(k) for k, v in names.items() if str(k).isdigit()}
    paldea, kitakami, blueberry = _ids(PALDEA, by_name), _ids(KITAKAMI, by_name), _ids(BLUEBERRY, by_name)
    assert len(paldea) == len(set(paldea)) == 400 and len(kitakami) == len(set(kitakami)) == 200, (len(paldea), len(kitakami))
    assert len(blueberry) == len(set(blueberry)) == 243, len(blueberry)
    dex = paldea + [p for p in kitakami if p not in set(paldea)]
    dex += [p for p in blueberry if p not in set(dex)]
    path = os.path.join(ROOT, "assets", "data", "paldea_area_data.json")
    raw = open(path, "rb").read().decode("utf-8")
    crlf = "\r\n" in raw
    raw = raw.replace("\r\n", "\n")   # (the file's own line ends are put back on writing)
    raw = re.sub(r'\n      "dex_list": \[[^\]]*\],\n      "kitakami_dex": \[[^\]]*\],(\n      "blueberry_dex": \[[^\]]*\],)?', "", raw)   # (a rerun replaces them)
    anchor = '\n      "dex_extra": [],'
    assert raw.count(anchor) == 1, "REGION_START.PALDEA's dex_extra line moved"
    raw = raw.replace(anchor, anchor + '\n      "dex_list": %s,\n      "kitakami_dex": %s,\n      "blueberry_dex": %s,' % (
        json.dumps(dex), json.dumps(kitakami), json.dumps(blueberry)))
    json.loads(raw)
    open(path, "wb").write((raw.replace("\n", "\r\n") if crlf else raw).encode("utf-8"))
    print(f"Paldea dex {len(paldea)} + {len(dex) - len(paldea)} Kitakami/Blueberry-only = {len(dex)}; "
          f"Kitakami dex {len(kitakami)}; Blueberry dex {len(blueberry)}")


if __name__ == "__main__":
    main()

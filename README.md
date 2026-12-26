# TWW3 mods

Campaign and unit mods for **Total War: WARHAMMER III**, grouped by faction. Each faction
folder holds the ready-to-use `.pack` files, their source folders and the Python builders that
generate the DB tables.

**On the Steam Workshop:** the Dark Elf mods are published together as one bundle,
[Vengeance of Naggaroth](https://steamcommunity.com/sharedfiles/filedetails/?id=3857915361). Subscribe there for the easy install; use the separate packs
below if you only want some of them (don't enable both).

| Faction | Folder | Mods |
|---|---|---|
| Dark Elves | [Faction_Dark_Elves](Faction_Dark_Elves) | Units, Naggarond (Malekith), Malekith lord effects, Cult of Pleasure (Morathi), Morathi lord effects |
| Lizardmen | [Faction_Lizardmen](Faction_Lizardmen) | (none yet) |
| Slaanesh | [Faction_Slaanesh](Faction_Slaanesh) | N'Kari (Expendable mortals, Corruptor), Seducers (starting army) |
| Vampire Counts | [Faction_Vampire-Counts](Faction_Vampire-Counts) | Drakenhof Conclave (starting army), Mannfred (no changes yet); in development |
| Warriors of Chaos | [Faction_WarriorsOfChaos](Faction_WarriorsOfChaos) | Decadent Host (starting army), Sigvald (lord effects); in development |

## Using a mod
The simplest way is the Steam Workshop bundle above. To use a separate pack instead:
1. Copy the `.pack` file into the game's `data` folder.
2. Enable it in the launcher's mod manager.
3. Start a new campaign unless the mod's notes say an existing save works.

The mods are built and tested with **Mixu's Unlocker** enabled. Most mods need the Immortal
Empires campaign.

## Building from source
Requires Python 3.12 and a local game install.
```
bash tools/setup.sh                     # zstandard + RPFM's schema_wh3.ron into tools/
cd Faction_Dark_Elves/_build_scripts
python -I build_morathi.py ../Druchii_Morathi_MOD
python -I build_pack.py ../Druchii_Morathi_MOD ../Druchii_Morathi_MOD.pack
```
Per-mod commands are in each faction's `CLAUDE.md`. `twpack.py` reads the game data from the
default Steam path; set `TWW3_DATA` to your `.../Total War WARHAMMER III/data` if it differs.

Game data and text belong to Creative Assembly / Games Workshop. This repo holds only the mod
changes and the tools that produce them.

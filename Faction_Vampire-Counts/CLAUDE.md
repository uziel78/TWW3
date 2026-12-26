# Faction_Vampire-Counts: rules for Claude

Read the repo-root CLAUDE.md first; everything there applies here.

- Mod prefix: `Vampires_` (packs, source folders, DB/loc fragment names).
- Masters: `<MASTERS>/warhammer_3/`.

## Mods
| Mod | What it changes | Builder | Status |
|---|---|---|---|
| `Vampires_Drakenhof-Conclave_MOD` | Mannfred's faction: starting army, faction effects, faction mechanics | `build_vampires_drakenhof_conclave.py` + Lua (`vampires_drakenhof_conclave.lua`, `vampires_drakenhof_conclave_frontend.lua`, in the mod folder) | v2: starting army, Drakenhof Templars with the Nagash DLC (2026-12-26, untested) |
| `Vampires_Mannfred_MOD` | Mannfred himself: innate skill, unique skills, items, stats | `build_vampires_mannfred.py` + Lua (`vampires_mannfred.lua`, log only, in the mod folder) | v1: lord effects also cover Drakenhof Templars (2026-12-26, untested) |

One mod per faction and one per lord, as in Faction_WarriorsOfChaos and Faction_Dark_Elves. Mannfred comes first; other
lords may follow later (author), each with their own pair of mods.

## Build commands
From `_build_scripts/`. For each mod: delete `../<Mod>/db` and `../<Mod>/text/db` if present, keep `script/`:
```
python -I build_vampires_drakenhof_conclave.py ../Vampires_Drakenhof-Conclave_MOD
python -I build_vampires_mannfred.py ../Vampires_Mannfred_MOD
python -I build_pack.py ../<Mod> ../<Mod>.pack
python -I ../../tools/refcheck.py ../<Mod>      # once the mod has db tables
```
Set `DEBUG_LOG = false` in every script for a Workshop release.

## Faction keys and facts
Subculture `wh_main_sc_vmp_vampire_counts`, military group `wh_main_group_vampire_counts` (shared by the race). Mannfred:
faction `wh_main_vmp_vampire_counts` ("The Drakenhof Conclave"), subtype `wh_main_vmp_mannfred_von_carstein`, playable in
Immortal Empires. The culture key is also `wh_main_vmp_vampire_counts`: check the faction NAME in scripts, never the
culture, or a change reaches every Vampire Counts faction. All his keys and vanilla values:
[docs/MANNFRED_RESEARCH.md](docs/MANNFRED_RESEARCH.md).

Other playable factions and their legendary lords (`frontend_faction_leaders`, 2026-12-26):

| Faction key | On-screen name | Legendary lord subtype |
|---|---|---|
| `wh_main_vmp_schwartzhafen` | Sylvania | `wh_dlc04_vmp_vlad_con_carstein` (CA's spelling), `wh_pro02_vmp_isabella_von_carstein` |
| `wh2_dlc11_vmp_the_barrow_legion` | The Barrow Legion | `wh_main_vmp_heinrich_kemmler` |
| `wh3_main_vmp_caravan_of_blue_roses` | Caravan of Blue Roses | `wh_dlc04_vmp_helman_ghorst` |
| `wh3_dlc29_vmp_neferata` | The Lahmian Sisterhood | `wh3_dlc29_vmp_neferata` |

Script logs (in `<GAME>`): `vampires_drakenhof_conclave_log.txt`, `vampires_mannfred_log.txt`.

# Faction_WarriorsOfChaos: rules for Claude

Read the repo-root CLAUDE.md first; everything there applies here.

- Mod prefix: `Chaos_` (packs, source folders, DB/loc fragment names).
- Masters: `<MASTERS>/warhammer_3/`.

## Mods
| Mod | What it changes | Builder | Status |
|---|---|---|---|
| `Chaos_Decadent-Host_MOD` | Sigvald's faction: starting army, faction effects, faction mechanics | `build_chaos_decadent_host.py` + Lua (`chaos_decadent_host.lua`, `chaos_decadent_host_frontend.lua`, in the mod folder) | v2: starting army with the Mark of Slaanesh (confirmed in game 2026-12-26), starting Sorcerer of Slaanesh (confirmed 2026-12-26; World Events hover not checked) |
| `Chaos_Sigvald_MOD` | Sigvald himself: innate skill, unique skills, items, stats | `build_chaos_sigvald.py` + Lua (`chaos_sigvald.lua`, log only, in the mod folder) | v1: own innate skill, speed +6 and campaign movement +10% (faction screen and "(Lord's army)" suffix confirmed 2026-12-26; battle speeds untested) |

The split follows the Dark Elves (Naggarond / Malekith, Hag Graef / Malus): one mod per faction, one per lord.

## Build commands
From `_build_scripts/`. For each mod: delete `../<Mod>/db` and `../<Mod>/text/db` if present, keep `script/`:
```
python -I build_chaos_decadent_host.py ../Chaos_Decadent-Host_MOD
python -I build_chaos_sigvald.py ../Chaos_Sigvald_MOD
python -I build_pack.py ../<Mod> ../<Mod>.pack
python -I ../../tools/refcheck.py ../<Mod>      # once the mod has db tables
```
Set `DEBUG_LOG = false` in every script for a Workshop release.

## Faction keys and facts
Subculture `wh_main_sc_chs_chaos`. Sigvald: faction `wh3_dlc20_chs_sigvald` ("The Decadent Host"), subtype
`wh_dlc01_chs_prince_sigvald`, Immortal Empires only. All his keys and vanilla values:
[docs/SIGVALD_RESEARCH.md](docs/SIGVALD_RESEARCH.md).

Other playable factions and their legendary lords (`frontend_faction_leaders`, 2026-12-26):

| Faction key | Legendary lord subtype |
|---|---|
| `wh_main_chs_chaos` | `wh_main_chs_archaon` |
| `wh3_dlc20_chs_kholek` | `wh_dlc01_chs_kholek_suneater` |
| `wh3_main_chs_shadow_legion` | `wh3_main_dae_belakor` |
| `wh3_dlc20_chs_azazel` | `wh3_dlc20_sla_azazel` |
| `wh3_dlc20_chs_festus` | `wh3_dlc20_nur_festus` |
| `wh3_dlc20_chs_valkia` | `wh3_dlc20_kho_valkia` |
| `wh3_dlc20_chs_vilitch` | `wh3_dlc20_tze_vilitch` |
| `wh3_dlc29_chs_host_of_the_triplets` | `wh3_dlc29_chs_glottkin` |

Script logs (in `<GAME>`): `chaos_decadent_host_log.txt`, `chaos_sigvald_log.txt`.

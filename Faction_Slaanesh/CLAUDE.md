# Faction_Slaanesh: rules for Claude

Read the repo-root CLAUDE.md first; everything there applies here.

- Mod prefix: `Slaanesh_` (packs, source folders, DB/loc fragment names).
- Masters: `<MASTERS>/warhammer_3/`.

## Mods
| Mod | What it changes | Builder | Status |
|---|---|---|---|
| Slaanesh_NKari_MOD | N'Kari's innate skill: Expendable for the non-daemonic units in his own army (CA's set wh3_dlc27_sla_non_daemonic); Corruptor (Marauders may become a Spawn, script + 6 popups) | build_slaanesh_nkari.py | 2026-12-18; Corruptor confirmed, Expendable likely (author) |
| Slaanesh_Seducers_MOD | N'Kari's starting army gets a Spawn of Slaanesh (IE and Realm of Chaos); faction-screen preview via Mixu's Unlocker | none (scripts only) | 2026-12-18, untested |

## Build commands
(from `_build_scripts/`, one block per mod)

Slaanesh_NKari_MOD (DB + loc from the builder; script/campaign/mod/slaanesh_nkari_mod.lua is hand-written):
```
python -I build_slaanesh_nkari.py ../Slaanesh_NKari_MOD
python -I build_pack.py ../Slaanesh_NKari_MOD ../Slaanesh_NKari_MOD.pack
python -I ../../tools/refcheck.py ../Slaanesh_NKari_MOD.pack
```

Slaanesh_Seducers_MOD (script-only, no builder; edit the two Lua files in the masters, then pack):
```
python -I build_pack.py ../Slaanesh_Seducers_MOD ../Slaanesh_Seducers_MOD.pack
python -I ../../tools/refcheck.py ../Slaanesh_Seducers_MOD.pack
```
**Workshop release** (item 3858242256, "N'Kari - The Corruptor"): always both mods in one pack, debug logs off. Never
upload Slaanesh_NKari_MOD.pack on its own:
```
python -I build_slaanesh_workshop.py <upload folder>/NKari_The_Corruptor.pack
```

Starting armies: `python -I ../../tools/startpos_armies.py <GAME>/data/campaigns/wh3_main_combi/startpos.esf <faction>`
(`wh3_main_chaos` for the Realm of Chaos). N'Kari's vanilla army is the same in both: Marauders x2, Marauders (great
weapons), Daemonettes x2, Hellflayer, Hellstriders, Fiends of Slaanesh.

## Faction keys and facts
Subculture `wh3_main_sc_sla_slaanesh` (from the game's db.pack, 2026-12-18). Playable factions and their legendary lords
(`frontend_faction_leaders`):

| Faction key | Legendary lord subtype |
|---|---|
| `wh3_main_sla_seducers_of_slaanesh` | `wh3_main_sla_nkari` |
| `wh3_dlc27_sla_the_tormentors` | `wh3_dlc27_sla_dechala` |
| `wh3_dlc27_sla_masque_of_slaanesh` | `wh3_dlc27_sla_masque_of_slaanesh` |

Other factions in the subculture (AI, quest battle, rebel, invasion, vassal owner): 13 more, e.g.
`wh3_main_sla_exquisite_pain`, `wh3_dlc20_sla_keepers_of_bliss`, `wh3_dlc29_slaanesh_vassal_owner`.
Azazel (`wh3_dlc20_chs_azazel`) is Slaanesh-marked but belongs to the Warriors of Chaos subculture, not this one.
Overlap with the Dark Elf mods: the Cult of Pleasure (Faction_Dark_Elves) copies several Slaanesh units and uses the
Mark of Slaanesh. A Slaanesh mod that changes those CA units does not reach the Cult's copies, and vice versa.

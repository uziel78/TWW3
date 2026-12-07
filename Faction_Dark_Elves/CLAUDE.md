# Faction_Dark_Elves: rules for Claude

Read the repo-root CLAUDE.md first; everything there applies here. Current state and the next
step: [docs/HANDOFF.md](docs/HANDOFF.md). Full dated design/test log: [docs/MOD_HISTORY.md](docs/MOD_HISTORY.md).

- Mod prefix: `Druchii_` (packs, source folders, DB/loc fragment names). `!!Druchii_` loads ahead
  of Mixu's `!b_mixer`.
- Masters: `<MASTERS>/warhammer_3/` (mods) and `<MASTERS>/warhammer_3/_build_scripts/`.

## Mods
| Mod | What it changes | Builder(s) | Status |
|---|---|---|---|
| `Druchii_Units_MOD` | Dark Elf unit attributes and base-unit changes (all factions: e.g. Doomfire Warlocks Stalk, Bleakswords 65% shields, Shades caps 4/4/4, Black Guard cap 6); the Royal Hydra (War Hydra clone, `royal_hydra.py`); the vanilla Slavemaster hero (every Dark Elf faction but the Cult) and his followers | `build_units.py` + `slavemaster_vanilla.py`, `slavemaster_followers.py` | Attributes confirmed; Slavemaster untested |
| `Druchii_Naggarond_MOD` | Malekith's faction: starting army, slave tribute, faction effects, Decrees of the Witch King (Ages), the Scourge of Khaine as starting vassal (relations, trade, Allegiance, Nocrusith's army, Phoenix Gate tier 2) | `build_naggarond_data.py`, `build_black_council.py`, `build_naggarond_vassals.py` + Lua | Tribute, decrees and Scourge start confirmed (log) |
| `Druchii_Malekith_MOD` | Malekith's lord effects (innate skill), Malekith's Legion, Circlet of Iron, Destroyer ("Unmade!" hits), Armour of Midnight (physical resistance 35%, "The Burning King"), Hotek's Armoury (his own Sea Dragon Cloak) | `build_malekith.py` + `malekith_scripts/` | Partly tested (v8) |
| `!!Druchii_Malekith_MOD_faction_screen` | Mixu's `campaign_select_new.twui.xml` copy that hides Malekith's "+0%" lord-effect row. **`<MASTERS>` only, not in this repo** (Mixu's file) | hand-edited XML | Untested; re-make when Mixu updates (`malekith_ui_mixu_source.txt`) |
| `Druchii_Cult-of-Pleasure_MOD` | Morathi's faction: army, buildings, Mark of Slaanesh, Cult unit copies with game caps, own roster, rite, pacts, garrisons, stance, items | `build_cult.py` (needs `loc_en.pkl`) + `cult_unit_copies.py` + Lua (4 files) | Mostly confirmed; see HANDOFF for pending tests |
| `Druchii_Cult-Characters_MOD` | Cult heroes and lords: Slaanesh Sorceresses, Cultist, the Cult's Slavemaster, the Depraved Noble (the Cult's Master), Cult skill trees, Names of Power, the Coven Assassin (the Cult's assassin) | `build_cult_characters.py` + `cult_gates.py`, `cult_army_skills.py`, `cult_names_of_power.py`, `slavemaster_followers.py` | Partly confirmed (Depraved Noble confirmed); see HANDOFF |
| `Druchii_Morathi_MOD` | Morathi's lord effects only: hero upkeep -50% in her army, spell range/intensity line (growth +20 removed 2026-11-26) | `build_morathi.py` | Untested (v2) |
| `Druchii_Tech-Tree_MOD` | The Dark Elf tech tree (`def_mil`, every Dark Elf faction incl. the Cult for now); Eras 1-3 reworked, Era 4 started (placeholders), overview in `docs/TECH_TREE.md` | `build_tech_tree.py` + Lua (`druchii_tech_tree.lua`, in the mod folder) | Partly tested (v40) |
| `Druchii_Magic-Items_MOD` | Magic items of non-named Dark Elves: new items and overrides of CA's (the upgraded Black Staff, Sorceresses only, the Cult rite's gift; The First Draich; the legendary Banner of Nagarythe, given to Naggarond with Tor Anlec) | `build_magic_items.py` + Lua (`druchii_items_banner_of_nagarythe.lua`, in the mod folder) | Untested (v1) |
| `Druchii_Hanil-Khar_MOD` | Vassal tribute for human Dark Elf players (slaves, items, a paltry-tribute dilemma); Black Ark tribute for Malekith | `build_hanil_khar.py` + `hanil_khar.lua` | Untested (v1) |
| `Druchii_Buildings_MOD` | Dark Elf building overhaul (vanilla chains, every Dark Elf faction; the Cult's own `druchii_cult_*` copies are built in `build_cult.py`): Dread Manse at tier 3, public order +2, no recruitment slot; Tower of Dark Sorcery tier 4; Black Guard tower upkeep -10% and Black Guard cap 20 (6 without it); Manticore Caves (ex Harpy Roost, Feral Manticores); Harpies at Torture Posts | `build_buildings.py` | Untested (v2) |
| `Druchii_Kouran_MOD` | Kouran Darkhand, Captain of the Black Guard: unique hero for Malekith's faction (a Master copy, own skills and items); joins Naggarond next to the army that takes the Altar of Ultimate Darkness or beats a legendary lord, with a lore popup | `build_kouran.py` + Lua (`druchii_kouran.lua`, in the mod folder) | Untested (v1) |
| `Druchii_Hag-Graef_MOD` | Malus Darkblade's faction: starting army (Medusa and Scourgerunner Chariots -> Cold One Chariots and Reaper Bolt Throwers, Darkshards -> Darkshards (Shields); first tick, Immortal Empires; faction-screen preview via Mixu), the Slavemaster as fifth Gift to the Witch King choice | `build_hag_graef.py` + Lua (`druchii_hag_graef.lua`, `druchii_hag_graef_frontend.lua`, in the mod folder) | Starting army untested (2026-12-07) |
| `Druchii_Malus-Darkblade_MOD` | Malus Darkblade's lord changes (planned; the builder writes nothing yet, so there is no pack) | `build_malus.py` | Not built |
| `DRUCHII_TEST_MOD` | Temporary test setup for a new campaign (tier 5 settlement, buildings, gold, level 30 characters); remove on request | `build_test.py` + `test_template.lua` | Test tool |

Planned: a Morathi + Sorceress + Supreme Sorceress **skills** mod (separate from Druchii_Morathi_MOD;
don't touch her skill tree elsewhere). `build_bg.py` is the retired BlackGuard_MOD builder (kept
for reference; replaced by Druchii_Units_MOD).

## Build commands
From `_build_scripts/` (run `bash ../../tools/setup.sh` once). For each mod: delete `../<Mod>/db`
and `../<Mod>/text/db`, run the builder(s), then pack:
```
python -I build_magic_items.py ../Druchii_Magic-Items_MOD          # before the characters pack (it reads this pack's Black Staff whitelist)
python -I build_cult_characters.py ../Druchii_Cult-Characters_MOD   # needs the Cult pack AND Druchii_Magic-Items_MOD installed
python -I build_units.py ../Druchii_Units_MOD                        # AFTER the characters pack is packed (reads its master pack)
python -I build_naggarond_data.py ../Druchii_Naggarond_MOD && python -I build_black_council.py ../Druchii_Naggarond_MOD && python -I build_naggarond_vassals.py ../Druchii_Naggarond_MOD
python -I build_malekith.py ../Druchii_Malekith_MOD && cp -r malekith_scripts/script ../Druchii_Malekith_MOD/
python -I make_loc_cache.py   # once, for build_cult.py
python -I build_cult.py ../Druchii_Cult-of-Pleasure_MOD   # needs Druchii_Units_MOD.pack built (Royal Hydra)
python -I build_morathi.py ../Druchii_Morathi_MOD
python -I build_buildings.py ../Druchii_Buildings_MOD
python -I build_kouran.py ../Druchii_Kouran_MOD
python -I build_hanil_khar.py ../Druchii_Hanil-Khar_MOD
python -I build_tech_tree.py ../Druchii_Tech-Tree_MOD       # keep script/ (hand-written Lua)
python -I build_test.py ../DRUCHII_TEST_MOD        # TEST script from test_template.lua (no db; don't delete script/)
python -I build_pack.py ../<Mod> ../<Mod>.pack
```
`!!Druchii_Malekith_MOD_faction_screen` has no builder and lives only in `<MASTERS>/warhammer_3/`:
edit its XML there and run `build_pack.py` on that folder.
Lua lives in each mod's `script/` folder (Malekith's in `_build_scripts/malekith_scripts/`). The Cult script is four
files (`druchii_cult_core/events/recruitment/start.lua`) sharing one environment table: Lua allows only 200 locals per
file, and the single file hit that limit (v40 never loaded). Check `<GAME>/lua_mod_log.txt` if the Cult script seems
missing in game.
Units and Cult builders re-copy overridden vanilla rows from the game data: **rebuild after
CA patches.**

## Faction keys and facts
- Naggarond: faction `wh2_main_def_naggarond`, Malekith innate `wh2_main_skill_innate_def_malekith`,
  faction-effects override row `wh2_main_def_malekith` in `faction_starting_general_effects`.
- Cult of Pleasure: faction `wh2_main_def_cult_of_pleasure`, Morathi innate
  `wh2_main_skill_innate_def_morathi`, skill set `wh2_main_skill_node_set_def_morathi`, starting
  bundle override `wh2_main_def_morathi` → `druchii_cult_faction_effects`.
- CA context expression for Cult-only building effects: `IsFactionMorathi`.
- Allies used by the Cult: N'Kari `wh3_main_sla_seducers_of_slaanesh`, vassal Cult of Excess
  `wh2_main_def_cult_of_excess`; Ghrond `wh2_main_def_ghrond`.
- Script logs (in `<GAME>`): `naggarond_faction_mod_log.txt`, `druchii_cult_of_pleasure_log.txt`
  (`DEBUG_LOG` flag in each script).
- Author decisions not to re-ask: Cult of Khaine Ascends keeps every other rite +5 turns cooldown; Kouran's Captain of the Black Guard skill keeps CA's Hold the Line! (both 2026-12-07); Raven Heralds RoR get no Devastating Flanker; Dark Riders 2
  360-degree fire arc declined; Cult keeps Naggarond's tribute and Age diplomacy lines.
  Slave top bar "(+N)" is CA's forecast (PendingFactorTotal: buildings/characters/upkeep only), the slave
  tooltip lists this turn's actual gains (FactorTotal: tribute, Hanil-Khar, battles, raiding too); the gap is vanilla
  behaviour and stays (2026-12-07, no top-bar UI override).

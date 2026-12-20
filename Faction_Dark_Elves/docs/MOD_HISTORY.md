# Faction_Dark_Elves mod history

Dated design and test log for every Dark Elf mod, in the order things happened (2026-11-22 to
2026-11-25). Append new entries at the end with the date, version and "untested"/"confirmed".
Paths: `<GAME>` = game install, `<MASTERS>` = RPFM MyMods folder (Dropbox). Cross-faction engine
lessons are collected in [../../docs/ENGINE_LESSONS.md](../../docs/ENGINE_LESSONS.md).

User mods Total War: Warhammer III with RPFM.

- Game: `<GAME>` (local mods must sit in `data\` for the launcher to see them). Don't modify vanilla game files.
- RPFM 5.3.3 at `<RPFM install>` (installed 2026-11-22, no Start Menu shortcut). MyMods folder set to `<MASTERS>` (master copies live in Dropbox; install a copy into `data\`).
- **Druchii_Units_MOD.pack** (replaced BlackGuard_MOD on 2026-11-23; the user keeps all Dark Elf unit changes in this one mod; builder `_build_scripts/build_units.py`; source in `<MASTERS>\warhammer_3\Druchii_Units_MOD\`). Everything is add-only, with no vanilla rows overridden (the user dislikes full land_units overrides). Black Guard keeps Contempt; Guardian was dropped and Formation Attack (`formed_attack`) added. Dark Riders 2 get `mounted_fire_move` (Fire Whilst Moving); Dark Riders 0/1 get `devastating_flanker`; Khainite Assassin gets `snipe`; Shades 0/1/2 get `strider`. Bleakswords get Bonus vs Infantry +8 via a hidden permanent passive (`stat_bonus_vs_infantry`; their weapon `wh2_main_def_sword` is shared with Corsairs (Handbows)) plus the bullet `anti_infantry` in `ui_unit_bullet_point_unit_overrides`. Raven Heralds RoR were not included. Untested.
- **Druchii_Naggarond_MOD.pack** (named MALEKITH-FACTION_MOD, then NAGGAROND-FACTION_MOD, and renamed again on 2026-11-23: the user prefixes all their Dark Elf mods with `Druchii_` so they group together; source in `<MASTERS>\warhammer_3\Druchii_Naggarond_MOD\`; DB/loc fragments are named `Druchii_Naggarond_MOD` and `Druchii_Naggarond_MOD_decrees`; internal keys, saved-value names, Lua file names and the log name `naggarond_faction_mod_log.txt` were kept so existing saves still work). Lua `script/campaign/mod/naggarond_faction_mod.lua`: (1) first-tick swap of Malekith's IE starting army to 2 Darkshards (Shields), 3 Dreadspears, 2 Black Guard; (2) slave tribute: on `PooledResourceChanged` (factor `battles`/`raiding`, other Dark Elf faction, amount > 0), Naggarond gets floor(5%) via `cm:pooled_resource_factor_transaction` on the custom factor `naggarond_slave_tribute`, wrapped in pcall with a `missions` fallback. Nothing is taken from the source faction, and it stops if Naggarond is dead. Logs to `naggarond_faction_mod_log.txt` in the game folder (DEBUG_LOG flag). The test-1 log proved the event fires with source and amount (e.g. battles 160), so v1's grant call failing silently was the real problem; v2's regular-income approach never logged anything. v3 (2026-11-23) is untested.
- Lessons: mod loc entries that **replace vanilla keys** did not show on the pre-game faction screen, but **new** keys work, and DB row overrides work. So v3 gives Malekith a new bundle `naggarond_mod_faction_effects` (via an override of the `faction_starting_general_effects` row keyed on `wh2_main_def_malekith`): tribute +5, diplomacy +20, loyalty +2, plus a new upkeep effect -25 on new unit set `naggarond_mod_upkeep_units` (vanilla def_black_council members + Master `wh2_dlc14_def_cha_master_0`-`4`). It needs a new campaign. Test 2 (2026-11-23) confirmed the tribute works (~189 slaves over 6 turns, from all Dark Elf factions, met or not); the tooltip showed 0 only because the factor resets before the player's turn. v4: per-capture share decided at capture time (at war with Naggarond 0%, trade agreement 10%, otherwise 5%, rounded up with math.ceil), saved as pending (`cm:set_saved_value`), and paid on Naggarond's `FactionTurnStart`. Untested.
- Frontend starting-unit preview: `ui/frontend ui/campaign_select_new.twui.xml` card_holder uses `CcoFrontendFactionLeader.UnitList` (from the startpos header). The user runs Mixu's Unlocker (`!b_mixer.pack`), which ships its own IE startpos.esf and its own campaign_select_new.twui.xml whose card_holder reads `ScriptObjectContext("mixer_starting_unit_override")`, filled by `mixer_add_starting_unit_list_for_faction(faction_key, units)` (in `script/_lib/mod/mixer_lib_frontend.lua`). It shows distinct unit types only. Tribute rates are now 10% standard and 15% with a trade agreement. On 2026-11-23 Diplomacy +20 was replaced by a new effect `naggarond_mod_effect_armour_elite` (+10 armour_mod on unit set `naggarond_mod_armour_units`: Black Guard, Bleakswords, Dreadspears, Darkshards 0/1, Cold One Knights/Dread Knights/Chariot, Reaper Bolt Thrower, the RoRs Hellebronai, Bolt-fiends and Ebon Claw, and Master 0-4). Loyalty +2 was replaced (2026-11-23) by the Black Council (renamed in display text to "Decrees of the Witch King" on 2026-11-23; internal keys still say black_council; faction-screen line has no turn numbers): script-triggered dilemma `naggarond_mod_dilemma_black_council` on turn 7 and every 12 turns, choosing one of four 12-turn faction bundles: `naggarond_mod_age_debauchery` (tribute 20%/25%, growth +20 instead of the loyalty chance, hero action cost, Slaanesh corruption, Dark Elf diplomacy -10), `_vengeance` (vs High Elves bonuses, character XP, character ward save, plus a Malekith character bundle with regional loyalty), `_glorious_torment` (captives, raid income, Black Ark growth +5, Corsairs, sea movement, plus a per-Black-Ark force bundle with circle-of-influence replenishment, refreshed each turn) and `_hateful_peace` (construction, raid income, growth, +50% own raided slaves via factor `naggarond_peace_raiding`, charge -20%). The script reads the active Age with `has_effect_bundle`. The vanilla loyalty Black Council dilemmas are limited via CND_FACTION to the other Dark Elf factions, and Naggarond gets `_naggarond` copies with a 20-round cooldown. Untested. Builder scripts are backed up to `<MASTERS>\warhammer_3\_build_scripts\` (twpack.py has a schema-driven `encode_db`). Frontend preview implemented 2026-11-23 as `script/frontend/mod/naggarond_faction_mod_frontend.lua` (ui-created callback, no-op if Mixu's function is missing). Its unit list must be kept in sync with the campaign script's army. Untested. The pre-game faction screen still shows the vanilla army (that preview is baked into startpos.esf); the user accepted this as cosmetic. Next planned: changes to his faction effects (trait bundle `wh2_main_lord_trait_malekith`) and lord effects (innate skill `wh2_main_skill_innate_def_malekith`).

**Pitfall:** the launcher's "override" checkbox under savegames broke things and caused the crash-on-load during testing. Before blaming a mod for crashes, ask whether that option is on.

**Why:** a long debugging session on 2026-11-22 chased pack-format theories when the real cause was that launcher setting.
**How to apply:** when a TW:WH3 mod crashes on load, check launcher/save settings first, then test on a new campaign with only that mod enabled.

- Ages revised 2026-11-23 (v6, untested): Debauchery Slaanesh corruption +1; Vengeance ward save removed; Glorious Torment drops Corsair bonuses and the Black Ark replenishment aura, its scripted Black Ark force bundle now gives +20% unit and character XP, and +30% Raiding-stance slaves via factor `naggarond_torment_raiding` (moved from Hateful Peace). Hateful Peace drops raid income, raided slaves and the charge penalty; it gains +15% building income and +15% trade tariffs, plus a scripted 20%/turn roll in which one random army Lord (not Malekith) loses 1 loyalty via `cm:modify_character_personal_loyalty_factor`.
- 2026-11-23 (v7): Glorious Torment's captives +25% was removed. The Naggarond-only 20-round override of the vanilla Black Council loyalty dilemmas was removed entirely, so the vanilla dilemmas are untouched again (CA default CND_ROUNDS_UNTIL_NEXT 10 for all Dark Elves). The Hateful Peace loyalty roll stays as one random Lord per turn; the user considered every Lord too harsh.
- 2026-11-23 (v8, untested): decrees now also bind every living Dark Elf faction not at war with Naggarond. Mechanics: `<age>_decree` bundles that leave out the Tithe of Flesh, all loyalty effects and Vengeance's Naggarond-only +10 Dark Elf diplomacy. They are applied with `cm:apply_effect_bundle` by `sync_decree`, which runs on Naggarond's turn start and after the choice. The current Age and its end turn are saved as `naggarond_faction_mod_decree_age` / `_decree_end_turn`. Factions now at war, or whose Age has expired, lose the bundle; factions now at peace gain it for the remaining turns. Human players also get incident popups `naggarond_mod_incident_decree_<age>` (CA's `cm:trigger_incident` is a no-op for AI). Black Ark XP and the Raiding-stance +30% extend to bound factions. Naggarond's Vengeance bundle got +10 diplomacy with Dark Elves. Lesson: the effect icon `politics.png` doesn't exist; check icons against ui.pack `ui/campaign ui/effect_bundles/`.
- 2026-11-24 (Naggarond, untested): DECREE_EXCLUDED = { wh2_main_def_cult_of_pleasure } in naggarond_faction_mod.lua; sync_decree never binds it (and lifts existing decree bundles at Naggarond's next turn start), so no decree bundle, popup, Black Ark XP aura or Glorious Torment raiding bonus for the Cult. NOT changed: the slave tribute (Naggarond gains from Cult captures, nothing taken from the Cult) and Naggarond's own Age bundles with Dark Elf subculture diplomacy (Debauchery -10, Vengeance +10), which also count towards the Cult. Pack rebuilt from Dropbox source; only the lua changed. User confirmed (2026-11-24): keep the tribute and the Age diplomacy lines as they are.
- STALL ROOT CAUSE (2026-11-24, logs _test27_decree_stall): AI Naggarond never answered the script-triggered Decrees dilemma (cm:trigger_dilemma) in every campaign after the first (log: "issues a decree" with no "decrees:" line); game stalled at Naggarond's next turn start (turn 8, "faction 41 of 241", twice). Fix in naggarond_faction_mod.lua: AI Naggarond gets no dilemma; decree_for_ai() picks a random Age, cm:apply_effect_bundle(age, Naggarond, 12), then start_chosen_age() (shared with the player choice path). Lesson: never trigger script dilemmas for AI factions.
- DIPLOMACY DIRECTION LESSON (2026-11-24): an effect "Diplomatic relations +n with X" (diplomatic_mod faction/subculture junction) on faction A raises X's attitude TOWARDS A (log: bundle on Ghrond "with the Cult" made cult:diplomatic_attitude_towards(ghrond)=60, ghrond->cult stayed -10). Ghrond v2: bundle druchii_cult_courting_ghrond on the CULT (new effect druchii_cult_effect_diplomacy_mod_ghrond), value 60 - ghrond:diplomatic_attitude_towards(cult), run once per campaign as load step ghrond_relations (saved druchii_cult_ghrond_v2), removes v1 bundle druchii_cult_ghrond_courtship from Ghrond. Rite relations bundle on the Cult is therefore the right way round.
- 2026-11-24 (untested): rite cost 600; rite corruption now wh3_main_effect_corruption_slaanesh_events +10 and wh3_main_effect_corruption_slaanesh_adjacent_provinces +5, both faction_to_province_own (corruption is per province). Section 21: garrison rows added to wh2_main_def_pleasure_cult_1-5 (new armed_citizenry groups druchii_cult_garrison_devotees / _devotees_crossbows + vanilla witch_elves_0 / daemonette_0 groups): T1 Dev, T2 2 Dev, T3 2 Dev+WE, T4 2 Dev+DevX+WE, T5 2 Dev+2 DevX+WE+Daemonettes. Settlement/walls chain garrisons shared (no faction column; no garrison-adding effect exists); Halls and Dread Manse give no garrison. Section 22: Cult-only outpost copy druchii_cult_allied_outpost_1-3 (Halls pattern; culture-variant rows on culture wh2_main_def_dark_elves), garrison Corsairs->Devotees, Black Guard->Devotees (Crossbows).
- 2026-11-23 test 6 (turn 7, chose Debauchery): the decree bound on 10 AI Dark Elf factions, and the Tithe of Flesh at 20% was confirmed (+200 paid on turn 8). Slaanesh corruption was set back to +3. Skipped factions are now logged with a reason.
- **Druchii_Malekith_MOD.pack** (2026-11-23, v1 untested; source in `<MASTERS>\warhammer_3\Druchii_Malekith_MOD\`, builder `_build_scripts\build_malekith.py`). It replaces Malekith's innate lord skill with a new skill `druchii_malekith_skill_innate`, by overriding node `wh2_main_skill_node_def_malekith_innate_01` to point at it. Slaves to the Throne gives +15% slave income provincewide and Control +3. Dread Majesty gives Causes Terror plus a passive enemy -8 leadership aura at 70 m (the game's base general aura radius, from `_kv_morale general_aura_radius`); Absolute Power disables it and enables a 140 m version. The vanilla enemy leadership -8 regionwide is kept. Aura bonuses from outside his tree can't be followed, because an ability's range is a fixed number. Needs a new campaign.
- Druchii_Malekith_MOD v2 (2026-11-23, untested). Dread Majesty was dropped. The innate skill now has: Slaves to the Throne; the vanilla enemy leadership -8 regionwide; Formation Attack (attribute `formed_attack`, linked to unit set `druchii_malekith_formation_units`: Bleakswords, Dreadspears, Darkshards 0/1, no RoR; scope general_to_force_own); and Iron Discipline, physical resistance 3% + 1% per rank on 10 rank-limited copies of CA's `dlc14_all_units_excluding_characters` (bonus `unit_damage_resistance_physical_mod`). Test point: whether the 10 per-rank tooltip lines look cluttered.
- Druchii_Malekith_MOD v3 (2026-11-23). **Lesson:** the startpos bakes Malekith's innate skill key `wh2_main_skill_innate_def_malekith`, and the pre-game faction screen (`FrontendFactionLeaderRecordContext.SkillEffectList`) lists that skill, so a replacement skill or node override never shows there and doesn't reach the starting Malekith. v3 therefore edits the vanilla skill's rows, keyed on (skill, effect, level): Control 8→3, construction -15→0 (it can't be deleted, so it may show "+0%"; test point), plus new rows. Ranks 1-9 of Iron Discipline use empty loc text (CA hides effects that way, e.g. `wh3_dlc25_effect_hidden_empty_dummy`). Circlet of Iron (`ancillary_to_effects`, keyed on ancillary+effect): drop chance 5→25, plus `wh3_main_effect_winds_of_magic_pool_cap` +25. This works in existing saves too. Fallback if the +0% line shows: swap the background skill in the campaign as CA's `wh3_campaign_innate_trait_reset.lua` does (`cm:remove_skill_point` + `cm:character_details_pick_background_skill`); the faction screen would still need the vanilla skill edits.
- Druchii_Malekith_MOD v4 (2026-11-23, untested). The user confirmed in game that v3 showed a red "Construction cost +0%" line and that the per-rank lines cluttered the tooltip. v4:
  - Malekith's Legion is ONE effect, `druchii_malekith_effect_legion_physical_resistance` (+1), linked to cumulative rank sets (3 all-rank base copies plus rank 1+..9+). This is CA's own per-rank pattern (Archaon innate `wh2_dlc16_scaling_experience_benefits_archaon`, `dlc16_all_units_rankN` are min N, max 9).
  - Option B: campaign Lua `script/campaign/mod/druchii_malekith.lua` swaps the background skill to the clean copy `druchii_malekith_skill_innate` (no construction row), via `cm:remove_skill_point` + `cm:character_details_pick_background_skill` + `cm:character_details_add_skill_point`. It runs on first tick and on Dark Elf FactionTurnStart.
  - The frontend Lua `druchii_malekith_frontend.lua` hides the "+0%" row in `lord_effects_list`, using `find_uicomponent`, which searches all descendants (`find_child_uicomponent` only searches direct children). It uses a 250 ms `repeat_real_callback`.
  - Script sources live outside the build folder: `<MASTERS>\warhammer_3\_build_scripts\malekith_scripts\`. Mixu's Unlocker has no hook for lord effects.
- Frontend lesson (2026-11-23, faction-screen test 1). In the frontend, `lord_effects_list` gets its rows from a ContextList that clones `template_effect`, and fills it after the screen opens. Walking it while it rebuilds crashed with "attempt to perform arithmetic on a function value": `UIComponent(nil)` from a vanished child produces a broken object. Every UI call (ChildCount/Find/Id/Visible/Parent/SetVisible) must be pcall-guarded, and nil addresses skipped. Script log: `druchii_malekith_frontend_log.txt` in the game folder (test-1 log archived as `_test1`).
- Frontend test 2 (2026-11-23): no errors, but the `lord_effects_list` found by name never got rows; it stayed as header + hidden template. The visible lord-effects list is another copy. v3 of the frontend script searches the whole `campaign_select_new` tree once a second, matching either the text "Construction cost" or `GetContextObjectId("CcoEffect")` = `wh_main_effect_building_construction_cost_mod`. It climbs to the row (counting distinct effect bindings), hides it if the value is +0%, then re-checks the remembered container every 250 ms. The no-text fallback is limited to the list that contains `druchii_malekith_effect` bindings. Logs are archived as `_test1` and `_test2`.
- Frontend test 4 (2026-11-23): `children(core:get_ui_root())` returns nothing, because ChildCount at the root isn't a number. That probably also explains test 1's "function value" crash. Find-by-name from the root does work. So all whole-tree walks were blind. Walks must start at `find_uicomponent(root, "campaign_select_new")`. In Mixu's twui, the lord rows are `template_effect` clones inside `lord_effects_list` (inside list_box > ... > holder_lord_details > tab_details); the text comes from ContextTextLabel CcoEffect.LocalisedText. Generated list entries are named `Cco<Type><id>`. The test-5 build logs the ancestors and children of the list found by name, plus every "effect"/"Cco*" component under the screen.
- Frontend test 5 (2026-11-23): `campaign_select_new` is found at the first main-menu click, with tab_lord hidden and only the template row; after `button_select_lord` it and `lord_effects_list` are NOT FOUND for the rest of the session, even from the root. The guarded `children()` also returned nothing under `campaign_select_new` despite ChildCount 5. v5 copies Mixu's working pattern: full-path `find_uicomponent`, plain `UIComponent(list:Find(i))`, triggered by FrontendScreenTransition "campaign_select_new" and clicks (100 ms bursts for 3 s), reading each row's own state text. Fallback if v5 fails: override Mixu's `campaign_select_new.twui.xml` so the lord list's ContextList becomes `...SkillEffectList.Filter(Value != 0).Sort(Priority, true)` (CcoEffect exposes `Value`/`EffectKey`). Downsides: the pack must out-prioritise `!b_mixer` and track Mixu's updates.
- Frontend test 6 (2026-11-23): even with Mixu's exact idiom, `campaign_select_new` and `lord_effects_list` can't be found from the moment the lord screen opens. **Frontend scripts can't reach this panel, so stop trying.** Fix shipped: a separate pack, **`!!Druchii_Malekith_MOD_faction_screen.pack`**, holding an edited copy of Mixu's `ui/frontend ui/campaign_select_new.twui.xml`. The one change is that the lord list's ContextList reads `FrontendFactionLeaderRecordContext.SkillEffectList.Filter(EffectKey != "wh_main_effect_building_construction_cost_mod" || Value != 0).Sort(Priority, true)`. The `!!` prefix is there so it loads ahead of `!b_mixer`. The frontend script was removed from Druchii_Malekith_MOD (archived in `_build_scripts\malekith_scripts_retired\`). The Mixu source fingerprint is in `_build_scripts\malekith_ui_mixu_source.txt`: re-make the copy whenever Mixu updates. Use it only together with Mixu's Unlocker. Untested.
- Druchii_Units_MOD v2 (2026-11-23). The user reported that the hidden-passive Bonus vs Infantry looked like armour-piercing rather than the Corsairs' stat, so a weapon-style stat must come from the weapon. Bleakswords now get their own copy of `wh2_main_def_sword` (`druchii_units_def_sword_bleakswords`, bonus_v_infantry 8), and a single overridden land_units row (`wh2_main_def_inf_bleakswords_0`, only `primary_melee_weapon` changed). The builder re-copies that row from vanilla on each build: **rebuild after CA patches.**
- 2026-11-23: the user confirmed in game that the Druchii_Units_MOD v2 Bleakswords show Bonus vs Infantry 8 correctly (own weapon copy + one land_units row override).
- Decision 2026-11-23: Raven Heralds (Dark Riders RoR, `wh2_dlc10_def_cav_raven_heralds_ror_0`) do NOT get Devastating Flanker. The user said no, so don't re-ask.
- **Druchii_Cult-of-Pleasure_MOD.pack** (2026-11-23, v1 untested; Morathi's faction effects mod; source in `<MASTERS>\warhammer_3\Druchii_Cult-of-Pleasure_MOD\`). **Druchii_Morathi_MOD** (v1 2026-11-24, untested; builder `_build_scripts/build_morathi.py`) holds her lord effects (innate skill `wh2_main_skill_innate_def_morathi`, add-only rows): vanilla 3 effects kept, plus `wh2_dlc14_effect_upkeep_reduction_heroes` -50 `general_to_force_own` and `wh_main_effect_province_growth_characters` +20 `character_to_province_own` (sycophants; v2). Her skill tree is left alone on purpose: the user plans a separate Morathi + Sorceress + Supreme Sorceress skills mod. Contents of v1:
  - Campaign Lua `druchii_cult_of_pleasure.lua`, on first tick (IE only): Morathi's army changes from 2 Dreadspears, 2 Witch Elves, 1 Daemonettes, 2 Shades to 2 Devotees, 1 Devotees (Crossbows), Daemonettes, Dark Riders 1 and Dark Riders 2. Her starting Khainite Assassin is killed silently and replaced by `cm:create_agent(faction, "runesmith", "wh3_dlc27_sla_druchii_anointed", x, y, true)` at the nearest valid spot. Log: `druchii_cult_of_pleasure_log.txt`.
  - Frontend Lua: Mixu preview of the same list.
  - Startpos decoding method: CBAB inner, string table entries are u32 len + ascii + u32 index; references are `0x0F` + u32 index. Index map cache `startpos_ascii_idx.pkl` (local, not committed). Morathi's army records sit around offset 3.87M.
- Cult-of-Pleasure v2 (2026-11-23). The user confirmed v1 works (army swap and Assassin→Anointed). v2 adds builder `_build_scripts\build_cult.py`:
  - new faction bundle `druchii_cult_faction_effects` (vanilla Morathi effects copied, plus a "Cult Recruitment changes" line), via the `faction_starting_general_effects` override for `wh2_main_def_morathi`; needs a new campaign;
  - Devotees of Slaanesh added to `wh2_main_def_pleasure_cult_2`/`_3` with `building_units_allowed.faction` = cult_of_pleasure.
  - Facts:
    - no Dark Elf Sorceress of Slaanesh exists, so one would have to be a new hero subtype (attribute `mark_slaanesh` exists);
    - buildings can be removed per faction via a `building_culture_variants` row with `faction` set and `disables` = True (CA does this 99 times, e.g. Avelorn handmaidens);
    - `building_units_allowed.enabled` is False on nearly all vanilla rows, so it is not a usable on/off flag.
- Cult v3 (2026-11-23). **Lesson:** faction-specific `building_units_allowed` rows need `enabled = True`. All 34 of CA's faction rows have it, while all non-faction rows have False; v2 copied False and did nothing in game. The faction line is now just "Cult Recruitment changes" (the user wants no elaboration). New first-tick swap: Quintex (`wh3_main_combi_region_ancient_city_of_quintex`) `wh2_main_def_barracks_1` (Conscription Halls) → `wh2_main_def_pleasure_cult_2` (Den of Indulgence), via `region_slot_instantly_dismantle_building` + `region_slot_instantly_upgrade_building` (CA pattern from `wh3_dlc27_nor_generic.lua`). Untested.
- 2026-11-23: the user confirmed Cult v3 works in game: Devotees recruitable at the Den of Indulgence, the Quintex Conscription Halls → Den of Indulgence swap, and the "Cult Recruitment changes" line. Still pending: the user's decision on a new Sorceress-of-Slaanesh hero (a big job) versus unlocking the Druchii Anointed at tier 2 instead.

## Cult v4 (2026-11-24): Daemonette caps + faction Mark of Slaanesh
- Faction unit caps: effect with bonus value `unit_cap` in `effect_bonus_value_unit_record_junctions` (or unit_set version), value in a faction bundle (faction_to_faction_own_unseen). Cult base 6/6 in druchii_cult_faction_effects.
- Variable caps: DB bundle + `cm:create_new_custom_effect_bundle` + `set_effect_value` (CHD Hellforge pattern). Cult: +1 Daemonettes per (Supreme) Sorceress, +1 Exalted per Supreme; garrison commanders excluded.
- No per-army cap exists in data. Scripted: `add/remove_event_restricted_unit_record_for_faction` toggled on CharacterSelected; queue tracked via RecruitmentItemIssued/CancelledByPlayer + `context:main_unit_record()` (UNVERIFIED that this context method exists, pcall + log warning), UnitTrained decrements. Player only. Tooltip loc key = campaign_localised_strings_string_<key>.
- `mark_slaanesh` attribute is only a label; CA's Mark = mark_slaanesh + immune_to_psychology + strider attributes, with +5% physical res and speed built into unit stats. Faction version: unit_set_unit_attribute effects + physical_mod 5 + mod_land_movement_battle 10 on Morathi-group non-RoR, non-char, non-daemon, non-marked units (29); attributes a unit already has are left out per attribute.
- Cult v5 (2026-11-24): own Halls chain druchii_cult_barracks_1-3 (copy of wh2_main_def_barracks, same instance key); vanilla disabled for Cult via culture variant faction row disables=True; copy disabled generally + enabled for Cult (Gork&Mork idols pattern). Culture-variant loc key = name_<building><culture><subculture><faction>. Script converts vanilla Halls in Cult regions. Province caps (2/1/1 per whole province) via custom bundle; 0 provinces -> event restriction. building_units_allowed faction rows can only ADD. Garrison groups (armed_citizenry) and settlement chain have no faction column -> can't be Cult-only.
- CRASH LESSON (2026-11-24): iterating faction:character_list() (character_subtype_key/has_military_force) in the turn-1 load after cm:kill_character crashed natively 3x (first tick, 1s callback, AND turn-1 FactionTurnStart, which fires during load before Continue). Fix tried: count only from turn 2, only character_subtype(key) on every char. First-tick order: new-campaign callbacks before every-load ones.
- Cult v7 (2026-11-24): Daemonettes cap 5 + owned pleasure_cult tier 2+ (Dens), Exalted 2 + tier 4+ (Halls of Hedonism), counted from region slots at load + Cult FactionTurnStart (bundle druchii_cult_den_daemonette_caps; old sorceress bundle kept in DB as legacy). wh2_main_def_coldones disabled for Cult + script dismantles owned ones. Per-army queue now read via common.get_context_value("CcoCampaignMilitaryForce", cqi, "PendingRecruitmentUnitList.Size" / ".At(i).First.UnitRecordContext.Key") (UNTESTED; event tracking drifted on cancel), fallback = event tracking. UI context property list: ui.pack ui/metadata.json. User wants vague (no numbers) effect descriptions.
- Cult v8 (2026-11-24): faction-select screen lists EVERY effect of the starting bundle (incl. _unseen) -> keep it to vanilla lines + "Cult Recruitment changes" + one Mark line; base caps (5/2) and Mark parts moved to script-applied bundles (druchii_cult_den_daemonette_caps custom values; druchii_cult_mark_of_slaanesh via cm:apply_effect_bundle(...,0) on load). +1 Khainite Assassin per wh2_main_def_murder_2 (Executioner's Hall) via den bundle. Queue UI read via CcoCampaignMilitaryForce cqi returned nil in game; v8 tries 4 paths (force cqi num/str, character MilitaryForceContext). Executioners removed for Cult (user chose option 1): exclusion set druchii_cult_exclusions + event restriction on every load (exclusion table only proven for lords/heroes by CA).
- Cult v9 (2026-11-24): building tooltips show static per-level data (units/effects), so script locks/exclusions don't change them -> Cult copy druchii_cult_murder_1/2 (House of Assassins / Executioner's Hall; tier 2: no Executioners, Assassin cap +2), vanilla murder Cult variant row overridden disables=True, script converts owned ones. Vanilla murder chain has ONLY faction rows (Cult, separatists, ssildra_tor); Temple of Khaine (worship) already disabled for Cult by CA. Queue read works via path 3 (CcoCampaignCharacter general cqi -> MilitaryForceContext.PendingRecruitmentUnitList). build_cult.py now needs loc_en.pkl beside it (copied to _build_scripts).
- Confirmed by user (2026-11-24): Cult building copies (Halls, House of Assassins) work in game. Black Guard at Naggarond's Towers of the Black Guard landmark stays (user OK).
- KEY LESSON: unit_cap bonus values only work on units with main_units campaign_cap >= 0. Units with -1 (most units, incl. Daemonettes, Exalted, Bleakswords, Darkshards, Dreadspears) ignore unit_cap entirely - Cult v4-v10 caps never enforced anything (v10 test: one army queued 8 Daemonettes past "cap 6").
- Cult v11 (2026-11-24, user chose script lock over overriding main_units): section 5 refresh_locks() counts all Cult armies (recruited + queued via UI path 1) and event-restricts a unit card only while its limit is reached: Den/Hall faction cap, 6 Daemonettes+Exalted in the selected army, province levies (whole provinces x 2/1/1). Tooltips druchii_cult_daemonette_cap_full / _army_daemonette_cap / _no_whole_province / _province_cap_full. Cap bundles kept for display only. Untested in game yet; v10 log archived as _test10_caps.
- Cult v12 (2026-11-24): v11 locks worked (army 6, Den cap 6, 0-province locks; log _test11_locks) but user disliked all Daemonette cards locking. v12: Daemonettes/Exalted never locked; 0.2s after RecruitmentItemIssuedByPlayer, enforce_daemonette_caps() cancels the newest queued one past the Den/Hall cap or 6/army by SimulateLClick on units_panel>main_units_panel>units child "QueuedLandUnit*" (card matched by context unit key, else queue position), shows non-persistent cm:show_message_event (loc druchii_cult_cancel_*, picture 703). Only units queued since the last check ("fresh") can be cancelled. Province caps stay locks. UNTESTED: whether SimulateLClick on a queued card cancels.
- Cult v13 (2026-11-24): v12 test confirmed SimulateLClick on a "QueuedLandUnit N" card cancels+refunds (card found by queue position; context unit-key match never hit). But fast clicks could leave 7/6: per-click "fresh" counter got wiped by a follow-up check before the panel showed the click. v13: baseline ("before") taken on CharacterSelected; cancel down to max(limit, before); skipped checks during a cancel retry after 0.3s. v12 log archived as _test12_cancel. v13 untested.
- Cult v13 confirmed by user + log (_test13_cancel): every 7th cancelled, settles at 6/6. The transient show_message_event message does not show in game (no error); user OK without it. Mark of Slaanesh: 28 units now, NO_MARK set in build_cult.py excludes Doomfire Warlocks (+ Khainite Assassin backstop), RoR by is_renown + "_ror" key.
- Cult (2026-11-24): DROPPED_EFFECTS in build_cult.py section 1 removes vanilla -25% Sorcery construction from druchii_cult_faction_effects (campaign + faction screen). Allied (allegiance) recruits: Mark set only lists the Cult roster (Morathi military group), so non-Druchii allied units never get it; Druchii units from allied Dark Elf factions share unit keys and can't be told apart - left as is.
- Cult rites (2026-11-24, build_cult.py section 10, untested): rites come from campaign groups (campaign_group_rituals + campaign_group_members keyed on id + member_criteria_factions). Cult moved from shared wh2_main_ritual_def (with Naggarond) to new group druchii_cult_rites by overriding member row wh2_main_ritual_def_cult_of_pleasure. Mathlann -> druchii_cult_ritual_slaanesh "Sacrifice to Slaanesh": empty payload, 600 def_slaves_rites, blank description, placeholder icon ui/flags/wh3_main_sla_seducers_of_slaanesh/mon_256.png (rite pics are 320x320 ui/skins/warhammer2/rites_*.png; none for Slaanesh).
- Cult start alliance with N'Kari (wh3_main_sla_seducers_of_slaanesh): first_tick_new force_make_peace + force_alliance(..., true). Untested.
- Cult N'Kari pact v2 (2026-11-24, build_cult.py section 12 + Lua section 9, untested): permanent relations +75 both ways (bundle druchii_cult_pact_nkari on Cult with vanilla wh3_main_ie_faction_political_diplomacy_mod_nkari; bundle druchii_cult_pact_nkari_seducers on N'Kari with new druchii_cult_effect_diplomacy_mod_cult_of_pleasure via effect_bonus_value_faction_junctions diplomatic_mod). Allegiance is PER ALLY (favour points; read via cm:war_coordination():get_faction_favour_points_toward_faction); no setter - granted via incident druchii_cult_incident_pact_nkari with cm:create_payload():favour_points(nkari_faction, 66), launched 1s after first tick. apply_dilemma_diplomatic_bonus(a,b,6) = ~+30, decays. Extra Khainite Assassin (agent type spy) spawned near wh3_main_combi_region_white_tower_of_hoeth via find_valid_spawn_location_for_character_from_settlement.
- Cult Encamp (2026-11-24, build_cult.py section 13 + Lua section 10, untested): allied recruitment in a stance is engine-fixed per stance type (garrisoned/Encamp), not data; Channelling cannot get it. Cult lords get Encamp via character bundle druchii_cult_lord_encamp (new effect druchii_cult_effect_enable_encamp, bonus available on SET_CAMP, scope general_to_force_own, Harkon pattern) applied by script with cm:apply_effect_bundle_to_character to Morathi + subtypes containing supreme_sorceress: Morathi in first_tick_new BEFORE replace_assassin kill (crash lesson), CharacterRecruited, FactionTurnStart turn>=2. Generic Encamp effects (wh_main_bundle_stance_army_fortification). Unknown: whether engine lets Dark Elves allied-recruit while encamped.
- CRASH LESSON 2 (2026-11-24, log _test16_encamp_crash): cm:apply_effect_bundle_to_character(Morathi) in first_tick_new followed by replace_assassin (reads character_list/positions, kill_character, create_agent) in the same tick crashed natively. Do not change characters before other character work in the turn-1 tick. Fix: Morathi gets Encamp from her innate skill wh2_main_skill_innate_def_morathi (new junction row, DB); script handles only supreme_sorceress subtypes (CharacterRecruited + turn>=2).
- CRASH 3 (2026-11-24, log _test17_crash): skill-row version ALSO crashed in replace_assassin (before its log line). Shared by both crashes vs working test15: Encamp available to Morathi on turn 1, and a CharacterRecruited listener (likely fired by create_agent of the Anointed). v4: both removed; Morathi + Supreme Sorceresses get bundle druchii_cult_lord_encamp only at Cult FactionTurnStart turn>=2; step logs added inside replace_assassin. Untested. If v4 loads, root cause still unknown (listener vs Encamp) - turn 2 will tell.
- ENCAMP VERDICT (2026-11-24, log _test18_encamp_turn2_crash): making Encamp (SET_CAMP) available to a Dark Elf army crashes the game natively, however given (script bundle turn 1, innate skill, bundle at turn 2 start). User: revert all Encamp, allied recruitment only in settlements as default. REVERTED: builder section 13 + Lua section 10 removed, no SET_CAMP/encamp rows left. Test18 confirmed turn 1 works: Anointed swap, Quintex swap, alliance, pact bundles, Saphery Assassin at 289,556, Allegiance incident sent (in-game effect of +66 / ~120 relations not yet confirmed by user).
- Cult allied Expendable (2026-11-24, build_cult.py section 13 + load step allied_expendable, untested): no engine filter for allied-recruited units exists; CA (Kislev Ice Court) targets all units outside the own roster. Unit set druchii_cult_allied_units = dlc14_all_units_excluding_characters minus 66 Morathi-group units, attribute expendable, bundle druchii_cult_allied_expendable (Borrowed Blades) applied on load. N'Kari Daemonettes / DEF allies units share roster keys -> not covered. Note: a test run reported 2026-11-24 15:15 produced no new log (game had not run with the 15:12 pack).
- CRASH 4 (2026-11-24, log _test19_expendable_crash): v1 Expendable (class-based set dlc14_all_units_excluding_characters copy + 68 record excludes) -> crash after loading into turn 1 (last log line: Allegiance incident sent; same turn-1 sequence worked in test18). CA uses class sets with expendable too, so cause not proven. v2: explicit record list = allied_recruitment_unit_permissions (765) minus Cult roster and lords/heroes = 732 units. Untested; if it still crashes, suspect the bundle/attribute itself or the incident.
- 2026-11-24: Saphery starting hero changed from Khainite Assassin to Sorceress (Lore of Dark Magic), agent type wizard, subtype wh2_main_def_sorceress_dark (spawn_saphery_hero, same spawn logic near wh3_main_combi_region_white_tower_of_hoeth). Untested.
- Test20 (2026-11-24, log _test20_turn7_ok): Expendable v2 (explicit 732-unit list) loads fine, played to turn 7 with no errors; pact, Allegiance incident, Saphery Sorceress all logged OK.
- Pacts v3 (2026-11-24, untested): Cult of Excess (wh2_main_def_cult_of_excess, Dark Elves) starts as Cult vassal via force_make_peace + force_make_vassal(cult, excess); relations +75 both ways (bundles druchii_cult_pact_excess / _excess_vassal, new effect druchii_cult_effect_diplomacy_mod_cult_of_excess). Allegiance +66 both ways for N'Kari and Excess: incident druchii_cult_incident_pact_nkari to Cult (favour_points nkari + excess), incident druchii_cult_incident_pact_ally to N'Kari and to Excess (favour_points cult) - unknown whether incidents to AI factions apply payloads. STARTING_HEROES list: Sorceress dark near White Tower of Hoeth, Khainite Assassin near wh3_main_combi_region_ghrond.
- CRASH 5 (2026-11-24, log _test21_hero_panel_crash): all turn-1 steps fine (vassal, heroes, 3 Allegiance incidents); crash later when user moved the Ghrond Assassin and the Anointed panel popped up; last log lines = refresh_locks with no army selected (reads every army queue via UI context on CharacterSelected/SettlementSelected). v4 fix: no check for non-army/settlement selections; army-select and units_recruitment panel checks deferred 0.1s via cm:callback + pcall. Also added: force_make_trade_agreement with N'Kari and Excess; Excess faction leader (Arathar, generic Dreadlord) +2 Bleakswords +1 Darkshards +2 Dark Riders 2 (cap 20). Untested.
- 2026-11-24: user confirmed pacts v4 build works (vassal, trade, Arathar, heroes). Added (untested): section 14 Frenzy->Pleasure Through Pain (wh3_dlc27_unit_passive_pleasure_through_pain) for Witch Elves 0 + Death Hag 0/1 via unit_set_unit_ability_junctions + effect_bonus_value_unit_set_unit_ability_junctions disable/enable, bundle druchii_cult_pleasure_through_pain (load step); Singing Doom RoR keeps Frenzy; no DEF tech touches Frenzy. Section 15: Cult how-they-play popup loc override event_feed_strings_text_wh2_scripted_event_how_they_play_cult_of_pleasure_secondary_detail without the Black Ark paragraph (built from loc_vanilla). Open: suggestions for helping N'Kari survive.
- 2026-11-24 (untested): Mark of Slaanesh now also on all 28 Dark Elf hero units (_def_cha_, caste hero; Assassin exclusion reversed by user "all heroes in Cult of Pleasure"), 56 units total. Section 16: Cult faction_agent_permitted_subtypes rows (general, wh2_main_def_dreadlord / _fem) overridden mod_disabled=True. Lua: reinforce_faction_leader() shared by Arathar and N'Kari (+2 wh3_main_sla_inf_daemonette_0, +2 wh3_main_sla_inf_marauders_0 = Devoted Marauders); N'Kari +1000 gold per his FactionTurnStart via cm:treasury_mod (no faction-level flat income effect exists; gdp_other is region-scoped).
- 2026-11-24 (untested): section 17 Cult-only Death Hag skill tree druchii_cult_skill_node_set_def_death_hag (character_skill_node_sets faction_key=Cult, CA DLC27 affinity-set pattern) = vanilla 47 nodes minus mount node wh2_main_skill_node_def_death_hag_mount_1 (Cauldron of Blood; user called it Shrine of Khaine). Faction-specific skill trees: copy set with faction_key, items via character_skill_node_set_items.
- STALL (2026-11-24, turn 8 end-turn, faction 41/241; log copy _test23_stall_t8): no errors in any log; Cult log ends in player turn; last write overall = Naggarond mod PAID tribute at Naggarond turn start 17:33:10. Added TRACE_TURNS diagnostic in Cult script: every FactionTurnStart -> druchii_cult_turn_trace.txt (time, turn, #index, faction); N'Kari income now logged. Set TRACE_TURNS=false once the stalling faction is found.
- Rite v2 (2026-11-24, untested): Sacrifice to Slaanesh costs 666; payload ritual_payload_effect_bundles druchii_cult_rite_slaanesh_bundle 6 turns: upkeep_mod -30 (set druchii_cult_rite_upkeep_units = Witch Elves, Devotees x2, Daemonettes x2 + 732 allied), melee_attack_mod +6, mod_land_movement_battle +6%, range_mod +30%, forced_spell_mastery_mod +30% (set all_units, scope faction_to_force_own), plus text-only lines. Lua section 12 while bundle active: treasury_mod +1000 at Cult turn start, apply_dilemma_diplomatic_bonus level 1 both ways with sla-subculture factions + Sigvald/Azazel each turn, force bundle druchii_cult_rite_slaanesh_channelling (+30 Winds) for armies in CHANNELING (ForceAdoptsStance + turn start + RitualCompletedEvent), permanent druchii_cult_rite_slaanesh_allied_cap (+6 wh3_main_effect_recruitment_cap_allied_units) once. Mark: Black Dragon, Kharibdyss, War Hydra, Feral Manticore excluded (52 units). Unit cards/building browser show base unit data only - effect-granted Mark/PTP appear on units in armies/battle.
- Rite v3 (2026-11-24, untested): removed range, spell intensity and +1000 gold. Added: Slaanesh corruption from characters +2 (wh3_main_effect_corruption_slaanesh_characters_no_tr, faction_to_character_own; +1 base = +3); relations also with High Elf subculture; allied cap = custom bundle 3 x saved druchii_cult_rites_performed (counted on RitualCompletedEvent for druchii_cult_ritual_slaanesh); followers: 10%/lord/turn (turn>=2) force_add_ancillary of 7 DEF pleasure followers (no follower-chance effect exists in data). Cult Channelling stance: +15 wh_main_effect_character_mod_ancillary_drop (magic item drop chance from battle, force_to_general_own), always.
- CRASH 6 (2026-11-24, logs _test24_rite_turn2_crash + trace_test24): rite performed OK (allied cap +3, Channelling bonus army 45 logged); crash at Cult turn-2 start before rite_turn_start log. Suspect: apply_dilemma_diplomatic_bonus over ALL world factions with sla/hef subculture incl. placeholder factions (*_confederation_owner, *_vassal_owner, invasion, hidden wh3_main_sla_slaanesh). Fix v4: only faction:factions_met() alive + has_faction_leader, skip owner/invasion/_qb/rebels; rite turn step deferred 0.5s via cm:callback; per-step logs (rite step: channelling/allied cap/relations/followers). Speed +6% removed and rite texts shortened (Perform Rite button now works). Untested.
- Rite v5 (2026-11-24, untested): relations levels via RITE_RELATIONS_LEVEL by subculture: 2 (~+10) Slaanesh + Sigvald/Azazel, 1 (~+5) DEF, HEF, WoC, Daemons (dae), Khorne, Nurgle, Tzeentch, Norsca (wh_dlc08_sc_nor_norsca, added on request); met factions only. Rite Channelling force bundle now +15 (stance 15 -> 30). Allied cap effect switched to wh3_main_effect_allied_recruitment_unit_cap (bonus allied_recruitment_unit_cap_mod = the army allied x/y cap; wh3_main_effect_recruitment_cap_allied_units is a recruitment-source unit_max_mod and did not change the army cap); re-applied on every load (run_step rite_allied_cap). Rite description "Slaves for the Dark Prince."
- CRASH 7 (2026-11-24, logs _test25_relations_crash): crash at Cult turn-2 start in rite step relations even with met-factions filter -> cm:apply_dilemma_diplomatic_bonus from a FactionTurnStart callback crashes (Cult has N'Kari ally + Excess vassal). AVOID it. Rite v6: relations are data in the rite bundle: druchii_cult_rite_diplomacy_slaanesh +10 (subculture sla + factions Sigvald/Azazel) and druchii_cult_rite_diplomacy_others +5 (subcultures def, hef, chs, dae, kho, nur, tze, nor), diplomatic_mod via effect_bonus_value_subculture/faction_junctions, scope faction_to_faction_own (Mannfred vlad pattern). Flat during the 6 turns, not cumulative. Channelling+followers merged into one text line. Lua rite_relations kept but unused.
- 2026-11-24 (untested): section 19 Dreadspears (wh2_main_def_inf_dreadspears_0) get Guardian (wh2_dlc09_unit_passive_guardian) via unit-set ability enable, bundle druchii_cult_guardian ("Shieldwall of the Cult") applied on load (run_step guardian), not on faction screen.
- 2026-11-24: Guardian = wh2_dlc09_unit_passive_guardian (same as Master): +15% physical resistance aura, 35 m, allies (not self). Rite now: upkeep -50% (was -30%, changed 2026-11-24), corruption +2, Channelling text, relations +10/+5; melee +6 removed; description "The Cult organises massive gatherings to please the Dark Prince through sacrifice and debauchery." Test26 log: Channelling bonus applied turn 2 on stance entry, follower (Kettle Drummer) to Morathi turn 3, no crash. Added diagnostic army report each Cult turn (stance, rite bundle, Winds via force:pooled_resource_manager():resource("wh3_main_winds_of_magic"), force:upkeep()).
- Rite v7 + Sacrifice (2026-11-24, untested): rite no longer touches Channelling; on RitualCompletedEvent: +3 allied cap AND gift = random item Morathi/faction leader lacks from RITE_GIFTS (Slaanesh's Blade, Jug of Dreamwine legendary; Armour of Eternal Servitude, Armour of Living Death, Black Dragon Egg, Cloak of Twilight, Blade of Ruin, Chillblade, Trickster's Helm, Talisman of Preservation rare). Sacrifice Slaves: dilemma druchii_cult_dilemma_channelling_sacrifice (Naggarond Decrees footprint; FIRST payload FACTION_POOLED_RESOURCE_TRANSACTION def_slaves factor rites -36 + TEXT_DISPLAY via campaign_payload_ui_details dummy), triggered 0.3s after ForceAdoptsStance into CHANNELING (human, >=36 slaves, not boosted); choice 0 -> force bundle druchii_cult_rite_slaanesh_channelling (+15 Winds) saved {cqi=turn}, removed at next Cult turn start (0.5s callback, after Winds income) or on leaving stance. Load step sacrifice_cleanup removes untracked old bundles. Section 12 rewritten cleanly (dead relations code removed).
- 2026-11-24: TEST_MODE, the +1000 test slaves and the test rite unlock REMOVED from the Cult script (House of Pleasure requirement active again). Test28: rite performed (cap +3, gift Cloak of Twilight), Sacrifice Slaves offered+applied, Ghrond improved per user (diplomatic_attitude_towards still logged -10, so that API seems to ignore effect bonuses), no turn-7 stall after the Naggarond AI-decree fix. Dreadspears leak: vanilla wh2_main_def_settlement_major_1-5/minor_1-3 allow Dreadspears (the only unit they allow); fix = HALLS_REQUIRED lock in refresh_locks: Dreadspears locked (tooltip druchii_cult_requires_halls_of_ravaging) unless the selected army's province has druchii_cult_barracks_3. Checked: Sisters only barracks_3, Black Guard only coldones (disabled) + Naggarond landmark, Witch Elves pleasure_cult 3+ / worship (CA-disabled), Bleakswords/Darkshards only barracks.
- 2026-11-24 (untested): user confirmed rite adjacent-province corruption and Devotees in settlement garrisons work. Section 23: Cult-only Sorceress recruitment on wh2_main_def_settlement_major_2-5 via building_effects_junction rows with context_requirement IsFactionMorathi (CA expression Owner.RecordKeyIsOneOf(cult)); tiers 2-3 = Abode (wh2_main_effect_agent_enable_recruitment_wizard_def + cap_increase_def_sorceress), 4-5 = Tower (+ recruitment_xp +4). User chose: all lores kept, major settlements only. LESSON: building_effect_context_expressions has per-faction conditions (IsFactionMorathi = Cult) -> Cult-only building effects without chain copies. Dreadspears from settlement still via script HALLS_REQUIRED lock (vanilla row cannot be removed per faction; building_units_allowed has no context column).
- 2026-11-24 (untested): section 23 REDONE on user request: settlement Sorceress recruitment unlock removed; only +1 Sorceress capacity (wh2_main_effect_agent_cap_increase_def_sorceress, faction_to_faction_own_unseen) on wh2_main_def_settlement_major_2-5 with IsFactionMorathi. Morathi skill wh2_main_skill_def_morathi_first_sorceress (The First Sorceress) unlocks Sorceress recruitment in all own provinces + cap +1 + rank +2.
- 2026-11-24 (untested): Ghrond (wh2_main_def_ghrond) relations towards the Cult ~60: first_tick_new court_ghrond() reads ghrond:diplomatic_attitude_towards(cult) and applies custom bundle druchii_cult_ghrond_courtship (effect druchii_cult_effect_diplomacy_mod_cult_of_pleasure) = 60 - start (fallback +40), on Ghrond only; turns 2-3 log both attitudes. If Ghrond side does not move attitude, add the Cult side too.
- Cult stance (2026-11-24, build_cult.py section 11, untested): own Channelling via campaign_stance_effects_junctions faction row (faction-only rows like Valkia/Masque) -> bundle druchii_cult_bundle_stance_channelling = vanilla DEF channelling effects + wh2_main_effect_stance_line_of_sight_mod 66 (force_to_general_own, Astromancy pattern, applies subsequent turn). All Cult armies. Stance types are engine-fixed (23); unlocks per lord via effect_bonus_value_stance_junctions available (e.g. Harkon innate). User plans paid extras later, probably via the Sacrifice to Slaanesh rite.
- Dark Riders (Repeater Crossbows) FWM finding (not implemented): rider battle entity wh2_main_cavarly_rider_170_blood has fire_arc_close 170 (Reavers 360; shared with Raven Heralds RoR); animation hu1d_elf_hr1_warhorse_sword_crossbow is used by no FWM unit (CA crossbow FWM = Dreadlords, own anims, arc 60); reload 14s vs 11s.
- 2026-11-24: mounted_fire_move REMOVED from Dark Riders 2 in build_units.py (user: did not work as intended); Druchii_Units_MOD rebuilt+installed. User declined the 360-degree arc fix. Alternatives offered: snipe, stalk, strider, devastating_flanker (none chosen yet).
- 2026-11-24: Druchii_Units_MOD: Dark Riders 2 get +50% acceleration (7->10.5), deceleration (8->12), turn speed (120->180) via own battle entity druchii_units_def_cavalry_fast_170_blood_agile + mount druchii_units_def_mnt_dark_steed_agile + overridden land_units row (re-copied from vanilla each build; 2nd override after Bleakswords). All factions. Untested.

## 2026-11-25
- Repo `TWW3` created; all Dark Elf mods, packs and builders mirrored into `Faction_Dark_Elves/`.
  `twpack.py` also looks for `pylib/` and `schemas/` in the repo's `tools/` (set up by
  `tools/setup.sh`) and honours `TWW3_DATA` / `TWPACK_SCHEMA`. New `make_loc_cache.py` rebuilds
  `loc_en.pkl` from `local_en.pack` (266,709 entries, identical to the previous cache).
- `!!Druchii_Malekith_MOD_faction_screen` (folder + pack) removed from the repo on the author's
  request: it contains an edited copy of Mixu's `campaign_select_new.twui.xml`. It stays in
  `<MASTERS>/warhammer_3/` and in the game's data folder; `.sync` no longer mirrors `!!` packs and
  `.gitignore` lists it. It is still in the first commit's history (8026a4e).
- Cult v14 (2026-11-25, untested; the author calls the Cult "COP"): (1) Sacrifice to Slaanesh
  icon='' (N'Kari's flag was drawn behind the rite effects). (2) Dread Manse vanilla again:
  section 7 + Lua coldones dismantle removed. (3) Section 25: Cult copy
  `druchii_cult_defence_major_1-3` of the Slave Gate chain (outpost method, same building
  instance, bmd tower layers copied); garrison Shades -> Devotees of Slaanesh, Shades (Additional
  Hand Weapons) -> Devotees (Repeater Crossbows); Lua converts vanilla Slave Gates. (4) All Death
  Hag changes undone (Mark, Pleasure Through Pain, mount-less tree); section 17: the Cult's Death
  Hag permitted-subtype row mod_disabled, Cultist `wh3_main_sla_cultist` (dignitary, like the Hag)
  permitted; Pleasure Cult tiers 2-5 give Cultist cap +1 + per-province recruitment, rank +2
  (tier 3) / +4 (tiers 4-5). (5) Section 24: Cult diktat group `druchii_cult_slave_diktats` (the
  Cult's member row of `wh3_main_feature_dark_elves_not_lokhir` repointed; the UI lists diktats by
  category SLAVE_RITUAL, the block effect works by category): all last 6 turns at vanilla cost;
  the Open Markets copy has no 1500 transaction, Lua section 14 pays +600 on RitualCompletedEvent
  and at the next 5 Cult turn starts (saved string). (6)+(7) Section 2b: Seekers of Slaanesh at
  Pleasure Cult 3-5, Spawn of Slaanesh at Sorcery 1-2 (Sorceress' Abode / Tower), faction rows;
  Seekers, Spawn and the Cultist added to military group `wh3_main_def_morathi` (so not
  Expendable) and to the rite upkeep set.
- Cult v15 (2026-11-25, untested): section 25 is now `cult_chain_copy()` (Slave Gate output
  unchanged) + 25b Beastmasters copy `druchii_cult_beasts_1-3`: Harpies ->
  `wh3_main_sla_inf_chaos_furies_0` (all tiers), Black Dragon -> `wh3_dlc27_sla_mon_preyton`
  (tier 3); names "Furies' Roost" / Beastmaster's Stables / "Preyton's Pen" with own short texts;
  Lua converts vanilla Beastmaster buildings and re-creates CA's Beastmaster follower trigger for
  the copy (CA's check uses chain key `wh2_main_def_beasts`). Furies + Preyton in the roster and
  rite upkeep set. Section 26: 20 Slaanesh ancillaries (6 dropped items + 14 followers) repointed
  to copied faction sets `druchii_cult_anc_set_exclusive_slaanesh` / `_multi_daemons_slaanesh`
  (same members + the Cult); CA's follower triggers are global and gated by faction set. Left out:
  subtype/quest items, mounts, Dominatrix/Enticer/Great Tempter (Seduce/Disciple mechanics), Banner
  of Depravity, multi-god sets.
- LESSON (2026-11-25): the `building_effects_junction` key is building + effect +
  context_requirement, so a vanilla effect row can't be gated per faction by an override (it adds
  a row). The Death Hag building cap/rank rows stay (unseen scopes, inert since the Hag is
  disabled for the Cult); removing them needs a Cult copy of the Pleasure Cult chain (not done).
  No data effect adds to faction base income, so Open Markets' +600 is scripted.
- CRASH 8 (2026-11-25, log `_test29_v15_turn1_crash`): v15 new campaign crashed on turn 1 before
  any click; script log complete; abort 0xc0000409/7. Cause: the new CharacterTurnStart listener
  (Beastmaster follower) called `character:faction()` during the turn-1 load, after the first-tick
  `kill_character`. Fix v15b: turn check first (turn < 2 or turn % 5 ~= 0 -> false), character
  reads inside pcall. Confirmed by the author: loads past turn 1. LESSON: any Character* listener
  must bail out on turn 1 before touching `context:character()`.
- Cult v16 (2026-11-25): section 25c Cult-only copy `druchii_cult_coldones_1-2` of the Dread Manse
  chain (`cult_chain_copy()` gained `units={level: [...]}` and `effect_swap`). Control +3/+5 ->
  `wh3_main_effect_corruption_slaanesh_buildings` (region_to_region_own) +3/+5. Tier 4 Dread Manse:
  Cold One Knights + Chaos Warriors of Slaanesh (hand weapon & shield); tier 5 "Palace of Pleasure":
  same + Pleasureseekers + Chaos Knights of Slaanesh. Chariots, Dread Knights, Black Guard dropped for
  the Cult. Lua converts vanilla Dread Manses.
- Cult v17: levy caps replace the whole-province rule: 1 Bleaksword per settlement, 1 Darkshards per
  tier 2+, 1 Dreadspears per tier 3+ (tier = trailing digit of the main settlement building).
  Recounted on load, Cult turn start, settlement change and settlement upgrade (BuildingCompleted,
  turn >= 2). Dreadspears still need Halls of Ravaging in the army's province.
- Cult v18-v19: flat 6 allied units per army (bundle `druchii_cult_allied_host`, +2); the rite's +3
  per rite removed (old bundle removed from saves). Rite upkeep -50% now only Devotees of Slaanesh
  (both) and every non-character unit with the `daemonic` attribute.
- Cult v20: Regiments of Renown (section 27): removed for the Cult via
  `units_to_exclusive_faction_permissions` override (allowed=False): Hellebronai, Singing Doom,
  Bolt-fiends, Crows of Khaine, Ebon Claw, Blades of the Blood Queen. Added: Scourge of Arden
  (Preyton) and Bringers of Beguilement (Exalted Daemonettes) via a Cult row in the Dark Elf RoR pool.
  RoR stay out of all mod caps.
- Cult v21-v22: levies auto-cancel and refund like Daemonettes (no card locks); the Dreadspears card
  is hidden where they can't be raised (the vanilla settlement building offers them). BLACK SCREEN
  (tests 30-32): the turn-1 intro went black after the "events" panel; cause = the hero-label
  listeners of Lua section 15 (PanelOpened/PanelClosed/ComponentLClickUp rewriting "Death Hag");
  switched off (`RELABEL_ENABLED = false`), confirmed by test 33. The v21 portrait attempt (section
  28, portrait file with one underscore) removed; the Cultist moved to the characters pack.
- NEW Druchii_Cult-Characters_MOD (2026-11-25/26, builder `build_cult_characters.py`): Cult-only
  copies of vanilla characters via `copy_character()` (every row naming the character's keys, keys
  renamed only in key/reference columns, defining tables only by their own key, Cult permissions,
  Cult military group, portrait entries in `portrait_settings__druchii_cult_characters.bin`, orphan
  assert, joins the Cult pack's unit sets). Sorceress (Slaanesh) hero and Supreme Sorceress
  (Slaanesh) lord: Lore of Dark Magic row swapped for Lore of Slaanesh in CA's order, spell group
  `wh3_main_lore_slaanesh`, UI groups `wh3_main_wizard_slaanesh` / `wh3_lord_wizard_slaanesh`, lord
  `magic_lore = wh3_main_lore_slaanesh` (lore tab). Cultist of Slaanesh: own subtype with female art
  sets (Dark Elf dignitary heroes are generated female); the vanilla Cultist permission is disabled
  for the Cult (this pack loads first). Dark Elf hero tab 610 renamed "Priestess" via
  `text/db/!!druchii_cult_characters_overrides.loc`.
- START-UP CRASHES (characters pack v2-v4): renamed group keys without group rows (v2/v3), then
  new rows in `main_unit_ownership_content_pack_junctions` (found by a cumulative table ladder, test
  2e). v5 loads; v9 confirmed by the author (lore tab, Priestess tab).
- Characters pack v6-v10 (2026-11-26): v7 "Priestess" rename failed (vanilla-key loc override in a
  file sorting after `agent_culture_details__.loc`), v8 moved it to `!!druchii_cult_characters_overrides.loc`
  (confirmed). Lore tab: v6 (UI group) and v8 (spell group) had no effect; v9 sets
  `agent_subtypes.magic_lore = wh3_main_lore_slaanesh` for the Supreme Sorceress (confirmed). Spells,
  Cultist portraits confirmed by the author. v10: building browser showed "placeholder" (Cultist) and
  "?" (Sorceress) -> `units_custom_battle_permissions` rows (general_portrait) for the 12 new units,
  faction = the Cult. v6 also stopped copying the vanilla Warshrine Cultist unit (OWN_KEY rule).
- Cult v23-v24 (2026-11-26): Regiments of Renown: v20's allowed=False rows and v23's pool move did
  nothing in a new campaign (the faction's pool comes from the campaign's starting state). v24 reverts
  v23; Lua section 16 sets the pool by script once per campaign (adds Scourge of Arden + Bringers of
  Beguilement, zeroes the six removed ones) and event-locks the six on every load; logs the pool.
  Allies: N'Kari +1000 -> +600 gold per turn, Cult of Excess +600 too; Arathar's extra units now 3
  Darkshards (Shields) + 2 Reaper Bolt Throwers. The how-they-play popup override works (the loc file
  sorts before `event_feed_strings__.loc`).
- Cult v25 (2026-11-26):
  - N'Kari's extra starting units and +600 gold per turn removed (for a later N'Kari faction mod);
    the alliance, relations bundles, trade agreement and Allegiance stay.
  - Cult of Excess veterans on a new campaign: each unit in its armies gets a random rank 1-4
    (`cm:add_experience_to_unit(unit, delta)`), lords and heroes level 6
    (`cm:add_agent_experience(char, levels, true)`).
  - Builder section 29: Summoned Daemon Prince of Slaanesh
    (`druchii_cult_mon_daemon_prince_slaanesh_summoned`), a non-character copy of the custom-battle lord
    unit `wh3_dlc20_chs_cha_daemon_prince_msla` (caste monster, class inf_mel like the Preyton, look 3,
    the lord's 60x130 card picture copied to `ui/units/icons`). Pleasure Cult tier 5, Cult only.
  - Lua caps: Seekers of Slaanesh 3 +1 per House of Pleasure (tier 3+), the Daemon Prince 1 per tier 5;
    Seekers count in the 6 daemon units per army. Both caps are listed in the Temples of Excess bundle.
  - The start-of-game "Dark Prince's Pact" popup is hidden (incident messages off for 2 seconds while
    the Allegiance incidents are sent); the Allegiance still applies.
  - CRASH (v24, new campaign, before Continue): Lua section 16 read the faction's mercenary pool for
    its log (`faction:mercenary_pool()`), an engine crash. CA only reads pools through a province.
    The read was removed; a line is logged before each pool call. v25 confirmed by the author: loads,
    RoR list is the agreed one.
- Cult v26 (2026-11-26): RoR batch 2 (own saved flag `druchii_cult_ror_pool_v2`, so existing
  campaigns get it): Pleasure Guard, The Princes of Perfection, Riders of the Mighty Serpent, Eternal
  Entourage. Daemon Prince: + Obsessive Adoration, Feasting on Fear, bound Okkam's Mindrazor (the
  Lahmian Handmaidens' version) and The Enfeebling Foe (the Keeper of Secrets RoR's version), 2 uses
  each; cost 2000 / upkeep 500 (a Keeper of Secrets'). Blissful Rapture is a lord skill, never on the unit.
- Cult v27 / Morathi v3 (2026-11-26): Morathi's +20 growth removed; her sorcery grows with Slaanesh
  corruption (builder section 30, Lua section 17): a character bundle with spell targeting range, spell
  intensity and barrier, each +(half the region's corruption)%, refreshed on load, turn start, after she
  moves and at PendingBattle (+ `cm:update_pending_battle()`, CA's pattern). Own range effect, because
  CA's "all spells" one misses `wh2_main_lore_morathi`. Faction mechanics list rewritten (no Black Arks).
- Morathi v4-v12 (2026-11-26): skill-tree overrides by node key (vanilla rows can't be deleted, so
  changed skills are Morathi-only copies): Doombolt (own starting-spell dummy; the vanilla one is
  shared with Drycha), Hysterical Frenzy (both added to her spell group), Blessed by Evil, A Thousand &
  One Dark Blessings (barrier; her unit 666 barrier), Student of the Dark Tower (top line: no character
  has a real 7th line), Gates of Slaanesh, A Dark Dalliance daemons only (own effects; the Summoned
  Daemon Prince left out to avoid a cross-pack reference), Intoxicating Allure (own copy of N'Kari's
  Harvester of Souls: upgraded rows, base phase 0.4%). Cult red line via `cult_army_skills.py`.
- Characters v11-v16 (2026-11-26): faction node sets (faction_key = the Cult, CA's method as for
  Avelorn's Handmaidens) for every vanilla Sorceress / Supreme Sorceress lore and the High Beastmaster.
  Mount removals, Gate of Slaanesh (one-level copy for heroes), Student moved to the top line,
  Soporific Musk and Veil of Excess for Supreme Sorceresses, red line swapped in every Cult lord tree.
  Cultist: Mistress of Debauchery (growth), Maintain Slave Stock (slaves; "..._unseen" effect scopes are
  hidden in tooltips, so a display-only line shows the number), own agent-action dummy without
  Establish Cult, Dechala's node dropped. The warshrine mount is CA's unit, left as is.
- Cult v28-v29 (2026-11-26): Kharibdyss out of the Cult roster (`cult_chain_copy` unit_swap None,
  exclusion set, script lock). Morathi's Will line of sight (builder section 31, Lua section 18): +6%
  campaign line of sight per Morathi's Will unit, up to +100%, on generals with the skill.
- Cult red line (`_build_scripts/cult_army_skills.py`, 2026-11-26): Line Breaker, Sheafmaster, Lash
  Master, Raid Leader (+ Riders of the Mighty Serpent), Champion of Excess (was Knight Lord),
  Daemonologist (was Slaughterlord; all daemons), Bound in Rapture, Morathi's Will (Snipe, range),
  Chosen of Excess (Fiendish Musk), Rapture of Blades. Own effects and unit sets, rows written into
  both the Morathi and the characters pack.
- CRASH 9 (2026-11-27, logs `_test35_v29_turn1_crash`, `_test36_turn1_crash`): new campaign crashed on
  turn 1 around the "Military Alliance negotiated" popup, the Cult log complete. Every dump had the
  same address (Warhammer3.exe+0x1cba448) as CRASH 8 and the 2026-11-26 21:07 skill-screen crash:
  character work during turn 1, after the first tick killed the starting Assassin. The new v27/v29 code
  did that: CharacterFinishedMoving listeners reading context:character(), and the Morathi's sorcery /
  Morathi's Will load steps and turn-1 FactionTurnStart listeners (bundle on Morathi, every general's
  skills). Fix (v29b, confirmed by the author): `character_from(context)` returns nil on turn 1 (and
  reads in pcall); the sorcery and line-of-sight steps run from turn 2; a turn-1 battle still gets
  Morathi's bonus from the PendingBattle check. Tip: compare minidump exception offsets to match a
  crash with a known cause.
- 2026-11-27 (Cult v30-v33, Morathi v13-v14, characters v17-v18):
  - Supreme Sorceresses' musk skill renamed Dark Radiance; Morathi's aura renamed Temptress Supreme.
  - Morathi starts with Hekarti's Blessing and The First Sorceress: one point on creation on both nodes,
    Hekarti's Blessing (her version) unlocks at rank 1; the Cult script grants any she lacks at the turn-2
    start (`cm:add_skill(character, key, true, true)`, CA's call).
  - Mark of Slaanesh list: Sorceresses only Dark Magic (+ the Slaanesh copy through the characters pack);
    lords added: Supreme Sorceress Dark Magic (+ Slaanesh copy) and the High Beastmaster.
  - Feral Manticore out of the Cult roster, like the Kharibdyss.
  - Offer to the Dark Prince (builder section 32, Lua section 19): the Cult's Raze. v31 gave the Cult its
    own option with a higher member priority (Rakarth's method); it did NOT replace the Dark Elf Raze. CA's
    working method (Aislinn) is to keep the faction out of the default group, so v32 points the Dark Elf
    Raze row (id 1032) at a group listing every Dark Elf faction except the Cult (31 base + 4 MIXER, read
    from the Workshop MIXER pack). Confirmed: the Cult sees the offering. Captives enslaved, no gold; from
    turn 2 the script adds +30 / +45 (province capital) slaves per settlement level through the payload of
    the incident "The Dark Prince Is Pleased" (event messages take fixed texts only) and +10 +5 per level
    Slaanesh corruption (`cm:change_corruption_in_province_by`, factor "events").
- 2026-11-28 (Cult v33b-v35, Morathi v15, characters v19):
  - Offer to the Dark Prince: the settlement's main building is already gone at the decision (test: level
    not readable, so +30 slaves / +15 corruption at level 1). A PendingBattle listener now notes the
    contested garrison's level and capital status per region (saved values); the offering uses that.
  - Cult of Excess: one Darkshards (Shields) became Devotees of Slaanesh (fixed rank 3); a Sorceress of Dark
    Magic spawned in Arathar's army (`cm:spawn_agent_at_military_force`, level 6 by the veterans step);
    Arathar renamed "Arathar the Depraved" (`cm:change_character_custom_name`) and kept at level 3.
  - The Cult's starting Sorceress near Saphery is now the Slaanesh one (fallback: Dark Magic).
  - Morathi also starts with Student of the Dark Tower (point on creation; fallback list, flag v2).
  - Sorceress lores: Fire, Death and Beasts disabled for the Cult and its separatists; bundle "Coven of the
    Dark Prince" (+6 Sorceress capacity). Lore of Shadows added to the Mark of Slaanesh.
  - Cult copy of the Sorcery chain (Sorceress' Abode, builder 25d): its own recruitment effect with only
    Dark Magic, Shadows (Cult pack) and Slaanesh (characters pack); Spawn of Slaanesh kept; vanilla Abodes
    converted by Lua section 7.
- 2026-11-28 (Cult v36, characters v20), after the first v35 test:
  - The Cult's Sorcery chain copy made the Sorceress' Abode disappear in game; reverted. The vanilla Abode
    is back, and it lists only Dark Magic, Shadows and Slaanesh for the Cult because the other lores are
    disabled by permission. A stale Cult-pack table pointing at the removed effect was deleted.
  - Cult of Excess: the Sorceress is now created and embedded in Arathar's army (`cm:create_agent` +
    `cm:embed_agent_in_force`; `spawn_agent_at_military_force` placed her beside it). Arathar back at
    level 6. Bael'Sammon and his army removed (first-tick callback); Arathar gets one more Devotees unit and
    2 Dark Riders.
- 2026-11-29 (Cult v37, characters v21-v22):
  - Cult Names of Power (new module `_build_scripts/cult_names_of_power.py`, called by the characters
    builder): the Cult's Supreme Sorceresses get their own Arcane (was Martial, now spellcasting), Revered
    and Aristocratic Names of Power; the High Beastmaster keeps CA's. Each category: 6 dilemmas x 2 names,
    as vanilla (skill -> character_skill_level_to_dilemmas_junctions -> GIVE_TRAIT payload -> trait ->
    title effect -> effect_bonus_value_name_record_junctions -> names_tables family name, frequency 0).
    Kept vanilla names reuse CA's titles and effects.
    - Arcane: Soulsipper / Soulreaver, Silvertongue / Pyrelust, the Endless Rapture / Deathsigh,
      Daemonkissed / Witherkiss, Witchbane / Frostkiss, the Silken Veil / the Burning Embrace. The spell
      names are bound spells from other lores (Spirit Leech, Fireball, Wind of Death, The Fate of Bjuna,
      Cascading Fire Cloak) and the Ice spell Ice Maiden's Kiss. Wind of Death and Fate of Bjuna get +1 use
      through a `uses_mod` effect, so 2 casts (no ability copy). Silvertongue is one Cult effect: -10% cost
      for the Slaanesh, Dark Magic and Shadows lore groups.
    - Revered: Lifequencher / the Exquisite Agony, Shadowdart / Dark Alchymist, the Grey Vanquisher / the
      Swift Delight, Beastbinder / Spawnmother, Velvetvoice / Painbound, the Siren's Call / the Flayed Smile.
      Unit-set health has no bonus value id in WH3, so Spawnmother gives physical resistance instead.
    - Aristocratic: the Plunderer of Pleasures / the Tormentor, Darkpath / the Endless Revel, the
      Fleshmonger / the Velvet Chain, the Feastmistress / the Silken Purse, the Temptress of Kings / the
      Painwright, the Unsated / the Herald of Excess.
    - CA's AI script only knows the vanilla skills: the characters pack ships
      `script/campaign/mod/druchii_cult_names_of_power.lua` (FactionTurnStart, AI Cult, turn 2+, a lord with
      a Cult Names of Power skill and no Cult name gets a random one).
    - Effects with "..._unseen" scopes get display-only twins so the names show their lines.
  - Supreme Sorceresses' last red-line slot: Veil of Excess (barrier 600) became High Temptress, CA's bound
    Hysterical Frenzy (2 uses) + 1 use = 3. The skill key stays the same for saves; the 600 barrier now comes
    only from the Silken Veil name.
  - Bael'Sammon and his army are back (author): the army outside Lothern may belong to High Elf opening
    missions. Arathar keeps his extra Devotees and Dark Riders.
- 2026-11-29 (characters v23-v25, Cult v38-v39, Morathi v16, TEST pack), untested in game:
  - Slaver hero (`druchii_cult_slaver`, characters pack): copy of the High Beastmaster lord on the unused
    "engineer" agent type, Cult and its separatists only. Its own recruitment tab "Slaver" (new
    agent_culture_details row, engineer / wh2_main_def_dark_elves, same pattern as the Druchii Anointed /
    runesmith). High Beastmaster portrait and stats, the Master's cost and upkeep. Tree: High Beastmaster
    mounts, uniques, Names of Power, beast line (army scopes general_to_force_* -> character_to_force_*) and
    combat line, plus the Master's hero lines and the engineer actions (shared vanilla nodes are copied
    into the Slaver's set). Unlocked at druchii_cult_beasts_1 (Furies' Roost, needs settlement tier 3; the
    chain has no tier 2 level). Caps 1/1/2 on beasts_1/_2/_3: an upgraded building keeps only its own
    level's effects, so each level holds the total.
  - Gates of Slaanesh (new shared module `_build_scripts/cult_gates.py`, used by the characters and
    Morathi builders): CA's Gate and Greater Gate only recharge while the caster is in melee
    (special_ability_to_recharge_contexts: engaged_in_melee), so they never counted down for Morathi and
    the Sorceresses. Cult copies without the recharge context (same summons, uses, cooldowns and UI; CA's
    dlc27 Gate cooldown effect linked to them) for Morathi, the Supreme Sorceresses, the Sorceresses and the
    Cult's Cultist.
  - Favour of the Dark Prince (`druchii_cult_skill_def_favour_of_the_dark_prince`): replaces Ward of Khaine
    (missile resistance +10%) in all 16 Cult trees and Morathi's (physical resistance +10%). The Master and
    the Khainite Assassin get Cult-only tree copies for it. Other Dark Elf factions keep Ward of Khaine.
  - Cult: the Open Markets diktat is renamed Flesh Markets. The Sacrifice to Slaanesh "Rite Unlocked" popup
    reads `event_feed_strings_text_wh2_event_feed_string_scripted_event_rite_unlocked_secondary_detail_<rite>`,
    which the Cult rite lacked; added, with a fuller rite description.
  - Regiments of Renown unlock by lord level (campaign_mercenary_unit_character_level_restrictions; the
    TEST level-30 lords unlocked all of them on turn 2). The six removed for the Cult get faction_override
    rows at level 99 for the Cult and its separatists.
  - Daemon Prince: the den caps were counted before the TEST buildings existed (cap 0). They now also
    recount on a Cult Pleasure Cult BuildingCompleted (turn 2+), on RegionFactionChangeEvent and 1.5 s after
    load (Lua).
  - Ghrond (Cult v38): the landmark stays vanilla; the Cult already only gets Dark Magic, Shadows and
    Slaanesh from it (other lores disabled). New region bundle `druchii_cult_ghrond_sight` ("Eyes of the
    Black Tower", line of sight +200%) while the Cult holds Ghrond (Lua section 20: RegionFactionChangeEvent,
    Cult FactionTurnStart, first tick).
  - TEST pack `Druchii_Cult-TEST_MOD` (temporary, remove when the author says "remove TEST script"): new
    Cult campaign starts with Quintex at tier 5 and its tier-5 buildings, +100000 gold, +5000 slaves, and
    Cult characters at level 30 (first tick + 2 s, recruits at turn start from turn 2).
- 2026-11-29 (Cult v40-v50, characters v26-v32, Units pack), mostly untested in game unless noted:
  - **Cult v40 never loaded** (`lua_mod_log.txt`: "main function has more than 200 local variables"): the single Cult
    script had exactly 200 top-level locals in v39, and three new tooltip names pushed it over, so the whole script
    was missing (vanilla starting army, Assassin not replaced, no Saphery Sorceress, no conversions). v39 reinstalled.
  - **v41: the script split** into `druchii_cult_core.lua` (header, shared names, log, load steps), `_events.lua`
    (rite, Flesh Markets, hero panel, Morathi's sorcery and Will, Offer, Ghrond sight), `_recruitment.lua` (caps,
    limits, levies, building conversions, RoR) and `_start.lua` (new-campaign setup). They share one environment
    table (`druchii_cult_env`, setfenv); the 19 names used across files have no `local`. Verified with a Lua 5.1
    harness (lupa): same listeners and identical logs as v39. Author confirmed: the game works as before.
  - **Banner of Ghrond** (v42; v48 effects): Morathi's starting enchanted item (WH3 lords have no banner slot), Cult
    only, one in the world: range +20%, reload time reduction +20%, Formation Attack, for whoever carries it (author:
    not army-wide). There is no vanilla "Standard of Ghrond" (only the Shield of Ghrond). Author: the banner looked good.
  - **Rite gift** (v42; v50): a **Convent Black Staff** (the Cult's own copy of the Black Staff, never dropped) for
    Morathi while the Cult owns fewer than 6 (`faction:num_ancillaries_owned`, CA's total count); at 6 the gift
    pauses. A Cult Supreme Sorceress other than Morathi carrying one gets Morathi's corruption sorcery at 20% of the
    region's Slaanesh corruption (Morathi: 50%), scripted (events section 17b), with a text line on the item.
  - **Summoned Daemon Prince**: armour 50, Perfect Vigour, card lines (Armour-Piercing, Daemon Prince, Soporific
    Musk, Perfect Vigour); campaign_cap 0 (the game's own cap).
  - **Recruitment limits**: v42 script locks (event restriction) draw the greyed "infinity" card, not chains and
    padlock (that is only the game's own unit cap); the Dreadspears card hiding never worked since v21 (it never found
    the panel). v43: **Cult-only copies** of Daemonettes, Exalted, Seekers, Bleakswords, Darkshards and Dreadspears
    with `campaign_cap 0`, capped by the existing unit_cap bundle effects (CA's Mistwalkers pattern): "x/y" on the card
    and the game's lock (`_build_scripts/cult_unit_copies.py`; copies join every set of the original; the Dreadspears
    copy only at the Halls of Ravaging). v44: the faction-wide exclusion set does NOT hide units; the doubled vanilla
    cards came from CA's Pleasure Cult rows and the Cult's roster group, so the Cult got **its own roster group**
    (`druchii_cult_roster`, Cult factions row override; the rebels keep CA's group). A Cult copy of the Pleasure Cult
    chain (to drop its Death Hag lines) was ruled out: the Cult's short victory objective needs CA's
    `wh2_main_def_pleasure_cult_4`, and five CA followers check that chain. v46/v47: an event-restricted unit in the
    queue doesn't finish recruiting; the 6-per-army daemon limit was dropped (author), faction caps unchanged.
    Author confirmed: the game caps work and the doubles are gone.
  - **Units pack** (author): the Bleakswords' Bonus vs Infantry sword and the Dark Riders (Repeater Crossbows) agility
    were removed (to be done in the tech tree); the Cult's Bleakswords copy follows.
  - **Slavemaster** (was the High Beastmaster test "Slaver", then "Overseer"; renamed because the Chaos Dwarf hero is
    the Overseer): engineer-slot hero. The Cult version is in the characters pack; a **vanilla Dark Elf version is in
    the Units pack** (`slavemaster_vanilla.py`, derived from the built characters pack: Ward of Khaine, no Mark, no Cult
    units; 33 Dark Elf factions; the same shared tab row). Recruited at the Slave Pens and Slave Market (+1 each; Cult
    `IsFactionMorathi`, vanilla `IsFactionNotMorathi`). Tree: Slaver's Net (Aranessa's net, 12 s, rank 4, 1/2/3 uses),
    Flaying Lash (vs infantry), Ammunition Train / Drilled Loaders (crossbow units), Sturdy Dawi-hide Khaitan (armour
    +5, enemy leadership -3 within 35 m), the Master's hero lines with Taskmaster, Slave Pens, Master of Works and
    Labour Gangs; innate slaves +10 per turn and slave income +10%. Out: the Manticore, Names of Power, the beast line.
    Stats cut to a support hero (46/40, 3500 HP, speed 3.6; judged against the Chaos Dwarf Overseer and the Dwarf
    Master Engineer with the elf/dwarf gaps). Followers (`slavemaster_followers.py`): engineers may take the Slaver,
    Overseer, Organ Merchant, Gravedigger and Rhetorician; three captives come with his skills (Dawi Slave, Collared
    Hung, Caged Skink). CA's slaves-per-turn effect only has an unseen scope: display-only twin lines.
  - TEST pack: the Slave Market replaces the Executioner's Hall in Quintex.
  - Lesson: Dropbox can hold a master `db` folder open ("Device or resource busy"); copy into it instead of deleting,
    and check the build chain actually completed.

- 2026-11-29/30 (Cult v51-v56, characters v33-v34 and the Depraved Noble, Units v6-v7, new Hanil-Khar pack, TEST v2):
  - **Slavemaster:** the Slave Pens / Collared Hung slaves lines use the visible `character_to_faction` scope
    (unseen lines never show in skills). He couldn't join armies: a hero embeds through an `assist_army` action, and
    Train Army had been dropped; Increase Mobility added. Lesson: every embeddable hero needs one assist_army action.
  - **Banner of Ghrond** is a real magic standard (banner category, own type, provided banner -> bundle).
  - **Convent Black Staff** (rare, barrier +200). v56 (author, after CRASH 10): the corruption-scaled bonus for Cult
    Supreme Sorceresses was dropped; the item now has flat effects: spell intensity +25 (replaces CA's +10), spell
    targeting range +25% (own effect over every lore incl. Morathi's), bound Black Staff and barrier +200 kept. Its
    script section (17b) is gone; the old bundle stays in the DB so saves holding it load. Morathi's own corruption
    sorcery adds on top for her (up to +75% at 100 corruption).
  - **CRASH 10** (reproducible from a turn-2 autosave, `Warhammer3.exe+0x245b5af`, 3 dumps): the Cult's turn-start
    Black Staff check died on a recruited Supreme Sorceress, between two log lines whose calls had both just succeeded
    on the line before (key-string compare instead of `character_subtype(key)` didn't help). Cause unexplained; the
    flat-effect item removes the code path. Step logs (`STEP_LOG` in druchii_cult_events.lua) still on for Morathi's
    Will. Method: compare minidump exception offsets (stream 6 address minus the module base from stream 4).
  - **Ghrond Minor Cult** (v53/v54): CA's `spawn_minor_cult` places a Cult of Pleasure Minor Cult in Ghrond on a new
    campaign. v53 crashed (reveal to a non-owner + targeted incident); v54 sends a plain incident at 4 s. Confirmed:
    placed, corruption works; only the region owner sees the building (author OK).
  - **Hanil-Khar pack** (new): vassal tribute for human Dark Elf players every 4 turns (slaves + items, a paltry-tribute
    dilemma); Malekith gets tribute from Black Ark lords. Builder `build_hanil_khar.py` + `hanil_khar.lua`.
  - **Depraved Noble** (characters pack, author-confirmed in game): the Cult's own Master (`druchii_cult_depraved_noble`,
    copy of `wh2_dlc14_def_master`); the vanilla Master is disabled for the Cult and its rebels. Same tab ("Master",
    culture-wide; author keeps it), recruited from the Halls of Ravaging. Tree, decided line by line:
    - line 0: + Delight in Cruelty (replaces Guardian: allies within 35 m deal +10% melee damage), a one-level skill;
    - line 1: Patron of Excess (leadership aura + enemy leadership -4 aura), Purveyor of Pleasures (slave income +10%,
      trade tariffs +3%), Sated Appetites (melee defence +8, heals 0.1%/s in melee: a copy of CA's The Hunger; the
      engine has no heal-on-kill), CA's Martial Names of Power;
    - line 2: Decadent Poise, Languid Grace, Insatiable (leadership +2/+6/+10, Immune to Psychology at level 3), Allure
      of Slaanesh (CA's N'Kari passive), Exquisite Torments, Gilded Armour, Restless Hunger, Exquisite Cruelty
      (Colossal Strike copy);
    - line 5: Cruel Instruction, Orgy Host (growth +6/+12/+18 on top of the Master's innate +10), Poisoned Chalice;
    - line 6 backgrounds: Lothern Renegade (+5% all income), Prolific Fiend (Unbreakable), Masochist (physical
      resistance instead of armour).
    Lessons: an ability with ANY `enable` bonus-value junction is off until something enables it (CA's Guardian has
    none), so an innate copy must not get one. `copy_character` now also copies mount items whose
    `provided_bodyguard_unit` is one of the copied units (the Master's Chariot and Pegasus items weren't "included" and
    would have turned the Noble into the vanilla unit). CA has no portrait entry for quest-battle art sets (`_qb_`).
  - **TEST v2** (any faction, generated by `build_test.py` from `test_template.lua`): Quintex's Slave Market slot now
    holds the Halls of Ravaging (Depraved Noble).

- 2026-11-30 (Naggarond): the **Scourge of Khaine** starts as Naggarond's vassal, the Cult of Excess pattern: peace +
  `force_make_vassal`, relations +75 both ways (own "Diplomatic relations with" effects in permanent bundles), a trade
  agreement, Allegiance +66 both ways (incidents with `favour_points`, messages hidden for 2 s). Nocrusith (found by his
  name record `names_name_2147359843`, faction leader as fallback): -1 Black Ark Corsairs (Handbows), +1 Black Guard,
  +2 Darkshards (Shields), level 6, his army's units a random rank 1-4. The Phoenix Gate (the Scourge's at the start,
  `..._fortress_gate_phoenix_untainted_1`, garrison = CA's Dark Elf major-settlement group) starts at tier 2. New builder
  `build_naggarond_vassals.py` (fragment `Druchii_Naggarond_MOD_vassals`). Confirmed in the log on a new campaign.
  - Reading the start position: the active IE startpos is Mixu's (`campaigns/wh3_main_combi/startpos.esf`); the outer
    CBAB holds an LZMA-compressed inner CBAB (props and size just before the footer; the stream start found by trial
    decompression). Inner footer: record names, utf16 and ascii string tables (length, text, index); string references
    are `0x0F` + u32 index. Each unit record carries its unit key, a random regiment name and its owning faction.

- 2026-11-30 (new **Druchii_Tech-Tree_MOD**, v1-v6): the Dark Elf tech tree. CA has one culture-wide node set
  (`def_mil`, 54 nodes, 41,500 RP; 4 eras x 3 tiers; Upgrade gates need the era-before branch heads), so every Dark Elf
  faction gets the changes, the Cult too (author: the Cult gets its own tree later; CA's own pattern is faction-keyed
  nodes in the same set, e.g. Endless Debauchery / Festivals of Ruin). Builder `build_tech_tree.py`: unit groups and new
  effects (unit-set bonuses, unit-set attributes, basic bonuses, display-only text lines), 'set' changes on vanilla techs,
  'replace' with a new tech key and automatic gate remapping. Era 1 reworked with the author (table in TECH_TREE.md);
  Battle as Business needs a script (Black Ark army bundle, +25% raiding slaves through an own factor).

- 2026-12-01 (tech tree v7-v15, Cult v57, characters pack): **Convent Black Staff** whitelist so Morathi can't carry it
  (CA's `ancillaries_included_agent_subtypes`, as the Staff of Nagash is Arkhan-only); the rite gift goes to the Cult's
  items. **Tech tree:** Era 1 tweaks (Hushalta moved to Upgrade I at +3%, Northern Watchtower Rotation reworked,
  Ascension Through Battle speed +10%); Era 2 reworked in all three branches (table in TECH_TREE.md), including Endless
  Toil (tech-gated building effects) and City Guard on Upgrade II (scripted: settlement defenders only, since battle
  contexts can't be limited to a unit group). The builder now handles 'set' on copied gates, 'basic' effects with
  several bonus values and tech-gated building effects.

- 2026-12-01 (tech tree v16-v34, TEST script): **Era 3** reworked in all three branches (table in TECH_TREE.md), and
  Eras 1-3 partly renamed by the author (Nagarythe Reborn!, For Nagarythe!, Druchii Slave Raids, Hakseer Cruise, The
  Land of Chill, The Six Cities Rise, Empire of Chains, ...). New effect kinds: poison by unit set (special ability
  phase), Frenzy removed by unit set (ability disable), hero recruit rank by agent type, bonus vs cultures (battle
  context). New scripts: Frontier Punishment Duty (Dreadlord armies' upkeep, watchtower sight), Supremacy & Treachery
  (Black Ark sight), mounted characters. **Tooltip portraits:** four rounds (v27-v32) to get one card per unit: per-type
  disjoint sets, split sub-types, and mounted character variants moved to script bundles (hidden effects and caste sets
  both still drew cards); the rules went to ENGINE_LESSONS.md and `tools/techcheck.py`. Lore quotes for every changed
  tech (they are the short description). **TEST script** now researches every tech for the played faction.

- 2026-12-01 (Malekith v5, reference doc): **Destroyer** gets "Unmade!" hits (a new contact phase from CA's Dampen!:
  magical attacks removed, ward save -15%, 15 s), granted to the wielder through a phase-record junction. A first version
  also deactivated Discouraged and added leadership -8; the author kept Discouraged and dropped both (Discouraged still
  showed in game, so the 'deactivate' route looked ineffective on an item). **Armour of Midnight**: wound recovery +3
  turns and the passive "The Burning King" (flat copy of CA's Blazing Body: damage reflection 25%, physical resistance
  +20%); a leadership -4 aura was tried and dropped (his innate already gives enemy leadership -8). New repo doc
  `docs/REFERENCE_ITEMS_AND_EFFECTS.md`: Dark Elf exclusive items/followers and the WH3-era attributes, contact effects
  and abilities that effects can grant.

- 2026-12-02 (tech tree v35-v40, Malekith v6-v8, new Druchii_Magic-Items_MOD, Cult v58, characters pack, Units pack):
  **Slavemaster** Hunter's Trap replaces Slaver's Net and gains Feasting on Fear (line 3, tier 10), both versions.
  **Black Staff:** the Cult's Convent Black Staff folded into CA's own Black Staff in the new magic items pack
  (Sorceresses only), and the rite gives it again. **Malekith:** The Burning King 25/20 -> 15% reflection, the armour's
  physical resistance put on the item (35% total, shown in its tooltip); Hotek's Armoury replaces his Sea Dragon Cloak.
  **Units:** Bleakswords 65% shields (land unit override, reaches the Cult copy), Doomfire Warlocks Stalk. **Tech tree:**
  Soul Harvesters gives Soul Hunters (Frenzy kept, no poison), Northern Watchtower Rotation gives the Dreadspears
  Defensive Stance (no Expert Charge Defence, no Bleakswords melee defence), renames Har Ganeth's Finest and Dread
  Citadels, Empire of Chains takes Blood & Death's income, and the three Era 4 Society techs are empty placeholders.

- 2026-12-03 (tech tree v41-v51, new Druchii_Hag-Graef_MOD and Druchii_Har-Ganeth_MOD, magic items v2, characters,
  Naggarond, Malekith, TEST): **Era 4** reworked (Dread Majesty, Eyes of the Dark Convent, The Witch King's Guard,
  Dreadlords Harnessing for War, Arenas of Naggaroth, Cult of Khaine Ascends, Bloodforged Platemail, placeholders,
  new gate **Upgrade IV**); new effect kinds agent_subtype, ritual, subculture and ability copies (Dreadspears'
  Defensive Stance only near a lord or hero). **Dreadlord poison** left the tech tree: a unit-set phase and then a
  character bundle never showed on the character; it is now the female Dreadlord's skill **Envenomed Blades** (rank 8),
  and the male Dreadlord gets **Watchtower Veteran** (CA's Wall Veteran) in the same slot. **Hag Graef:** the Malus rite
  can call a Slavemaster. **Har Ganeth:** Tullaris Dreadbringer, a lords-only follower (Frenzy and Terror for the
  Executioners), given to Hellebron after two conquered provinces; set up like Malus's followers after the
  unique_to_world flag stopped him being re-equipped. Hellebron's starting army: 3 Dreadspears and the Sisters out, 2
  Witch Elves and The Hellebronai in, with the faction-screen preview through Mixu. **Magic items:** Black Staff
  intensity only for the Dark Magic and Slaanesh lores; The First Draich. The Cult's legacy Convent Black Staff now
  mirrors the modded Black Staff. **Naggarond:** Doomfire Warlocks in Malekith's army, the starting Sorceress becomes a
  Slavemaster; Cult and Naggarond start-of-campaign diplomacy deferred for AI factions. **Malekith:** Eternal Hatred
  free (`cm:character_details_add_skill_point`). **TEST:** no fog of war; modded items into the pool, followers onto a
  character who can take them, legendary lords' quest items equipped. New repo tool `tools/startpos_armies.py`.

- 2026-12-06 (Units, Malekith; untested): **Malekith:** Slaves to the Throne is now slave income +5% in every region
  while he is on the map (not wounded), scope `character_to_region_own_when_on_map` (CA uses it for the Slaanesh Daemon
  Prince's GDP skill); was +15% in his province. Control +3 in his province unchanged. **Units:** faction caps for
  Shades: 4 each of Shades, Shades (Dual Weapons) and Shades (Greatswords) (first 6/5/4, lowered the same day; Black
  Arks count toward it, and the Cult recruits the same vanilla units, so it is capped too), using the game's own `main_units.campaign_cap`
  (three vanilla rows overridden and re-copied on each build; every faction that recruits them, AI included).
  **Tech tree v52:** Bewitch Dragon Eggs renamed Pit-Blooded (name only).
- 2026-12-06 later (Units, Cult, Characters, Naggarond; untested): **Royal Hydra** (`royal_hydra.py`, in
  Druchii_Units_MOD): a War Hydra clone, model +5% (variant scale 1.2 -> 1.26), body radius/height/mass +5%, health
  +10% (10,400 -> 11,440), melee +5% (own weapon 147/315) and Fiery Breath +5% (own ability, projectile 57/34 and
  explosion copies), armour +20 (body_80). campaign_cap 0, and Pit-Blooded (vanilla key `wh2_main_tech_def_3_2_1`) adds
  a unit_cap effect of 3 (CA's tech pattern, scope faction_to_faction_own_unseen). Recruited with the Black Dragons:
  Dragon Hatchery and the Black Arks' Dragon Towers (incl. Lokhir's); the Cult's Preyton's Pen. Joins the War Hydra's 9
  vanilla unit sets, the Dark Elf and Cult rosters and the Cult's Names of Power beasts set. Same cost and upkeep as the
  War Hydra. The Cult and Characters packs now reference it, so Druchii_Units_MOD must be built first and enabled.
  **Faction effects check:** the author saw vanilla "+50% Allegiance points" on Malekith. The data has it only in
  CA's `wh2_main_lord_trait_malekith`, referenced only by the faction_starting_general_effects row the Naggarond pack
  overrides; no other installed pack overrides that row, no script applies it, and neither the vanilla nor Mixu's IE
  startpos bakes faction bundles. The Naggarond and Cult scripts now log on every load which bundle the faction has
  (CA's or the mod's) and swap CA's out if present. Found on the way: Black Council (`bc_black_council.pack`, workshop)
  adds "Flames of Hatred" to Malekith's vanilla innate skill, which the campaign swap to the clean copy drops.
  Same day, after a test: the Naggarond log shows the faction has only naggarond_mod_faction_effects (CA's bundle
  false), yet the character panel still lists CA's "+50% Allegiance"; the author thinks only the text remains (as on
  the faction screen before). The Malekith script now also logs whether CA's bundle sits on Malekith himself and
  removes it from him (`lord bundle on Malekith` lines in druchii_malekith_log.txt). **Royal Hydra cost +25%**
  (author): recruitment 2000, upkeep 500, custom battles 1938.
  **Royal Hydra size +20%** (author: +5% hard to see): model scale 1.44, body radius 5.16, height 5.4, mass 6000.
  Royal Hydra size confirmed fine in game (author); **mass +50%** over the War Hydra (7,500). Black Council
  (`bc_black_council.pack`) was inactive and the author unsubscribed it, so its "Flames of Hatred" row on Malekith's
  vanilla innate skill (dropped by our skill swap) is moot.
- 2026-12-06 (Units, tech tree v53; untested): **monster caps** via `main_units.campaign_cap` (vanilla rows overridden,
  re-copied each build, all factions incl. AI and the Cult): Black Dragons 4, War Hydras 6, Kharibdysses 6 (the
  Monstrous Arcanum Black Dragon and the RoRs keep their own caps). **Arenas of Naggaroth** now also covers the
  Bloodwrack Shrine (own set `druchii_tech_set_bloodwrack_shrine`: melee attack/defence +5, and its own leadership +5
  line, since CA's def_beasts set lacks it). Audit (scratch script, vanilla + packs merged): the Royal Hydra gets all 10
  tech-tree effects the War Hydra gets (plus its cap); the Shrine now gets the same 5 as the Medusa.
- 2026-12-06 (TEST script; untested): on every load, for the test faction: **every rite unlocked** (CA's saved value
  `<rite>_<faction>_unlocked` set, its condition listener removed, `cm:unlock_ritual`); **legendary quests counted as
  done** (saved value `<mission>_issued` set, CA's rank-up listener removed, an already issued quest mission
  cancelled); **no RoR popups** (event `mercenary_unit_character_level_restriction_lifted` off in the event feed, set
  off by the level-30 raise). The rite and quest lists are generated by build_test.py from CA's
  wh2_campaign_rites.lua and main_warhammer wh_quests.lua in data_script.pack.
- 2026-12-06 (**Druchii_Buildings_MOD v1**, new; untested): a mod for the Dark Elf building overhaul (author).
  Dread Manse (`wh2_main_def_coldones_1`, settlement chain; the Black Ark Dread Manses are other buildings, untouched):
  needs settlement tier 3 (was 4; cost and build time kept, the Palace of Dread Knights stays at tier 5), public order
  +2 (was +3), the province recruitment slot +1 overridden to 0 (rows can't be deleted). The Cult's own copy
  (`druchii_cult_coldones_1`, build_cult.py) is unchanged.
- 2026-12-06 (**Druchii_Buildings_MOD v2**; untested): Tower of Dark Sorcery (`wh2_main_def_sorcery_2`) at settlement
  tier 4 (was 5). Towers of the Black Guard (Naggarond landmark): Black Guard upkeep -10% (was -5%). Harpy Roost
  (`wh2_main_def_beasts_1`, tier 3) renamed **Manticore Caves** with a new lore line, and recruits Feral Manticores
  (new units-allowed row, key 1991206401). Harpies moved to the Torture Posts chain (`wh2_main_def_order_1-3`): the
  six vanilla Harpy rows of the beasts chain re-pointed by their `key` (the table's only key column), two per level,
  as each level must list all its units. The Cult gets Harpies at Torture Posts too (it uses the vanilla order
  chain); the Black Arks' Harpy Cages are unchanged.
- 2026-12-06 **CRASH 11** (Cult new campaign, turn 1, a few minutes in; log `druchii_cult_of_pleasure_log_test41_buildings_crash.txt`,
  dump `D2026-12-06_T16-26-53`): `Warhammer3.exe+0x1cba448`, the same address as CRASH 8/9 (turn-1 character work after
  the Cult kills the starting Assassin). The run's new factor: the first Cult run of the TEST script since 12-03, which
  put 13 followers and 3 quest items on Morathi during the turn-1 load (Naggarond runs were fine). Fix (untested): the
  TEST script gives the Cult its legendary items and followers at turn 2 start instead. If it recurs, the next suspects
  are today's other Cult-side changes (Buildings pack: Harpies at Torture Posts; Units caps; tech tree v53).
- 2026-12-06: CRASH 11 fix confirmed (author): the Morathi re-test ran fine; Buildings pack v2 buildings and recruitment
  looked right in game (Dread Manse, Tower of Dark Sorcery, Black Guard tower, Manticore Caves, Harpies at Torture Posts).
- 2026-12-06 (**Coven Assassin**, Cult + Characters packs; untested): the Cult's own assassin.
  - Characters pack section 3f: `druchii_cult_coven_assassin`, a copy of the Khainite Assassin (same models, stats,
    actions, cost, agent type spy) with "Coven Assassin" names and a new description; Snipe added to the copy's own
    attribute group (the Units pack gives it to the Khainite one's group). The Khainite Assassin is disabled for the
    Cult and its rebels (recruited ones stay). Her tree = the vanilla assassin tree (shared vanilla nodes) with her own
    Favour of the Dark Prince node in place of the shared Ward of Khaine node; ready for a rework.
  - Cult pack section 9: the House of Assassins copy is now the **Veiled Sanctum** (name + lore) at settlement tier 3
    (was 4); the Executioner's Hall can no longer be built (no upgrade; rows kept for saves). Its effects use the
    Cult's own keys `druchii_cult_effect_agent_cap_increase_coven_assassin` / `..._enable_recruitment_coven_assassin`
    (agent-type cap / availability, Coven wording; the subtype link is in the characters pack). The Den bundle's
    assassin cap line uses the Coven key too (builder + `druchii_cult_recruitment.lua`).
  - Cult script: the extra starting assassin near Ghrond is a Coven Assassin (Khainite one if the characters pack is
    missing). Not done: the tech tree's Khainite Fervour assassin set doesn't list her (the Tech-Tree pack serves every
    Dark Elf faction and would reference a Characters-pack unit); its per-agent-type rank bonus still reaches her.
- 2026-12-06 **CRASH 12** (new Cult campaign, during loading, before any script log; dumps `D2026-12-06_T17-41-15` and
  `T17-43-11`, `Warhammer3.exe+0x4d0727`, both the same; log copy `_test42_coven_load_crash`): the Coven Assassin build
  disabled the Khainite Assassin subtype for the Cult (`faction_agent_permitted_subtypes.mod_disabled`), but the Cult's
  start position holds a Khainite Assassin (the one the script swaps out on the first tick). Fix (untested): the
  Khainite Assassin stays permitted; he can't be recruited because his subtype unlock only comes from the House of
  Assassins (the Cult copy now uses the Coven effect) and the Temples of Khaine (CA disables them for the Cult). The
  Depraved Noble's Master switch-off is fine: the Cult has no starting Master.
  That did NOT fix it (author: still crashed, dump `T17-48-49`, same address). Row diff of both packs against the last
  commit: the only structural change was the Cult's House of Assassins chain keeping `druchii_cult_murder_2` as a level
  1 that no upgrade led to. Fix 2 (untested): the Executioner's Hall is gone from the Cult chain entirely (one level, the
  Veiled Sanctum); the script turns a vanilla House of Assassins or Executioner's Hall into the Sanctum. An old save
  holding a `druchii_cult_murder_2` won't load now (test saves only). Also restored CRLF line endings that a `sed -i`
  had changed in druchii_cult_recruitment.lua (whole-file diff; harmless to Lua, but noisy in git).
  That did NOT fix it either (author: still crashes, dump `T17-53-12`, same address). Real cause found by listing every
  table that references the vanilla and Coven keys: the Coven land unit's `primary_melee_weapon` was
  `druchii_cult_coven_assassin`, a weapon that doesn't exist. CA's assassin melee weapon key is the same string as
  his subtype key, so `copy_character` renamed it with the subtype. Fix 3 (untested): `copy_character` never renames
  `primary_melee_weapon`/`primary_missile_weapon`, plus an assert that the Coven's weapon exists. Fixes 1 and 2 stay
  (harmless). Characters pack rebuilt and installed; the Cult pack is unchanged since fix 2.
- 2026-12-06 (author): CRASH 12 fix 3 **confirmed** (new Morathi campaign loads). Coven Assassin tweaks (untested):
  Bound by Contract -> her own node with **Cult's Eyes** (`druchii_cult_skill_def_coven_assassin_cults_eyes`: CA's agent
  campaign line of sight +25 and movement range +20, character_to_character_own); Mark of Slaanesh in her own attribute
  group (the Cult's Mark set only reaches units in an army; she stays in it for the Mark's stats); Snipe removed; melee
  attack/defence 70/42 -> 64/36. Spy tab (culture row 619) "Khainite Assassin" -> "Assassins" for every Dark Elf
  faction, in `!!druchii_cult_characters_overrides.loc` next to the Priestess rename (description made generic too).
- 2026-12-06 (author): Coven Assassin tweaks **confirmed** in game (Cult's Eyes, Mark of Slaanesh, no Snipe, melee
  64/36, "Assassins" tab).
- 2026-12-06 (author): Veiled Sanctum name and lore kept; the Cult keeps fewer, earlier assassins (one-level
  chain, no Executioner's Hall capacity); no Harpies at Torture Posts for the Cult is good as is. Hold the push.
- 2026-12-06 (author; untested): **Coven Assassin** missile strength -15%: her own handbow and bolt (copies of CA's, damage
  140 -> 119, AP 40 -> 34). **Black Guard** faction cap 6 (Druchii_Units_MOD, `main_units.campaign_cap`); the **Towers of
  the Black Guard** raise it to 20 for the faction owning Naggarond (Druchii_Buildings_MOD: new effect
  `druchii_buildings_effect_unit_cap_black_guard`, unit_cap +14, scope building_to_faction_own as CA's Mistwalker HQs).
- 2026-12-06 (**Druchii_Kouran_MOD v1**, new; untested): Kouran Darkhand, Captain of the Black Guard (`druchii_kouran_darkhand`,
  `build_kouran.py`): unique hero for Naggarond, a copy of CA's Master (foot unit, art set _01), cap 1, never in the
  recruitment pool, doesn't use a hero slot. Melee attack 75 (Tyrion's). Tree: mounts -> Captain of the Black Guard (Black
  Guard MD +6, WS +10%), The Tower of Grief (Black Guard armour +10, Fear), Hold the Line! (passive + army leadership +4),
  Gutter-Brawler (MA +6, charge +10); Noble-Born Ruler -> A Commoner's Command (aura +6, size +75%); Sycophantic Schemer
  -> Iron Rule (public order +4, corruption -10); random innates -> The Witch King's Chosen (Morathi's lord-loyalty
  effect); Immortality from the start. Items: CA's Crimson Death, new Armour of Grief (armour +15, passive Paralysing
  Pain: 10% melee damage reflected, CA's Blazing Body template) and Blade of Ensorcelled Iron (enchanted item, MA +10).
  Script `druchii_kouran.lua`: created next to Malekith on the new-campaign first tick (named, items, action points
  refilled at +0.2 s, all before Druchii_Naggarond_MOD's Sorceress swap at +0.3 s). Log `druchii_kouran_log.txt`.
- 2026-12-06 (author; Kouran v2, untested): Iron Rule public order +2 and corruption -2, both his own province
  (`character_to_province_own`); stats melee defence 55 and leadership 80 (Tyrion's 60/85 minus 5), hit points the
  Master's +10% (3692 -> 4061); Blade of Ensorcelled Iron dropped (two items now); hero actions stay the Master's.
- 2026-12-06 (author; Kouran v3, untested): Kouran has Charge Defence (all) instead of vs Large. Captain of the Black Guard
  -> Murderous Mastery (CA's upgrade of his Murderous Prowess), Hold the Line! passive, and "The Captain's Wall": a 55 m
  aura (copy of CA's Dark Renown, Drazhoath) giving Charge Defence to Black Guard only (CA's invalid-target flag
  unit_is_not_contempt; Black Guard are the only Dark Elves with Contempt, from Druchii_Units_MOD). Tower of Grief now
  has the old Captain effects (Black Guard MD +6, WS +10%). Gutter-Brawler = passive melee damage reflection +10 (own
  Blazing Body copy, adds to Paralysing Pain's +10). Martial Name of Power -> Only the Strongest are Worthy (Black Guard
  in his army: experience gain +20%, xp_gain_rate_mod on CA's def_blackguard set). Hold the Line! skill keeps only army
  leadership +4 until the author picks a replacement.
  Spell intensity (question): all "Spell intensity: %+n%" effects use the bonus value spell_mastery_percentage_mod, so
  sources add up (skills, items, bundles); per-spell ones use forced_spell_mastery_mod (separate). Not tested in game.
- 2026-12-06 (author): the Cult will get its own tech tree after the main one; Cult-only tech changes (e.g. Coven
  Assassins in Khainite Fervour) go there.
- 2026-12-06 (Kouran v4, Magic items v3, untested): Kouran's Hold the Line! skill became **No Retreat** (option 1):
  a passive like The Captain's Wall (Dark Renown copy, 55 m, Contempt units only = Black Guard) giving Unbreakable;
  the army leadership +4 is gone. **Black Staff v3:** CA's own spell intensity +10% (every spell) kept again, plus
  +15% for Lore of Dark Magic and Lore of Slaanesh spells (own effect, was +25% alone); rarity one step up from rare
  150 to legendary 200, randomly_dropped kept True (as on CA's two random-drop 200 items). Cult pack rebuilt (its
  legacy Convent staff copy unchanged).
- 2026-12-06 (Kouran v5, Magic items: Banner of Nagarythe; untested): **Kouran** no longer starts on the map. The
  script brings him the first time Naggarond takes the Altar of Ultimate Darkness (GarrisonOccupiedEvent) or one of
  its lords beats a legendary lord who gives a defeated trait (CA's ScriptEventCharacterDefeatedLegendaryLord from
  wh2_campaign_traits.lua), next to that army (fallbacks: faction leader, capital), with a large lore incident
  (is_large_incident, Dark Elf faction picture; two openings, one per trigger). **Banner of Nagarythe:** new
  legendary Dark Elf magic standard built like CA's Banner of Avelorn (item -> battle banner -> bundle -> passive);
  base effect leadership +10 within 60 m (Dark Renown aura copy, no flags), score 200, never dropped. Given to
  Naggarond's items the first time it holds Tor Anlec (RegionFactionChangeEvent + turn-start backstop, covers
  capture, settling and confederation), with a lore popup. More effects pending the author's pick.
- 2026-12-06 (Banner of Nagarythe v2, untested): author picked options 1, 5 and 9: aura leadership +15 (was +10) and
  physical resistance +10% (60 m), Unbreakable for the carrying unit (CA's attribute effect on the banner bundle).
  The popup is now a large incident with new lore: Malekith's loyalists in Nagarythe kept the banner hidden beneath
  Anlec for his return, hunted by the Shadow Warriors.
- 2026-12-06 (tech tree v54, untested): **Pit-Blooded** keeps CA's Black Dragon armour +5 and weapon strength +10%
  and adds Black Dragon physical resistance +5% (CA set def_dragons) and High Beastmaster recruit rank +2 (agent
  subtype junction, Wulfhart's scope as for the Dreadlords).
- 2026-12-06 (tech tree v55): Pit-Blooded gets its own lore line (the beast pits: dragons, Hydras, Beastmasters) in
  place of CA's dragon-egg text.
- 2026-12-06 (tech tree v56, untested): Placeholder 4 -> **The Exiles**: per Dark Riders unit in an army campaign line
  of sight +5% (on the general) and ambush defence +5%, per Shades unit ambush success +3%; no data mechanism counts units,
  so the script puts a custom force bundle with those values on each army (turn start, research, new army, unit
  trained, army selected by a human); the tech shows display-only lines. Shades recruit rank +2 (CA set def_shades).
  Black Arks renamed **Supremacy of the Seas** (no effects yet).
- 2026-12-07 (Kouran v6/v7, untested): Kouran gets Contempt and Perfect Vigour, Caradryan's hit points (4466), his own
  halberd (damage 400: 161 + 239 armour-piercing, from 360), armour +10 (plate 100); art set _03; counts toward the
  Master cap; unique skills unlock at ranks 3/5/5/7/11; arrival popup picture `epithets`. Hold the Line! kept on
  Captain of the Black Guard (author).
- 2026-12-07 (tech tree v57-v73, untested): **Era 4 finished.** Supremacy of the Seas (Fleetmaster and Corsair rank
  +2, Corsair melee attack +5, Kharibdyss capacity +1 per Black Ark by script); Cult of Khaine Ascends (Sacrifice to
  Khaine slave cost -33%, own key so it stacks with Hellebron's; every other rite +5 turns cooldown kept; Khainite
  leadership +5 moved back from Placeholder 3); Bloodforged Platemail (Executioners Perfect Vigour, missile resistance
  +15%); **Death Night Cometh!** (was Outlaws 2: Khainite Assassin rank +2; while Sacrifice to Khaine is active, by a
  script bundle: Assassin action success +20%, Stalk for Witch Elves, the on-foot Death Hag and the on-foot Hellebron);
  **Brides of Khaine** (was Placeholder 3: Death Hag rank +2; during the rite charge +20% and armour-piercing +20% for
  Witch Elves, Sisters of Slaughter, every Death Hag and Hellebron). Icons swapped on 9 techs (`ICONS`). Card-only
  effects (empty text, value 0) so script techs show their unit cards. **Era 5:** gate behind Lothern (lock by
  script, now switched off: `ERA5_CLOSED`), three branches of four techs, all "TBA" and locked. **Costs:** heads
  halved; children Era 3 1300, Era 4 1700, Era 5 2000 (Eras 1-4: 44,500 RP vs CA's 41,500; gold unchanged).
- 2026-12-07 (Hag-Graef, untested): Malus's starting army (Immortal Empires, first tick): Bloodwrack Medusa -> Cold
  One Chariots, Scourgerunner Chariots -> Reaper Bolt Throwers, Darkshards -> Darkshards (Shields); faction-screen
  preview via Mixu's hook. `build_malus.py` set up for Malus's own lord mod (no pack yet).
- 2026-12-07 (TEST): renamed Druchii_Cult-TEST_MOD -> DRUCHII_TEST_MOD (script druchii_TEST.lua); step 10 brings Crone
  Hellebron by absorbing Har Ganeth on turn 2 (`TEST_HELLEBRON`). `.sync` lists DRUCHII_TEST_MOD and build_malus.py.
- 2026-12-07 (Cult tech tree, confirmed in game): first tried a Cult node set copying CA's Slaanesh tree (N'Kari's version); the game ignored it, as each faction's tree is baked into the startpos (FACTION_TECHNOLOGY_MANAGER). Replaced by Cult-only "*" copies of 8 Druchii techs at the same spots (Beast-Pens of the Arks, Death Night Sacrifices, Supremacy & Treachery, Khainite Fervour, Cult of Khaine Ascends, Supremacy of the Seas, Bloodforged Platemail, Death Night Cometh!) plus a Cult Upgrade IV; Tech-Tree builder `CULT_STAR`.
- 2026-12-08 (untested): Tech-Tree v74 (gate heads +100 RP; Khaine slave cost and rite cooldown moved to Death Night Cometh!); Black Staff rare 150 again; Kouran v8 upkeep 0; Cult: no confederation with other Dark Elves, fixed caps of 6 on its copies of Chaos Warriors/Knights of Slaanesh, Cold One Knights, Preytons, Pleasureseekers; Cult-Characters sets include every Cult copy.

- **2026-12-09, Cult of Pleasure: Depraved Cultists (untested).** Author: a new early-game unit of novice devotees for the Cult (the Devotees of Slaanesh are unchanged). `druchii_cult_inf_depraved_cultists` in build_cult.py section 36c: the Devotees' model, card and voices; Bleakswords' melee attack 36 / defence 32, charge 16 and sword; leather 15, no shield, morale 50; Murderous Prowess; the Devotees' attributes (Mark of Slaanesh, Immune to Psychology, Strider, forest hiding) plus Expendable and Rampage; own battle entity, run 3.9 / walk 1.7 / charge 4.7 (Bleakswords 3.3 / 1.5 / 4.1); 160 men, 8 ranks, CA's chaotic loose spacing (as Clanrats); 400 gold / 100 upkeep, no cap; recruited at every Pleasure Cult level, Cult only. TEST script: 2 for Morathi on a new campaign. Installed; refcheck 0.

- **2026-12-09, Depraved Cultists v2 (untested).** Author's test: the card looked like the Devotees', and both units rampaged as soon as the battle started. Cause: the `rampage` unit attribute is the rampaging state itself (CA gives it through abilities and effects for a time), not "can rampage". Fix: the attribute is gone; the unit has CA's Feral Rage passives instead (`wh3_dlc24_unit_passive_feral_rage_i`/`_ii`, as Squig Herds and Feral Manticores: 40 s of rampage, once each, when health falls below 75% and 25%). Own card: unit_card `druchii_cult_inf_depraved_cultists`, the Devotees' card and info picture mirrored, violet turned crimson and darkened by `_build_scripts/card_art.py` at build time (needs Pillow; the PNGs are CA-derived and stay out of the repo via .gitignore); datacard lines Expendable and Rampage. Installed; refcheck 0.

- **2026-12-09, Depraved Cultists v3 (untested).** Author: physical resistance 6% (drugged, they barely feel pain; land unit damage_mod_physical). The Summoned Daemon Prince's card (a CA image) is no longer tracked in the repo and is ignored with the Depraved Cultists' cards. Installed; refcheck 0.

- **2026-12-09, Cult of Pleasure: Coven Guard (untested).** Author: the Cult's Dreadspears copy (`druchii_cult_def_inf_dreadspears_0`) is named Coven Guard (build_cult.py section 42), with the Cult-only texts that name it (cap line, Halls of Ravaging cancel/lock messages, Guardian line). Shared texts (tech tree, the army-wide melee lines the Morathi pack also defines) still say Dreadspears. Installed; refcheck 0.

- **2026-12-09, Depraved Cultists v4 (untested).** Author: a faction cap of 6, like the other fixed caps: campaign_cap 0 and a unit_cap line in the Regiments of the Cult bundle (build_cult.py section 41; the Cult script puts the bundle on the faction). Installed; refcheck 0.

- **2026-12-09, Cult levy caps fixed (untested).** Author: 6 Bleakswords, 6 Darkshards and 3 Coven Guard for the whole Cult, replacing 1 per settlement / tier 2+ / tier 3+. druchii_cult_recruitment.lua section 6 sets the fixed values on the same custom Cult Levies bundle (saves pick them up at the next load or Cult turn start); the settlement counting and its region/building listeners are gone. Bundle and lock/cancel texts reworded (no more "take or grow settlements"). Installed; refcheck 0; Lua syntax checked.

- **2026-12-09, Depraved Cultists v5 (untested).** Author: the cap of 6 removed again (campaign_cap -1, no line in Regiments of the Cult); cost reviewed against their numbers and abilities: 400/100 -> 550/138 (reasoning in build_cult.py section 36c). Installed; refcheck 0.

- **2026-12-10, Cult of Pleasure: Anointed Blade Maidens (untested).** Author: the Cult's Witch Elves are named Anointed Blade Maidens and capped at 6 for the faction. A Cult copy (cult_unit_copies.py FIXED_CAP_SOURCES; the Cult only gets Witch Elves from Pleasure Cult tiers 3-5, CA disables the Temple of Khaine for it), its line in Regiments of the Cult (build_cult.py section 41), name in section 42, vanilla original locked by the script (VANILLA_ORIGINALS). The copy is in every unit set the original is in across the Druchii packs (checked). Shared army-wide melee texts (also in the Morathi pack) still say Witch Elves. Not done: mixing ~30% Witch Elf models into the Depraved Cultists, as one unit has one skeleton and animation set (Witch Elves hu1b female, Devotees hu1d). Installed; refcheck 0.

- **2026-12-10, Anointed Blade Maidens v2 (untested).** Author: no Frenzy, Witchbrew or Khaine references; Pleasure Through Pain on the unit itself (the copy left section 14's set, whose effects are now unseen and only cover vanilla Witch Elves in old saves); melee attack 38 -> 42, defence 26 -> 30; own short/long text; own card and info picture (card_art.py variant E: the Witch Elves' blue sky turned violet, mirrored; PNGs gitignored); the Madness of Khaine card line removed. Cult skill and Name of Power texts (cult_army_skills.py, cult_names_of_power.py; Cult, Characters and Morathi packs) say Anointed Blade Maidens. Installed; refcheck 0 for all three.

- **2026-12-10, Cult skills, Morathi's army and caps (untested).** Author: Depraved Cultists join Devoted Murderers (CA's Druchii Anointed skill: its Frenzy effect gets a second unit-set ability row for a Cult set with only the Depraved Cultists, so they don't pick up CA's other Devotees effects; the CA effect text now names both units) and Line Breaker (the Cult pack adds them to druchii_cult_set_line_breaker itself; text in cult_army_skills.py). Morathi's start army: the 2 Devotees become Depraved Cultists, the Dark Riders (Repeater Crossbows) an Anointed Blade Maidens unit; faction-screen preview list matches (and its stale file reference fixed). Caps: FIXED_CAPS per unit (cult_unit_copies.py, build_cult.py section 41): new copies of Sisters of Slaughter 6, Bloodwrack Medusa 6, Bloodwrack Shrine 3, War Hydra 3; Pleasureseekers and Preytons 6 -> 3. Seekers 6 and Summoned Daemon Prince 3 are fixed in the Dens bundle (druchii_cult_recruitment.lua; no longer +1 per House / tier 5 temple). The copy code now handles land unit keys that differ from the unit key (War Hydra: _0) and unit_variants (keyed by land unit); vanilla Sorcery chain and Clar Karond lairs rows get Cult copy rows; the Tech-Tree's own Shrine set gets the Shrine copy from the Cult pack. Installed; refcheck 0 for the Cult, Characters and Morathi packs.

- **2026-12-10, Cult of Excess: Depraved Cultists (untested).** Author: Arathar's 2 extra Devotees of Slaanesh are now 4 Depraved Cultists, and every second Bleakswords (2nd, 4th, ...) in each Cult of Excess starting army is swapped for Depraved Cultists (druchii_cult_start.lua swap_excess_bleakswords, new campaign, after the reinforcement and before the veteran ranks; the fixed rank 3 moved from Devotees to Depraved Cultists). Installed; refcheck 0.

- **2026-12-10, Tech tree: The Cult Settles (untested).** Author: the Cult's first tech is named "The Cult Settles" and gives growth +5 in every province instead of income from slaves +3%. A Cult-only node on the root's spot with its own tech (druchii_tech_cult_def_0_0_0; CA's row copied, own effect wh_main_effect_province_growth_tech, faction_to_province_own_unseen) and the root's three links; CULT_OWN in build_tech_tree.py for Cult techs with their own name and effects. Other Dark Elves keep Nagarythe Reborn!. Installed; refcheck 0, techcheck clean.

- **2026-12-10, Tech tree: Cult names in Era 1 (untested).** Author: for the Cult, For Nagarythe! is "Dark Coven's Allure" and Northern Watchtower Rotation is "Draughts of Delirious Delights" (CULT_OWN without own effects: the generic tech's effects are copied, CA's rows included; new quotes). Upgrade I needs For Nagarythe!, so the Cult has its own Upgrade I (CULT_COPY_ONLY). Installed; refcheck 0, techcheck clean.

- **2026-12-10, Tech tree: the Cult's own tree, first draft (untested).** Author: rework the Cult's tree (Eras 1-4) toward sorcery, luxuries and trade, heroes and diplomacy, no Black Arks; rough draft to be reworked. New module cult_tech_tree.py (sets, groups, 39 effects, 49 Cult techs with name, quote and effects), hooked into build_tech_tree.py (CULT_OWN replaces the starred copies; all Cult copies now keyed druchii_tech_cult_<def_...>; era gates II and III are Cult techs too). Kept: Pit-Blooded, Festivals of Ruin, Endless Debauchery. The Cult pack adds the Depraved Cultists to druchii_tech_set_cult_depraved. Installed; refcheck 0 for both packs, techcheck clean (99 techs).

- **2026-12-10, Tech tree: Cult tree fixes (untested).** Author: some Cult techs still showed Witch Elves; the Devotees' melee buffs should also reach the Crossbows. The Cult's unit lines now use own sets of the Cult's units (cult_tech_tree.CULT_SET_MEMBERS: Blade Maidens/Sisters, Bleakswords/Coven Guard, Darkshards, Daemonettes, Seekers, Pleasureseekers, Preyton/War Hydra, Medusa/Shrine, Chaos Warriors copies; empty in the Tech-Tree pack, filled by the Cult pack) instead of CA's sets, which also hold the vanilla units. CA's Festivals of Ruin gets a Cult tech (CULT_CHANGES, same values: ward save +5% for Anointed Blade Maidens and Sisters of Slaughter, Slaanesh corruption +1). Melee attack, charge, speed and weapon strength lines on both Devotees units and the Depraved Cultists. Installed; refcheck 0 for both packs, techcheck clean (100 techs).

- **2026-12-10, Cult of Pleasure: Anointed Blade Maidens v3 (untested).** Author: Possession, triggered like their old Witchbrew but with its own icon and effect (Slaanesh-daemon buffs), and Magical Attacks instead of Poisoned Attacks. build_cult.py: weapon copy druchii_cult_def_dual_swords_anointed_blade_maidens (no poison contact phase); ability druchii_cult_unit_abilities_possession, a copy of Witchbrew's rows (active, self, one use, 24 s) with CA's Daemonic Possession icon, phase: speed and charge speed x1.25, base damage x1.5 and armour-piercing damage x2 (2026-12-11, author: hit harder; was AP x1.5 only), physical resistance +10, ward save +15, Unbreakable and fatigue immunity (Perfect Vigour), and Magical Attacks only while possessed (phase imbue_magical; author: magical only when possessed). Long text: consecrated blades and possession instead of envenomed blades. Installed; refcheck 0.

- **2026-12-11, Cult of Pleasure: Brides of Ecstasy (untested).** Author picked 4 of 10 suggestions: the Cult's Sisters of Slaughter copy is named Brides of Ecstasy (own short and long text, unit cap text); its whip copy (druchii_cult_def_sisters_of_slaughter_silken_lash) has CA's Charmed contact effect (melee attack -8, 10 s) instead of poison; Trial of Blades is replaced by Exquisite Torment (druchii_cult_unit_passive_exquisite_torment, a copy of Allure of Slaanesh's rows: enemies within 20 m leadership -6 and melee defence -6; note the Brides lose Trial's own +8 melee attack / +4 armour-piercing); new active Dance of the Seven Veils (druchii_cult_unit_abilities_dance_of_the_seven_veils: Witchbrew's timing, one use, 24 s; self phase melee defence +15 and missile block +25, enemy phase within 25 m leadership -8 and melee attack -6, Plaguereaper's self + enemies layout). Texts that named the Sisters for the Cult now say Brides of Ecstasy: Cult tech tree (cult_tech_tree.py), Line Breaker and Rapture of Blades (cult_army_skills.py; Characters and Morathi packs), Names of Power The Faithful (option The Brides of Khaine -> The Anointed). Tech-Tree, Cult, Characters and Morathi packs installed; refcheck 0 for all four, techcheck clean.

- **2026-12-11, Cult of Pleasure: building trees for the Blade Maidens and Brides (untested).** Author asked whether the Cult's building trees name the new units. A scan of every Dark Elf and Cult building's effects found only CA's shared medicine resource chain (and two landmarks, Hellebron's Palace and the Yvresse amphitheatre, left as they are) still saying Witch Elves and Sisters of Slaughter. build_cult.py adds a Cult-only copy, druchii_cult_resource_medicine (Coven House pattern: vanilla levels disabled for the Cult by faction culture variants, the copy disabled for everyone else; same levels, slot sets, availability and AI values), whose recruitment cost, recruit rank and upkeep lines are Cult effects on druchii_tech_set_cult_brides (Anointed Blade Maidens and Brides of Ecstasy), and whose Death Hag recruit rank goes to the Cultist. Unit recruitment lists already show the new names. TEST script regenerated (chain top added). Installed; refcheck 0.

- **2026-12-11, Cult of Pleasure: own landmarks (untested).** Author: instead of Cult copies of the two Dark Elf landmarks that still named Witch Elves and Sisters, two new Cult landmarks in their slots (build_cult.py CULT_LANDMARKS; one-level chains copied from the vanilla ones: cost 10,000, 5 turns, settlement level 5, one per world, same slot sets and AI values; vanilla disabled for the Cult, the Cult's disabled for everyone else). The Rapture Pits (Har Ganeth, CA's Divine Circus icon): Anointed Blade Maidens and Brides of Ecstasy recruitment cost -30% and recruit rank +3 in the province, upkeep -5%; Cultist capacity +1; Slaanesh corruption +5; income from slaves +15%; public order +10. The Veiled Pavilion (Tor Yvresse, CA's Scented Pavilion icon): Sorceress capacity +1 and recruit rank +3; Winds of Magic reserve capacity +15 for armies in the region and adjacent ones; diplomatic relations +10 with all factions; public order +10. Every (effect, scope) pair is one CA's own buildings use (the builder asserts it). TEST script regenerated. Installed; refcheck 0.

- **2026-12-11, Cult of Pleasure: no Khaine regiments (untested).** A scan of the Cult's 101 recruitable units found Khaine content only in four of CA's Dark Elf Regiments of Renown and in the Coven Assassin's long text (CA's Khainite Assassin text); Murderous Prowess/Mastery (CA's Dark Elf-wide mechanic, 74 units) left as it is. Author: the four RoRs (Sisters of the Singing Doom, Blades of the Blood Queen, The Crows of Khaine, The Hellebronai) are out for the Cult like the Har Ganeth Executioners: build_cult.py KHAINE_RORS in the exclusion set, and druchii_cult_core.lua's no_executioners step locks them (druchii_cult_no_khaine_ror). Coven Assassin: own long text (build_cult_characters.py COVEN_LONG). Cult and Characters packs installed; refcheck 0 for both.

- **2026-12-11, Cult of Pleasure: Coven Guard stats (untested).** Author: the Coven Guard are specialists, halfway between CA's Dreadspears and the Silverin Guard in stats and cost. build_cult.py (after the Coven Guard name block): armour 40 -> 55, melee attack 26 -> 27, leadership 66 -> 70, charge 8 -> 6, bonus hit points 55 -> 57, magic resistance 0 -> 15; own spear druchii_cult_def_spear_coven_guard (19/6/14 -> 21/7/17); cost 450 -> 650, upkeep 113 -> 163. Logged for reversal in docs/COP_GARRISON_LOG.md. Installed; refcheck 0.



- **2026-12-11, Cult of Pleasure: cultist garrisons (untested).** Author: the Cult's garrisons were CA's Dark Elf ones (Dreadspears, Shades, Executioners, Dark Riders: units it can't recruit). Garrison units come only from building levels (no faction column), so build_cult.py section 43 makes Cult-only copies of the major and minor settlement chains and the walls (druchii_cult_settlement_major/minor, druchii_cult_defence_minor/norsca; slot unlocks, city models, downgrade rows and AI synergies copied too, no Dreadspears recruitment). Garrisons keep CA's count per tier (author: normal size): the Cult's Bleakswords and shieldless Darkshards as the line, Devotees and Depraved Cultists, and from tier 2-3 up a few specialists (Coven Guard, Anointed Blade Maidens, Brides of Ecstasy, Daemonettes at tier 5). The Pleasure Cult chain's garrison now uses the Blade Maidens and the Cult's Daemonettes. druchii_cult_recruitment.lua swaps the vanilla buildings the Cult owns or captures (primary slot in place, as CA's Vermintide endgame does) and swaps them back when another Dark Elf faction takes the settlement. Special settlements keep their vanilla garrisons. More Depraved Cultists through a tech: researched only (options in the log). Every change logged in docs/COP_GARRISON_LOG.md. Cult and TEST packs installed; refcheck 0.

- **2026-12-11, Cult of Pleasure: Ghrond's levies (untested).** Author: while the Cult owns Ghrond, Morathi's own city, faction limits +9 Coven Guard, +6 Bleakswords, +6 Darkshards (first asked as +9 Coven Guard on the Rapture Pits in Har Ganeth, moved the same day). Tied to Ghrond's unique Convent of Sorcery (so no tier-4 settlement fallback was needed). The caps are the script's levy bundle values, so druchii_cult_recruitment.lua adds the bonus when the Cult owns Ghrond with the Convent (turn start, on completion, when a settlement changes hands); the Convent shows a Cult-only text line (druchii_cult_effect_ghrond_levies, IsFactionMorathi). Logged in docs/COP_GARRISON_LOG.md. Installed; refcheck 0.

- **2026-12-11, Cult of Pleasure: Purveyor of Excess (untested).** CA's short-victory reward for every Dark Elf lord, Morathi included, is the follower Black Ark Privateer (wh3_dlc29_anc_follower_def_ruthless_captor: slaves captured +50%, captives +40%, post-battle loot +25%, slave income +10%; nothing needs a Black Ark). Author: keep it, but a Cult name and quote. build_cult.py section 44: copy druchii_cult_anc_follower_purveyor_of_excess (same effects, Cult and Cult rebels only), "Purveyor of Excess", quote about slaves and Black Lotus sold across the world; druchii_cult_events.lua listener druchii_cult_purveyor_swap replaces the Privateer when a Cult character gains it. Installed; refcheck 0.

- **2026-12-11, Cult of Pleasure: Beastmasters picture (untested).** Author picked CA's Slaanesh monster-chain picture (slaanesh_military_support_sensuous_caress, the Sensuous Caress chain that recruits Preytons) for all three levels of the Cult's Beastmasters copy (Furies' Roost ... Preyton's Pen), instead of the Dark Elf dragon (dark_elves_beasts). build_cult.py BEASTS_ICON, after the beasts chain copy. Vanilla chain unchanged. Installed; refcheck 0.

- **2026-12-11, Cult of Pleasure: Quintex garrison and victory reward fixes (untested).** Author's test: Darkshards with shields in Quintex's garrison, and the short-victory rewards screen still named the Black Ark Privateer. (1) The Slave Gate copy (druchii_cult_defence_major, major-settlement walls) swapped CA's Darkshards (Shields) for the Cult's shieldless Darkshards (2/3/3); no shield Darkshards are left in any Cult garrison (logged, docs/COP_GARRISON_LOG.md section 5). (2) druchii_cult_events.lua: a pre-first-tick callback points the Cult's short-victory ancillary in CA's victory config (_victory_objectives_ie.config, built on WorldCreated; missions issued in a first-tick callback, reward read again at victory) at the Purveyor of Excess, on every load: new campaigns show it on the rewards screen, every campaign gets it at victory; the swap listener stays as the backstop. Campaigns started before keep the old text on the screen. Installed; refcheck 0.

- **2026-12-12, Cult tech tree Era 1 rework and Cult unit changes (untested).** Author's list:
  (1) The Umbral Pall (CA's Druchii Anointed skill wh3_dlc27_skill_sla_druchii_anointed_unique_8): its Evasion effect
  (wh3_cp1_effect_ability_enable_evasion_sla_devotees, used by that skill only) gets a second unit-set ability row for the
  Depraved Cultists set, as Devoted Murderers' Frenzy; text names both units (build_cult.py, after Devoted Murderers).
  (2) Fixed caps of the Cult's Chaos Warriors and Chaos Knights of Slaanesh 6 -> 3 (cult_unit_copies.FIXED_CAPS).
  (3) Dark Coven's Allure: cost -10% and leadership +4 now also for Bleakswords, Darkshards and Coven Guard (own effects
  allure_cost / allure_leadership on group cult_allure). (4) Draughts of Delirious Delights: physical resistance +6% for
  the faithful instead of leadership +5; Vanguard Deployment (attribute guerrilla_deploy) for Depraved Cultists.
  (5) Initiates of the Coven: + leadership +5 for Devotees and Depraved Cultists. (6) No Fiends in the Cult's tree: own
  set cult_roost_units (Chaos Furies wh3_main_sla_inf_chaos_furies_0, Spawn of Slaanesh) instead of CA's
  sla_furies_spawn_fiends in Feeding the Roost and Spectacles of the Arena; texts without Fiends. (7) Rites of
  Indulgence and Whispers in the Dark swapped spots (Rites now the 300 RP branch head, Whispers the 600 RP child);
  Rites growth +10 -> +15. (8) Feeding the Roost renamed Sorcerous Experiments, new quote (vats, flesh-bending).
  (9) The Sorceress's Pupils: recruit rank +2 for Cultists of Slaanesh instead of Sorceresses; Winds of Magic reserve
  dropped; ward save +6% for the Cultist's battle units (set druchii_tech_set_cult_cultist_hero, filled by the
  Cult-Characters pack; force scope, so it counts when the Cultist fights in an army); Slaanesh corruption +1 from each
  Slaanesh Sorceress and Supreme Sorceress: no subtype-filtered corruption bonus exists, so druchii_tech_tree.lua puts
  the character bundle druchii_tech_bundle_cult_pupils_corruption (wh3_main_effect_corruption_slaanesh_characters,
  character_to_province_own, +1, as the Slaanesh characters' skills) on each of them at turn start and after the
  research (never on turn 1; log "The Sorceress's Pupils"); the tech shows a text-only line. (10) Velvet Diplomacy to be
  replaced by a slave tech: options offered to the author, nothing built. Packs rebuilt: Cult, Cult-Characters,
  Tech-Tree; installed; techcheck clean.

- **2026-12-12, Cult tech tree: Chains of Velvet (untested).** Replaces Velvet Diplomacy (Cult Era 1, druchii_tech_def_0_3_3's
  spot). Author: post-battle captives a bit below the other Druchii, raiding slaves doubled. Captives +10% on every army
  (wh_main_effect_force_all_campaign_captives, faction_to_force_own_unseen; the other Druchii get +15% from Continuous Slave
  Supply plus +10% on Black Arks). Raiding: druchii_tech_tree.lua's raiding listener now takes a rate per tech
  (RAIDING_TECH_RATES: Battle as Business 0.25, druchii_tech_cult_def_0_3_3 0.5; first built at 1.0, author lowered it to +50% the same day) and pays the bonus through the same
  factor; the tech shows the raiding text line at +50%. New quote. Tech-Tree pack rebuilt and installed.

- **2026-12-12, Cult of Pleasure: Coven garrisons (untested).** Author: +1 Depraved Cultists per settlement tier in
  every Cult settlement once The Coven Spreads (Cult Era 2 head) is researched. Twins of the Cult settlement chains
  (build_cult.py 43b, druchii_cult_coven_settlement_major/minor, cult_chain_copy twin=True) with the extra cultists,
  swapped in by druchii_cult_recruitment.lua when the owner has the tech (turn start, capture, research). Details and
  the per-tier table in docs/COP_GARRISON_LOG.md 43b. Garrisons seem capped at 20 units (Quintex). Cult and TEST packs
  rebuilt (TEST knows the twin chain tops); install was blocked while the game ran.
  Same day, reworked before install (author: the cultists must never replace other units, only add where there is
  room): twins per extra count k (druchii_cult_coven<k>_settlement_*), a generated garrison-size table
  (druchii_cult_garrison_sizes.lua) and coven_adjust picking the largest k that keeps the whole garrison <= 20
  (rechecked at turn start, capture, research, building completed). Cult + TEST installed.

- **2026-12-12, Cult tech tree: The Verdant Covens, Draughts fix, Initiates (untested).** Era 2 head renamed The
  Verdant Covens (was The Coven Spreads), new quote; tooltip lines for the Coven garrisons and the jungle (text only).
  Jungle acclimatisation (author): with the tech, the jungle climate has no penalties for the Cult. Climate suitability
  can't depend on a tech, so CA's Cathay way: build_cult.py 43c region bundle druchii_cult_jungle_acclimatised (each
  effect of CA's wh3_dlc20_climate_unsuitable_jungle at the opposite value: construction time -50%, cost -30%, income
  +15%, public order +1, replenishment +8%), put on every Cult jungle region by druchii_cult_recruitment.lua
  (jungle_refresh: turn start, capture, research; settlement:get_climate() as CA's scripts) and removed when the
  region is lost (listener druchii_cult_jungle_lost). Draughts of Delirious Delights: vigour loss reduction -15 (was
  +15: shown red and actually more vigour loss; CA writes it negative). Initiates of the Coven: speed +6% instead of
  experience +20%. The game picked a Coven twin itself when the author captured Petrified Forest; the script put the
  plain chain back at once (log "extra Depraved Cultists 2 -> 0") - the twins can't be kept out of the occupation
  choice, the script is the guard. Cult and Tech-Tree packs installed.

- **2026-12-12, Cult of Pleasure: Supreme Sorceress recruit rank +3 (untested).** Author: a new line in the Cult's
  faction bonuses (druchii_cult_faction_effects, the bundle the faction-select screen lists): "Lord recruit rank: +3
  for Supreme Sorceresses". Own effect druchii_cult_effect_supreme_sorceress_recruit_rank (template: CA's Caravan Master
  rank effect, Cathay tech cth_19, same scope faction_to_faction_own_unseen), agent-subtype links to the lores the Cult
  recruits: Dark Magic, Shadows and the Slaanesh copy (Fire/Death/Beasts are disabled for the Cult). build_cult.py
  section 1. Cult pack installed.

- **2026-12-12, fix: Supreme Sorceress recruit rank did nothing in game (confirmed working in game by the author).** Author: the faction-select screen
  showed the +3, but a newly recruited Supreme Sorceress started at rank 1. Cause: the Caravan Master template used
  faction_to_faction_own_unseen, which only works for Cathay's caravan recruitment. Now CA's pattern for recruited
  characters (Daemon Prince bundle wh3_main_bundle_dae_slaanesh_07): the shown effect at faction_to_province_own_unseen plus
  a hidden twin (..._hidden, priority 0) at faction_to_force_own_unseen, both +3 on recruitment_level for the same three
  subtypes. build_cult.py section 1. Cult pack installed.

- **2026-12-14, vigour check (Naggarond side), fix (untested).** Author: check Malekith/Naggarond for vigour penalties like
  the Cult's Draughts. Scan of every installed Druchii pack (tech, bundle, skill, item and building effects on
  vigour/fatigue; ability phases with fatigue changes): one hit, the generic Era 1 tech Legacy of Nagarythe (all Druchii
  but the Cult) had "vigour loss reduction" +15 (shown red, a real penalty). Now -15 (build_tech_tree.py). Malekith's,
  Kouran's and every other character's skills, units, items and buildings: none.
- **2026-12-14, Black Ark plunder share for Malekith (untested).** Author: 10% of the gold that non-enemy Dark Elf Black
  Arks plunder, paid with the Hanil-Khar Black Ark tribute. Hanil-Khar script (hanil_khar.lua): sacking gold from CA's
  CharacterSackedSettlement context:loot(); battle gold by the faction's treasury before (PendingBattle) and after
  (BattleCompleted), since no event reports it; raiding-stance gold can't be read by a script and isn't counted. Only
  Fleetmasters (wh2_main_def_black_ark, _blessed_dread) of factions not at war with Naggarond, his own included (as the
  tribute). Collected at the moment of plunder (saved value druchii_hanil_khar_fleet_plunder), paid every 4th turn with
  the tribute (also when no Fleetmaster is left). Event text mentions the share. Log druchii_hanil_khar_log.txt.
- **2026-12-14, Cult tech tree and Preytons (untested).** Author's list:
  - The Sorceress's Pupils: the Cultist's picture showed twice (her two variants). The tech names only the first; the
    second gets the ward save from a force bundle (druchii_tech_bundle_mounts_cult_def_0_3_2) the script puts on every
    army, as the Dreadlords' mounts (CULT_HIDDEN_SETS, CULT_MOUNT_BUNDLES, Lua MOUNT_TECHS).
  - Levies of Ghrond: + speed +10% (Bleakswords, Darkshards, Coven Guard).
  - Whispers in the Dark: Slaanesh corruption in adjacent provinces +1 (CA's building effect, in every own province)
    instead of corruption +1.
  - The Verdant Covens: growth +15 (+10) instead of the hero capacity +1.
  - Secrets of the Convent: hero capacity +1 for Cultists and Druchii Anointed (CA's effect), research rate +12% per
    Book of Nagash held by the faction's armies (nine faction bundles, druchii_tech_tree.lua picks the one for CA's book
    count at turn start, after the research and on ScriptEventBookOfNagashUpdated). Winds of Magic cost and caster XP gone.
  - Spectacles of the Arena -> Sorcerous Alterations (new lore): Spawn of Slaanesh melee damage reflection +10% (CA's
    Pusbags stat effect; value from CA's Thousand Claws passive, 10%; author suggested 5), War Hydra (Cult copy only, not
    the Royal Hydra) spell resistance +25% (CA's Rakarth hydra effect). Recruit rank and public order gone.
  - Masked Revellers -> Agents of the Mother (new lore): CA's Shades/Dark Riders reload effect +10% (faster reload,
    green) and speed +10%. Hero upkeep and hero success gone.
  - Blades of Ecstasy: melee attack +4 now also Anointed Blade Maidens and Brides of Ecstasy; their weapon strength +10%
    (was 5) and speed +6% (new).
  - Pleasure Markets: + Depraved Noble and Slavemaster (engineer agent type) hero recruit rank +2.
  - Preytons gone for the Cult: out of the roster (ROSTER_ADDITIONS), no Cult copy (cult_unit_copies FIXED_CAP_SOURCES),
    Beastmasters tier 3 offers no Preyton and is renamed Hydra Pens (was Preyton's Pen), Scourge of Arden out of the
    Cult's Regiments of Renown, army skill Lash Master and Names of Power beasts without them, tech sets without them.
    Every CA Preyton (Slaanesh, Beastmen allied, Monstrous Arcanum, both RoR) excluded (druchii_cult_exclusions) and
    script-locked ("The Cult of Pleasure does not keep Preytons."). Old saves with a Cult Preyton copy in an army will
    not load cleanly (its unit key is gone).
  Packs rebuilt and installed: Tech-Tree, Cult, Cult-Characters, Morathi, Hanil-Khar. techcheck: 100 techs, no repeats;
  refcheck: no new missing references.

- **2026-12-14, Naggarond: Malekith has met every Dark Elf faction at the start (untested).** Author: all Dark Elf
  factions except the Cult of Pleasure. naggarond_faction_mod.lua section 6: on a new campaign's first tick, CA's
  cm:make_diplomacy_available both ways between Naggarond and every living Dark Elf faction (Lokhir, Rakarth,
  Hellebron, Malus, the minor ones), not the Cult. Log line "Malekith knows his kin: met N Dark Elf factions: ..." in
  naggarond_faction_mod_log.txt. Pack repacked and installed.
- **2026-12-14, author's Malekith test.** Kouran's new event image: confirmed perfect. Malekith meeting his kin: works
  for the minor Dark Elf factions (shared vision); Lokhir and Rakarth were met but don't share vision, and the author
  is fine with that (no change).
- **2026-12-14, Black Ark tribute gold shown in the event (untested).** Author: a "Tribute to the Witch King" gold line
  like the slaves'. Not possible as a named treasury-tooltip line: gold is not a pooled resource (no factors), and the
  tooltip only lists per-turn income categories. Instead hanil_khar.lua pays the tribute + plunder share through the
  Black Arks event as a treasury_adjustment payload (cm:create_incident_builder / launch_custom_incident_from_builder,
  as CA's Changeling sacks and treasure maps), so the event shows "+N" gold next to its tribute text; falls back to
  treasury_mod + the plain event if the builder fails. Hanil-Khar pack rebuilt and installed.
- **2026-12-14, Cult of Excess vs Eataine (untested).** Author: they made a non-aggression pact on turn 1 of a Malekith
  campaign; worsen their starting relations a fair bit. build_naggarond_vassals.py: effects "Diplomatic relations: %+n
  with Eataine / the Cult of Excess" (diplomatic_mod + effect_bonus_value_faction_junctions, as the Scourge pact) in
  permanent bundles naggarond_mod_hatred_eataine (on the Cult of Excess) and naggarond_mod_hatred_cult_of_excess (on
  Eataine), -60 each. naggarond_faction_mod.lua section 7 applies them once (saved value
  naggarond_faction_mod_hatred_applied) on the first tick of a new campaign or an existing save; an existing pact is
  left alone. Naggarond pack rebuilt and installed.
- **2026-12-14, Magic Items: two items out of the Cult's rotation (untested).** Author: Cloak of Hag Graef and Armour
  of Living Death should not be in rotation for the Cult of Pleasure. build_magic_items.py: own faction set
  druchii_items_set_dark_elves_not_cult (Dark Elf culture + a remove row for wh2_main_def_cult_of_pleasure, CA's
  "remove" pattern) and both CA item rows overridden with it (nothing else changed). Battle drops and CA's random-item
  picker (ancillary_is_available_to_faction) follow the set; every other Dark Elf faction still gets them. Magic Items
  pack rebuilt and installed.
- **2026-12-14, Magic Items: the Cult's replacements (untested).** Author: open the Rod of Command to the Cult; explore
  the Slaaneshi Familiar for the Cult; add a Soulstone (Cult only, arcane item, strong miscast protection, author's lore
  text). Found: the Rod of Command and the Slaaneshi Familiar are already the Cult's since 2026-11-25 (build_cult.py
  section 26: Slaanesh item / follower sets copied + the Cult; CA's followers script offers the Familiar to any
  character on CharacterRankUp after turns in enemy regions, 8%, and the game only grants what the faction set allows,
  CanFactionUseAncillary). A duplicate Rod override briefly added to the Magic Items pack was removed again.
  New: Soulstone druchii_items_anc_arcane_item_soulstone (build_magic_items.py): copy of CA's Tome of Furion row, set
  druchii_items_set_cult_of_pleasure (the Cult only), score 145 (as the Armour of Living Death), drops normally,
  generic arcane icon, effect wh_main_effect_character_stat_miscast -35 (author: first -50, then -35; CA's strongest use: Mother Ostankya's -50;
  items use -10/-15; only overcast spells can miscast, base 0.5). Magic Items pack rebuilt and installed.
- **2026-12-14, Magic Items: Demon Dagger and Wyrd-spawn Familiar, Cult only (untested).** Author picked from 10
  options each (author's lore texts). build_magic_items.py, both in set druchii_items_set_cult_of_pleasure:
  Demon Dagger druchii_items_anc_weapon_demon_dagger (option 5 "Soul Feast"): copy of CA's Venom Sword row (weapon,
  drops, score 100); attacks cause Spirit Leech (CA's effect from the Dagger of Souls) and Inevitable End (from
  Heartseeker). Wyrd-spawn Familiar druchii_items_anc_follower_wyrd_spawn_familiar (option 1 + a medium option 2):
  copy of CA's Power Familiar row (follower that drops after battles, any character), own type with the Power
  Familiar's icon, score 100; all enemies permanently Revealed in battle (CA's Lahmian Spy effect and scope), ambush
  defence +20%, ambush success +10% (army, character_to_force_own_alt_text). Magic Items pack rebuilt and installed.
- **2026-12-14, Magic Items: Dark Feather's Cloaks (untested).** Author: a standard in all but name (as CA's Empire
  Dragon Hide Cloaks), Raven Herald lore, Dark Riders only; picked option 5 limited to the unit itself (Stalk) + option
  8 (Causes Fear, Discouraged attacks). build_magic_items.py: copy of CA's Banner of Murder (Dark Elf standard, drops
  normally, score 80, every Dark Elf faction incl. the Cult), Dragon Hide Cloaks icon; own banner + bundle (CA's
  attribute / contact enables at character_to_character_own_banner) and own unit set druchii_items_dark_riders
  (Dark Riders, Shields, Repeater Crossbows; not the Raven Heralds RoR) in banners_permitted_unit_sets. Own lore text.
  Magic Items pack rebuilt and installed.
- **2026-12-14, Cult tech tree batch (untested).** Author's list; cult_tech_tree.py unless noted.
  Secrets of the Convent: research text now flat ("+12 for each Book of Nagash", CA's research effect has no %; the
  bundles were already flat) + Sacrifice to Slaanesh cost -33% (new effect, ritual junction percentage_cost_mod in the
  Cult pack, build_cult.py, CA's bonus id from its rite cost effect). Depraved Noble recruit rank +2 moved from Pleasure
  Markets to Gilded Invitations. Sorcerous Alterations: + Sorceress recruit rank +2 (CA's effect, agent type wizard, so
  the Cult's Slaanesh Sorceresses too). Thralls of Desire: + slave diktats one turn longer (new effect, CA's payload
  duration bonus effect_bundle_duration_mod as Dechala's, junctions on the three Cult diktats in the Cult pack); the
  diktats' base duration 6 -> 5 (DIKTAT_TURNS), Flesh Markets pays 5 times, 6 with the tech (druchii_cult_events.lua
  section 14). Daemonic Courtesans: + Winds of Magic cost -1 for Lore of Slaanesh spells (per-spell cost_mod junctions,
  12 spells, as CA's flat Shadows/Dark cost effect; new builder kind 'ability' in build_tech_tree.py). Silken Daggers:
  + relations +5 with the Dark Elves and CA's "Humans" (Empire, Bretonnia, Kislev, Cathay, Tilea/Estalia). Agents of the
  Mother: + the Stalking stance for every army (CA's wh3_dlc26_effect_enable_stance_stalk_skarsnik, stance-level, as
  Skarsnik's faction bundle / Dechala's gift; the stance icon is the game's own, not changeable in data). Festivals of
  Ruin renamed Revels of the Dark Prince (own lore): only while Sacrifice to Slaanesh lasts, a faction bundle
  druchii_tech_bundle_cult_revels (Slaanesh corruption +2 own provinces / +1 adjacent; leadership +10 and ward save +10%
  for Druchii Anointed, Anointed Blade Maidens, Brides of Ecstasy, Cultists, Sorceresses, Supreme Sorceresses and
  Morathi: sets cult_revels_vanilla, cult_brides, cult_revels_characters filled by the Characters pack); the tech card
  shows text lines. Script druchii_tech_tree.lua (Revels section) puts the bundle on with the rite bundle's remaining
  turns on rite completion, Cult turn start and research. The old permanent Festivals effects (Brides ward +5%,
  corruption +1) are gone. Bolts Dipped in Nectar (author picked option 2 of 5): hits by
  Devotees of Slaanesh (Crossbows) and Darkshards inflict the contact phase "Sweet Exhaustion"
  (druchii_tech_phase_cult_sweet_exhaustion: copy of CA's Sticky Webs, 15 s, extra vigour loss 0.01, leadership -8,
  enemies only, no slow, Acquiescence's Slaanesh icon; new CULT_PHASES in cult_tech_tree.py, made by build_tech_tree.py;
  CA's gnoblar poison contact effect as template). Tech-Tree, Cult and Cult-Characters packs rebuilt and
  installed; techcheck OK.
- **2026-12-15, Cult tech tree batch 2 (untested).** Author's list; cult_tech_tree.py. Frenzied Throng: charge 15 -> 18%,
  speed 5 -> 6%, + Causes Fear for Devotees and Depraved Cultists (CA's Corsairs' unit-set attribute effect). Initiates
  of the Coven: speed removed; + Depraved Cultists casualty replenishment +6% (campaign, CA's unit-set bonus
  replenishment_percentage_bonus, as its High Elf tech). The Coven Ascendant: Winds of Magic 10 -> 6, + local
  recruitment capacity +1 (wh_main_effect_unit_recruitment_points, faction_to_province_own as CA's techs). Seductive
  Diplomacy: + hero recruitment cost -15% (stacks with Whisperers in Every Court's -15%) + the Slaanesh corruption from
  each Slaanesh (Supreme) Sorceress, moved from The Sorceress's Pupils (PUPILS_TECH now druchii_tech_cult_def_2_3_0 in
  cult_tech_tree.py and druchii_tech_tree.lua; the character bundle is now titled "Seductive Diplomacy"). The Verdant
  Covens: growth 15 -> 10. Processions of Pleasure: raiding-stance replenishment idea dropped
  (author). Trade Princes renamed Fleshmarket Connections: + slaves per turn from Dark Elf ports, Landing / Harbour /
  Port +5 / +10 / +15 (own copy druchii_tech_effect_cult_port_slaves of CA's building slave effect, same factor
  def_slaves_buildings; building rows behind the context Owner.IsTechnologyResearched("druchii_tech_cult_def_2_2_0"));
  tariffs +10% and income +5% unchanged; a text line on the tech. Building browser (author): the Coven
  copies of the Cult city stay (no change was made to them; the layout difference the author saw isn't from a build).
  Tech-Tree pack rebuilt and installed; techcheck OK.
- **2026-12-15, Cult Era 3, Processions branch (untested).** Author picked from 10 options per tech (cult_tech_tree.py).
  Processions of Pleasure: + magic item drop chance from battle +10% (CA's ancillary drop effect, its tech scope; items
  only, CA has no follower-chance effect). Ecstatic Numbness: physical resistance 5 -> 6% (stacks with Draughts of
  Delirious Delights' +6%), + missile resistance +10% for Devotees and Depraved Cultists. Chaos-Touched Champions:
  + Chaos Warriors of Slaanesh unit capacity +3 (the Cult's fixed cap 3 -> 6): effect row in the Tech-Tree pack,
  unit_cap junction on the Cult's copy druchii_cult_chs_inf_chaos_warriors_msla in build_cult.py section 41. The
  Depraved Court renamed "Placeholder 1" for now; its Depraved Noble rank +2 removed (Gilded Invitations has it); lords'
  leadership +5 stays. Tech-Tree and Cult packs rebuilt and installed; techcheck OK.
- **2026-12-15, Cult Era 3, Fleshmarket branch part 1 (untested).** Eyes Among Partners: relations +5 with all factions
  dropped (author: the trade partners' visibility is big enough alone). Seekers' Chase: + charge bonus +10% for Seekers
  of Slaanesh and Pleasureseekers. Fleshmarket Connections and Gifts for the Pens: new options asked for. Tech-Tree pack
  rebuilt and installed.
- **2026-12-15, Cult Era 3, Fleshmarket branch part 2 (untested).** Fleshmarket Connections: Slavemaster hero capacity +1
  (agent type engineer, the Slavemaster only, as the Characters pack's own cap effect) instead of tariffs +10% (tariffs
  are already +25% from Era 1-2); income +5% and port slaves stay. Gifts for the Pens: + Scourgerunner Chariots missile
  strength +10% (CA's Scourgerunner set). Tech-Tree pack rebuilt and installed.
- **2026-12-15, Chaos-Touched Champions: cap dropped (untested).** Author reconsidered the Chaos Warriors of Slaanesh unit
  capacity +3 (maybe later): removed (effect row and the Cult pack's unit_cap junction); instead speed +6% for Chaos
  Warriors of Slaanesh. The Cult's fixed cap stays 3. Tech-Tree and Cult packs rebuilt and installed.
- **2026-12-15, Cult tree research costs.** Author: the Cult's tree should cost as the modded Dark Elf one. Checked all
  52 Cult nodes against the Dark Elf node on the same spot: 51 already matched; Revels of the Dark Prince had CA's
  Festivals of Ruin cost 600, now 800 as the Dark Elf tech there ('cost' in CULT_CHANGES). Tech-Tree pack rebuilt.
- **2026-12-15, The Voiceless Ones (untested).** Placeholder 1 (was The Depraved Court) renamed The Voiceless Ones, own
  lore (tongueless Coven Guard). Leadership +5 now for Coven Guard and Depraved Nobles only (was all lords and embedded
  heroes): sets cult_coven_guard (Cult pack, the Dreadspears copy) and cult_noble_hero (Noble on foot, the card) +
  hidden twin cult_noble_hero_other (mounted variants 1-4, force bundle druchii_tech_bundle_mounts_cult_def_2_1_3, added to
  MOUNT_TECHS in druchii_tech_tree.lua). Coven Guard armour +10. Coven Guard faction cap +3: the Cult script's levy caps
  (druchii_cult_recruitment.lua section 6, VOICELESS_LEVY_BONUS; its card locks read the script's caps, so a DB cap effect
  alone wouldn't lift the lock), refreshed on research; a text line on the tech. build_cult_characters.py: the tree's
  set block moved below the Noble's copy. Tech-Tree, Cult and Cult-Characters packs rebuilt and installed.
- **2026-12-15, The Voiceless Ones: cap dropped (untested).** Author: Ghrond's Convent already raises the Coven Guard cap,
  so the tech's +3 (script) is gone again (VOICELESS_LEVY_BONUS and its research listener removed from
  druchii_cult_recruitment.lua); instead Coven Guard melee attack +6 and melee defence +6. The tech now: leadership +5
  (Coven Guard, Depraved Nobles), Coven Guard melee attack +6, melee defence +6, armour +10. Tech-Tree and Cult packs
  rebuilt and installed.
- **2026-12-15, The Voiceless Ones: leadership dropped (untested).** Author: the leadership +5 line removed, with what only
  it used (Noble sets cult_noble_hero / _other, the hidden twin's army bundle and its MOUNT_TECHS entry). The tech now:
  Coven Guard melee attack +6, melee defence +6, armour +10. Tech-Tree and Cult-Characters packs rebuilt and installed.
- **2026-12-15, Gilded Invitations: High Elf relations from Slaanesh corruption (untested).** Author: the fixed High Elf
  relations +10 replaced. Per High Elf faction (18 listed, cult_tech_tree.py SEDUCTION_HEF_FACTIONS): average Slaanesh
  corruption over its regions / 10, rounded up (max +10, no regions = 0), both ways. Data: one diplomacy effect per High
  Elf faction (faction junction, on the Cult) + one towards the Cult (on the High Elves); two empty faction bundles
  (druchii_tech_bundle_cult_seduction / _seduced). Script (druchii_tech_tree.lua, last section): at the Cult's turn start
  and after the research, custom bundles with add_effect for values above 0; skips when the saved state is unchanged.
  The tech shows a text line ("up to %+n, rising with the Slaanesh corruption"). Tech-Tree pack rebuilt and installed.
- **2026-12-16, Seductive Diplomacy trimmed (untested).** Author: relations +5 with all and loyalty +1 dropped; hero
  action success +10% added. The tech now: Slaanesh corruption from each Slaanesh (Supreme) Sorceress, hero recruitment
  cost -15%, hero action success +10%. Tech-Tree pack rebuilt and installed.
- **2026-12-16, Bloodwrack Visions: random visions (untested).** Author: + a script feature, human Cult only. At its turn
  start, 6% per Bloodwrack Shrine in its armies (vanilla or Cult copy; garrisons not counted). On a hit, a random faction
  (alive, holds regions; not the Cult, rebels, quest-battle or invasion/incursion factions) has every region made visible
  in the shroud (cm:make_region_visible_in_shroud, lasts about a turn), and a located message names it (primary line =
  factions_screen_name_<target>; click goes to its capital). Tech text line added; ward save and upkeep unchanged.
  druchii_tech_tree.lua (last section), cult_tech_tree.py VISIONS_LOC. Tech-Tree pack rebuilt and installed.
- **2026-12-16, Mantles of the Coven (was Whisperers in Every Court; untested).** Author: redone as lore auras for the
  Cult's Sorceresses (35 m) and Supreme Sorceresses (55 m), same values: Lore of Shadows "Veil of Shadows" (allies gain
  Stalk), Lore of Dark Magic "Quickening Darkness" (ability recharge -15, CA's sign: negative = faster), Lore of Slaanesh
  "Bliss of the Dark Prince" (heal 0.15% of hit points a second). Six passives copied from CA's Shadow Banner
  (wh3_dlc29_unit_passive_provide_aoe_stalk) with own range/phase fields; icons from Prismatic Plurality / Blood Oath.
  The tech shows three text lines (no unit cards); the switches are in the force bundle druchii_tech_bundle_cult_auras,
  put on every Cult army through MOUNT_TECHS (turn start, research, new army). Sets: Tech-Tree pack (Dark, Shadows) and
  Cult-Characters pack (Slaanesh copies). Hero action success +10% / hero cost -15% gone from this slot. Tech-Tree and
  Cult-Characters packs rebuilt and installed.
- **2026-12-16, Converts of the Battlefield (was Cultists of Desire; untested).** Author: redone (Cultist rank +2,
  corruption action +1 and Slaanesh corruption +1 gone). After a battle won by a Cult lord who led it (first attacker or
  defender in CA's pending battle cache), chance 20% + Slaanesh corruption in the region / 5 (max 40%; at sea 20%) that a
  Depraved Cultists unit (druchii_cult_inf_depraved_cultists) joins the army if it has under 20 units
  (cm:grant_unit_to_character). Human and AI Cult; the human gets a located message. Never on turn 1. + post-battle loot
  +15% (CA effect, faction_to_character_own_unseen). Siege option declined by the author (CA's siege rework is coming).
  druchii_tech_tree.lua (last section), cult_tech_tree.py CONVERTS_LOC. Tech-Tree pack rebuilt and installed.
- **2026-12-16, Converts of the Battlefield fixed (untested).** Author: the two converts lines merged into one; post-battle
  loot +15% replaced by casualties captured post-battle +15% (slaves; stacks with Chains of Velvet's +10%).
- **2026-12-16, Cult Era 4 reworked (untested).** Author: to the Dark Elf tree's format, three lines per tech, the two
  empty end slots filled (CULT_OWN wh2_main_tech_def_3_2_1 / druchii_tech_def_3_3_2, nodes and links copied from the
  Dark Elf ones). Empire of Pleasure: growth -> savanna acclimatisation (build_cult.py 43d SAVANNA_BUNDLE, CA's
  unsuitable-savanna penalties reversed; druchii_cult_recruitment.lua jungle_refresh handles both climates, + research
  listener). New: The Velvet Shades (Shades: poison attacks via CA's wh_main_unit_contact_poison, rank +2, melee attack
  +5), Chosen of the Dark Prince (Chaos Warriors of Slaanesh: armour +10, melee attack +5, rank +2). Third lines added:
  Anointed Host (Maidens/Brides upkeep -10%), Perfect Excess (their AP damage +15%), Palaces of Indulgence (Cult
  building construction -15%), Wealth Beyond Measure (lord/hero upkeep -15%), Daemonic Hosts (ward save +10%), Morathi's
  Favour (lord/hero leadership +10), Sorcerous Supremacy (spellcaster XP +25%).
  Climate popups: human Cult, on researching The Verdant Covens or Empire of Pleasure, CA's dialogue_box with a
  checkbox_toggle ("Do not show this again", remembered in druchii_tech_tree_popups.txt next to the logs); falls back to
  an event message. Tech-Tree and Cult packs rebuilt and installed.

- 2026-12-16 (climate popup padding): the author saw the climate popup in game via TEST; its text sat flush with the
  top edge, so the popup text now starts with a blank line (druchii_tech_tree.lua popup_dialog). Tech-Tree pack rebuilt
  and installed. Era 5 (Dark Elf and Cult) stays locked until at least update 9.1.

- 2026-12-16 (Cult Era 4, second pass, untested): Converts of the Battlefield + Depraved Cultists upkeep -15%;
  Mistresses of the Convent -> Riders of Excess (Cold One Knights, Chaos Knights of Slaanesh, Pleasureseekers: charge,
  melee attack, melee defence, recruit rank); Palaces of Indulgence: own Pleasure Cult building set and cost effect
  (CA's line named the Cult of Khaine); Sorcerous Supremacy: miscast and per-spell cooldown for the Sorceresses and
  Morathi (new builder kind 'set_ability', force bundle via MOUNT_TECHS) and Gate of Slaanesh +1 use (junction in
  cult_gates.py: Characters and Morathi packs); Night of a Thousand Pleasures: +1 Chaos Warriors / Daemon Prince cap per
  rite after research (Cult pack: druchii_cult_night_caps, druchii_cult_night_rites); Endless Debauchery replaced on
  CA's node: rite cooldown -5 (ritual junction in the Cult pack), Daemonette/Exalted caps x2 (update_den_caps);
  Morathi's Favour: Gilded Invitations' corruption relations for 23 Dark Elf factions (SEDUCTION_GROUPS). Tech-Tree,
  Cult, Cult-Characters, Morathi and TEST packs rebuilt and installed.

- 2026-12-16 (untested): Morathi added to Mantles of the Coven's Shadows Supreme set (cult_aura_shadow_supreme). The
  Slavemaster's own Whiplash! (druchii_cult_character_abilities_slaver_whiplash, copied for the Dark Elf Slavemaster by
  slavemaster_vanilla.py), every bonus halved; Hunter's Trap level details ranks 4/7/10. Tech-Tree, Cult-Characters and
  Units packs rebuilt and installed.

- 2026-12-16 (untested): Chosen of the Dark Prince removed (Cult node collided with CA's Endless Debauchery). Seductive
  Diplomacy: Morathi (wh2_main_def_morathi) in PUPILS_SUBTYPES. Kouran: Iron Rule rank 5, Only the Strongest rank 9.
  Cult victory (druchii_cult_events.lua section 17): extra short/long listeners for the Cult's Daemonette copy and
  Slaanesh Sorceresses; new campaigns get long objectives druchii_cult_victory_hoeth_long (Dark Library of Hoeth) and
  druchii_cult_victory_itza_long (own Itza, 100 Slaanesh corruption), CA's two Khaine listeners removed there.
  Tech-Tree, Cult and Kouran packs rebuilt and installed.

- 2026-12-16 (untested): NEW pack Druchii_Dilemmas_MOD (build_dilemmas.py + dilemmas.lua). 18 of CA's WH2 Dark Elf
  loyalty dilemmas (generate off, never triggered in WH3) copied to druchii_dilemma_* keys with CA's choices and
  payloads (loyalty kept), no CND conditions; triggered by script for human Dark Elf factions, turn 10 then every 12
  (never on a Hanil-Khar or Decrees turn), at a random non-leader Lord with an army; no repeats until the pool is used.
  Pools: All Along the Watchtowers only Naggarond, Har Ganeth, Hag Graef; Black Council (negative) not Naggarond or
  the Cult; Black Dragon Egg and Sorcerer Delinquent not Naggarond (Malekith himself); Blessing of Khaine not the Cult;
  Insurgents only Naggarond; Price of Treachery, A Tribute, Assassin!, The Alchemist, The Audience, Curse of Kurnous,
  The Dagger, The Hermit, The Relic, The Statue, The Traitors, Wrongly Accused? for all. Cult text variants (_cult):
  Black Dragon Egg and Sorcerer Delinquent (Malekith as Morathi's son), Wrongly Accused? (the Cult's court). Left out:
  Contest of Claws, Dark Crag, Stitch-Up, Sunless Seas, The Purge, positive Black Council (Naggarond's Decrees do it),
  The Beastmaster. TEST step 11: dilemmas from turn 2, one per turn. Dilemmas and TEST packs built and installed.

- 2026-12-16 **CRASH 12** (new Cult campaign, loading screen, `Warhammer3.exe+0x2453d7f`, 2 dumps): inside the Cult's
  pre-first-tick long-victory swap (victory_long_objectives: table.concat + string.find over CA's objective conditions,
  a new objectives table). Rewritten to compare strings only and edit CA's objective tables in place: fixed (author).
- 2026-12-16 (untested): climate popups once per campaign + queued + tick tracked by clicks (Tech-Tree script). Cult
  long victory Nagarythe -> Gaean Vale (CONTROL_N_REGIONS_FROM, loc mission_text_text_druchii_cult_victory_gaean_vale_long).
  Hanil-Khar: Cult excluded (vassal tribute, fleet tribute, plunder share). Techs: Perfect Excess + brides_ward 6;
  Supreme Indulgence + wh_main_faction_xp_increase_generals 2; The Velvet Shades + ambush attack success 10;
  Daemonic Hosts + druchii_tech_effect_cult_possession_upgrade (Cult pack: druchii_cult_unit_abilities_possession_upgraded,
  set druchii_cult_set_possession, disable/enable junctions). Tech-Tree, Cult, Hanil-Khar packs built and installed.

- 2026-12-16 Cult landmarks (build_cult.py CULT_LANDMARKS, generalised for chains not named like their level):
  druchii_cult_special_har_ganeth_pits_of_agony (Fiery Pits; Executioner lines -> Coven Guard via
  druchii_cult_set_coven_guard, new druchii_cult_effect_agent_recruitment_xp_coven_assassin) and
  druchii_cult_special_shrine_of_asuryan_flame_of_excess (Corrupted Flame; Slaanesh corruption only). Laurelorn def
  landmark added to cult_unit_copies VANILLA_BUILDING_PREFIXES (Cult Darkshards copy). druchii_cult_recruitment.lua:
  LANDMARK_SWAPS / swap_landmark in convert_barracks, listener druchii_cult_landmark_returned. Untested.
- 2026-12-16 Cult landmarks 2: druchii_cult_special_itza_desecrated_altar, druchii_cult_special_pyramid_of_bound_souls,
  druchii_cult_special_nagashizzar_cursed_pit_rites (replacing wh2_main_special_itza_emerald_pools,
  wh2_main_special_pyramid_of_nagash_other, wh2_dlc14_special_nagashizzar_other for the Cult). New sets
  druchii_cult_set_spawn / druchii_cult_set_daemonic, effects druchii_cult_effect_building_unit_xp_levels_spawn /
  druchii_cult_effect_recruitment_cost_daemonic. Lua: LANDMARK_SHARED / LANDMARK_BACK_DEF. Untested.
- 2026-12-16 Cult region landmarks (Zlatlan, Sorcerers' Islands: no landmark slot): build_cult.py REGION_LANDMARKS
  region bundles + set druchii_cult_set_coldblood_pens; Lua REGION_LANDMARKS / region_landmark_refresh (called from
  jungle_refresh), tier 3+ while the Cult owns the city. Untested.
- 2026-12-16 Magic items: Banner of Nagarythe on the not-Cult faction set (build_magic_items.py).
- 2026-12-16 CRASH 13: turn-1 Military Alliance message crash; start_diplomacy hides wh_event_category_diplomacy messages for 2 s.
- 2026-12-16 CRASH 13 fix 2: first-tick set-up hides wh_event_category_character / _agent messages for 2 s (script-made heroes' recruited messages crashed on click).
- 2026-12-16 CRASH 13 fix 3: naggarond_faction_mod.lua Slavemaster swap hides character/agent messages for 2 s.
- 2026-12-16 CRASH 13 fix 4: Ghrond Minor Cult incident not sent (target-less copy of CA's region-targeted intro); first-tick set-up also hides province messages (Quintex demolition).
- 2026-12-16 Ghrond: Minor Cult placement removed; new campaign sets Ghrond province Slaanesh corruption to 60 (seed_ghrond_corruption) with a plain popup (build_cult.py section 39 reworked).
- 2026-12-16 Quintex start building: Cultist Gathering (tier 1) instead of Den of Indulgence (tier 2).
- 2026-12-16 Workshop bundle: build_bundle.py merges the 14 packs into Druchii_Ascendant.pack (working title); description draft in docs/WORKSHOP_DESCRIPTION.md. Local test build only, not uploaded.
- 2026-12-17 CRASH 14 (Cult building completion, `+0x244a7df` / `+0x244b607`, null event objects) fixed, confirmed by the author: the Cult's six BuildingCompleted listeners (den caps, Ghrond convent, Coven garrisons, rite unlock, long victory, plus the interim shared reader) replaced by one listener (`druchii_cult_building_completed`, condition `true`, live only in the Cult's turn) whose handler schedules `on_cult_building_completed` reactions 0.3 s later, outside the event. Test-only listener logger + bisect builds kept in the masters' `_bundle/debug/` (not published).
- 2026-12-17 Workshop bundle renamed: "Vengeance of Naggaroth", `Vengeance_of_Naggaroth.pack` (was Druchii_Ascendant). build_bundle.py now rebuilds each separate pack from its folder first and replaces the masters .pack (and the data copy) when its files changed, so the separate packs stay current for a later split.
\n
- 2026-12-17 (untested) Cult of Excess: Arathar's 2 added Dark Riders -> 3 Depraved Cultists (reverted the same day: the author meant Bael'Sammon's army, see below). Dilemmas: Cult schedule turn 12 + every 6; Cult Sorcerer Delinquent text + Naggarond relations payloads instead of loyalty (build_dilemmas.py CULT_PAYLOADS / POOL_TARGETS, dilemmas.lua target_faction).
- 2026-12-17 red-line audit (Morathi, Supreme Sorceresses): every Cult red-line skill shows the vanilla unit and the Cult's copy (duplicate cards: Bleakswords, Darkshards, Dreadspears, Sisters, Daemonettes, Seekers, Cold Ones, Chaos Warriors/Knights, Pleasureseekers, Medusa, Shrine), because the shared sets list vanilla units and the characters pack adds each copy next to them (cult_unit_copies.add_copies_to_own_sets). Also listed: units the Cult can't recruit (Reaper Bolt Throwers, Darkshards (Shields), the vanilla Witch Elves/Sisters/Hydra, and in Daemonologist / Bound in Rapture every Khorne, Nurgle and Tzeentch daemon plus Dechala's). The Cult can recruit only from its own chains (barracks, beasts, coldones), the Pleasure Cult chain and the vanilla riders/exiles/order/sorcery chains.
- 2026-12-17 (untested) Cult of Excess: Bael'Sammon's army (the second starting army) loses its Dark Riders and gets 3 Depraved Cultists (druchii_cult_start.lua reshape_bael_sammon_army); Arathar's army restored.
- 2026-12-17 (untested) Red line, option A (author): cult_army_skills.py cuts every set to CULT_UNITS (the Cult's copies, the vanilla units it fields, its roster's Regiments of Renown; the Royal Hydra wherever the War Hydra is) and reuses no vanilla set; Lash Master's Medusa reload gets its own set (druchii_cult_set_lash_master_2); Daemonologist / Bound in Rapture list only the Cult's daemons; Dark Dalliance no longer uses CA's sla_daemonettes. Morathi pack now depends on the Cult pack.
- 2026-12-17 (untested) Dilemmas: the Cult's 14 CA dilemmas all have Cult variants (A0-A14: Sorceress-first target, texts, no loyalty, Discontent bundles for CA losses of 3+, Cult copies of CA's loyalty bundles, Egg/Sorcerer Naggarond relations, Price of Treachery corruption, Khaine statue) and 6 new Cult-only dilemmas (B3, B4, B5, B6, B10, B18), data in _build_scripts/dilemmas_cult.py; unit rewards granted by dilemmas.lua (GRANTS + DilemmaChoiceMadeEvent); target lists (first alive: Cathay for Silks).
- 2026-12-17 (untested) Malekith faction screen: the `!!Druchii_Malekith_MOD_faction_screen.pack` fix had dropped out of the launcher's load list when the list moved to the bundle; re-added (it can't go into the bundle: Mixu's file).
- 2026-12-17 (untested) Slavemaster voice: agent_subtypes.audio_voiceover_actor_group = CA's Dreadlord voice for the Cult's Slavemaster (build_cult_characters.py) and, through slavemaster_vanilla.py, the Dark Elf one; the inherited High Beastmaster voice called him "High Beastmaster".
- 2026-12-17 (untested) Cult tech icons: cult_tech_tree.CULT_ICONS, 42 Cult techs (Eras 1-4 incl. Revels of the Dark Prince and Endless Debauchery) get CA Slaanesh or fitting Dark Elf icons, each once; build_tech_tree.py asserts the icon exists in CA's data and no repeats.
- 2026-12-17 CRASH 15 (untested fix): a new Cult campaign crashed while loading, the log ending right before Bael'Sammon's army step (first-tick remove_unit_from_character / grant_unit_to_character on the Cult of Excess's second army). The step now runs at the Cult of Excess's first FactionTurnStart (flag druchii_cult_bael_sammon_pending), logging each call.
- 2026-12-17 (untested) Red line RoRs: CULT_UNITS lists only the Cult's hireable RoRs (minus the six ROR_REMOVED), so The Hellebronai, Bolt-fiends, Singing Doom etc. no longer show; Names of Power Flayed set without Singing Doom.
- 2026-12-17 (untested) Bael'Sammon's army back on the first tick (author: Arathar's army is right on turn 1), written like reshape_army (Morathi): no force-list walk or unit-list read, fixed Dark Rider keys removed by key, calls logged.
- 2026-12-17 (untested) Malekith construction cost: CA's -15% kept (author's choice) instead of zeroed, in the vanilla innate skill and in druchii_malekith_skill_innate; the faction screen showed the zeroed row as a red "+0%".
- 2026-12-17 Malekith construction -15%: confirmed in game by the author. Red line RoRs: confirmed fixed.
- 2026-12-17 (untested) Cult root tech: The Cult Settles (druchii_tech_cult_def_0_0_0) researched by script on the first tick if the Cult lacks it; the startpos only had the vanilla root researched, so the Cult had to research its copy.
- 2026-12-18 (untested) DLC ownership: druchii_dlc_ownership.lua (Druchii_Units_MOD) locks the mod's copies of DLC units and characters for human players without the DLC (Queen & Crone, Shadow & Blade, Tides of Torment Dechala/Sayl, Champions of Chaos; from CA's ownership tables), and the starting armies/heroes, Kouran and Converts of the Battlefield use base stand-ins for them. AI unaffected. TEST step 12 reports ownership; TEST_DLC_MISSING fakes a missing DLC. Workshop page has a DLC section.
- 2026-12-18 (author) DLC ownership revised: the mod's own heroes and lords (Slavers, Depraved Nobles, Supreme Sorceresses of Slaanesh, Slavemaster, Kouran) are not gated, though built from DLC characters; only the unit copies, Morathi's starting Devotees/Anointed, Malekith's Doomfire Warlocks and the Converts unit are.
- 2026-12-18 (author confirmed) CRASH 16 fix: string.find with its fourth (plain) argument damages the game's Lua state (Cult turn-2 crash whenever a court dilemma picked a Lord; CRASH 12 too). All five uses (dilemmas Lord pick, Cult events x2, Cult recruitment, tech-tree Visions) now use a two-argument contains(). Also: the tech tree's UnitTrained handler called a method units don't have (unit:military_force() now, pcall); the Cult root tech is researched once per campaign; dilemmas.lua logs each step and writes its log before out().
- 2026-12-20 (untested) Cult confederation: the Cult of Excess and Cult separatist exceptions removed from druchii_cult_start.lua section 10 (Morathi confederated the Cult of Excess in the author's campaign); the Cult can't confederate any Dark Elf faction. Vengeance bundle rebuilt and staged for upload (not uploaded).

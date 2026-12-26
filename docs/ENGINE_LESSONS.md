# TW:WH3 engine lessons (all factions)

Facts learned from in-game tests and CA's data while building these mods. Each point says what
works, what doesn't, and the CA pattern to copy. Add new lessons with the date and the test that
proved them; mod-specific history belongs in `Faction_<Name>/docs/MOD_HISTORY.md`.

## Testing and crashes
- **Launcher "override" checkbox** (under savegames) broke loading during tests. When a mod
  crashes on load, check launcher/save settings first, then test a new campaign with only that
  mod enabled.
- **Never trigger script dilemmas for AI factions** (`cm:trigger_dilemma`): the AI never answers
  and the end turn stalls at that faction's next turn start. Apply the AI's choice directly.
  `cm:trigger_incident` is a no-op for AI factions.
- **Turn-1 load:** don't change characters (effect bundles, skills) and then read/kill/spawn
  characters in the same tick. Iterating `faction:character_list()` after `cm:kill_character` in
  the turn-1 load crashed natively. Turn-1 `FactionTurnStart` fires during loading, before
  Continue. New-campaign first-tick callbacks run before every-load ones.
  Giving ancillaries (`cm:force_add_ancillary`, 16 items/followers) to a lord in a turn-1 load where another
  character was killed likely did it too (Faction_Dark_Elves CRASH 11, same address `+0x1cba448`; fix untested).
- **Don't copy a CA incident that CA sends with a target and send it without one.** A target-less copy of CA's Minor
  Cult intro (`wh3_main_minor_cult_intro`, region-targeted, `ui_image` minor_cult) crashed the game whenever its World
  Events entry was hovered or opened (`Warhammer3.exe+0x1eb7d2c`, null read at 0x8; Faction_Dark_Elves CRASH 13). For a
  plain script popup copy `wh2_main_incident_intercontinental_diplomacy` (no option rows, no payload,
  `cm:trigger_incident`). A World Events tooltip crash can sit in any entry: list the entries and remove suspects.
- **Do no work inside a mod's `BuildingCompleted` listeners for the player's buildings.** Reading the event in a
  mod condition (`context:building()`, even once, in a pcall, objects kept referenced), or just running several mod
  conditions in the same dispatch, left the event's objects null for the next native read, ours or CA's
  (`Warhammer3.exe+0x244a7df` `context:building()`, `+0x244b607` `context:garrison_residence()`; Faction_Dark_Elves
  CRASH 14). It hit buildings finished by construction (the player's pre-turn phase, before its `FactionTurnStart`) and
  instant (slave) builds; AI buildings and turns with no completion were fine. Removing `cm:model()` calls from the
  conditions did not help. What worked: ONE listener, condition the literal `true` (CA's dispatcher then calls no Lua
  for it), added at the faction's `FactionTurnStart` and removed at its `FactionTurnEnd` (so it sits after CA's
  listeners), whose handler never touches `context` and only schedules a recount with `cm:callback` (0.3 s); turn-start
  recounts cover the pre-turn completions. The context getters fetch the event object through a per-Lua-state
  "lookup" record (registry `lookup`), which is why Lua work before them matters. To find which listener breaks an
  event: wrap `core.add_listener` in a test-only pack to log each condition/handler (flushed) before it runs, then
  register the suspects back one at a time from the same save.
- **Never call `string.find` with its fourth (plain) argument** (`string.find(s, part, 1, true)`). The game's Lua
  build breaks on it: no error, but the Lua state is damaged from then on (the real C `string.len("<1.0s>")` returned
  its argument instead of 6), CA's own `out()` then fails with "attempt to perform arithmetic on a string value"
  (`all_scripted.lua:225`) and the game dies natively soon after, wherever the next Lua or engine work happens
  (`Warhammer3.exe+0x2453d7f`, null read at 0x18; Faction_Dark_Elves CRASH 12 and CRASH 16). CA never uses it: its
  two such lines in `lib_core.lua` are commented out, "uncomment if we move to a later version of lua". For a
  plain-text search escape the magic characters and call `string.find` with two arguments:
  `string.find(text, (string.gsub(part, "[%^%$%(%)%%%.%[%]%*%+%-%?]", "%%%0"))) ~= nil`. Found by a test-only probe
  that ran CA's failing expression after every listener, then between every step of the suspect handler.
- **An uncaught error in an event handler escapes into the engine in the released game** (CA's dispatcher calls
  handlers unprotected unless a tweaker is set), and the rest of that event's handlers are skipped. Wrap handler
  work in `pcall` and log the error. Check method names against CA's scripts: the unit interface has
  `military_force()`, not `has_military_force()`.
- **`cm:apply_dilemma_diplomatic_bonus` from a `FactionTurnStart` callback crashed** (with an ally
  and a vassal present). Use data instead: a `diplomatic_mod` effect in a bundle.
- **Encamp (`SET_CAMP`) for Dark Elf armies crashes natively**, however it is granted.
- **A land unit whose `primary_melee_weapon` doesn't exist crashes a new campaign while loading**, before any script
  runs (`Warhammer3.exe+0x4d0727`, null read at 0x6c; Faction_Dark_Elves CRASH 12). Watch blind key renames when
  copying a character: CA's Khainite Assassin melee weapon key IS the subtype key (`wh2_main_def_khainite_assassin`),
  so renaming every column that holds the subtype key also renamed the weapon. Two earlier guesses (switching off a
  subtype the start position holds; a building level no upgrade leads to) were undone without effect.
- **Unit sets for attributes/abilities: use explicit unit records.** A class-based set with 68
  record excludes, given `expendable`, crashed after loading; an explicit 732-unit list worked.
- **Hero/army panels:** reading recruitment queues via UI context on every selection crashed when
  a hero panel opened. Skip non-army selections and defer the read (`cm:callback`, 0.1 s, pcall).

## DB data
- **Mod loc entries that replace vanilla keys don't show on the pre-game faction screen**; new
  keys do, and DB row overrides do. Give custom bundles/effects new keys.
- **The faction-select screen lists every effect of the starting bundle**, `_unseen` ones too. Keep
  it short and apply mechanical parts by script (`cm:apply_effect_bundle(..., 0)` on load).
- **Removing a vanilla line from a lord's faction effects / lord effects (no "+0%" lines)** (Faction_Lizardmen,
  Mazdamundi, 2026-12-20; CONFIRMED in game by the author: no "+0%" lines in Faction effects or Lord effects, and the
  copies' new lines (e.g. Temple Guard Barrier) show). Junction rows can't be deleted and a zeroed row still shows
  (red "+0%"). Instead point the lord at CLEAN COPIES that hold only the lines wanted, and leave CA's rows untouched:
  - Faction effects: override his `faction_starting_general_effects` row (key = agent_subtype) with a new bundle (copy
    CA's `effect_bundles` row + title/description loc; add only the wanted `effect_bundles_to_effects_junctions` rows).
  - Lord effects: copy the innate skill (`character_skills` row + name/description loc, wanted effect rows) and override
    the EXISTING innate node row (`character_skill_nodes`, key = node key, e.g. `wh2_main_skill_node_lzd_mazdamundi_innate_01`)
    with `character_skill_key` = the copy. Check first that nothing else uses the bundle / skill / node.
  - Works for new campaigns; items are the exception (an item key is tied to quests, payloads and quest UI, so a copy
    means overriding all of those). Example: Faction_Lizardmen `build_lizardmen_hexoatl.py`.
- **Lord effects on the faction screen come from the innate skill on the lord's EXISTING innate node.** Overriding that
  node row's `character_skill_key` with a copy of the skill DOES show there (corrected 2026-12-20, confirmed with
  Mazdamundi; the earlier Dark Elf note "replacing the skill or the skill node never shows there" was wrong as a general
  rule; what the Dark Elf attempt changed isn't recorded, probably a new node or a different skill, not the existing
  node pointed at a copy). The other
  route still works: edit the vanilla skill's rows
  (`character_skill_level_to_effects_junctions`, keyed on skill + effect + level). Rows can't be
  deleted, only overridden (a zeroed row shows as "+0%"); a campaign-side swap to a clean copy is
  `cm:remove_skill_point` + `cm:character_details_pick_background_skill`.
- **Fixed faction caps:** `main_units.campaign_cap` > 0 is a faction-wide cap counted over every army (Black Arks too).
  Locked-until-unlocked: campaign_cap 0 plus a `unit_cap` effect (`effect_bonus_value_unit_record_junctions`) on a tech,
  scope `faction_to_faction_own_unseen` (CA: `wh3_dlc25_tech_emp_state_troops_1`). (2026-12-06, untested)
- **Unit clones** need no art: copy main/land unit, battle entity (radius/height = collision and missile hitbox),
  `variants` row (`scale`; CA uses 0.7-1.5), `unit_variants` (own `name`), weapon, abilities (own projectile/explosion
  for different damage), plus every unit set / unit-record effect / roster / building row of the original. No
  ownership rows. Example: Faction_Dark_Elves `royal_hydra.py`.
- **Faction starting bundles are not baked into startpos.esf** (neither CA's IE startpos nor Mixu's has any
  `lord_trait` key): the `faction_starting_general_effects` row decides at campaign start.
- **`unit_cap` bonus values only work on units with `main_units.campaign_cap >= 0`.** Most units
  have -1 and ignore it. Per-army or per-building limits need a script lock
  (`add/remove_event_restricted_unit_record_for_faction`).
- **Faction-specific `building_units_allowed` rows need `enabled = True`** (all CA faction rows have
  it; non-faction rows have False). These rows can only add units, never remove them.
  BUT `building_units_allowed` is keyed on its integer `key` column alone, so a vanilla row can be re-pointed
  (same key, other building) to move a unit out of a chain (Faction_Dark_Elves Harpies, 2026-12-06, untested).
  Each level must list every unit it recruits; levels don't inherit units from the levels below.
- **Per-faction buildings:** a `building_culture_variants` row with `faction` set and
  `disables = True` removes a building for that faction (CA does this ~99 times). For a
  faction-only version of a chain: copy the chain, disable the copy generally, enable it for the
  faction, disable the vanilla chain for the faction. Culture-variant loc key:
  `building_culture_variants_name_<building><culture><subculture><faction>`.
- **Per-faction building effects without copies:** `building_effects_junction.context_requirement`
  with an expression from `building_effect_context_expressions` (e.g. `IsFactionMorathi`).
- **Garrisons:** `building_level_armed_citizenry_junctions` + `armed_citizenry_unit_groups` +
  `armed_citizenry_units_to_unit_groups_junctions`. No faction column and no effect adds
  garrison units, so shared chains (settlement, walls) can't be faction-specific.
  Observed 2026-12-12 (Cult, Quintex tier 5): the garrison stops at 20 units (as an army); units from further buildings
  beyond that don't appear. No tech/skill effect adds garrison units (only building levels do; a tech can only enable
  a building, CA: Sylvanian Outpost).
- **Faction-specific skill trees:** `character_skill_node_sets.faction_key` + node set items.
- **Faction-specific stances:** a `campaign_stance_effects_junctions` row with a faction.
  Stance types are engine-fixed; allied recruitment per stance is engine behaviour, not data.
- **Rites:** come from campaign groups (`campaign_group_rituals` + `campaign_group_members`).
  Lock/unlock as CA's `wh2_campaign_rites.lua` does (`cm:lock_ritual` / `cm:unlock_ritual`).
- **Corruption is per province.** Neighbouring provinces: CA's `..._adjacent_provinces` effects.
- **Diplomacy direction:** an effect "Diplomatic relations +n with X" on faction A raises X's
  attitude towards A. `diplomatic_attitude_towards` ignores effect bonuses.
- **Variable effect values:** `cm:create_new_custom_effect_bundle` + `set_effect_value`.
- **Allegiance** is per ally (favour points); no setter, but an incident payload
  `favour_points(faction, n)` grants it.
- **Weapon stats** (e.g. Bonus vs Infantry) must come from the weapon. A hidden passive looks
  like a different stat in the UI. Copy the weapon and override the one land unit row.
- **Unit cards and building browsers show base unit data.** Effect-granted attributes/abilities
  appear on units in armies and in battle.
- Effect bundle icons must exist in ui.pack `ui/campaign ui/effect_bundles/` (`politics.png`
  doesn't).
- No faction-level flat income effect exists (`gdp_other` is region-scoped); use
  `cm:treasury_mod` from script.
- The `rampage` unit attribute is the rampaging state itself, not "can rampage": a unit that has it in its attribute
  group rampages from the first second of the battle. CA's rampaging units (Squig Herds, Feral Manticores, Stegadons)
  get the Feral Rage passives instead (`wh3_dlc24_unit_passive_feral_rage_i` / `_ii`: 40 s of rampage, once each, when
  health falls below 75% / 25%, via the auto-deactivate flags `health_above_75%` / `health_above_25%`), plus the card
  line `rampage` (ui_unit_bullet_point_unit_overrides). (Depraved Cultists, 2026-12-09.)
- A unit's card and info picture come from `unit_variants.unit_card`: `ui/units/icons/<unit_card>.png` (60x130) and
  `ui/units/infopics/<unit_card>.png` (120x260). A new unit_card key with its own two PNGs gives a copied unit its own card.

- **Lizardmen Geomantic Web strength** (Faction_Lizardmen, confirmed in game 2026-12-20): strength comes from the hidden
  effect `wh2_main_effect_geomancy_building_dummy` (Pylon 3, Spire 4, Locus 5). The same effect in a bundle ADDS to
  the buildings: faction bundle with scope `faction_to_province_own` (every province) and army bundle with
  `force_to_province_own` (the province the army stands in) both work, and the shown strength goes past 5. But a node
  runs at the strength of its strongest link to a neighbouring province capital, so a bonus on one province can't lift
  it above its best neighbour; test with strong neighbours (Lizardmen_TEST_MOD v2). Strengths 5..10 all map to the _5
  commandment bundle in `provincial_initiative_strength_levels`. No script API reads web strength.
  Region bundles (`cm:apply_effect_bundle_to_region`) with scope `region_to_province_own` also add (confirmed
  2026-12-20, test 7). `region_to_province_adjacent_any_unseen` does NOT feed the web (CA never uses that scope):
  to reach a neighbouring province, put an own-province region bundle on its capital by script
  (`region:province():adjacent_provinces()` -> `:capital_region()`). Overriding the strength rows 6..10 to new
  bundles works: the level 6+ effects show on the commandments. No script API reads or re-issues a provincial
  commandment (CA scripts only have character/faction initiatives).
- **Scripted event messages: popup or list-only** (2026-12-20, from CA's Glottkin gardens): the index_num of
  `cm:show_message_event(_located)` picks a group via `campaign_group_member_criteria_values` (member, value) ->
  `campaign_group_members` -> `campaign_groups` -> `event_feed_message_events` (event = scripted_persistent/transient_
  (located_)event, group, image, override_icon, instant_open). instant_open False = waits as an icon in the event
  list (like Population Surplus); True = opens at once. An own group needs those four rows; pick an unused value.
- **Ritual effect duration** (Faction_Lizardmen, 2026-12-20): the bonus value `effect_bundle_duration_mod`
  (effect_bonus_value_ritual_junctions, as on Dechala's rites) did NOT shorten the Lizardmen Rite of Sotek (still 15
  turns in game). Re-applying the payload bundle with a shorter duration in `RitualCompletedEvent` also did not
  change what the author saw (log confirmed the re-apply ran). No working route found; Hexoatl locks the rite
  instead (`cm:lock_ritual`, after removing CA's `<rite>_<faction>_listener` from wh2_campaign_rites.lua).
  A locked rite still shows in the panel; to REPLACE a rite for one faction, override its
  `campaign_group_members` row (keyed on id) to point at an own group (Hexoatl v3, Cult of Pleasure).
- **Lizardmen commandments follow the web** (Faction_Lizardmen, author's test 2026-12-20): an active alignment
  commandment re-levels itself at the next turn start when the Geomantic Web strength changes (logged
  crafting_8 -> crafting_9 with no re-issue; an earlier campaign logged 5 -> 4 on a drop). Only the panel during
  the turn shows the old level.

- **No flat battle speed bonus** (Faction_WarriorsOfChaos, Sigvald, data study 2026-12-26, untested in game): the unit-set
  bonus `mod_land_movement_battle` (443 CA rows) and the ability-phase stat `scalar_speed` (always `mult`) are
  percentages. For "+N speed", group the units by base speed (`battle_entities.run_speed` x 10, of the mount for cavalry
  and chariots) and give each group its own percentage. Hide those effects with priority 0 and no icon (CA does this on
  innate skills) behind one text-only line. Example: `build_chaos_sigvald.py`.

## Steam Workshop
- **The hidden `mod` tag is required** (2026-12-21, Vengeance of Naggaroth user report): CA's mod manager does not
  list a subscribed item without the type tag `mod`, even though Steam downloads its pack into
  `workshop\content\1142710\<id>`. CA's launcher adds `mod` on upload; SteamCMD `workshop_build_item` does not, and
  the Workshop page's category list never shows it. Set it with the tags tool (ISteamUGC SetItemTags) on every item.
  Of 58 subscribed items, the 55 from other modders all had it.
  2026-12-26: with the tag set, all three items show in the mod manager on a clean install. People who subscribed
  before the tag may need to unsubscribe and resubscribe (likely, not confirmed by a user yet).

## Frontend / UI
- Frontend scripts can't reach the lord-effects panel of `campaign_select_new` once the lord
  screen opens. Change the twui XML instead (a `!!`-prefixed pack loading ahead of Mixu's
  `!b_mixer`), and re-make it whenever Mixu updates his copy.
- UI component calls must be pcall-guarded; `UIComponent(nil)` from a vanished child gives a
  broken object. `ChildCount` at the UI root isn't a number: start walks from a named component.
- Mixu's Unlocker owns the starting-unit preview: `mixer_add_starting_unit_list_for_faction`.
- A queued unit card (`QueuedLandUnit N`) can be cancelled with `SimulateLClick` (refunds).
- UI context property list: ui.pack `ui/metadata.json`.

## Startpos
- Starting armies, characters and the faction screen's army preview are baked into
  `startpos.esf` (Mixu ships his own). Change starting armies by script on the first tick of a new
  campaign (`cm:remove_unit_from_character` / `cm:grant_unit_to_character`, `add_first_tick_callback_new`).
- **Faction screen preview:** with Mixu's Unlocker loaded, a frontend script
  (`script/frontend/mod/<mod>_frontend.lua`) can call `mixer_add_starting_unit_list_for_faction(faction, {units})` in
  `core:add_ui_created_callback` (one card per unit type). Without Mixu the vanilla preview stays.
- **Reading a startpos:** `tools/startpos_armies.py <GAME>/data/campaigns/wh3_main_combi/startpos.esf <faction>` lists a
  faction's starting armies. The file is ESF (ABCB) wrapping an LZMA-compressed inner ESF (outer records
  COMPRESSED_DATA + COMPRESSED_DATA_INFO: u32 size and 5 LZMA property bytes); records FACTION > MILITARY_FORCE >
  UNIT > UNIT_RECORD_KEY. WH3 adds string types 0x21/0x25 (ascii index) and 0x23/0x24 (1/2 bytes).

## Characters, skills, followers and special settlements (studied 2026-11-25)
Source: a published Workshop mod that gives the Cult of Pleasure Slaanesh lords/heroes (read-only
study of its pack; nothing copied). Patterns below are CA-style and reusable for any faction.

### New lords / heroes for a faction (e.g. a Supreme Sorceress / Sorceress with Lore of Slaanesh)
- **Make a new agent subtype** (`agent_subtypes`, key like `<vanilla>_<lore>_<mod>`) instead of
  editing the vanilla one: `associated_unit_override` -> its own `main_units` / `land_units` rows
  (one per mount variant: `_0` foot, `_1.._5` mounts), `is_caster`, `auto_generate` (appears in the
  lord/hero pool), voice actor group from the vanilla subtype.
- **Allow it per faction:** `faction_agent_permitted_subtypes` (agent type + faction + subtype).
  Add the faction's rebel/separatist factions too.
- **Looks:** new `campaign_character_art_sets` (unique `art_set_id`, `agent_subtype`, `is_male`) +
  `campaign_character_arts` (uniform/animations copied from the vanilla art sets) + portrait
  entries for the new ids in the mod's own portrait files
  `ui/portraits/portholes/portrait_settings__<modname>.bin` and
  `ui/portraits/units/portrait_settings__<modname>.bin` (note the **double underscore**: vanilla is
  `portrait_settings__.bin`). Format v4: u32 version, u32 count, entries = id, head camera (5 f32 +
  str), u8 has-body (+ 5 f32 + str), u32 variants x (filename, diffuse, mask1, mask2, mask3).
- **Gender comes from the culture's hero row** (`agent_culture_details`: agent type + culture +
  `gender`). Dark Elf `dignitary` is `f` (Death Hag), so a Slaanesh Cultist given to a Dark Elf
  faction is generated female and needs **`is_male = False`** art sets, otherwise the game finds no
  art set and shows default (dwarf-like) portraits. Vanilla Cultist art sets are `is_male = True`
  (the Slaanesh/Chaos rows are `m`), although the model looks female.
- **Hero group names** in the recruit panel are `agent_culture_details_onscreen_name_<key>`, one per
  culture (DEF dignitary = 610 "Death Hag", spy = 619). They can only be renamed culture-wide (the
  mod used neutral names: 610 "Hierophant", 619 "Martinet").
- **Mounts:** new mount ancillaries per subtype (`ancillaries`, `ancillary_to_included_agents`,
  `ancillaries_included_agent_subtypes`) granted by mount skills
  (`character_skill_level_to_ancillaries_junctions`).
- **Lore of magic = skills in the tree:** the subtype's own `character_skill_node_sets` row
  (`agent_key`, `agent_subtype_key`) with nodes for the vanilla spell skills (e.g.
  `wh3_main_skill_sla_magic_slaanesh_01_lash_of_slaanesh` .. `_07_phantasmagoria`, plus the
  generic `wh_main_skill_all_magic_all_*`) in one row; those skills enable the spells.
- **Don't override CA scripts to register subtypes.** The mod replaced the whole
  `script/campaign/wh_campaign_experience_triggers.lua` to add its subtypes to CA's hero XP lists;
  that is what breaks it after every game patch. Hook in with your own listeners instead.

### New skill lines for existing lords / heroes (faction-only)
- Add `character_skill_nodes` rows **to the vanilla node set** with `faction_key` = the faction
  (only that faction sees them). `indent` = row (0 = top row; vanilla trees use 0-8, 99 = hidden
  scaling node), `tier` = column. Faction nodes appended to an existing row used high tiers
  (355, 356, 357) so they sort after the vanilla ones; a whole new line used a free `indent`.
- Chain them with `character_skill_node_links` (`parent_key`/`child_key`, link positions,
  `initial_descent_tiers`), lock alternatives with `character_skill_nodes_skill_locks` (pick one of
  several), describe levels in `character_skill_level_details`, effects in
  `character_skill_level_to_effects_junctions` (ability unlocks = `effect_bonus_value_unit_ability_junctions`
  "enable" effects, scope `character_to_character_own`; army auras `character_to_force_own`).
- One row set per faction: the mod repeats every node for the Cult, its separatists and Ssildra
  Tor (node keys suffixed with the faction).

### Followers, magic items and banners from another race
- Who can get an ancillary is its `faction_set`. Copy the source sets (members + the faction,
  `faction_set_items` faction rows) and point the ancillaries at the copies. CA's follower triggers
  and post-battle item drops are global and filtered by the faction set, so they start dropping for
  the faction. The mod also covered the shared Chaos-god sets
  (`anc_set_multi_*_slaanesh`): items such as Banner of Hellfire, Standard of Chaos Glory, Torment
  Blade, Etherblade.

### Special settlements switching culture (Ulthuan gates, Empire forts, Ziggurat of the Dawn)
- A special settlement's slot is a **building set** (`building_chain_set_items`), e.g.
  `wh3_main_primary_core_special_fort_emp`, `..._fort_eagle_gate` / `_gryphon_gate` /
  `_phoenix_gate` / `_unicorn_gate`, landmark `wh3_main_secondary_addon_landmark_ziggurat_of_dawn_beacon`.
  The owner gets whichever chain in that set it may build; on capture the game converts it.
- To give one faction its own version: copy the closest vanilla variant chain (e.g. the `_chaos`
  one) as a new chain (`building_chains`, `building_levels`, upgrades/downgrades,
  `campaign_settlement_display_building_ids` -> same model, slot unlocks, cai values), put it in the
  same set (`building_chain_set_items`) and the culture's availability set
  (`building_chain_availability_sets`, e.g. `wh2_main_bas_def`), then `building_culture_variants`:
  the copy disabled for everyone and enabled for the faction, every other variant in that set
  disabled for the faction. Effects on the copy: e.g. `wh3_main_effect_corruption_slaanesh_buildings`
  (`region_to_region_own` or `region_to_province_own`). No script needed.

### Start-up crash from renamed group keys (2026-11-25)
- Copying units/subtypes with renamed keys: some vanilla groups are **named after the unit or
  subtype** (`land_units.attribute_group` = the land unit key, `main_units.ui_unit_group_land` = the
  subtype key for the Cultist, a `unit_sets` row named after a garrison unit). Renaming the
  reference without copying the group row made the game close at the start-up logos (no dump).
  Copy `unit_attributes_groups` + `unit_attributes_to_groups_junctions` and `ui_unit_groupings` too.
- `tools/refcheck.py <mod folder> [other packs]` checks every schema reference column of a mod's
  tables against vanilla + the given packs + the mod. Misses that point at engine enum tables (not in
  db.pack: campaign_anim_set_enums, audio_vo*, unit_training_level_enum, ...) are normal.
- **Never add rows to `main_unit_ownership_content_pack_junctions` (or
  `agent_subtype_ownership_content_pack_junctions`).** Copying a vanilla unit's DLC-ownership row
  for a new unit made the game close a few seconds after Play (no dump, no log), even for a single
  Sorceress copy; found by a cumulative table-by-table ladder of test packs (2026-11-25). Modded units
  and subtypes without ownership rows are always available.
- Bisecting a start-up crash: build cumulative test packs (each step self-contained, checked with
  `tools/refcheck.py`), enable exactly one per start, and confirm the active list in
  `%APPDATA%\The Creative Assembly\Warhammer3\logs\modified.log` ("Mod:" lines) after every run.
- **Overriding vanilla loc keys:** put them in a loc file whose name sorts before vanilla's
  (`text/db/<table>__.loc`), e.g. `text/db/!!<mod>_overrides.loc`. The first file defining a key
  wins, compared case-insensitively: `text/db/Druchii_<mod>.loc` lost to `agent_culture_details__.loc`
  (a < d) but beat `event_feed_strings__.loc` (d < e; the Cult's how-they-play text override works).
  A `!!` name beats every vanilla file (2026-11-26). New keys can live in any loc file.
- **Lore tabs in the lord recruitment list** come from **`agent_subtypes.magic_lore`** (lords only;
  heroes leave it empty), e.g. `wh2_main_lore_dark_magic`, `wh_main_lore_fire`,
  `wh3_main_lore_slaanesh`. Changing `main_units.ui_unit_group_land` (v6) or the unit's spell group
  `special_ability_groups_to_units_junctions.ability_group` (v8) did not move a copied lord out of the
  Dark Magic tab (2026-11-26). Set all three for a lore copy: magic_lore for the tab, the spell group
  for the battle spell bar, the UI group for unit grouping.
- **Regiments of Renown pools come from the campaign's starting state, not the DB pool tables.** For
  the Cult, neither `units_to_exclusive_faction_permissions` allowed=False nor moving the regiments'
  `mercenary_pool_to_groups_junctions` rows to another pool changed the list in a new campaign
  (2026-11-26). Change a faction's pool by script on the first tick:
  `cm:add_unit_to_faction_mercenary_pool(faction, unit, "wh3_main_regiments_of_renown_pool", count,
  replenish_chance, cap, max_per_turn, "", "", "", partial_replenishment, unit_group)` (CA's Imrik
  dragon script; there is no remove function, so unwanted ones get count 0 / cap 0 plus an event
  restriction lock). Untested result at the time of writing: see the Cult log's "RoR pool" lines.
- **Character pictures where no character exists yet** (building browser "recruits" icons) come from
  `units_custom_battle_permissions.general_portrait` of the unit; without a row the game shows the
  unit card (the vanilla Cultist's is literally `placeholder`; a card name with no image shows "?").
  A copied hero/lord unit needs a row; faction = the mod's own campaign faction keeps it out of
  custom battles (2026-11-26).

## Tech trees (learned on Druchii_Tech-Tree_MOD, 2026-11-30 to 2026-12-01)
Reference build: `Faction_Dark_Elves/_build_scripts/build_tech_tree.py` (data) + `druchii_tech_tree.lua` (script parts).

### Structure
- **One node set per culture** (`technology_node_sets`, e.g. `def_mil`): a change reaches every faction of the
  culture. Faction-only techs are faction-keyed nodes in the same set (CA: the Cult's `..._slaanesh` nodes).
- **A faction's node set is baked into the startpos** (`FACTION_TECHNOLOGY_MANAGER` holds the set key; the file is
  LZMA-compressed, read it with `tools/startpos_armies.py`'s `inner_esf`). A new `technology_node_sets` row with a
  `faction_key` (as CA's Azazel or Nakai sets) does NOT reach an existing faction: tried for the Cult 2026-12-07, it
  kept `def_mil` on a new campaign. No script call switches trees either.
- **One faction's version of a tech:** a faction-keyed node at the same tier and indent as the generic one, with a
  copied tech; the faction sees its node, everyone else the generic one. Copy every arrow in and out (CA's Clan Eshin
  heads link to the shared children like the generic heads). Confirmed in game for the Cult's "*" techs, 2026-12-07.
- **Era gates** ("Upgrade I-III") need the first tech of each branch of the era before
  (`technology_required_technology_junctions`).
- **Two ways to change a tech:**
  - Add or override effect rows on the vanilla tech (same key: saves, AI and gates untouched). Vanilla rows can't
    be deleted; a zeroed row still shows "+0".
  - Put a NEW tech key on the node (a copied `technologies` row with its own effects, plus a `technology_nodes`
    row). Every gate that requires the old key needs a copy with remapped requirements, or the next era never
    unlocks. New keys need a new campaign.

### Tooltip text
- **The lore quote is `technologies_short_description_<key>`.** CA's long description is empty and never shows.
- **Overriding a vanilla tech's text** works from a loc file whose name sorts before `technologies__.loc`
  (`Druchii_...` < `technologies__`); see the loc override lesson above.

### Unit portraits in the tooltip
The tooltip draws a **unit card for every unit record** in the unit sets of all the tech's effects, vanilla effects
included. Card art is `unit_variants.unit_card`. Rules:
1. **Disjoint per-type sets.** Use CA's own sets where they fit (`def_spearmen`, `def_crossbowmen`, `def_shades`,
   ...: the ones the vanilla effects on the same tech use). One effect row per set (CA's pattern). No unit in two
   sets within one tech.
2. **Sub-type bonuses** (Darkshards with shields only, Dark Riders with crossbows only): split the type into two own
   sets, and replace the vanilla effects on that tech with own copies on the split pair. Copy every bonus value of
   the vanilla effect: some have two (`missile_damage_mod_mult` + `missile_damage_ap_mod_mult`).
3. **Characters share one card across all their mounts.** A Dreadlord set of 10 mount variants showed 10 identical
   cards. What failed (2026-12-01): a hidden twin effect on the tech (text `[HIDDEN]` showed as a line; with CA's
   empty text the line went but its cards still showed); **caste sets** (a `lord`/`hero` caste row plus excludes) drew
   a card for every matching unit, other mods' copies included. **What to do:** the tech effect names only one
   variant per card (e.g. the Dreadlord on foot), and the other mounts get the same bonus from a **force bundle** that a
   script puts on every army of a faction with the tech (turn start, 2 turns, and right after `ResearchCompleted`).
   The bundle holds twin effects on the other mounts' set, with scope `force_to_force_own`. Reference: v32,
   `MOUNT_BUNDLES` in build_tech_tree.py and "Mounted characters" in druchii_tech_tree.lua.
4. **Check every build** with `tools/techcheck.py <mod folder>`: it scans each tech for repeated cards.

### Effect recipes
Catalogue of what can be granted (Dark Elf items, WH3-era attributes, contact effects, abilities, with CA template
effects): `docs/REFERENCE_ITEMS_AND_EFFECTS.md`.
- **Unit stat or recruit rank** (`effect_bonus_value_ids_unit_sets`): unit stats use scope `faction_to_force_own_unseen`;
  recruit rank uses bonus `unit_xp_mod` with scope `faction_to_character_own_unseen`.
- **Attribute** (Vanguard = `guerrilla_deploy`, Contempt, Snipe, Stalk, ...): `unit_set_unit_attribute_junctions` +
  `effect_bonus_value_unit_set_unit_attribute_junctions` (`enable`).
- **Poison and other contact phases:** `unit_set_special_ability_phase_junctions` (`wh_main_unit_contact_poison`) +
  `effect_bonus_value_unit_set_special_ability_phase_junctions` (`active`). CA: Gnoblars.
- **Remove an ability from some units only:** `unit_set_unit_ability_junctions` +
  `effect_bonus_value_unit_set_unit_ability_junctions` (`disable`). CA: Tz'arkan.
- **Hero recruit rank by agent type:** `effect_bonus_value_agent_junction` (`recruitment_level`, agent `champion` /
  `spy` / `engineer` / ...), scope `faction_to_province_own_unseen`.
- **Bonus against certain cultures:** `effect_bonus_value_battle_context_junctions` with a CA context such as
  `fighting_culture_daemons_chaos_norsca`.
- **Building effects that switch on with a tech:** `building_effects_junction.context_requirement` +
  `building_effect_context_expressions` `Owner.IsTechnologyResearched("<tech>")`.
- Copy a CA template effect's `effects_tables` row (icon, priority, category) for every new effect.

- **Recruit rank for chosen lord/hero subtypes:** `effect_bonus_value_agent_subtype_junctions` (`recruitment_level`,
  CA: Wulfhart's recruit trait), scope `faction_to_province_own_unseen`.
- **Rite cooldowns:** `effect_bonus_value_ritual_junctions` (`cooldown_mod`), scope `faction_to_faction_own_unseen`.
- **Diplomacy with cultures:** `effect_bonus_value_subculture_junctions` (`diplomatic_mod_tech`, one row per subculture;
  Chaos = `wh_main_sc_chs_chaos`, `wh3_main_sc_dae_daemons`, the four god subcultures, Norsca `wh_dlc08_sc_nor_norsca`),
  scope `faction_to_faction_own_unseen`.
- **A passive that works only near a friendly lord or hero:** copy the ability (all its phases), set
  `target_intercept_range` and add the auto-deactivate flag `no_commander_class_allies_in_intercept_range` (CA: Temple
  Guard's Sacred Duty 55 m, Gorbad's Boyz 35 m). Used for the Dreadspears' Defensive Stance (40 m).
- **New era gate:** a `technology_nodes` row (copy a gate: `cost_per_round` is the gold cost) and
  `technology_required_technology_junctions` for its requirements; CA's gates have no incoming node links. The TEST
  script's research-all hides the gold cost (researched techs show none).

### Needs a script
- **No scope reaches a force type** (e.g. Black Arks = `SEA_LOCKED_HORDE`): apply a force bundle at each turn start for
  2 turns, and right after `ResearchCompleted`.
- **Battle contexts have no unit-set dimension:** "these units, only when defending a settlement" needs a force bundle
  applied at `PendingBattle` + `cm:update_pending_battle()`, removed at `BattleCompleted`.
- **Armies led by a given lord, or specific regions:** turn-start bundles (force / region), removed again when they
  no longer apply.
- Show script-applied parts on the tech as display-only effects (an `effects` row and text, no bonus junction).
- **Testing:** the TEST script researches every tech for the played faction (`cm:instantly_research_all_technologies`,
  CA's crisis scripts), on the first tick and at each turn start.
- Track research with a saved flag (`ResearchCompleted`) as a fallback to `faction:has_technology`, wrapped in pcall.
- Engine gaps found: no acceleration bonus for unit sets; no raiding-slave percentage effect (scripted through a
  pooled-resource factor). An ability with any `enable` junction is off until enabled.

## Items and contact effects (2026-12-01)
- **New passive ability on an item:** copy a CA ability end to end (`unit_abilities` with `requires_effect_enabling`,
  `unit_special_abilities` with a new `unique_id`, `special_ability_phases`, `special_ability_to_special_ability_phase_junctions`,
  phase stats) and enable it with an effect (`effect_bonus_value_unit_ability_junctions`, `enable`) on the item. CA
  abilities may also carry intensity rows (`special_ability_intensity_settings`) and auto-deactivate flags; leave them
  out for a flat, always-on version.
- **Contact effect on one character:** `effect_bonus_value_special_ability_phase_record_junctions` (`active`) from an
  item or skill effect (CA: Gorduz's poison). Taking a vanilla contact effect away with `deactivate` (CA's DLC29
  "Replaces Poison attacks") did not seem to work on an item: Destroyer's Discouraged still showed in game.
- **Effect-granted contact effects don't show on the unit/character profile** (Dreadlord poison from a tech, 2026-12-01);
  weapon-built ones (`melee_weapons.contact_phase`, e.g. Witch Elves' poison) do. Check them in battle. A character
  bundle with the same effect didn't show either (v48); poison for a lord type is now a skill
  (`wh_main_effect_character_stat_enable_poison_attacks`, `character_to_character_own`), as CA's items and skills do.
- **Followers:** never set `unique_to_world` (no CA ancillary uses it): Tullaris with it couldn't be put back on a lord
  once unequipped. CA's story followers (Malus's Hauclir, Arleth Vann, ...) are `general` with an empty subcategory, not
  randomly dropped, uniqueness 200, handed out by script. Followers can't be equipped from the faction's item pool, so
  a script gives them with `cm:force_add_ancillary(character, key, true, true)` (equipped).
- **Per-skill weapon split for a lord type:** male and female generic lords have separate skill trees, so a skill can
  go to one only (male Dreadlord: sword + repeater crossbow; female: sword only).
- Vanilla item rows are keyed on ancillary + effect: the same effect overrides the value (Armour of Midnight's wound
  recovery -1 -> +3); rows can't be removed, so shared effects (Discouraged is on ~20 items and skills) can't be taken
  off one item by data.
- **A table a builder stops writing keeps its old file** in the mod folder (builders overwrite in place), so its stale
  rows still go into the pack (the Slavemaster Net's invalid-target rows after the switch to Hunter's Trap). Compare
  `ls <mod>/db` with a fresh scratch build and overwrite a dropped table with an empty one (`encode_db(t, version, [])`)
  rather than deleting the folder.
- **Item tooltips only show the item's own effects:** a stat split between the item and an ability it grants shows only
  the item's part (Armour of Midnight showed 5% of 35%). Put the headline value on the item.
- A lord's shared vanilla skill can be swapped for him alone by copying the skill under a new key and overriding his
  skill tree's node row (same node key, new `character_skill_key`): Malekith's Sea Dragon Cloak -> Hotek's Armoury.
- Installed packs are locked while the game runs ("Device or resource busy"); build into the masters and copy after.

### Lord/hero recruit rank per subtype (confirmed in game, 2026-12-12)
recruitment_level on effect_bonus_value_agent_subtype_junctions at scope faction_to_faction_own_unseen shows on the
faction-select screen but does nothing for normally recruited characters (it only serves Cathay's caravan recruitment).
Use CA's pair (wh3_main_bundle_dae_slaanesh_07): the shown effect at faction_to_province_own_unseen plus a hidden twin
(priority 0) at faction_to_force_own_unseen, both linked to the same subtypes.

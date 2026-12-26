# Handoff: Faction_Dark_Elves

Last updated: 2026-12-26. Rewrite this file at the end of every session; history goes in
[MOD_HISTORY.md](MOD_HISTORY.md).

## State

- **2026-12-08 batch (all untested):**
  - Tech-Tree v74: the three heads each era gate needs (Eras 1-4) +100 RP (300/400/500/600); Sacrifice to Khaine
    slave cost -33% and other rites +5 cooldown moved from Cult of Khaine Ascends to Death Night Cometh!.
  - Magic-Items: Black Staff back to rare (150).
  - Kouran v8: upkeep 0 (Caradryan's); recruitment stays 1,200.
  - Cult: no confederation with other Dark Elves either way (druchii_cult_start.lua section 10). 2026-12-20: the
    Cult of Excess and Cult separatist exceptions REMOVED (the author saw Morathi confederate the Cult of Excess in a
    campaign); now the whole subculture is blocked. Bundle uploaded to the Workshop 2026-12-21. The block is
    logged as applied on the laptop (2026-12-25/26, "confederation with other Dark Elves blocked"); not tried in play. Fixed caps of 6 on Cult copies of Chaos Warriors and Chaos Knights of
    Slaanesh, Cold One Knights, Preytons and Pleasureseekers (cult_unit_copies.FIXED_CAP_SOURCES, build_cult.py
    section 41, bundle druchii_cult_regiment_caps applied by druchii_cult_recruitment.lua 5c; originals locked).
    The Cult-Characters pack now adds every Cult copy to its own sets (army skills, Names of Power).
- **Cult tech tree (Druchii_Tech-Tree_MOD, 2026-12-07):** the Cult keeps the Druchii tree. A separate Slaanesh-style
  node set was tried and dropped: a faction's tree is fixed in the startpos (FACTION_TECHNOLOGY_MANAGER = def_mil for
  the Cult), so DB rows can't switch it. Instead 8 techs that need changing for the Cult have Cult-only copies named
  "<name> *" on the same spot (faction_key = the Cult, CA's method), arrows copied; plus a Cult copy of Upgrade IV
  (needs the Cult's Cult of Khaine Ascends *), locked by the script like the original. `CULT_STAR` in
  build_tech_tree.py. Copies keep the current effects until redesigned. Confirmed in game 2026-12-07: the Cult sees
  the "*" techs, other Dark Elves the originals, no crash.
- **Druchii_Hag-Graef_MOD** (2026-12-07): Malus's starting army: Bloodwrack Medusa -> Cold One Chariots, Scourgerunner
  Chariots -> Reaper Bolt Throwers, both Darkshards -> Darkshards (Shields); first tick of a new Immortal Empires
  campaign (druchii_hag_graef.lua, "Starting army"); faction-screen preview through Mixu (druchii_hag_graef_frontend.lua).
  Untested. Druchii_Malus-Darkblade_MOD: builder only (build_malus.py), no pack until it has content.
- **Druchii_Tech-Tree_MOD v73** (v73: children Era 3 1300, Era 4 1700, Era 5 2000 RP; v72: Era 5 children 1800 RP; all 13 Era 5 techs locked; v71: research costs: heads half, Era 3 children +200, Era 4 children +300, TECH_TREE.md "Research costs"; v70: card-only effects (empty text, value 0) so Era 4 script techs show unit cards: Exiles Dark Riders, Seas Kharibdyss, Brides and Death Night the Khainites/Hag/Hellebron (+ Assassin); v69: Brides of Khaine third effect = armour-piercing +20% during Sacrifice to Khaine; v68: Placeholder 3 named Brides of Khaine, lore + description; v67: Placeholder 3 = Death Hag rank +2 + charge +20% for Khainites/Hags/Hellebron during Sacrifice to Khaine; third effect, name, lore TBD; v66: Khainite leadership +5 moved from Placeholder 3 to Cult of Khaine Ascends, Placeholder 3 now empty; v65: Death Night Stalk also for the on-foot Death Hag and Crone Hellebron; v64: Outlaws 2 -> Death Night Cometh! (Assassin rank +2; during Sacrifice to Khaine: Assassin success +20%, Witch Elves Stalk, script bundle); v63: all Era 5 texts "TBA", gate locked for everyone, `ERA5_CLOSED` in the script; v62: icons swapped on 9 techs where CA's icon did not fit, `ICONS` in the builder;
  v61: Era 5 = three branches of four placeholder techs, no effects, under the gate;
  v60: Upgrade IV is now the **Era 5** gate (placeholder name, no effects), locked unless the
  faction holds Lothern; v58/v59: Cult of Khaine Ascends Sacrifice to Khaine slave cost -33% instead of cooldown -5 (every other rite +5 turns cooldown kept, author 2026-12-07);
  Bloodforged Platemail adds Executioners missile resistance +15% and (v59) Perfect Vigour; v57: **Supremacy of the Seas** effects: Fleetmaster rank +2, Corsairs rank +2 and melee
  attack +5, Kharibdyss capacity +1 per Black Ark (script faction bundle); v56: Placeholder 4 is **The Exiles** (per-unit Dark Riders/Shades army bonuses by script, Shades recruit rank +2), Black Arks renamed **Supremacy of the Seas**; v55: Pit-Blooded lore; v54: Pit-Blooded adds Black Dragon physical resistance +5% and High Beastmaster recruit rank +2; v53: Arenas of Naggaroth also covers the Bloodwrack Shrine). Eras 1-4 reworked (tables in [TECH_TREE.md](TECH_TREE.md)); gate **Upgrade IV**
  (tier 12, 25,000 gold, needs Dread Majesty, Arenas of Naggaroth, Cult of Khaine Ascends; Black Ark growth +10 as a
  placeholder). v52: Bewitch Dragon Eggs renamed **Pit-Blooded** (vanilla effects and lore text kept; it also unlocks
  the Royal Hydra cap, a row in the Units pack). Open Era 4 slots:
  none (Brides of Khaine done). 40 ideas for the Beasts & Plunder slots are in TECH_TREE.md.
- **Druchii_Units_MOD (2026-12-06):**
  - **Monster caps** (same mechanism as Shades): Black Dragons 4, War Hydras 6, Kharibdysses 6 per faction.
  - **Shades caps** 4 / 4 / 4 (Shades, Dual Weapons, Greatswords) per faction: `main_units.campaign_cap`, three
    vanilla rows overridden and re-copied each build. Counts every army (Black Arks too); the Cult uses the same units.
  - **Royal Hydra** (`royal_hydra.py`): War Hydra clone, model and body +20% (scale 1.44; size confirmed fine
    in game 2026-12-06), mass +50% (7,500), health +10%, melee and Fiery
    Breath damage +5% (own weapon, ability, projectile, explosion), armour +20, cost/upkeep +25% (2000 / 500). Cap 0 until
    Pit-Blooded, then 3 per faction. Recruited at the Dragon Hatchery, the Black Arks' Dragon Towers (Lokhir's too) and
    the Cult's Preyton's Pen. Joins the War Hydra's vanilla unit sets, the Dark Elf rosters, the Cult roster and the
    Names of Power beasts set. Card and description are the War Hydra's; only the name is new.
- **Druchii_Buildings_MOD (new, 2026-12-06, untested):** the Dark Elf building overhaul (`build_buildings.py`; vanilla
  rows overridden and re-copied each build). Dread Manse (`wh2_main_def_coldones_1`): settlement tier 4 -> 3, public order
  +3 -> +2, recruitment slot +1 overridden to 0 (check whether the tooltip shows "+0"). v2: Tower of Dark Sorcery tier 4; Towers of
  the Black Guard upkeep -10%; Harpy Roost renamed Manticore Caves (recruits Feral Manticores); Harpies moved to
  Torture Posts / Fighting Pits / Arena (vanilla rows re-pointed by key: check they are gone from the beasts chain).
  Must be ticked in the launcher.
- **Coven Assassin (2026-12-06, confirmed in game by the author):** the Cult's own assassin (`druchii_cult_coven_assassin`, characters pack
  section 3f; the Khainite Assassin stays permitted (start position, CRASH 12) but nothing the Cult builds unlocks him) recruited from the **Veiled Sanctum** (the Cult's House of
  Assassins copy, now tier 3; Executioner's Hall no longer buildable). One starts near Ghrond. Tree = vanilla assassin's
  (with Favour), to be reworked. Check: Cult's Eyes in place of Bound by Contract (+25 line of sight, +20 movement); Mark of Slaanesh shown, no Snipe; melee 64/36; spy tab reads "Assassins" (all Dark Elf factions); recruitment shows the Coven, not the
  Khainite one; building texts; the starting one near Ghrond. Cult-only tech changes wait for the Cult's own tree.
  Decided (author 2026-12-06): Veiled Sanctum name and lore kept; one-level chain kept (fewer assassins for the
  Cult, but earlier); no Harpies at Torture Posts for the Cult is fine as is. Not pushed yet (author adds more first).
- **Black Guard caps (2026-12-06, untested):** faction cap 6 (Units pack), 20 with the Towers of the Black Guard
  (Buildings pack). Check: card shows x/6; Naggarond's owner x/20 and the tower tooltip line. Coven Assassin handbow -15%.
- **Druchii_Kouran_MOD (new, 2026-12-06, untested; tick it in the launcher):** Kouran Darkhand, unique Naggarond hero
  (Master copy, v3: MA 75, MD 55, Ld 80, HP +10%, Charge Defence; Black Guard aura The Captain's Wall). Details in MOD_HISTORY. v5: no longer on the map at start; he joins the first time Naggarond takes the Altar of Ultimate
  Darkness or a Naggarond lord beats a legendary lord (CA's defeated-trait event), next to that army, with a large lore
  popup. Check: new Malekith campaign loads (log line names who holds the Altar at start); Kouran appears after either
  trigger, named, two
  items equipped, can move on turn 1; tree (row 0 Black Guard skills, row 1 Commoner's Command / Iron Rule, innate The
  Witch King's Chosen, Immortality ticked); not in the recruitment pool; log `druchii_kouran_log.txt`.
  Decided: Iron Rule +2/-2 own province; Blade dropped; Master's hero actions kept. No Retreat (Unbreakable aura
  for Black Guard) replaces Hold the Line!. Author 2026-12-07: start rank 1 (create_agent's default, no change); the
  Altar is never Naggarond's at start, so trigger a) always works. v7: art set the Master's _03 (author looked at
  _02 in v6); counts toward the Master (champion) cap; popups use the 'epithets' picture (lone armoured warrior; 'faction'
  showed Witch Elves); skill ranks Tower of Grief 3, Captain 5, Only the Strongest 5, Gutter-Brawler 7, No Retreat 11
  (Commoner's Command / Iron Rule 3 as before). Also v6: hit points 4,466 (Caradryan's with Fuelled by Flame), armour 100,
  own halberd damage 400 (161 + 239 armour-piercing), Contempt (his own No Retreat / Captain's Wall now cover him) and
  Perfect Vigour. Still open: check No Retreat and The Captain's Wall reach Black Guard
  only; the Captain of the Black Guard skill still also enables CA's Hold the Line! (melee defence +5, leadership +4,
  35 m, all allies): kept (author 2026-12-07); Crimson Death his own unique copy (CA's drops randomly for every Dark Elf); more
  Black Guard/control skills; does the large popup layout look right with the Dark Elf picture (author reports).
- **Druchii_Magic-Items_MOD v3 (untested):** Black Staff spell intensity +10% all spells (CA's) and +15% more for
  Dark Magic / Slaanesh; legendary (200), can still drop. Check the item card and a Sorceress's spell intensity.
  **Banner of Nagarythe (new, untested):** legendary Dark Elf magic standard (Banner of Avelorn setup). v2 (options 1, 5,
  9): 60 m aura from the unit carrying it, leadership +15 and physical resistance +10% (Dark Renown copy); that unit
  Unbreakable. Script gives it to Naggarond the first time it holds Tor Anlec, with a
  large lore popup (loyalists kept it for Malekith's return; log `druchii_items_log.txt`). In TEST it is already in the item pool. Check: equip it on a unit, the
  aura shows and reaches nearby units; take Tor Anlec. The aura also reaches non-Dark Elf allies (no Dark Elf-only target flag exists; accepted by the author 2026-12-07).
- **Druchii_Malekith_MOD:** Slaves to the Throne is now slave income +5% in every region while Malekith is on the map
  (scope `character_to_region_own_when_on_map`; was +15% in his province). Eternal Hatred given free (confirmed).
  Script v-latest also logs/removes CA's lord bundle if it sits on Malekith himself (`lord bundle on Malekith` lines).
- **Faction effects check:** Naggarond and Cult scripts log on load which faction bundle is present (`faction effects:`
  lines) and swap CA's out if present. Test (2026-12-06): Naggarond has only `naggarond_mod_faction_effects`.
- Earlier, unchanged: Cult-Characters (Envenomed Blades / Watchtower Veteran, Slavemaster), Har-Ganeth (Tullaris,
  Hellebron's army), Hag-Graef (Malus rite Slavemaster), Magic-Items v2, Naggarond (army, Slavemaster, Scourge).
- **DRUCHII_TEST_MOD** (renamed from Druchii_Cult-TEST_MOD 2026-12-07; step 10 brings Crone Hellebron by absorbing Har Ganeth on turn 2):
  still in. Remove only when the author says "remove TEST script" (ask first). 2026-12-06: it also unlocks every rite, counts the legendary quests as done and hides the RoR popups (untested).
- **Script rule:** no character reads or changes during turn 1 except first-tick setup patterns that already work.
- **Build order:** Magic-Items, Cult, characters, Units, then Cult (and characters) again when the Units pack changes:
  the Cult reads its land units and asserts the Royal Hydra is in it. Cult and Characters packs need the Units pack
  enabled (Royal Hydra references).
- Tools: `tools/refcheck.py`, `tools/techcheck.py`, `tools/startpos_armies.py`. `twpack.py` cannot read some files in
  `variants.pack` (newer compression: "Corrupt input data"); use RPFM for model/texture files.
- Not committed to git this session: run `bash tools/sync_from_masters.sh`, review, commit (repo masters are in sync).

## Pending in-game tests

- 2026-12-17 **Steam Workshop:** Vengeance of Naggaroth published as item 3857915361 (SteamCMD), public since 2026-12-17;
  author confirmed the subscribed copy works (Morathi and Malekith campaigns). The author's data\ no longer holds the
  separate Druchii packs or a local bundle; test new builds by uploading an update (or ask the author first).

- 2026-12-26 **Clean-install test (author's laptop, 2026-12-25/26):** game freshly installed, all three Workshop items
  subscribed, no local copies in data\. Author: everything worked as intended, apart from N'Kari's starting army (local
  only, see Faction_Slaanesh). Last session loaded only Mixu's Unlocker, MCT and the three items. Logs: every mod script
  loaded; seven new campaigns (Cult of Pleasure, Hexoatl, Seducers, Naggarond, Hag Graef, Har Ganeth, Sigvald) with no
  errors; no crash reports. The items show in the mod manager, so the missing `mod` tag looks fixed for new
  subscribers. Users who still don't see them are asked to unsubscribe and resubscribe; none has confirmed yet.
  NOT covered: anything past turn 2 (court dilemmas start on turn 12) and the DLC stand-ins (all DLCs owned, 0 locks).

- 2026-12-18 **CRASH 16** (author: new Morathi campaign, all DLCs, bundle + TEST in data\, crash at the start of turn 2;
  dump `D2026-12-18_T11-29-49`, `Warhammer3.exe+0x2453d7f` null read +0x18, the same address as CRASH 12). The DLC
  script reported everything owned, 0 locks. The Cult log's turn-2 start ran to its end (Ghrond relations); the TEST log
  has no turn-2 line and the dilemma log no new line. In load order the next actor is Druchii_Dilemmas_MOD, which TEST
  makes fire on turn 2 and which logged only AFTER cm:trigger_dilemma_with_targets. Main suspect: one of the six new
  Cult-only dilemmas (never fired before; the 2026-12-17 run's ten picks were all older ones). Their DB rows, payload
  formats and referenced keys (traits, ancillary, bundles, TEXT_DISPLAY lookups and icon) all check out against CA's.
  dilemmas.lua now logs "triggering <key> ..." before the call. Next: reload the turn-1 autosave and end turn (or a
  new campaign) and read the last line of druchii_dilemmas_log.txt.
  Reload of the 11:28 autosave crashed the same (dump `D2026-12-18_T11-39-24`, same address and stack) with NO new
  dilemma line: no dilemma was triggered, so the dilemma suspect is out. Added a TEST-only tracer,
  DRUCHII_TEST_MOD/script/campaign/mod/!!druchii_trace.lua (loads first; wraps core:add_listener and cm:callback, logs
  entry/exit of every mod listener condition, callback and timed callback on turn 2 to druchii_trace_log.txt). The
  last ">" line with no "<" names the culprit. Remove the tracer once CRASH 16 is found.
  Trace run 1 (11:48): the last mod entry is "B> druchii_dilemmas_turn" with no "<": the handler never returned and
  every later FactionTurnStart callback (TEST included) was skipped, yet it wrote no log line (not even "no Lord").
  The game went on (effect updates, UI clicks) and died 1 s later inside CA's Skulltaker timer
  (wh3_dlc26_cloak_of_skulls.lua:432, pooled-resource transactions on every army's general). CRASH 12 hit the same
  address inside pure-Lua string code, so this may be Lua-state damage rather than one bad call. Run 2 setup: the
  tracer now logs "!! ... FAILED" with error and traceback for any failing listener or timer (then re-raises);
  dilemmas.lua writes its file before out() (protected) and logs steps (handler start, run start, options, Lord,
  picked key) and runs run() under xpcall with a traceback.
  Run 2 (11:58): the tracer caught 147 failures of druchii_tech_exiles_unit_trained (UnitTrained, since v56 on
  2026-12-06) over turns 1-2: `unit:has_military_force()` does not exist on the unit interface. In the released game
  (unprotected event callbacks) every one of those errors escapes into the engine. The dilemma then failed INSIDE
  CA's out() (all_scripted.lua:225, `11 - string.len(timestamp)`, "arithmetic on a string value": impossible in a
  sound Lua state; no mod overrides string.len), and the game died in druchii_tech_mounts_turn: a different place
  each run = damaged script state. Fix: the handler uses `unit:military_force()` (as CA does) inside a pcall that
  logs. Other earlier runs survived because TEST/AI trained far fewer units on turn 1. **UNTESTED**: reload the 11:28
  autosave; expect no "!!" lines in druchii_trace_log.txt, the dilemma to fire on turn 2 and no crash. If it holds,
  remove the tracer and the dilemma step logs.
  Run 3 (12:08, same autosave): no "!!" lines (the UnitTrained fix holds), but the dilemma again failed inside CA's
  out() (all_scripted.lua:225; the only copy is in data_script.pack; no loaded mod touches string/string.len/_G) and
  the game again died inside druchii_tech_mounts_turn before its first log line (cm:apply_effect_bundle_to_force).
  Reading: native memory damage from turn 1, Lua code only the victim. Newest engine-touching change since the last
  good TEST run (2026-12-17 18:21, dilemmas turns 2-10): the Cult root tech research on the first tick (21:32), which
  this campaign logged twice (new game and reloaded autosave: has_technology did not see it). Now once per campaign
  (saved value druchii_tech_cult_root_done) with has_technology logged. Caveat: CRASH 12 had the same address before
  the root tech existed. UNTESTED; needs a NEW Morathi campaign (the old autosave lacks the saved value). If it still
  crashes: same new campaign without DRUCHII_TEST_MOD.pack, to split TEST's research-all from the mod itself.
  Run 4 (12:18, NEW campaign): root tech NOT the cause (log: "already researched" at the start, no scripted
  research), yet the same out() error at the dilemma and the same crash in druchii_tech_mounts_turn: deterministic.
  Static searches of all 900 CA scripts, mixer, groovy_mct and all our packs find nothing that replaces string or
  string.len. Run 5 setup: the tracer probes "%" .. 11 - string.len("<1.0s>") .. "s" (plus string/string.len identity)
  after every wrapped condition, callback, timer and the first tick, all turns; the first failure is logged once as
  "!!! PROBE BROKEN after <what ran> (last fine after <...>)" with where string.len now comes from. The root-tech
  once-per-campaign change stays (harmless, and right anyway).
  Run 5 (author): Malekith new campaign and Morathi new campaign both passed turn 2, but neither fired a dilemma
  ("no Lord"); the probe stayed fine. Run 6: Morathi with a Supreme Sorceress army, no battle: crash. PROBE BROKEN
  after druchii_dilemmas_turn (fine after the previous callback): the real C string.len("<1.0s>") returned the string
  itself = the Lua state is damaged during the dilemma handler's Lord path (pick_lord with a Lord, random_number,
  target, logs, trigger_dilemma_with_targets -> transient intervention). Every crash so far fired a dilemma; every
  clean run did not. Run 7 setup: DRUCHII_TRACE_CHECK (tracer global) called by dilemmas.lua between every step of
  that path ("?? dilemmas: <step> ok|BROKEN" in druchii_trace_log.txt).
  Run 7: first BROKEN between "pick_lord candidate 1510 ok" and "pick_lord after subtype": the only calls there are
  character_subtype_key() and `string.find(subtype, "supreme_sorceress", 1, true)`. CAUSE: string.find's fourth
  (plain) argument damages the game's Lua state (CA never uses it; lib_core.lua comments its two uses out, "uncomment
  if we move to a later version of lua"). CRASH 12 died in string.find too. See docs/ENGINE_LESSONS.md. FIX: all five
  plain finds (dilemmas, cult_events x2 incl. the Hag-name UI walk, cult_recruitment UI walk, tech_tree Visions
  exclusions) now use a local `contains()` (magic characters escaped, two-argument find). **UNTESTED**: new Morathi
  campaign with a Supreme Sorceress army; expect every "?? dilemmas" line ok, no PROBE line, the dilemma on screen
  at turn 2 and no crash. Then remove the tracer (TEST pack) and the check() calls (dilemmas.lua).
  **Fixed (author 2026-12-18):** new Morathi campaign with a Supreme Sorceress army: dilemma on screen at turn 2, no
  crash. Tracer and check() calls removed; the dilemma "step" log lines and the protected log() stay. The second
  dilemma that turn was CA's own (issued with no mod listener waiting for it), not Druchii_Dilemmas_MOD's.

- 2026-12-18 **DLC ownership** (author; UNTESTED):
  - New Druchii_Units_MOD/script/campaign/mod/druchii_dlc_ownership.lua: the mod's copies of DLC units (no ownership
    rows: those crash) are locked every load for a human faction that owns none of their products (CA's event
    restriction, tooltip druchii_requires_dlc_<group>, loc from build_units.py); locks lift once owned. Gated: Sisters
    of Slaughter (Queen & Crone), Bloodwrack Medusa/Shrine (Shadow & Blade), Depraved Cultists, Pleasureseekers
    (Tides of Torment: Dechala), Chaos Warriors/Knights (Champions of Chaos). Copies of CA's core Slaanesh units are
    not gated (tied to TW_WH3_ROC_UPDATE, which may not read as owned).
  - Author's decision: the mod's own heroes and lords are NOT gated (Slavers, Depraved Nobles, Supreme Sorceresses of
    Slaanesh, Slavemaster, Kouran), although they reuse the Master's, High Beastmaster's and Supreme Sorceress's DLC
    models and art. Kouran spawns and Malekith's Sorceress -> Slavemaster swap happen for everyone.
  - Stand-ins where the scripts hand CA's DLC content out (human only): Morathi's 2 Depraved Cultists -> Anointed Blade
    Maidens, Devotees (Crossbows) -> Darkshards (Shields), the Anointed swap skipped (Assassin stays); Malekith's
    Doomfire Warlocks -> Dark Riders; Converts of the Battlefield gives Coven Guard (own message). The Cult's set_lock
    keeps a DLC lock whatever else applies.
  - Check: TEST step 12 logs the ownership per group and the locked units. To test stand-ins without uninstalling a
    DLC, set TEST_DLC_MISSING in test_template.lua (rebuild TEST).
  - Workshop page: new "DLC" section (WORKSHOP_DESCRIPTION.md, _workshop/workshop_description.bbcode.txt).
  - Testing route (author 2026-12-18): unsubscribe from the Workshop item and test a local copy in data\.

- 2026-12-17 (author's Malekith test feedback; UNTESTED):
  - **Malekith "Construction cost +0%"** on the faction screen (author's option 3; CONFIRMED in game 2026-12-17): the mod no longer zeroes CA's
    construction cost -15% on Malekith's innate skill; it stays in the vanilla skill and in the copy
    `druchii_malekith_skill_innate` the campaign swaps in, so the faction screen shows a normal green "-15%" line and
    Malekith keeps the bonus in the campaign. The `!!Druchii_Malekith_MOD_faction_screen.pack` (Mixu's file) is no
    longer needed for this. Check: faction screen and Malekith's background skill in the campaign both show -15%.
  - **Cult root tech** (author: "The Cult Settles" had to be researched; the Dark Elf root starts researched): the
    startpos only knows the vanilla root, not the Cult's copy `druchii_tech_cult_def_0_0_0`. druchii_tech_tree.lua now
    researches it on the first tick when the Cult lacks it (`cm:instantly_research_technology`, as CA's dlc29 vampire
    techs), new campaigns and older saves alike; log line "Cult root tech: ... researched". Check: Cult starts with it
    done and its growth +5 shows.
  - **Slavemaster voice**: both Slavemasters (Cult and Dark Elf) now use CA's male Dreadlord voice
    (`wh2_main_vo_actor_Dark_Elves_Dreadlord`) instead of the High Beastmaster's, which named him "High Beastmaster".
  - **Red line RoRs** (author's test: The Hellebronai still listed): `CULT_UNITS` now holds only the RoRs the Cult can
    hire (CA's Dark Elf pool minus druchii_cult_recruitment.lua ROR_REMOVED, plus ROR_ADDED/_2); Names of Power "Flayed"
    no longer lists Singing Doom. Audit clean (no Hellebronai/Singing Doom/Bolt-fiends/Ebon Claw/Blood Queen/Harpies RoR).
  - **Bael'Sammon**: the turn-start version is replaced by the first-tick one above (author: should be right on turn 1).
  - **Cult tech icons**: every Cult tech of Eras 1-4 has a fitting icon, mostly CA's Slaanesh tech icons, each once
    (cult_tech_tree.py `CULT_ICONS`, applied in build_tech_tree.py). Era gates and the locked Era 5 unchanged.
- 2026-12-17 (author's Morathi/Cult test feedback; ALL UNTESTED, installed in data\ as Vengeance_of_Naggaroth.pack):
  - **Cult of Excess, Bael'Sammon's army** (the second starting army, outside Lothern): its Dark Riders are removed and
    3 Depraved Cultists granted (druchii_cult_start.lua `reshape_bael_sammon_army`). **CRASH 15 (author 2026-12-17):** the first version (force list walk +
    unit-list read, then remove/grant on the first tick) crashed a new Cult campaign while loading. Now back on the first
    tick but in reshape_army's proven pattern (general via the character list, fixed keys removed by key, no unit-list
    read), each call logged first. Check the log lines "Cult of Excess second army ...". Arathar's army is as before (4 Depraved, 2 Dark Riders...). Check: the
    army outside Lothern on turn 1, log line "Cult of Excess second army: ...".
  - **Red line (option A)**: every Cult red-line set (cult_army_skills.py `CULT_UNITS` / `cult_only`; Dark Dalliance in
    build_morathi.py) lists only Cult-fieldable units, copies in place of originals; no vanilla set reused. Audit: no
    duplicate cards, nothing non-Cult, in Morathi's and the Supreme Sorceresses' trees. Sheafmaster no longer names
    Reaper Bolt Throwers. **Druchii_Morathi_MOD now needs the Cult of Pleasure pack (and the Units pack).**
  - **Dilemmas** (docs/CULT_DILEMMAS_PROPOSAL.md, A0-A14 and B3/B4/B5/B6/B10/B18 approved): turn 12 then every 6; a
    Supreme Sorceress is picked when the Cult has one leading an army; all 14 CA dilemmas have a Cult variant (Morathi's
    voice, "she"; no loyalty; a CA loyalty loss of 3+ becomes a 5-turn public-order malus, "Discontent in the Cult";
    CA bundles with loyalty swapped for Cult copies without it; Black Dragon Egg and Sorcerer = Naggarond relations;
    Price of Treachery's kill = Slaanesh corruption; the Statue is Khaine's). Six Cult-only dilemmas (A Daemonette's
    Bargain, The Pleasure Barge, Silks of Cathay, Lost to Excess, The Feast of Six Excesses, The Velvet Debt); the
    Daemonette and Velvet Debt unit rewards are granted by script (dilemmas.lua GRANTS, to the Sorceress's army or
    another with room). Data: _build_scripts/dilemmas_cult.py. The TEST script shows one per turn from turn 2.
- 2026-12-17 **CRASH 14, FIXED (author 2026-12-17, test 11: slave build + end turn both fine).** A Cult building
  finishing crashed the game (`Warhammer3.exe+0x244a7df` in `context:building()`, `+0x244b607` in
  `context:garrison_residence()`, both null objects): by normal construction in the Cult's pre-turn phase (the
  BuildingCompleted events fire before the Cult's FactionTurnStart), and by an instant slave build in its turn. Found
  with the Workshop bundle (then Druchii_Ascendant) (Quintex at tier 1 exposed it; the Den at tier 2 had only hidden it). A test-only
  listener logger (`_bundle/debug/`, not in any pack) showed the crash is always the FIRST native read of the event
  after the Cult's own listener conditions: ours or CA's next one (`custom_event_generator_ScriptEventPlayerBuildingCompleted`
  condition, `building_completed_agriculturalist_trait` handler). Bisect: no Cult listener passed; adding them back
  crashed by the fourth, even with conditions making no game call, and one shared reader (pcall, objects kept
  referenced) didn't help. Fix (druchii_cult_core.lua): the Cult has ONE BuildingCompleted listener,
  `druchii_cult_building_completed`, condition the literal `true`, live only in the Cult's turn (added at its
  FactionTurnStart, removed at its FactionTurnEnd, on at load if it is the Cult's turn); its handler never reads the
  context and only schedules the reactions 0.3 s later (`on_cult_building_completed`: den caps, province caps,
  barracks + Coven garrisons via convert_all_barracks, rite unlock, long victory), each a full recount like at turn
  start. Pre-turn completions are picked up by the turn-start recounts. Side effect: a vanilla barracks built
  instantly converts at once. Root cause in the engine not found (the getter reads the event object through a
  per-Lua-state "lookup" record); see docs/ENGINE_LESSONS.md.
- 2026-12-16: **Workshop bundle, local test build** `Vengeance_of_Naggaroth.pack` ("Vengeance of Naggaroth", the author's name 2026-12-17; was the working title Druchii_Ascendant), built by `_build_scripts/build_bundle.py` from the 14 built `Druchii_*_MOD` packs (not TEST, not the `!!` faction-screen pack, which holds Mixu's file). No path collisions; one db conflict resolved in WINNERS (the Cult's vanilla Cultist row: Cult-Characters wins). Installed in data\ (normal bundle, rebuilt 2026-12-17 after CRASH 14). Test it with the 14 separate packs disabled. Description draft: docs/WORKSHOP_DESCRIPTION.md. Mixu's Unlocker is recommended, not required. UNTESTED.
- 2026-12-16: Quintex starts with a Cultist Gathering (pleasure_cult_1) instead of a Den of Indulgence. UNTESTED.
- 2026-12-16 CRASH 13 (Warhammer3.exe+0x1eb7d2c, null +0x8): clicking the turn-1 "Military Alliance with Seducers of
  Slaanesh" message in World Events (posted by force_alliance at the first tick, druchii_cult_start.lua
  start_diplomacy). Fix: diplomacy messages switched off during the starting treaties, on again 2 s later (CA's
  pattern). Still crashed: the author then clicked the turn-1 "hero recruited" World Event (the script-made heroes:
  Druchii Anointed, Sorceress, Coven Assassin; the Excess Sorceress embedded right after creation). Fix 2: character +
  agent message categories off during the first-tick set-up (druchii_cult_start.lua), on again 2 s later.
  Needs a NEW campaign. Test 3 still crashed (same address) on merely hovering a World Event (tooltip). Fix 3: the
  Naggarond mod's turn-1 Sorceress -> Slavemaster swap (custom subtype; Naggarond meets every Dark Elf faction on
  turn 1, so its events show for the Cult) hides character/agent messages the same way. Still crashed, BEFORE any
  battle, and also with the 2026-12-14 packs (so older); fine with only Mixu's mod (so ours). Turn-1 World Events:
  Demolition complete, The Faithful of Ghrond, Path to Glory, Mission Issued. Fix 4: the Ghrond Minor Cult event
  (druchii_cult_incident_ghrond_minor_cult, a target-less copy of CA's region-targeted wh3_main_minor_cult_intro)
  is no longer sent; the Quintex swap's demolition message hidden (province category). Morathi sorcery change of
  fix 3b reverted (unchanged since 11-27). Fix 5 (author): no Minor Cult in Ghrond any more; on a new campaign the
  script raises Ghrond province's Slaanesh corruption to 60 and sends "The Faithful of Ghrond" as a plain popup
  (Har Ganeth pattern: intercontinental-diplomacy template, no options, no payload). Fix 5 CONFIRMED on turn 1 by
  the author (World Events hover no longer crashes); a few more turns being played.
- 2026-12-16: Banner of Nagarythe moved to druchii_items_set_dark_elves_not_cult (no item for the Cult). UNTESTED.
- 2026-12-16 (Cult landmarks 2): Cult versions in the landmark slots of Itza (The Desecrated Altar of the Old Ones:
  Slaanesh corruption, Winds reserve, Lizardmen relations down; growth/replenishment kept), the Black Pyramid (The
  Pyramid of Bound Souls: Winds reserve + starting Winds up; CA's agent/general XP and magic resistance kept) and
  Nagashizzar (The Rites of the Cursed Pit: Spawn rank, Daemonic cost, CA's income kept). Shared "other cultures"
  landmarks swap back for any owner, Dark Elf-only ones for Dark Elf owners only. Zlatlan / Sorcerers' Islands have
  no landmark slot (start position): author chose region bundles instead, druchii_cult_landmark_zlatlan (The Coldblood
  Pens: Cold One Knights + Chaos Furies cost/rank) and druchii_cult_landmark_sorcerers_islands (The Tower of Siren Song:
  Sorceress cap, Winds reserve in the province), on while the Cult owns the city at settlement tier 3+. UNTESTED.
- 2026-12-16 (Cult landmarks): Cult versions of the Fiery Pits of Sacrifice (The Pits of Exquisite Agony: Coven Guard
  cost/upkeep/rank, Cultist + Coven Assassin rank, Slaanesh corruption, loot) and the Corrupted Flame of Asuryan (The
  Flame of Excess: Slaanesh corruption only, +15). Laurelorn offers the Cult's Darkshards copy. Script swaps an
  already-built vanilla landmark to the Cult one on capture/turn start, and back for any other owner (also covers the
  Rapture Pits / Veiled Pavilion, which had no swap). Check: build, tooltips, capture swap, Laurelorn recruit. UNTESTED.
- 2026-12-16 (Cult batch 5): climate popups once per campaign (saved value), queued one at a time, "don't show again"
  tick tracked from its own clicks (was never read: popup came back each turn with TEST). Long victory: Nagarythe ->
  control Gaean Vale (CA region objective; new campaigns). No Hanil-Khar for the Cult (no tribute, its Black Arks pay
  Malekith nothing). Perfect Excess + ward save 6 (Maidens/Brides, stacks); Supreme Indulgence + Lord recruit rank 2;
  The Velvet Shades + ambush success 10%; Daemonic Hosts: Maidens' Possession swapped for an upgraded copy (weapon
  strength x1.2 while possessed: base 1.8, AP 2.4) via unit-set disable/enable (CA's Zhangu pattern).
- 2026-12-16 **CRASH 12** (new Cult campaign, loading screen; dump `D2026-12-16_T17-29-23`, `Warhammer3.exe+0x2453d7f`,
  null read +0x18): the Cult log's last line is the pre-first-tick "victory config: ... Purveyor" (the first line of a
  run), 1 s before the dump; no first-tick log from any pack. The next code is section 17's pre-first-tick callback
  (long-victory swap), which should have logged and didn't. Step logs ("victory step: ...") added; next suspects if
  they all show: CA's new-game victory missions built from the swapped objectives, then today's DB changes.
  Run 2 (dump T17-40-08, same address): last line "victory step: new game true, long config true", so the crash is
  inside victory_long_objectives (table.concat/string.find over CA's conditions, new objectives table). Rewritten to
  compare strings only and edit CA's objective tables in place, a log line per objective. **Fixed (author 2026-12-16).**
- 2026-12-16 (NEW pack Druchii_Dilemmas_MOD, enable it in the launcher): CA's old Dark Elf court dilemmas (the dead
  WH2 loyalty ones) for human Dark Elf factions: first on turn 10, then every 12 turns, aimed at a random Lord with an
  army who is not the faction leader; no repeats until the pool is used up. With TEST: one per turn from turn 2.
  Check: the dilemma shows, choice payloads land on that Lord (XP, traits, wounds) and **loyalty changes** (CA's LOYALTY
  payload, unused since WH2: if it does nothing, switch to cm:modify_character_personal_loyalty_factor in script).
  Cult text variants: Black Dragon Egg, The Sorcerer Delinquent, Wrongly Accused?. Log: druchii_dilemmas_log.txt.
- 2026-12-16 (Cult Era 4): 12 techs, three lines each; The Velvet Shades (under Palaces of Indulgence) and Chosen of the
  Dark Prince (under Morathi's Favour) sit in the slots that were empty. Shades show poison attacks after research.
  Empire of Pleasure: savanna regions get the "Empire of Pleasure" region bundle (penalties cancelled).
- 2026-12-16 (victory, Kouran, Seductive Diplomacy): the Cult's Short victory now counts its own Daemonettes (rank 6)
  and its Slaanesh Sorceresses (Short rank 10, Long rank 20) on CA's objectives, every campaign. NEW campaigns only:
  Long victory objectives "Construct landmark: Dark Library of Hoeth" (White Tower of Hoeth; the tier 5 Sorcerous White
  Tower counts too) and "Own Itza with 100% Slaanesh corruption" replace the Shrine of Widowmaker and the Sword of
  Khaine (druchii_cult_events.lua section 17; Cult log lines "victory config: Cult long objectives swapped: 2 of 2" and
  "victory: Cult long objectives ... active"). Check: the victory panel shows the two new lines, they tick when done.
  Kouran: Iron Rule rank 5 (was 3), Only the Strongest are Worthy rank 9 (was 5), as the Master's 3/5/7/9.
  Seductive Diplomacy: Morathi gets the Slaanesh corruption bundle (counts as Lore of Slaanesh there).
- 2026-12-16 (Morathi, Slavemaster): Mantles of the Coven gives Morathi the Shadows Supreme aura (Veil of Shadows,
  55 m; author: she counts as a Lore of Shadows Supreme Sorceress where a tech picks a lore). Both Slavemasters (Cult and
  Dark Elf) have their own Whiplash! at half strength (charge speed x1.125, charge x1.1, melee and AP damage x1.25;
  Rakarth's and the High Beastmaster's untouched), and Hunter's Trap levels 2/3 need ranks 7/10 (level 1 rank 4).
  Check: Morathi shows the aura in battle; the Slavemaster's Whiplash! tooltip values; the skill tree's rank locks.
- 2026-12-16 (Cult Era 4, second pass): Converts of the Battlefield third line (Depraved Cultists upkeep -15%).
  Riders of Excess (was Mistresses of the Convent): Cold One Knights, Chaos Knights of Slaanesh, Pleasureseekers charge
  +10%, melee attack +5, melee defence +5, recruit rank +2. Palaces of Indulgence: own "Pleasure Cult buildings" cost line
  (no Khaine). Sorcerous Supremacy: miscast -15% and spell cooldown -10% for Sorceresses, Supreme Sorceresses and
  Morathi (army bundle "Sorcerous Supremacy" from the next turn start), Gate of Slaanesh +1 use (Greater Gate untouched:
  Morathi still one Keeper). Night of a Thousand Pleasures: Chaos relations kept; each Sacrifice to Slaanesh after the
  research +1 Chaos Warriors of Slaanesh and +1 Summoned Daemon Prince cap for good (bundle "Night of a Thousand
  Pleasures", log line in the Cult log). Endless Debauchery (CA's Cult node, now own tech): rite cooldown -5,
  Daemonette and Exalted caps doubled. Morathi's Favour: Dark Elf relations from Slaanesh corruption, as Gilded
  Invitations (bundle "Morathi's Favour" on the Cult and the Dark Elf factions). Check each in game: the cap "x/y" on
  the cards, the rite's cooldown, the Gate's use count in battle, miscast/cooldown in the spell tooltips.
  Chosen of the Dark Prince removed (it sat on Endless Debauchery's spot; author 2026-12-16).
- 2026-12-16 (climate popup padding): author saw the popup via TEST (it appears during the load screen there, because TEST
  researches everything on the first tick); text sat flush against the top, so the text now starts with a blank line.
  Check: a little space above the first line; real research (not TEST) shows it once the campaign is running.
- 2026-12-16 (climate popups): researching The Verdant Covens / Empire of Pleasure as the human Cult shows a dialog
  with OK and a checkbox (bottom left; tooltip "Do not show this again"). Check: text fits, checkbox position, OK closes,
  a ticked box writes druchii_tech_tree_popups.txt and the popup stays away next campaign. If the dialog fails, an event
  message appears instead and the log says so.
- 2026-12-16 (Converts): one converts line + "Casualties captured post-battle: +15%".
- 2026-12-16 (Converts of the Battlefield, was Cultists of Desire): name, lore, three lines. After each battle a Cult
  lord leads and wins, the log shows "Converts: ... % chance, rolled ..."; on a hit a Depraved Cultists unit joins (not
  in a full army) and the human gets a message. Reinforcing Cult armies must not roll too.
- 2026-12-16 (Mantles of the Coven, was Whisperers in Every Court): name, lore, three text lines, no unit cards. After
  research every Cult army carries "Mantles of the Coven"; in battle a Shadows Sorceress shows "Veil of Shadows" (allies
  within 35 m stalk; 55 m for a Supreme), a Dark Magic one "Quickening Darkness" (check spells recharge faster), a
  Slaanesh one "Bliss of the Dark Prince" (wounded allies heal slowly). Check a hero standing alone in a settlement
  (no army) has no aura; that is expected.
- 2026-12-16 (Bloodwrack Visions, human Cult): the tech shows the visions line. With Shrines in armies, each turn start
  logs "Bloodwrack Visions: n Shrine(s), x% chance, rolled y" in druchii_tech_tree_log.txt; on a hit the target's lands
  are unshrouded and a message shows the faction's name (click goes to its capital). Check no quest-battle/invasion pick.
- 2026-12-16 (Seductive Diplomacy): three lines only: Sorceress corruption, hero cost -15%, hero action success +10%.
- 2026-12-15 (Gilded Invitations): the tech shows the corruption text line (no fixed High Elf +10). After research and
  at each Cult turn start, druchii_tech_tree_log.txt logs "Gilded Invitations (...)" with the values; the Cult's faction
  effects show "Diplomatic relations: +n with <High Elf faction>" for corrupted ones, and the diplomacy screen shows the
  same value both ways (Cult towards them and them towards the Cult). No corruption = no line.
- 2026-12-15 (The Voiceless Ones, was Placeholder 1): name, lore, three lines (Coven Guard melee attack +6, melee
  defence +6, armour +10), the Coven Guard card once; the Coven Guard cap is unchanged (x/3, x/12 with Ghrond's Convent).
- 2026-12-15: Fleshmarket Connections shows Slavemaster hero capacity +1 (no tariffs line) and the Slavemaster cap
  rises by one after research; Gifts for the Pens shows Scourgerunner missile strength +10%.
- 2026-12-15: Eyes Among Partners shows only the trade partners' visibility line; Seekers' Chase shows charge +10%.
- 2026-12-15 (Cult Era 3, Processions branch): Processions of Pleasure shows "Magic item drop chance from battle +10%";
  Ecstatic Numbness physical +6% and missile resistance +10% (Devotees, Depraved Cultists); Chaos-Touched
  Champions shows Chaos Warriors of Slaanesh speed +6% (no cap line; their card stays x/3); the old
  Depraved Court reads "Placeholder 1" with only the lords' leadership line.
- 2026-12-15 (Cult tech batch 2, new Cult campaign): Frenzied Throng charge +18%, speed +6%, Causes Fear (Devotees and
  Depraved Cultists show the fear icon in battle). Initiates of the Coven: no speed line, "Casualty replenishment rate
  +6% for Depraved Cultists" (a damaged Depraved unit refills faster between turns). The Coven Ascendant: Winds +6,
  local recruitment capacity +1 (one more recruit slot per province). Seductive Diplomacy: hero cost -15% and the
  Sorceress corruption line; after it (not after The Sorceress's Pupils) each Slaanesh (Supreme) Sorceress carries the
  "Seductive Diplomacy" bundle. The Verdant Covens: growth +10.
  Fleshmarket Connections (was Trade Princes): after research, a Dark Elf Landing / Harbour / Port of the Cult shows an
  extra "Slaves: 5 / 10 / 15 per turn (Fleshmarket Connections)" line and the slave income rises by it; other Dark Elf
  factions' ports unchanged.
- 2026-12-14 (Cult tech batch, new Cult campaign): Secrets of the Convent reads "Research rate: +12 for each Book of
  Nagash" (no %) and "Sacrifice to Slaanesh cost: -33%"; after research the rite's cost drops by a third. Gilded
  Invitations shows the Depraved Noble rank +2 (Pleasure Markets only the Slavemaster). Sorcerous Alterations: new
  Sorceresses (also the Cult's Slaanesh ones) start at rank 3. Slave diktats last 5 turns, 6 after Thralls of Desire
  (Flesh Markets log: 5 / 6 payments). Daemonic Courtesans: Lore of Slaanesh spells cost 1 Wind less in battle.
  Silken Daggers: +5 relations with Dark Elves, Empire, Bretonnia, Kislev, Cathay, Tilea/Estalia (diplomacy tooltip).
  Agents of the Mother: every Cult army can pick the Stalking stance. Revels of the Dark Prince (was Festivals of
  Ruin): name, lore and four "While Sacrifice to Slaanesh lasts" lines; when the rite is performed the faction gets
  "Revels of the Dark Prince" for the same turns (log "Revels of the Dark Prince (rite)"), it ends with the rite; in
  battle the listed characters, Blade Maidens and Brides show leadership +10 and ward +10%.
  Bolts Dipped in Nectar: the new "Attacks inflict Sweet Exhaustion" line; in battle enemies hit by the Cult's
  crossbow Devotees or Darkshards show "Sweet Exhaustion" (Slaanesh icon) for about 15 s, tire faster, leadership -8.
- 2026-12-14 (Magic Items): Dark Feather's Cloaks can only be attached to the three Dark Rider units (not Raven
  Heralds, not other units); the unit shows Stalk, Causes Fear and Discouraged attacks; cloak icon and lore show.
- 2026-12-14 (Magic Items, Cult): Demon Dagger (lore; Spirit Leech and Inevitable End lines) and Wyrd-spawn Familiar
  (follower; enemies Revealed in battle, ambush +20/+10) show and can drop for the Cult only; in battle with the
  familiar's army, all enemies stay visible. Item icons: dagger generic weapon, familiar the Power Familiar's icon.
- 2026-12-14 (Magic Items, Cult): Soulstone (arcane, Cult only) shows the author's lore and "Miscast base chance -35%"
  in green; overcast spells of its bearer rarely or never miscast.
- 2026-12-14 (Magic Items): Cloak of Hag Graef and Armour of Living Death never drop for the Cult of Pleasure (hard to
  prove by play; at least: other Dark Elf factions still get them, and the Cult's item rewards still work).
- 2026-12-14 (new Cult campaign): tooltips of Levies of Ghrond (speed +10%), Whispers in the Dark (adjacent-province
  corruption), The Sorceress's Pupils (Cultist picture once; log "Mounted characters"-style line for
  druchii_tech_cult_def_0_3_2), The Verdant Covens (growth +15, no hero capacity), Secrets of the Convent (hero capacity,
  books line; with a Book of Nagash in a Cult army the faction shows "Secrets of the Convent" with research +12 per book,
  log "Secrets of the Convent ..."), Sorcerous Alterations (name, lore, Spawn and War Hydra cards), Agents of the Mother
  (reload and speed lines green), Blades of Ecstasy, Pleasure Markets (Slavemaster starts at rank 3; the Depraved Noble now via Gilded Invitations).
  Preytons: none in the Cult's recruitment, buildings (tier 3 Hydra Pens), RoR panel, army skills or Names of Power;
  allied outposts don't offer them.
- 2026-12-14 (any new campaign or a loaded save): the Cult of Excess carries "Hatred of Eataine" and Eataine "The Cult
  of Excess" (relations -60 with each other); no turn-1 non-aggression pact between them; log "Old hatred: ... applied".
- 2026-12-14 (Naggarond, Hanil-Khar every 4th turn): the Black Arks event shows the gold as its own "+N" line and the
  treasury rises by it (log "custom Black Ark event failed" means the old direct payment was used).
- 2026-12-14 (Naggarond): Legacy of Nagarythe shows vigour loss reduction -15% in green. Hanil-Khar Black Ark tribute
  (every 4th turn): log lines "Black Ark plunder (sack|battle)" and "Black Ark battle: ... treasury a -> b" (check the
  battle gold is really in the 'after' value), and the tribute's "+N gold share of plunder".
- 2026-12-12 (Cult tech tree Era 1 + units; new campaign needed for the tree): Dark Coven's Allure lines and cards
  include Bleakswords, Darkshards, Coven Guard; Draughts of Delirious Delights shows physical resistance +6% (no
  leadership) and Depraved Cultists get Vanguard Deployment (deploy ahead in battle); Initiates of the Coven leadership +5;
  no Fiends card or text anywhere in the Cult tree (Sorcerous Experiments, Spectacles of the Arena); Rites of Indulgence
  is the branch head (growth +15) and Whispers in the Dark its child; Feeding the Roost now reads Sorcerous Experiments;
  The Sorceress's Pupils: Cultist recruit rank +2, Cultist ward save +6% in battle, and after research every Slaanesh
  Sorceress / Supreme Sorceress carries the corruption bundle (since 2026-12-15 from Seductive Diplomacy instead) (province corruption +1 near her; log line
  "The Sorceress's Pupils" in druchii_tech_tree_log.txt). The Umbral Pall: Depraved Cultists in that Druchii Anointed's
  army get Evasion. Cult Chaos Warriors and Chaos Knights of Slaanesh cards show x/3.
- 2026-12-12: Chains of Velvet (Cult Era 1, replaced Velvet Diplomacy): captives +10% in the post-battle screen; a raid
  pays +50% slaves (log "Druchii Slave Raids: ... raided N slaves -> +N/2, rounded up" in druchii_tech_tree_log.txt; slave tooltip
  shows the "Raiding (Druchii Slave Raids)" factor).
- 2026-12-11: Quintex (any Cult major settlement with a Slave Gate): garrison shows the Cult's shieldless Darkshards,
  no Darkshards (Shields). New campaign: the short-victory rewards screen lists Purveyor of Excess (log "victory config:
  Cult short-victory follower -> Purveyor of Excess"); campaigns started before still show the Privateer there.
- 2026-12-11: the Cult's Beastmasters chain (all three levels) shows Slaanesh's Sensuous Caress picture, not the dragon.
- 2026-12-11: Cult short victory: the reward follower shows as "Purveyor of Excess" with the Cult quote (log
  "Black Ark Privateer -> Purveyor of Excess"); same effects as CA's Black Ark Privateer; other Dark Elves keep the Privateer.
- 2026-12-11: Ghrond's levies: with Ghrond and its Convent of Sorcery the cards show x/12 Bleakswords, Darkshards and
  Coven Guard (log "levy caps: Bleakswords 12, Darkshards 12, Coven Guard 12"), back to 6/6/3 if Ghrond is lost;
  Cult-only tooltip line on the Convent. Other Dark Elves see no new line.
- 2026-12-12: The Verdant Covens (Cult Era 2 head, renamed): jungle regions of the Cult get the "Verdant Covens" region
  bundle after the research (log "Verdant Covens: jungle acclimatisation on ..."; region panel: climate penalties
  cancelled), and lose it if captured. Draughts of Delirious Delights now green (vigour -15%); Initiates speed +6%.
- 2026-12-12: Coven garrisons: after The Verdant Covens, each Cult settlement gets up to +1 Depraved Cultists per tier,
  only as far as the garrison stays <= 20 (never replacing units; log "Coven garrisons: ..."; docs/COP_GARRISON_LOG.md
  43b). Check: extra cultists in small settlements, none where the garrison is full, same names and city model.
- **Confirmed 2026-12-12 (author, Quintex tier 5 with TEST):** the swap runs on turn 1 (log) and the garrison shows the
  Cult units: 20 units = settlement 5 + walls 3 (Dread Bulwark, the Slave Gate chain) + Pleasure Cult, shieldless Darkshards, no Dreadspears/Shades/
  Executioners. The garrison seems capped at 20 (Pleasure Cult units beyond that missing). Still open from the list below:
  city model/slots, tier upgrade, captured/resettled settlements, swap back to vanilla.
- 2026-12-11: the Cult's own settlement and walls chains with cultist garrisons (build_cult.py section 43, Lua
  SETTLEMENT_SWAPS; full list and revert steps in docs/COP_GARRISON_LOG.md). Check: the starting settlements swap
  (log "swapping wh2_main_def_settlement_..."), same city model and slots, the garrison panel shows Cult units (CA's
  count per tier), upgrades, captured / resettled settlements become the Cult chain, another Dark Elf faction taking a
  Cult settlement gets the vanilla chain back. Pleasure Cult garrison: Blade Maidens and Cult Daemonettes.
- 2026-12-11: Coven Guard halfway between Dreadspears and Silverin Guard (armour 55, leadership 70, magic resistance
  15, spear 21/7/17, cost 650 / upkeep 163); details in docs/COP_GARRISON_LOG.md.
- 2026-12-11: no Khaine Regiments of Renown for the Cult (Sisters of the Singing Doom, Blades of the Blood Queen, The
  Crows of Khaine, The Hellebronai): exclusion set + script lock with the message "This regiment serves Khaine, not
  the Cult of Pleasure." Check the RoR panel (locked or gone) and that other Dark Elves still get them. Coven
  Assassin: own long text (no Khaine).
- 2026-12-11: the Cult's own landmarks: The Rapture Pits (Har Ganeth, instead of Hellebron's Palace) and The Veiled
  Pavilion (Tor Yvresse, instead of the Warden's Tower). Check the Cult sees only its own landmark in each slot (other
  Dark Elves still the vanilla ones), names, quotes, icons and effect lines; the TEST script's max-buildings builds both.
- 2026-12-11: the Cult's own medicine chain (druchii_cult_resource_medicine: Herb Gatherer's Camp, Exotic Hothouse,
  Alchemy Workshop): its unit lines name the Anointed Blade Maidens and Brides of Ecstasy, and the Workshop's recruit
  rank goes to the Cultist instead of the Death Hag. Check a herb settlement offers the Cult copy only (the vanilla
  chain must not show for the Cult) and that other Dark Elves still get the vanilla one. Buildings the Cult already
  has in old saves stay vanilla.
- 2026-12-11: Brides of Ecstasy (the Cult's Sisters of Slaughter copy): name and texts; whip with CA's Charmed instead
  of poison; Exquisite Torment (passive, replaces Trial of Blades: enemies within 20 m leadership -6, melee defence -6;
  Lash of Slaanesh icon); Dance of the Seven Veils (active, one use, 24 s; Dance of Dreaming icon: own melee defence
  +15, missile block +25%; enemies within 25 m leadership -8, melee attack -6). Check both icons, that the aura and
  the enemy part of the Dance actually hit nearby enemies, and the renamed texts in the Cult tech tree, Line Breaker,
  Rapture of Blades and the Names of Power choice The Faithful (option now The Anointed).
- 2026-12-10: Anointed Blade Maidens v3: no Poisoned Attacks (own weapon copy), and a
  Possession button (Witchbrew's timing: one use, 24 s; Daemonic Possession icon): speed and charge speed +25%,
  base damage +50%, armour-piercing damage x2, physical resistance +10%, ward save 15%, Unbreakable, Perfect Vigour, Magical Attacks only while it runs. Check the icon,
  the stat panel (no poison; magical only while possessed) and the buffs while it runs.
- 2026-12-10: Cult tech tree fixes: no vanilla Witch Elves or Dreadspears unit cards or texts in the Cult's techs (own
  sets of the Cult's units; Festivals of Ruin's ward save now names Anointed Blade Maidens and Sisters of Slaughter),
  and the Devotees' melee lines (melee attack, charge, speed, weapon strength) now cover the Crossbows too.
- 2026-12-10: the Cult's own tech tree draft (cult_tech_tree.py; table in docs/TECH_TREE.md): every Era 1-4 tech has
  a Cult name, quote and effects; check names, effect lines and unit cards in the tooltips, that each era gate
  unlocks the next era, and that the heroes' recruit-rank lines reach the Cult's own heroes. New campaign needed.
- 2026-12-10: Cult tech names in Era 1's first branch: Dark Coven's Allure (was For Nagarythe!) and Draughts of
  Delirious Delights (was Northern Watchtower Rotation), same effects, new quotes; the Cult's own Upgrade I needs Dark
  Coven's Allure, so check Era 2 still unlocks. New campaign needed.
- 2026-12-10: the Cult's first tech is "The Cult Settles" (own Cult-only node on Nagarythe Reborn!'s spot): growth +5
  in every province, no slave income line; its three children still unlock from it. New campaign needed.
- 2026-12-10: Cult of Excess (Arathar's army) gets 4 Depraved Cultists instead of 2 Devotees, and every second
  Bleakswords (2nd, 4th, ...) in each starting army becomes Depraved Cultists (log: "Cult of Excess: N Bleakswords found, M swapped for
  Depraved Cultists"); those Depraved Cultists get the fixed rank 3 the Devotees had.
- 2026-12-10 batch: (1) Druchii Anointed's Devoted Murderers gives Depraved Cultists Frenzy too (effect text names
  both); (2) Line Breaker (Morathi, Supreme Sorceress, High Beastmaster) covers Depraved Cultists; (3) Morathi starts
  with 2 Depraved Cultists, 1 Devotees (Crossbows), Dark Riders (Shields), Anointed Blade Maidens, Cult Daemonettes
  (TEST script still adds 2 more Depraved Cultists); faction-screen preview (Mixu) uses the copy keys now, check the
  cards show; (4) caps: Sisters of Slaughter x/6, Bloodwrack Medusa x/6, Bloodwrack Shrine x/3, War Hydra x/3,
  Pleasureseekers x/3, Preyton x/3 (Regiments of the Cult bundle), Seekers x/6 and Summoned Daemon Prince x/3 (Dens
  bundle, fixed now). Sisters/Medusa/Shrine/War Hydra are new Cult copies: vanilla ones gone for the Cult; Medusa and
  Shrine from the Sorcery chain, War Hydra also from Clar Karond's lairs; Arenas techs still reach the Shrine copy.
- 2026-12-10: the Cult recruits Anointed Blade Maidens (its Witch Elves copy, `druchii_cult_def_inf_witch_elves_0`) at
  Pleasure Cult tiers 3-5, card x/6; the vanilla Witch Elves are gone for the Cult; Pleasure Through Pain instead of
  Frenzy; other Dark Elves still have Witch Elves. v2: melee attack 42 / defence 30, no Frenzy, Witchbrew or Madness of
  Khaine line, Pleasure Through Pain on the unit, own text, violet mirrored card; Cult skill lines say Anointed Blade Maidens.
- 2026-12-09: Cult levy caps are fixed: cards show x/6 Bleakswords, x/6 Darkshards, x/3 Coven Guard (Cult Levies
  bundle; log line "levy caps: Bleakswords 6, Darkshards 6, Coven Guard 3").
- 2026-12-09: the Cult's Dreadspears copy shows as "Coven Guard" (card, cap line, Halls of Ravaging messages, Guardian
  line); other Dark Elves still have Dreadspears.
- 2026-12-09: Depraved Cultists (`druchii_cult_inf_depraved_cultists`, build_cult.py section 36c): offered by every
  Pleasure Cult level for the Cult only; a loose 160-man horde, 8 deep; a bit faster than Bleakswords.
  v2 (after the first test): no rampage at battle start (Feral Rage now: rampage only below 75% / 25% health); own
  crimson, mirrored card and info picture; datacard lines Expendable and Rampage. Card options A-D in card_art.py
  (CARD_VARIANT in build_cult.py). v3: physical resistance 6%. v4/v5: no cap (the cap of 6 was removed again); cost 550 / upkeep 138. TEST pack: 2 of them in Morathi's starting army (log line
  "Depraved Cultists: +2 units for Morathi").
- 2026-12-08: Cult cards show x/6 for the five copies (and the originals are gone); no confederation offer between the
  Cult and other Dark Elves; Death Night Cometh! tooltip shows the slave cost and cooldown lines; Black Staff blue;
  Kouran's upkeep 0; era-head costs.
- Royal Hydra: locked before Pit-Blooded, then x/3 on the card; +20% size visible; stats, cost 2000 / upkeep 500;
  offered at the Dragon Hatchery / Dragon Tower / Preyton's Pen; War Hydra skill and tech bonuses reach it.
- Monster caps 4 / 6 / 6 (Black Dragon, War Hydra, Kharibdyss); Arenas lines on the Bloodwrack Shrine.
- Shades caps 4 / 4 / 4 (Naggarond and the Cult); Pit-Blooded's name in the tree.
- Malekith: slave income +5% in every region, gone while wounded.
- Logs after a load: `lord bundle on Malekith` (druchii_malekith_log.txt), `faction effects:` (Cult log).
- Older: Tullaris re-equip; Hellebron's army and preview; Upgrade IV row and unlock; Arenas lines on Medusas and
  Dragons; Dreadspears' Defensive Stance off away from lords/heroes; Envenomed Blades / Watchtower Veteran; Eyes of the
  Dark Convent relations; Cold Ones upkeep -10%; City Guard, Endless Toil, Frontier Punishment Duty, Black Ark sight,
  Hanil-Khar tribute, Depraved Noble backgrounds, Names of Power dilemmas.

## Open questions / known gaps

- **Malekith's "+50% Allegiance" text** still shows on his character panel in game (author: the effect is gone, the
  text remains). Only source: CA's `wh2_main_lord_trait_malekith`; the faction doesn't have it, no mod/script applies
  it, startpos files don't bake it. Not the background-skill tooltip, not the unit-card panel's lists. Next: a screenshot
  (which panel element), then hide it (copy of CA's panel twui, masters only) or neutralise the vanilla bundle's rows.
- **Royal Hydra recolour** (red head scales): needs a recoloured copy of `def_war_hydra_01_base_colour.dds`, own
  material + wsmodel + variantmeshdefinition, and the variant row pointed at it (CA's Chill of Sontar does the same).
  Check first whether the `_mask` texture tints those scales. CA-asset copies stay in the masters, not in the repo.
- **Era 5 (Dark Elf and Cult) on hold** until at least game update 9.1 (about mid-January 2027, author's call 2026-12-16): stays locked/TBA, no work before then.
- Era 4: check Death Night Cometh! in game (bundle on/off with the rite); Era 5 gate name/effects and names/effects of the 12 Era 5 placeholder techs (theme: the End Times foe); Placeholder 3 name. Check Supremacy of the Seas: Kharibdyss card shows
  x/(6 + Black Arks), log line "Supremacy of the Seas" in druchii_tech_tree_log.txt. Check The Exiles in game: army
  bundle values follow its Dark Riders/Shades (log `druchii_tech_tree_log.txt`), refresh after moving units between armies.
- Dreadlord sword upgrade (Armour Destruction suggested), not built. The First Draich's icon may be missing.
- Kouran legendary hero: on hold. CRASH 10's root cause is still unknown (avoided).

## Ideas for later (Cult of Pleasure, researched only, author 2026-12-09)

Ways to set the Cult further apart from the generic Dark Elves. Nothing built.
- **Cult sites spread by Sorceresses, unlocked by tech.** CA's Ghrond Minor Cult can't be multiplied: one copy per Minor
  Cult, owned by CA's minor-cult faction, one per region. Native route instead, as the Slaanesh/Khorne/Nurgle/Tzeentch
  "Establish Cult" actions: a new wizard `agent_actions` row (success `wh3_main_agent_action_hinder_settlement_success_establish_cult`,
  CA has it only for dignitary/runesmith), switched on by an `active` effect (`effect_bonus_value_agent_action_record_junctions`,
  as the Vampire Coven) put in a tech; a campaign group limited to the Cult and its Sorceress subtypes
  (`campaign_group_member_criteria_*`) pointing at our own CULT-type slot set (`campaign_group_agent_action_foreign_slots`),
  whose buildings are modelled on the Ghrond one. Untested: a wizard using that action.
- **Gates (Be'lakor's rifts).** Teleport networks are baked into the startpos, so a new Cult network won't exist in a
  campaign. Workable: add the Cult to faction set `belakor` (network `wh3_main_teleportation_network_belakor`, shared with
  Be'lakor) and open rifts by script (`cm:teleportation_network_open_node(province_key[, template])`), e.g. one per Cult
  site after a tech. Alternative: a ritual teleport (`ritual_payload_teleport_armies`).
- **Novice Devotees**: built 2026-12-09 as the Depraved Cultists (see Pending in-game tests). Rag-tag look still
  possible later: our own variantmeshdefinition mixing existing human parts (Asset Editor work).

## Pick up here

1. New campaign as the Cult: test the 2026-12-10/11/12 batches (Pending in-game tests).
2. Older: Royal Hydra, Shades caps, Malekith "+50% Allegiance" screenshot; Era 4 Beasts & Plunder picks (TECH_TREE.md).

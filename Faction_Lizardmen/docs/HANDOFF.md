# Handoff: Faction_Lizardmen

Last updated: 2026-12-26

## State
- Research: docs/MAZDAMUNDI_RESEARCH.md (Mazdamundi's effects, skills, items, how the Geomantic Web works).
- Idea (author 2026-12-18): web strength 6..10 tied to Lord Mazdamundi (buildings only reach 5). Design waits for the
  web-strength test below.
- Lizardmen_TEST_MOD (TEST only, never ship): builder build_lizardmen_test.py + script lizardmen_test.lua. Built,
  refcheck 0, syntax-checked, copied into data. Not mock-run.
- Lizardmen_Hexoatl_MOD (2026-12-20, UNTESTED): builder build_lizardmen_hexoatl.py. Mazdamundi's faction bundle gets
  lizardmen_hexoatl_diplomacy_corruption: -80 on top of the vanilla -20 (total -100) with 13 corrupting subcultures
  (chs, dae, kho, nur, sla, tze, nor, bst, skv, vmp, cst, nag, chd) + faction wh2_main_def_cult_of_pleasure. Cult of
  Excess left out (author). Cobra Mace: poison row set to 0, Dampened attacks added (author's option A; other options
  offered were enemy spell cost +15%, custom "Unforging" cooldown hits, more item theft). Built, refcheck 0, in data.
  2026-12-20 later: Star Chamber -40% set to 0, replaced by upkeep -20% for armies led by Slann (18 Slann subtypes +
  Mazdamundi; copy of Kroq-Gar's Oldblood effect). Innate: Temple Guard upkeep -30% set to 0, replaced by Temple Guard
  Barrier +500 in his army (unit set lzd_templeguard). Diplomacy text shortened (no Cult of Pleasure mention).
- Slann Channelling (2026-12-20, UNTESTED, mock-run OK): replaces Rite cost -30% (row set to 0; faction screen gets a
  text-only line). Script lizardmen_hexoatl.lua (DEBUG_LOG on, lizardmen_hexoatl_log.txt) adds force bundle
  lizardmen_hexoatl_slann_channelling to Hexoatl armies led by a Slann/Mazdamundi in Channelling (ForceAdoptsStance +
  0.2 s, FactionTurnStart, first tick) and removes it otherwise. Bundle: WoM reserve +10/turn, corruption -1 in the
  province (force_to_province_any), web strength +1 (geomancy dummy, force_to_province_own: does a force scope feed
  the web? unknown). Beyond 5 only matters once levels 6..10 exist.
- 2026-12-20 rework ("+0" red lines, author): Mazdamundi now uses his own faction bundle
  lizardmen_hexoatl_mazdamundi_faction_effects (faction_starting_general_effects override) and his own innate skill
  lizardmen_hexoatl_skill_innate_mazdamundi (node wh2_main_skill_node_lzd_mazdamundi_innate_01 override); CA's are
  untouched. Only the Cobra Mace keeps a 0-value poison row (quest-bound item). Starting army: Bastiladon
  (Revivification Crystal) + Kroxigor -> Feral Carnosaur (first tick, IE only; Mixu preview in the frontend script).
  Stance listener now logs every Hexoatl stance change (first test: no log at all, army died before the next turn).
- 2026-12-20 test 2 (author): faction screen clean, starting army fine. Log: Slann Channelling bundle WAS added on
  entering Channelling and removed when recruiting switched the army to Muster. Author still saw only the vanilla
  stance tooltip -> Hexoatl now has its own Channelling stance bundle (vanilla effects + Slann text line,
  campaign_stance_effects_junctions faction row). Cobra Mace item theft +50% -> +25%. Temple Guard barrier +500 -> +1000.
- 2026-12-20 test 3 (author): Lord effects confirmed clean (no +0% Temple Guard line, Barrier +1000 shows); stance
  tooltip showed the Slann text line. v3: stance WoM line is an own copy reading "+15 per turn (+10 more when led by a
  Slann Mage-Priest)"; the text line now reads "When led by a Slann Mage-Priest: Geomantic Web strength +1 and
  corruption -1 in this province". ENGINE_LESSONS updated (confirmed) and the old Dark Elf note corrected.
- 2026-12-20 test 4 (author): Hexoatl capital showed web strength 2 on turns 1 and 2 (Locus there, +3 TEST bundle,
  Mazdamundi channelling in the province). Cause: a node runs at the strength of its strongest link to a neighbouring
  province capital (CA loc geomantic_web_strength_tooltip / hp point 3); the neighbours were weak, so 2 hid both
  bonuses. Design consequence: a +1 on one province can't lift it above its best neighbour; going past 5 needs the
  neighbours past 5 too (faction-wide bonus or neighbouring Slann). TEST v2: nearest 3 province capitals transferred
  to Hexoatl with a Locus, Hexoatl capital gets a Spire (4). Expected turn 2: 8 both add / 7 only +3 / 5 only army +1
  / 4 neither.
- 2026-12-20 test 5 (author, CONFIRMED): TEST v2 showed Hexoatl at web strength 8 on turn 2 (Spire 4 + faction
  bundle +3 + Slann Channelling +1; neighbours Skeggi, Pahuax, Isle of the Crimson Skull with a Locus = 5 + 3 = 8).
  Log: Mazdamundi channelling in the Isthmus of Lustria, Slann bundle on. So: bundle strength ADDS to buildings, and
  the army-scope force_to_province_own +1 feeds the web. Strength above 5 is shown (8) though commandments still use
  the _5 bundle for 5..10: levels 6..10 need new commandment bundles (provincial_initiative_strength_levels rows).
- 2026-12-20 NEW Lizardmen_Geomancy_MOD (all Lizardmen; builder _build_scripts/build_lizardmen_geomancy.py; script
  script/campaign/mod/lizardmen_geomancy.lua). UNTESTED. Built, refcheck 0, Lua mock OK, installed.
  1. Web levels 6..10: provincial_initiative_strength_levels rows 6..10 of the four commandments point at new bundles
     lizardmen_geomancy_alignment_of_<X>_<6..10> = CA's _5 bundle + shared bonuses, step n = 1..5: replenishment +n%,
     ward save +n% and leadership +n vs armies that spread corruption (CA's battle-context effects + their _morathi
     twins for the Cult of Pleasure), upkeep -3n% (-15% at 10), and corruption in ADJACENT provinces -1/-1/-2/-2/-3
     (CA's wh3_main_effect_corruption_reduction_adjacent_provinces, scope province_to_province_adjacent_any; author
     2026-12-20 dropped the local corruption -n as too much; Order keeps only its own -5).
  2. Temple cities Hexoatl, Itza, Zlatlan: region bundle lizardmen_geomancy_temple_city while Lizardmen-held (script,
     owner change + Lizardmen turn start + load): web +1 own province (CA effect, visible) and +1 adjacent provinces
     (own copy with the "geomancy" bonus value, hidden _unseen scope, ownership "any").
  The Hexoatl Channelling +1 stays in Lizardmen_Hexoatl_MOD.
- 2026-12-20 Hexoatl v4 (author), UNTESTED: Lord: spell range +50% -> +25% plus spell cooldown -15%; enemy miscast
  +25% -> Winds of Magic cost +15% for enemy spells. Faction: Slann Mage-Priests (not Mazdamundi) spell targeting range
  +25% (character bundle lizardmen_hexoatl_slann_spell_range put on by the script: load, Hexoatl turn start,
  CharacterCreated/Recruited; text line on the faction screen); Rite of Awakening cooldown -5 turns (10 -> 5, bonus
  cooldown_mod); Rite of Sotek effect duration -5 turns (15 -> 10, bonus effect_bundle_duration_mod, as Dechala's).
- 2026-12-20 Lizardmen_TEST_MOD v3: +100,000 gold, whole Hexoatl province + 3 nearest province capitals, Locus (5) on
  Hexoatl and those capitals, all Hexoatl characters rank 3, Mazdamundi's Cobra Mace + Sunburst Standard. Web test
  bundles +2 (turn 2) then +4 (turn 3): expected Hexoatl web 6 / 8 / 10 on turns 1 / 2 / 3.
- 2026-12-20 Lizardmen_TEST_MOD v4 (author): also removes every Slaanesh-culture army standing in Hexoatl's province
  (the "Carnality" armies; faction names logged), researches all technologies, sets every Hexoatl settlement's main
  building to the top (5 / minor 3), raises every building to the top of its chain (CHAIN_TOP generated from the
  game data) and fills empty slots from a list with the defence building first; refused buildings are logged.
  Saved key lizardmen_test_v4_setup_done: needs a NEW campaign.
- 2026-12-20 test 6 (author, TEST v4): Mazdamundi channelling in Hexoatl's province every turn; web read 5 / 7 / 9 / 9
  on turns 1-4 = Locus 5 + faction test bundle 0 / +2 / +4 / +4. Log: temple-city bundle on Hexoatl from turn 1, Slann
  bundle from turn 2. Reading: the neighbours (Locus + same test bundle) were 5 / 7 / 9 and capped Hexoatl, so the
  own-province +1s were hidden, NOT disproved; but the neighbours did not show the temple "adjacent" +1 (Skeggi would
  have been one higher) -> that part most likely failed. Fix (Geomancy v2): the adjacent +1 is now CA's own web effect
  in its own region bundle lizardmen_geomancy_temple_city_adjacent (was an own effect copy). TEST v5: Hexoatl Pylon
  (3), neighbours Locus + region bundle +3; expected Hexoatl 4 / 5 / 6 / 10 on turns 1-4 (own +1 / Channelling +1 /
  adjacent +1 from the nearest neighbour / +4 faction-wide), neighbours 8.
- 2026-12-20 test 7 (author, TEST v5): CONFIRMED the level 6+ shared effects show on the commandments, and the faction
  and lord changes (Hexoatl v4) look right on the pre-game faction screen. Open: an ALREADY ACTIVE commandment (issued
  on an earlier turn) did not show the new level. No script API reads or re-issues a provincial commandment (CA
  scripts only have character/faction initiatives), so it is engine behaviour. To tell apart: (a) a one-turn lag
  (the TEST script raises strength in FactionTurnStart, likely after the engine set the commandment level) or
  (b) the level is fixed when the commandment is issued (re-issue needed). Asked the author.
- 2026-12-20 test 7 result (author, TEST v5): Hexoatl web 4 / 5 / 5 / 9. CONFIRMED: temple-city own-province +1 (region
  bundle, region_to_province_own) and Slann Channelling +1. FAILED: the region -> adjacent-province scope (bundle on
  Skeggi on turn 3 did not reach Hexoatl). Geomancy v3: the script now puts lizardmen_geomancy_temple_city_neighbour
  (own-province +1) on the capital of each province bordering a Lizardmen-held temple city, while Lizardmen-held;
  the retired adjacent bundle stays in the data and is removed by the script. Mock OK, UNTESTED in game. TEST v6:
  turn-3 step dropped; check "Temple-City of the Old Ones: Neighbouring Province" on Skeggi.
- 2026-12-20 test 8 (author, TEST v6): Hexoatl 4-5-5-9; Skeggi showed "Temple-City of the Old Ones: Neighbouring
  Province" all turns and read 5-5-5-9 = capped by Hexoatl (its only linked neighbour of ours), so the neighbour +1 is
  not readable there; same effect + scope as the confirmed own-province +1, counted as very likely working.
  Active commandment: does NOT update (or display) when the web grows; author OK to leave it, asked for a reminder
  popup as backup. Scripts can't read web strength; TEST v7 logs whether faction_province:has_effect_bundle sees the
  commandment bundle (turn start + end). If it does, the reminder can be built on it (and on known strength raises:
  Geomantic building completed, temple-city bundles, Channelling start).
- 2026-12-20 test 9 (author, TEST v7 log): CONFIRMED faction_province:has_effect_bundle sees the commandment bundle,
  and the level is FIXED when issued (crafting_8 stayed 8 with the web back at 9; re-issued -> crafting_9; the turn
  after switching shows none). Built the reminder (Geomancy script, UNTESTED): event message for a human Lizardmen
  player's province (and its neighbours) with an active commandment below 10, once per province per turn, when a
  Geomantic building completes, a temple-city bundle is gained, a region changes owner, or Hexoatl's Slann Channelling
  starts (Hexoatl script calls the global lizardmen_geomancy_web_may_rise). Rite of Sotek: vanilla duration 15
  (ritual_payload_effect_bundles), ours -5 = 10; no other installed pack touches it.
- 2026-12-20 (author): Rite of Sotek still lasted 15 turns -> the bonus value effect_bundle_duration_mod did not
  work for Sotek. Now the Hexoatl script re-applies wh2_main_ritual_lzd_sotek for 10 turns on RitualCompletedEvent
  (Hexoatl only, AI too); the faction-screen line is text only. UNTESTED: perform the rite, check the faction
  effects show 10 turns left (the Rites panel may still show CA's 15 from the data).
- 2026-12-20 (author): the re-apply did not work either (still 15; the log shows it ran). Author's call: lock the
  Rite of Sotek for Hexoatl (lore: the Slann hold to the Great Plan). Script (UNTESTED): removes CA's unlock
  listener wh2_main_ritual_lzd_sotek_wh2_main_lzd_hexoatl_listener (wh2_campaign_rites.lua, set up pre-first-tick)
  and calls cm:lock_ritual on every load and Hexoatl turn start (AI too). Faction screen: the duration line is
  replaced by a red text line "Cannot perform Rite of Sotek: the Slann hold to the Great Plan".
- 2026-12-20 (author): corruption factions must not get better than about -80 with Mazdamundi (vanilla region gift
  = +40 attitude, cai wh3_default REGION_GIFT). Built A + B (UNTESTED): penalty -100 -> -150 in total (extra -130 on
  vanilla's -20); script blocks "regions,payments,state gift,state gift unilateral" offered by the corrupting
  subcultures + Cult of Pleasure to Hexoatl (cm:force_diplomacy, offer/accept false, one direction, every load).
  New text line on the faction screen: "Factions that spread corruption cannot offer settlements or payments".
  Test: as/against Morathi, the region and gold options towards Hexoatl are greyed out; relations show -150 line;
  log "gifts from corruption factions blocked". Fallback if they still climb past -80: a turn-start script cap
  (diplomatic_attitude_towards + cm:apply_dilemma_diplomatic_bonus).
- 2026-12-20 (author's test, TEST v8): web 8 -> 9 -> 8 with no re-issue; log shows crafting_8 (turn 2) ->
  crafting_9 (turn 3) -> commandments FOLLOW the web at the next turn start (log ended before turn 4). Sotek lock
  worked but the greyed-out rite looked wrong -> author: replace it. Hexoatl v5 (UNTESTED): own rite group
  lizardmen_hexoatl_rites (member row wh2_ritual_main_lzd_hexoatl overridden) = Awakening, Ferocity, Primeval
  Glory + Rite of Tepok (lizardmen_hexoatl_ritual_tepok: 3000 gold, cooldown 20, bundle 5 turns, icon
  rites_liz_mastery). Script reveals every climate_jungle region in cai_region_hint_area_lustria/southlands each
  round while the bundle is on; locked for a human until a Scrying Pool (wh2_main_lzd_scrying) stands. Awakening
  cooldown -5 and all Sotek lines removed; faction screen has one Rite of Tepok line. Needs a NEW campaign.
- 2026-12-20 (author): Tepok should unmask Skaven settlements and fully reveal enemy armies. No script API or data
  lifts the Skaven "ruin" disguise (searched CA scripts + Warhammer3.exe strings; only the Hero Scout Settlement
  action / colonise attempt, engine side; payload reveal_army_line_of_sight needs a target army). Built (UNTESTED):
  each round Under-Cities of Skaven factions in the area are revealed (cm:foreign_slot_set_reveal_to_faction); on
  performing the rite a located list-only message (group lizardmen_hexoatl_event_feed_tepok_skaven, index 47852)
  marks every Skaven-held settlement in the area. Armies in visible regions show units as usual; Ambush-stance
  armies stay hidden. TEST v9: Scrying Pool built turn 1 + lock check -> rite available turn 1; logs Skaven regions.
- 2026-12-21 (author's test): Rite of Tepok WORKS (unlock turn 1, jungle vision, Under-Cities revealed; no Skaven
  armies seen in jungle regions, maybe none there). The "Rite Unlocked" popup body was empty -> added
  event_feed_..._rite_unlocked_secondary_detail_lizardmen_hexoatl_ritual_tepok (unlock lore + rite lore + CA's
  instructions), as the Cult's rite. UNTESTED.
- 2026-12-21 (author): commandment text left as it is; the reminder now also fires when the web may DROP
  (UNTESTED): own text "The Geomantic Web may have weakened" (loc prefix ..._reminder_down_, same event group).
  Triggers: Lizardmen region lost (the losing human's provinces there + next to it, RegionFactionChangeEvent
  previous_faction), temple-city bundle removed, Geomantic building demolished (BuildingDemolished), Hexoatl Slann
  Channelling ending (global lizardmen_geomancy_web_may_drop). Throttle per province per turn per direction;
  skipped at commandment level 1. Test: Channelling on (rise message next turn), then off -> drop message.
- 2026-12-21 (author): Mazdamundi himself gives Geomantic Web +2 when he channels; other Slann still +1. Own force
  bundle lizardmen_hexoatl_slann_channelling_mazdamundi (same as the Slann bundle, web 2.0); the script picks the
  bundle by the general's subtype and never leaves both on a force (old saves move over at the next Hexoatl turn
  start or on load). Faction-screen and stance texts name both values. Uploaded to the Workshop item 2026-12-21. UNTESTED.
- 2026-12-21: RELEASED on the Steam Workshop as "Lord Mazdamundi - Master of the Geomantic Web (Hexoatl Overhaul)",
  item 3860072465 (public; tags campaign, overhaul). One bundle pack of Hexoatl + Geomancy
  (build_bundle.py --packs=Lizardmen_Hexoatl_MOD,Lizardmen_Geomancy_MOD); DEBUG_LOG = false in both scripts for the
  release (set true for local tests). Workshop files live in the masters _workshop\mazdamundi folder (not in the repo).
- 2026-12-20 (author): reminder should look like Population Surplus. Now an own event feed group
  lizardmen_geomancy_event_feed_reminder (index 47851, campaign_groups / campaign_group_members /
  campaign_group_member_criteria_values / event_feed_message_events, copied from CA's Glottkin "list only" plague
  message): persistent, located, instant_open False, province icon event_province_positive.png, picture
  lzd/civilisation_up. UNTESTED.
- 2026-12-26 clean-install test (author's laptop): the Workshop item shows in the mod manager, both scripts load without
  errors, a new Hexoatl campaign starts. DEBUG_LOG is off in the release, so the pending tests below are not covered.
## Pending in-game tests
- Mazdamundi Channelling: his army gets "Slann Channelling" with Geomantic Web +2 (another Slann: +1); stance
  and faction-screen texts show "+2 for Lord Mazdamundi".
- Geomancy mod: a province at web strength 6+ shows the commandment's level-5 effects plus replenishment, ward save /
  leadership vs corrupters, upkeep and "Corruption in adjacent provinces" lines (neighbours' corruption drops) (check the _morathi twins don't show as doubled lines; the
  commandment UI may still say level 5). Temple cities: settlement shows "Temple-City of the Old Ones"; web +1 in its
  province and the neighbours (region scopes feeding the web are UNCONFIRMED); bundle goes when the city is lost
  (lizardmen_geomancy_log.txt).
- Channelling stance tooltip (Hexoatl): "Winds of Magic power reserve: +15 per turn (+10 more when led by a Slann
  Mage-Priest)", movement cost, "When led by a Slann Mage-Priest: Geomantic Web strength +1 and corruption -1 ...".
  Check the WoM breakdown still credits the stance (the copy uses CA's channelling factor).
- Faction screen: no "+0" lines; Mazdamundi starts with a Feral Carnosaur, no Bastiladon / Kroxigor (log lines
  "starting army"). Cobra Mace tooltip (rank 12 quest): is there a red poison line?
- Hexoatl diplomacy: diplomacy screen with any Chaos/Daemon/Skaven/vampire/Norsca/Beastmen/Nagash faction or the Cult
  of Pleasure shows two Mazdamundi lines (-20 and -80); other non-Lizardmen only -20.
- Cobra Mace: tooltip shows Dampened attacks and NO poison line (a 0-value override; if poison still shows or still
  works, the override didn't win and another route is needed).
- Faction / lord screens: no Star Chamber line, no Temple Guard upkeep line (0-value overrides); new lines "Upkeep -20%
  for armies led by Slann Mage-Priests" and "Barrier hit points +1000 for Temple Guard units".
- Slann Channelling: put a Slann/Mazdamundi army in Channelling in an own province. Army effects show "Slann
  Channelling"; next turn +10 more WoM reserve, province corruption -1, web strength +1 on that province (if the
  force scope works). Leave the stance or swap the general: bundle goes (log). Faction screen: no Rite cost line.
- Web strength stacking (Lizardmen_TEST_MOD): new IE campaign as Hexoatl. Turn 1: every Hexoatl province capital gets
  main building level 5 + a Geomantic Locus; note the web strength. Turn 2: bundle "TEST: Geomantic Web +3" is
  applied; 8 = bundle and buildings add up, 5 = only the higher value counts. lizardmen_test_log.txt logs the
  capitals, their buildings and the bundle.
- Hexoatl v4: lord tooltip shows range +25%, cooldown -15%, enemy WoM cost +15% (no miscast line); faction screen
  shows the Slann range line, "Rite cooldown -5 turn(s) for Rite of Awakening", ""Cannot perform Rite of
  Sotek: ..." (check {{tr:}} names resolve); Rites panel: Awakening cooldown 5, Sotek locked even after 3 Sotek-set
  units (log "Rite of Sotek locked"); a Slann's
  character effects show "Mage-Priests of Hexoatl" (log "spell range bundle added").
## Open questions for the author
## Pick up here
- Game-test Lizardmen_Geomancy_MOD (levels 6..10 + temple cities); remove Lizardmen_TEST_MOD from data before shipping.

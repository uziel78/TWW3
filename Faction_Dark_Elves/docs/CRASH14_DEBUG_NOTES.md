# CRASH 14: debug notes (2026-12-16/17)

Key points from the listener-logger runs that found CRASH 14. The 71 MB log itself was deleted on 2026-12-17; this
is what is worth keeping from it. The fix and the rule are in HANDOFF.md (Pending in-game tests), MOD_HISTORY.md
and docs/ENGINE_LESSONS.md ("Do no work inside a mod's BuildingCompleted listeners").

## The crash

- Native access violation, null object, in a script context getter of the `BuildingCompleted` event:
  - `Warhammer3.exe+0x244a7df`: `context:building()`
  - `Warhammer3.exe+0x244b607`: `context:garrison_residence()`
- When: a building of the human Cult finishing.
  - by normal construction, in the Cult's pre-turn phase. The game fires these `BuildingCompleted` events before the
    Cult's `FactionTurnStart`, right after the `PooledResourceRegularIncome` events.
  - by an instant (slave) build, in the Cult's own turn.
- Never seen: for AI buildings (even with our listeners reading the event), or in turns with no completion.
- Always the FIRST native read of the event after the Cult's own listener conditions had run:
  - ours (the Coven condition, in the original code),
  - CA's next condition (`custom_event_generator_ScriptEventPlayerBuildingCompleted`, `wh_campaign_setup.lua`),
  - or CA's first handler (`building_completed_agriculturalist_trait`), when ours were the last conditions.
- CA's Fervour condition read `context:garrison_residence()` fine earlier in the same event, before ours.

## Engine side (from the exe, not fully understood)

- Getters `+0x244a7b0` (building) and `+0x244b5d8` (garrison_residence) both call `0x141353364`, then `0x141321e40`.
- `0x141353364` looks up `registry["lookup"][L]` for the calling Lua state: a full userdata holding
  `{ lua_State *, valid flag }`.
- `0x141321e40` returns null when the flag is off. Otherwise it reads and pops the top value of that state's stack.
  The flag is cleared on a type mismatch (error text "Trying to retrieve type %s, found type %s").
- So the getters fetch the event object through a per-Lua-state "lookup" record, and Lua work done by the conditions
  before them can leave it stale. What exactly breaks it was not found.

## Tests (same turn-2 save, quarry queued, end turn; then a turn-3 slave build)

| Build | Cult BuildingCompleted listeners | Result |
|---|---|---|
| Bundle, original code | den caps, Ghrond convent, Coven, rite, long victory (each reading the event in pcall) | crash in the Coven condition (`context:building()`) |
| Single reader | one reader (reads once into strings, objects kept referenced) + the others reading its strings | crash moved to CA's generator condition (`garrison_residence`) |
| GC test | reader + forced `collectgarbage()` | crashed at once |
| GC paused | reader + GC stopped | still crashed (so GC is not the whole story) |
| Test 4 | none | pass |
| Test 5 | reader | pass |
| Test 6 | reader + Coven | pass |
| Test 7 | reader + Coven + rite | pass |
| Test 8 | reader + Coven + rite + den caps | crash (CA's generator condition) |
| Test 9 | all, no `cm:model()` in conditions | crash (same place) |
| Test 10 | all, registered only in the Cult's turn | pre-turn pass; slave build crash (CA's first handler) |
| Test 11 | ONE listener, condition `true`, handler only schedules reactions | pass (slave build + end turn) |

## Listener order in a Cult BuildingCompleted event (test 11, the fixed build)

Conditions in registration order ("early" = registered before mod scripts load), then the handlers of those that
passed. CA evaluates every condition first, then runs the handlers (`core_object:event_callback`, lib_core.lua).

- Early conditions: `BuildingCompleted_ForceClimateTemperate`, `FervourSettlementConstruction_BuildingCompleted`,
  `thanquol_narrative_listeners_BuildingCompleted_Engine_4`, `building_completed_pledge_to_knowledge`.
- (Before the fix the Cult's six conditions came here, as soon as mod scripts load.)
- CA conditions: `custom_event_generator_ScriptEventPlayerBuildingCompleted`, `sea_region_building_listener`,
  `sword_of_khaine_BuildingCompleted`, `checking_progression_factor_2`, `lair_BuildingCompleted`,
  `BuildingCompletedBeastmen`, `KislevBuildingCompleted`, `IEVictoryConditionDefMorathiBuildLandmarkShort` / `Long`,
  `harmony_building_completed`, `UnderdeepBuildingCompleted`, `BuildingCompleted_mc_dwarf_builders`,
  `BuildingCompletedNeferata`, `BuildingCompletedVampiricClimate`, `BuildingCompletedVmpLibrary`,
  `BuildingCompleted_ulric_decrees_initiatives`, `Glottkin_Rotborne_NoTargets_BuildingCompleted`,
  `wh3_dlc29_gardens_of_nurgle_building_completed`, `wh3_dlc29_gardens_building_completed_mission`.
- Handlers: `building_completed_agriculturalist_trait` (early), `building_completed_industrialist_trait` (early),
  `custom_event_generator_ScriptEventPlayerBuildingCompleted`, `scripted_mis_wh3_dlc29_nag_mortarchs_nagashizzar`,
  then ours, `druchii_cult_building_completed` (condition `true`, added at the Cult's turn start, so last).

## The logger (to reuse for another event crash)

Kept in the masters folder, `_bundle/debug/` (not in the repo, not published):

- `!!druchii_debug_listeners.lua`: wraps `core.add_listener` (and the 361 listeners registered before it loads, tagged
  "early") so each condition (`C`) and handler (`H`) writes its name, event and source line, flushed, BEFORE it runs.
  It also logs `cm:callback` (`CB`). The last line of the log is the listener that crashed. Output:
  `druchii_debug_listeners_log.txt` in the game folder (about 70 MB per session).
- `make_debug.py "<label>" <names to keep>`: the normal bundle + the logger. It registers only the named Druchii
  `BuildingCompleted` listeners, so they can be put back one at a time from the same save (bisect).

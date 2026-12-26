# Handoff: Faction_WarriorsOfChaos

Last updated: 2026-12-26

## Pick up here (on the main PC)
1. `git pull` in the repo. This folder was made on the laptop, so the masters don't have it yet.
2. Copy `Chaos_Decadent-Host_MOD`, `Chaos_Sigvald_MOD` (folders and .pack files) to `<MASTERS>/warhammer_3/`, and
   `build_chaos_decadent_host.py` and `build_chaos_sigvald.py` to its `_build_scripts/`. From then on the masters are the
   source of truth and `tools/sync_from_masters.sh Faction_WarriorsOfChaos` works as for the other factions.
3. Copy both packs into the game's data folder and enable them, then do the pending tests below.
4. Not on the Workshop. The author publishes from the main PC only. Before a release: `DEBUG_LOG = false` in every script,
   rebuild, and keep the `mod` tag (docs/ENGINE_LESSONS.md).

The N'Kari upload that adds the starting Spawn also waits for the main PC: Faction_Slaanesh/docs/HANDOFF.md.

## State
The author is happy with both mods for now (2026-12-26).
- **Chaos_Decadent-Host_MOD v2** (faction, script only): Slaanesh starting army, starting Chaos Sorcerer (Shadows) ->
  Chaos Sorcerer of Slaanesh (Lore of Slaanesh), faction-screen preview. CONFIRMED in game: the army, the Sorcerer's lore,
  and that he can move on turn 1. Players without Champions of Chaos keep CA's versions of what needs it (mock-run only).
- **Chaos_Sigvald_MOD v1** (lord): own innate skill with Speed +6 for non-daemonic Slaanesh units and campaign movement
  +10% (Lord's army). CONFIRMED in game: the faction screen, no extra lines, the "(Lord's army)" suffix.
- **Gifts of Chaos:** Sigvald has the same gifts and unit pools as Azazel in game 9.0.5, so no mod change. The author
  remembers a bug about a month earlier (Daemonettes missing), probably fixed by CA since. His Slaanesh gifts cost 25% less;
  that is CA's bonus and correct (author). Details: [SIGVALD_RESEARCH.md](SIGVALD_RESEARCH.md).

## Pending in-game tests
- New Sigvald campaign, turn 1: hover the World Events entries, no crash (the hero swap, Faction_Dark_Elves CRASH 13).
- Battle speeds with Chaos_Sigvald_MOD: Chaos Warriors of Slaanesh 33 -> 39, Marauders 40 -> 46, Spawn 47 -> 53, Chariots
  83 -> 89, Hellstriders 100 -> 106; Daemonettes unchanged.
- Optional: the gift Joyous Degradation gives Sigvald a Daemonette unit at once and another every 3 turns.
- Without Champions of Chaos: not testable on the author's account (all DLCs owned).

## Open questions for the author
- What else should change for Sigvald and the faction? Ideas at the end of SIGVALD_RESEARCH.md.

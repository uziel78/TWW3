# Handoff: Faction_Dark_Elves

Last updated: 2026-11-29. Rewrite this file at the end of every session; history goes in
[MOD_HISTORY.md](MOD_HISTORY.md).

## State

- **Druchii_Cult-of-Pleasure_MOD v39.** Confirmed in game up to v37's turn 1 (all packs load). New and
  untested (needs a new campaign):
  - Flesh Markets (was Open Markets); Sacrifice to Slaanesh "Rite Unlocked" popup text;
  - the six removed Regiments of Renown need lord level 99 for the Cult (faction_override rows);
  - den caps recount on building completion, settlement change and after load (Daemon Prince fix);
  - Ghrond: "Eyes of the Black Tower" (+200% line of sight) while the Cult holds it (Lua section 20).
- **Druchii_Cult-Characters_MOD v25.** New and untested:
  - Slaver hero on the engineer slot with its own "Slaver" tab, unlocked at the Furies' Roost (beasts_1),
    caps 1/1/2;
  - Cult Gates of Slaanesh that count down outside melee (`_build_scripts/cult_gates.py`, shared with
    Morathi);
  - Favour of the Dark Prince (+10% physical resistance) instead of Ward of Khaine in every Cult tree,
    including new Cult trees for the Master and the Khainite Assassin.
- **Druchii_Morathi_MOD v16.** Uses the Cult Gates and Favour of the Dark Prince.
- **Druchii_Cult-TEST_MOD** (temporary): tier 5 Quintex, +100000 gold, +5000 slaves, level-30 characters.
  Remove it from the masters, game data and this repo when the author says "remove TEST script" (ask
  before deleting).
- **Script rule:** no character reads or changes during turn 1 except the first-tick setup itself (see
  MOD_HISTORY, CRASH 9). New character features start on turn 2 (or at PendingBattle).
- Tools: `tools/refcheck.py` (run it on every new pack; all three packs: 0 missing references). Build
  packs from the masters' mod folders. Builders need `tools/pylib` and `tools/schemas` (or TWPACK_SCHEMA /
  PYTHONPATH pointing at them). `cult_gates.py` was added to `.sync`.

## Pending in-game tests

- With the TEST pack: Slaver recruitable from the Furies' Roost, tab named "Slaver", caps; Daemon Prince
  recruitable at the tier 5 Pleasure Cult; Gates count down in battle for Morathi, Supreme Sorceresses,
  Sorceresses and the Cultist; Favour of the Dark Prince in the trees; no removed RoR (e.g. Hellebronai)
  with level-30 lords; the rite popup text; Ghrond sight bonus after taking Ghrond.
- Older: Names of Power dilemmas and titles, AI Cult names from turn 2, High Temptress (3 uses), Cult of
  Excess start, Offer to the Dark Prince settlement-level log, Morathi's starting skills, Dark Radiance,
  Seekers cap, Cultist skills.

## Open questions / known gaps

- The other Regiments of Renown unlocking at level 30 is vanilla behaviour (unlock by lord level).
- Names of Power: the AI only gets names from turn 2 (turn-1 rule). Lords who already have a vanilla name
  keep it.
- Spawnmother uses physical resistance instead of health (no unit-set health bonus in WH3).
- The Dark Elf Raze is regrouped to every Dark Elf faction except the Cult (base game + MIXER); a Dark Elf
  faction added by another mod would lose Raze.
- Ghrond's Convent of Sorcery and the Dark Elf Tower of Hoeth landmarks still use CA's Sorceress effect.
- Later: High Beastmaster's two red-line slots, the Daemon Prince lord version, the how-they-play text,
  the Cult copy of the Pleasure Cult chain (inert Death Hag rows).

## Pick up here

Get the results of the TEST-pack campaign (Slaver, Daemon Prince, Gates, Favour, RoR, rite popup, Ghrond);
fix what fails, then remove the TEST pack when the author asks.

# Handoff: Faction_Dark_Elves

Last updated: 2026-11-29. Rewrite this file at the end of every session; history goes in
[MOD_HISTORY.md](MOD_HISTORY.md).

## State

- **Druchii_Cult-of-Pleasure_MOD v37.** Confirmed in game (2026-11-27/28): a new campaign loads and plays
  turn 1 with all three packs; "Offer to the Dark Prince" replaces Raze on the Cult's capture screen.
  Untested since v35:
  - the vanilla Sorceress' Abode is back (the Cult copy of the chain was reverted, v36);
  - Cult of Excess: Arathar the Depraved at level 6, with a Sorceress of Dark Magic embedded in his army,
    extra Devotees and Dark Riders; Bael'Sammon's army is kept again (v37);
  - the settlement level the offering notes before the battle (v33b);
  - the Coven bundle (+6 Sorceress capacity), lores limited to Dark Magic, Shadows and Slaanesh.
- **Script rule:** no character reads or changes during turn 1 except the first-tick setup itself (see
  MOD_HISTORY, CRASH 9). New character features start on turn 2 (or at PendingBattle).
- **Druchii_Cult-Characters_MOD v22.** Cult-only skill trees for every Sorceress / Supreme Sorceress lore
  and the High Beastmaster. New and untested:
  - Cult Names of Power for the Supreme Sorceresses (Arcane / Revered / Aristocratic, 6 dilemmas x 2 names
    each; builder module `_build_scripts/cult_names_of_power.py`; AI script
    `script/campaign/mod/druchii_cult_names_of_power.lua`). Full list in MOD_HISTORY (2026-11-29).
  - Last red-line slot: High Temptress (bound Hysterical Frenzy, 3 uses); was Veil of Excess (same key).
- **Druchii_Morathi_MOD v15.** Unchanged this session (see MOD_HISTORY).
- **Cult red line** (`_build_scripts/cult_army_skills.py`): Inspiring Presence, Line Breaker, Sheafmaster,
  Raid Leader, Lash Master, Champion of Excess, Daemonologist, Dark Radiance (Supreme Sorceresses), rank 7
  Bound in Rapture, Morathi's Will, Chosen of Excess, Rapture of Blades, then High Temptress (Supreme
  Sorceresses). The High Beastmaster keeps Strength Through Spite and Kindle the Fury.
- Tools: `tools/refcheck.py` (run it on every new pack). Build packs from the masters' mod folders. Builders
  need `tools/pylib` and `tools/schemas` (or TWPACK_SCHEMA / PYTHONPATH pointing at them).

## Pending in-game tests

- New Cult campaign: Arathar the Depraved (level 6) with the embedded Sorceress, Devotees and Dark Riders;
  Bael'Sammon's army outside Lothern; the Abode offering only Dark Magic, Shadows and Slaanesh.
- Supreme Sorceress: the three Names of Power skills fire Cult dilemmas; the chosen name shows in her title
  and tooltip; spell names (Frostkiss, Deathsigh: 2 casts) and Velvetvoice's Perfect Vigour in battle.
- AI Cult (play another faction): its lords get Cult names from turn 2.
- High Temptress: bound Hysterical Frenzy with 3 uses.
- Offer to the Dark Prince on turn 2+: log "settlement level N (noted before the battle)".
- Older untested items: Morathi's starting skills and tree, Dark Radiance, Daemon Prince at a tier 5
  Pleasure Cult, Seekers cap, Cultist skills.

## Open questions / known gaps

- Names of Power: the AI only gets names from turn 2 (turn-1 rule). Lords who already have a vanilla name
  keep it.
- Spawnmother uses physical resistance instead of health (no unit-set health bonus in WH3).
- The Dark Elf Raze is regrouped to every Dark Elf faction except the Cult (base game + MIXER); a Dark Elf
  faction added by another mod would lose Raze.
- Ghrond's Convent of Sorcery and the Dark Elf Tower of Hoeth landmarks still use CA's Sorceress effect.
- Later: High Beastmaster's two red-line slots, the Daemon Prince lord version, the how-they-play text,
  the Cult copy of the Pleasure Cult chain (inert Death Hag rows).

## Pick up here

Get the results of the pending tests above (Names of Power dilemmas and titles, Cult of Excess start, High
Temptress); adjust numbers and texts as the author asks.

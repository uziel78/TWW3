# Handoff: Faction_Dark_Elves

Last updated: 2026-11-28. Rewrite this file at the end of every session; history goes in
[MOD_HISTORY.md](MOD_HISTORY.md).

## State

- **Druchii_Cult-of-Pleasure_MOD v35.** Confirmed in game (2026-11-27): a new campaign loads and plays
  turn 1 with all three packs; "Offer to the Dark Prince" replaces Raze on the Cult's capture screen
  (captives enslaved, no gold), and from turn 2 its incident and corruption work. Untested: the settlement
  level noted before the battle (v33b; the first test read level 1),
  Sorceress lores limited to Dark Magic, Shadows and Slaanesh (Fire, Death, Beasts disabled) with the
  "Coven of the Dark Prince" bundle (+6 Sorceress capacity), the Cult's own Sorcery chain (Abode offers only
  those three lores), Cult of Excess changes (Arathar the Depraved at level 3, a level-6 Sorceress of Dark
  Magic and rank-3 Devotees in his army), the Saphery starting Sorceress as Lore of Slaanesh,
  RoR batch 2, Summoned Daemon Prince, Seekers cap, Morathi's corruption sorcery and Morathi's Will
  (from turn 2), Kharibdyss and Feral Manticore removed (chain, exclusion, script lock), Morathi's
  starting-skill fallback (turn 2).
- **Script rule:** no character reads or changes during turn 1 except the first-tick setup itself (see
  MOD_HISTORY, CRASH 9). New character features start on turn 2 (or at PendingBattle).
- **Mark of Slaanesh** (Cult unit list): Sorceresses and Supreme Sorceresses of Dark Magic, Shadows and
  Slaanesh; the High Beastmaster; the Master and the Khainite Assassin. Morathi and the
  other lores don't have it; Preyton, War Hydra and Doomfire Warlocks stay unmarked (author's choice).
- **Druchii_Morathi_MOD v15.** Her tree: Doombolt, Hysterical Frenzy, own Blessed by Evil, own A Thousand
  & One Dark Blessings (barrier +222 / +444; her unit has 666 barrier), A Dark Dalliance daemons only,
  Student of the Dark Tower and the two Gates of Slaanesh on her top line, Cult red line, "Temptress
  Supreme" (her weaker copy of N'Kari's Harvester of Souls) for Stand or Die!. She starts with Hekarti's
  Blessing, The First Sorceress and Student of the Dark Tower (points on creation; Cult script fallback at
  turn 2, flag v2). Untested.
- **Druchii_Cult-Characters_MOD v19.** Cult-only skill trees (faction node sets) for every Sorceress and
  Supreme Sorceress lore and the High Beastmaster. Supreme Sorceresses: Dark Radiance (the Fiendish Musk
  aura) and Veil of Excess (barrier 600) in the red line. Cultist: Mistress of Debauchery, Maintain Slave
  Stock, no Establish Cult. Untested in game.
- **Cult red line** (`_build_scripts/cult_army_skills.py`, identical rows in the Morathi and characters
  packs): Line Breaker, Sheafmaster, Raid Leader, Lash Master, Champion of Excess, Daemonologist, then
  rank 7 Bound in Rapture, Morathi's Will, Chosen of Excess, Rapture of Blades. The High Beastmaster keeps
  Strength Through Spite and Kindle the Fury for now.
- Tools: `tools/refcheck.py` (run it on every new pack; engine-list misses and MIXER faction keys are
  normal). Build packs from the masters' mod folders, never from a scratch copy.

## Pending in-game tests

- Offer to the Dark Prince on turn 2+ after a settlement battle: log "settlement level N (noted before the
  battle)" and matching slaves in the incident.
- Sorceress' Abode and hero / lord lists show only Dark Magic, Shadows and Slaanesh; Coven bundle (+6);
  log "Sorcery tier N ... converted" for vanilla Abodes; Mark on Shadows Sorceresses.
- New campaign: Arathar the Depraved (level 3) with a level-6 Sorceress and rank-3 Devotees; Saphery
  Sorceress of Slaanesh; Morathi with Student of the Dark Tower ticked.
- New Cult campaign: Morathi starts with Hekarti's Blessing and The First Sorceress; her tree and texts
  (Temptress Supreme quote); barrier bar; Sorcery of Excess from turn 2.
- Supreme Sorceress, Sorceress and High Beastmaster trees and the Mark of Slaanesh on their unit cards;
  Dark Radiance and Veil of Excess in battle.
- Cultist skills, Daemon Prince at a tier 5 Pleasure Cult, Seekers cap, Beastmasters without Kharibdyss
  and Feral Manticore.

## Open questions / known gaps

- The Dark Elf Raze is regrouped to every Dark Elf faction except the Cult (base game + MIXER); a Dark Elf
  faction added by another mod would lose Raze. The Cult pack names MIXER's four Dark Elf factions.
- Ghrond's Convent of Sorcery and the Dark Elf Tower of Hoeth landmarks still use CA's Sorceress effect
  (all five lores listed; the removed ones are disabled for the Cult anyway).
- The percentage barrier effect in Morathi's Sorcery of Excess is defined by CA but unused; unproven.
- Later: High Beastmaster's two red-line slots, the Daemon Prince lord version, the how-they-play text
  once the Cult is finished, the Cult copy of the Pleasure Cult chain (inert Death Hag rows).

## Pick up here

Get the results of the pending tests above (offering level, Sorceress lores and Abode, Cult of Excess start);
adjust numbers and texts as the author asks.

# Cult of Pleasure: Coven Guard and garrison change log (2026-12-11)

The author asked for a log of these changes so they can be reversed. Each entry lists what changed, where, the old
values, and how to undo it. Every change is in the Cult pack (Druchii_Cult-of-Pleasure_MOD), built by
`_build_scripts/build_cult.py`. After any revert: rebuild the pack, run refcheck, install it, and regenerate the
TEST mod (`build_test.py`).

Status: built, refcheck 0, installed. **Not yet confirmed in game.**

## 1. Coven Guard stats and cost

The Cult's Dreadspears copy (`druchii_cult_def_inf_dreadspears_0`, named Coven Guard) now sits halfway between
CA's Dreadspears and the High Elves' Silverin Guard.

| Value | Old (Dreadspears) | New | Silverin Guard |
|---|---|---|---|
| Armour | `wh2_main_plate_40` (40) | `wh2_main_plate_55` (55) | 75 |
| Melee attack | 26 | 27 | 28 |
| Melee defence | 42 | 42 | 42 |
| Leadership | 66 | 70 | 75 |
| Charge bonus | 8 | 6 | 4 |
| Bonus hit points | 55 | 57 | 60 |
| Magic resistance | 0 | 15 | 30 |
| Spear damage / AP / bonus vs large | 19 / 6 / 14 | 21 / 7 / 17 | 24 / 8 / 20 |
| Recruitment cost (also multiplayer and battle cost) | 450 | 650 | 850 |
| Upkeep | 113 | 163 | 213 |

- **Where:** `build_cult.py`, the block after `print('Coven Guard:', ...)`: `COVEN_GUARD_STATS`, `COVEN_GUARD_WEAPON`,
  `COVEN_GUARD_COST`, and the new weapon `druchii_cult_def_spear_coven_guard`.
- **Kept:** the shield, formation, anti-large charge defence and charge reflection.
- **Revert:** delete that block. The asserts in it record the old values.

## 2. Pleasure Cult chain garrison (section 21)

| Old garrison group | New garrison group | Unit |
|---|---|---|
| `wh2_main_def_inf_witch_elves_0` (CA's) | `druchii_cult_garrison_blade_maidens` | Anointed Blade Maidens |
| `wh3_main_sla_inf_daemonette_0` (CA's) | `druchii_cult_garrison_daemonettes` | the Cult's own Daemonettes |

Same counts per tier as before.

- **Revert:** in section 21, set `G_WITCH_ELVES` / `G_DAEMONETTES` back to those vanilla group keys, and delete the
  `_GARRISON_COPIES` import if nothing else uses it. Section 43 uses it too.

## 3. The Cult's own settlement and walls chains (section 43)

### New chains

The vanilla chains are disabled for the Cult (culture variant faction rows), and the copies are disabled for
everyone else.

| Vanilla chain | Cult copy | Levels |
|---|---|---|
| `wh2_main_def_settlement_major` | `druchii_cult_settlement_major` | 1–5, ruin |
| `wh2_main_def_settlement_minor` | `druchii_cult_settlement_minor` | 1–3, ruin |
| `wh2_main_def_defence_minor` (walls) | `druchii_cult_defence_minor` | 1–2 |
| `wh2_main_def_defence_norsca` (walls) | `druchii_cult_defence_norsca` | 1 |

### Rows copied from vanilla, unchanged

- chain, levels, upgrades
- set items, building sets, availability set `wh2_main_bas_def`
- effects, campaign bmd layers
- AI values and synergies
- slot unlocks, city models (`campaign_settlement_display_building_ids`), downgrade rows
- culture variant names and texts

### Changes from vanilla

- **No Dreadspears recruitment on the settlement levels.** The Coven Guard come only from the Halls of Ravaging.
- **Section 23's Sorceress capacity** (+1, major settlement tiers 2–5) is added to the Cult copy too. The rows on
  the vanilla chain stay.
- **New garrisons.** Each level has its own group, named after the level. Unit counts per tier are CA's.

### Garrisons

| Level | Vanilla | Cult |
|---|---|---|
| minor 1 (5) | 2 Bleakswords, 1 Darkshards, 2 Dreadspears | 2 Bleakswords, 1 Darkshards, 1 Devotees, 1 Depraved |
| minor 2 (6) | 2 Bleak, 2 Darkshards, 2 Dreadspears | 2 Bleak, 2 Darkshards, 1 Devotees, 1 Depraved |
| minor 3 (7) | 2 Bleak, 2 Darkshards, 2 Dreadspears, 1 Witch Elves | 2 Bleak, 2 Darkshards, 1 Devotees, 1 Depraved, 1 Blade Maidens |
| major 1 (8) | 3 Bleak, 3 Darkshards, 2 Dreadspears | 3 Bleak, 3 Darkshards, 1 Devotees, 1 Depraved |
| major 2 (10) | 3 Bleak, 3 Darkshards (shields), 4 Dreadspears | 3 Bleak, 3 Darkshards, 2 Devotees, 1 Depraved, 1 Coven Guard |
| major 3 (11) | 3 Bleak, 4 Darkshards (shields), 3 Dreadspears, 1 Shades | 3 Bleak, 3 Darkshards, 2 Devotees, 1 Devotees (Crossbows), 1 Coven Guard, 1 Blade Maidens |
| major 4 (11) | 2 Bleak, 4 Darkshards (shields), 3 Dreadspears, 1 Shades, 1 Executioners | 2 Bleak, 3 Darkshards, 2 Devotees, 1 Dev. (Crossbows), 1 Coven Guard, 1 Blade Maidens, 1 Brides of Ecstasy |
| major 5 (12) | 2 Bleak, 4 Darkshards (shields), 3 Dreadspears, 2 Shades, 1 Executioners | as tier 4, plus 1 Daemonettes |
| walls 1 (5), Norscan walls 1 | 2 Bleak, 2 Darkshards, 1 Dark Riders | 2 Bleak, 2 Darkshards, 1 Depraved |
| walls 2 (6) | 2 Bleak, 1 Darkshards, 2 Shades, 1 Dark Riders | 2 Bleak, 1 Darkshards, 1 Dev. (Crossbows), 1 Devotees, 1 Depraved |

Notes on the units:
- Bleakswords, Darkshards, Coven Guard, Blade Maidens, Brides and Daemonettes are the Cult's own unit copies.
  The Darkshards are the shieldless kind.
- "Devotees" is CA's Devotees of Slaanesh. "Depraved" is the Cult's Depraved Cultists.
- The Pleasure Cult chain's garrison (section 2) still comes on top of these.

### What stays vanilla

- Special settlements (Naggarond, Har Ganeth, Lothern, Tor Yvresse, Sartosa...).
- The Slave Gate copy's garrison (section 25a, approved earlier): Darkshards with shields and Dark Riders.

### Campaign script (`druchii_cult_recruitment.lua`)

- **`SETTLEMENT_SWAPS` and `swap_settlement_building`**, called first in `convert_barracks`. Runs at the Cult's
  turn start and on capture. Each vanilla building the Cult owns becomes the Cult copy of the same tier:
  - Primary slot: upgraded in place, never dismantled. CA's Vermintide endgame swaps a primary slot the same way.
  - Walls: dismantled, then rebuilt as the copy.
- **Listener `druchii_cult_settlement_returned`:** when another Dark Elf faction takes a settlement, the copies go
  back to the vanilla chains.

### To test in game

**2026-12-12, confirmed by the author (Quintex, tier 5, TEST mod):** 1 Coven Guard, 2 Bleakswords, 6 Darkshards (no
shields), 1 Daemonette, 2 Anointed Blade Maidens, 1 Brides of Ecstasy, 4 Devotees, 2 Devotees (Crossbows), 1 Dark Riders
= settlement major 5 + Dread Bulwark (walls tier 3 of the Slave Gate chain, defence major 3) + part of the Pleasure Cult garrison. 20 units in total: the
garrison looks capped at 20, the remaining Pleasure Cult units don't appear.

- A new campaign: the Cult's starting settlements show the Cult chain from turn 1 or 2. The script log shows
  `swapping wh2_main_def_settlement_...`.
- The city model and the slots stay the same, and the garrison panel lists the new units.
- Capturing a Dark Elf settlement and a non-Dark Elf settlement both give the Cult chain.
- Ruins resettled by the Cult.
- Upgrading tiers works.
- Another Dark Elf faction taking a Cult settlement gets the vanilla chain back.

### Revert

1. Delete section 43 in `build_cult.py`.
2. Delete the `garrisons=` option of `cult_chain_copy`. It's unused without section 43, so it can also stay.
3. Delete the Lua block `SETTLEMENT_SWAPS` / `swap_settlement_building`, the `if not swap_settlement_building(...)`
   wrapper in `convert_barracks`, and the listener `druchii_cult_settlement_returned`.
4. Saves where the Cult already owns the copies: before reverting, add a temporary Lua swap back. Call
   `swap_settlement_building(region, slot, name, false)` for the Cult's regions.

## Not done: more Depraved Cultists through a tech

Researched only. A garrison comes only from building levels; no effect, tech or script adds garrison units. Ways
it could work:
- **(a) A tech-locked walls tier (recommended).** A new level 3 on the Cult's walls chain, whose upgrade needs a
  Cult tech, with extra Depraved Cultists in its garrison. The likely table is CA's
  `technology_required_building_levels_junctions` (79 rows, e.g. a High Elf tech and their smith building). Which
  way that link works (does the tech unlock the building, or need it?) is still to be checked.
- **(b) The tech swaps chains.** The tech's script swaps every Cult settlement to a parallel "militia" copy of the
  settlement chains (twice the copies, heavier).

## 4. Ghrond's levies (author 2026-12-11)

- **What:** while the Cult owns Ghrond (Morathi's own city) with its Convent of Sorcery standing, the faction limits
  go up:
  - Coven Guard +9 (3 -> 12)
  - Bleakswords +6 (6 -> 12)
  - Darkshards +6 (6 -> 12; the Cult's shieldless copy)
- **Why the Convent:** Ghrond has its own unique building, so the tier-4 main-settlement fallback wasn't needed. The
  author first asked for the Coven Guard bonus on the Rapture Pits (Har Ganeth) earlier the same day, then moved it
  here.
- **How:**
  - `druchii_cult_recruitment.lua` section 6: `GHROND_REGION`, `GHROND_CONVENT`, `GHROND_LEVY_BONUS`,
    `holds_ghrond_convent`, and the extra lines at the top of `update_province_caps`.
  - Two recounts: listeners `druchii_cult_ghrond_convent_built` (BuildingCompleted) and `druchii_cult_ghrond_region`
    (RegionFactionChangeEvent).
- **Tooltip:** a text-only effect `druchii_cult_effect_ghrond_levies` on CA's Convent levels
  `wh2_main_special_ghrond_convent_of_sorcery_1/2`. It's limited to the Cult (`IsFactionMorathi`) and is added on
  top of the vanilla rows, which stay unchanged.
- **Revert:** delete those Lua lines and listeners, and the `GHROND_LEVY_TEXT` block in `build_cult.py`.

## 5. Slave Gate copy: shieldless Darkshards (author 2026-12-11, seen in Quintex)

- **What:** the major-settlement walls (`druchii_cult_defence_major`, the Slave Gate copy) still had CA's Darkshards
  with shields in the garrison. They're now the Cult's shieldless copy (`druchii_cult_def_inf_darkshards_0`) in the
  same numbers: 2 / 3 / 3.
- **Unchanged:** the Dark Riders (1 per level), which the Cult can recruit, and the Devotees.
- **Where:** `build_cult.py`, the `garrison_swap` of the `cult_chain_copy('wh2_main_def_defence_major', ...)` call.
- **Revert:** delete the `wh2_main_def_inf_darkshards_1` line there.

## 43b. Coven garrisons (2026-12-12, untested)

Author: once the Cult has researched **The Verdant Covens** (was The Verdant Covens) (Era 2 head, `druchii_tech_cult_def_1_0_0`), every Cult
settlement gets **up to +1 Depraved Cultists per tier** (minor up to +3, major up to +5), and the cultists must
**never push other units out**: they only fill room left under the garrison limit (20 units, seen in Quintex).

- A garrison can't depend on a tech, so `build_cult.py` section 43b makes twins of the Cult's settlement chains for
  each extra count k: `druchii_cult_coven<k>_settlement_major` (k 1-5) and `_minor` (k 1-3), copies of everything
  (`cult_chain_copy(..., twin=True)`), garrison = section 43's + min(k, tier) Depraved Cultists.
- The builder also writes `script/campaign/mod/druchii_cult_garrison_sizes.lua` (GARRISON_SIZES: garrison units of
  every building level, game data + Druchii packs + the Cult pack; 1,735 levels). Generated: don't edit.
- `druchii_cult_recruitment.lua` `coven_adjust` (after the swaps in `convert_barracks`: turn start, capture, right after
  the research; and listener `druchii_cult_coven_building` when a Cult building completes): k = the largest value
  <= tier with (plain tier garrison + every other building's garrison + k) <= 20; k = 0 keeps the plain Cult
  building. Swapped in place on the primary slot. Log: `Coven garrisons: <region> tier N, other buildings' garrison
  M, extra Depraved Cultists a -> b (<building>)`. Another Dark Elf faction taking the settlement gets the vanilla
  chain back (every twin).
- Example: Quintex at tier 5 with the Dread Bulwark and a Pleasure Cult is already over 20, so it gets none. A
  minor tier-2 settlement with tier-1 walls (6 + 5) gets +2.

To test: research The Verdant Covens, then check the log for `The Verdant Covens researched` and the `Coven garrisons:`
lines; the garrison panel shows the extra Depraved Cultists and every other unit still there; building something
in that settlement lowers the extra if room runs out (new log line).
Reverse: delete section 43b, `druchii_cult_garrison_sizes.lua` and the Lua Coven part (see the comments in both).

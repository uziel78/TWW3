# Cult of Pleasure dilemmas: proposal for approval (2026-12-17)

Two lists for the author:
- **A:** changes to the CA court dilemmas the Cult already gets.
- **B:** 20 new Cult-only dilemmas to pick 6 from.

**Status (2026-12-17):** the author approved A0-A14 (A14 included) and B3, B4, B5, B6, B10 and B18; all are built
(untested; data in `_build_scripts/dilemmas_cult.py`). Changes from this proposal while building:
- Units "added to the recruit pool" are granted to an army by script instead (Dark Elves have no mercenary pool screen).
- A14: a CA loyalty loss of 3 or more becomes a 5-turn public-order malus ("Discontent in the Cult") rather than nothing.
- B6's vow of abstinence gives Avatar of Agony; B18's secrets give Paranoia; B10's rival court is Naggarond.

Already done (asked for directly, untested):
- The Cult gets a dilemma on turn 12, then every 6 turns (18, 24, 30, ...).
- The Sorcerer Delinquent (Cult text):
  - "Send him to Malekith" improves relations with Naggarond.
  - "Take his offering" keeps CA's bonus but worsens relations with Naggarond slightly.
  - No loyalty changes.
  - The text is now in Morathi's voice.

How the Cult's dilemmas work now:
- The Cult draws from 14 of CA's old Dark Elf court dilemmas, with no repeats until the pool is used up.
- Each one is aimed at a random army commander who isn't Morathi; for the Cult that is a Supreme Sorceress or a High Beastmaster.
- CA's texts speak of "Lords", "he" and Malekith's court.

## A. Changes to the Cult's existing dilemmas

General (applies to all 14):

- **A0.** The Cult's dilemmas are aimed at a **Supreme Sorceress** when the Cult has one leading an army (otherwise any
  commander, as now). Every Cult text then says "one of your Sorceresses" / "she" instead of "one of your Lords" /
  "he", and "your court" becomes "your revels" or "the Cult" where it fits.

Per dilemma (Cult text variants; payloads unchanged unless stated):

| # | Dilemma | Proposed change |
|---|---|---|
| A1 | Black Dragon Egg | As the Sorcerer: **Hand it over** = better relations with Naggarond instead of loyalty; **Take it** = XP as now, slightly worse relations with Naggarond instead of loyalty. |
| A2 | The Price of Treachery | "my lord" becomes "my Queen". **Kill the Lord** becomes "Give his soul to the Dark Prince" (adds a little Slaanesh corruption in the region). **Accept** stays. |
| A3 | A Tribute | A Sorceress brings the gold to one of your revels as tribute to the Hag Queen. "Taxes" become "tithes". Payloads as now. |
| A4 | Assassin! | Set at one of your revels; a Sorceress severs his arm. **I'll have his soul!**: bound into an artefact for Slaanesh, not by the hags. Payloads as now. |
| A5 | The Alchemist | The Asur Mage is wanted as a pleasure-slave. "Hated foes are not kept for pleasure" becomes "Such a mind is wasted on one Sorceress's bed". Payloads as now. |
| A6 | The Audience | The annual summons becomes an invitation to Morathi's private revels. "Fiefdom" becomes "a pleasure-house of her own". Payloads as now. |
| A7 | The Curse of Kurnous | Pronouns only; "Kurnous is not worshipped here" fits the Cult already. |
| A8 | The Dagger | Pronouns only. |
| A9 | The Hermit | Pronouns only (the hermit Sorceress is a Sorceress's sister). |
| A10 | The Relic | Pronouns, and the relic is found during a revel, not a feast. |
| A11 | The Statue | Hukon the Sunderer becomes **Khaine** (a statue of the Bloody-Handed God in a Cult city). **Topple it** ("Khaine is not worshipped here"); **Levy a fine**; the third option becomes "Let the Dark Prince enjoy the show" (flogging; payloads as now). |
| A12 | The Traitors | Conspirators against the Hag Queen; "the mark of pain" stays. Pronouns. |
| A13 | Wrongly Accused? | Already has a Cult text ("the politics of the Cult"); "Lords" become "Sorceresses"; option 4's feast becomes a revel. |
| A14 | (optional) | Remove **loyalty** payloads from every Cult variant (Supreme Sorceresses barely use the loyalty system in practice). Only if wanted: it changes the balance of most choices. |

## B. 20 new Cult-only dilemmas (pick 6)

Payload kinds are the game's own dilemma payloads:
- gold;
- XP;
- traits;
- items and followers;
- wounds;
- relations with a faction;
- units added to the recruit pool;
- timed effect bundles, such as public order, growth, Slaanesh corruption or recruit cost.

Values to be set after picking; texts will use no hard numbers.

| # | Title | Premise | Choices (payload kinds) |
|---|---|---|---|
| B1 | The Masque of Shadows | At a masked revel, one guest is an Asur spy. | Unmask him now (XP); let the revel go on and feed him lies (timed bundle: enemy ambush chance down); give him to the Daemonettes (Slaanesh corruption, item). |
| B2 | The Perfumer of Clar Karond | A perfumer offers a scent that drives men to madness. | Buy her service (gold -, follower); steal the recipe and kill her (item); test it on the slave pens (XP, public order -). |
| B3 | A Daemonette's Bargain | A Daemonette visits a Sorceress's dreams, offering to serve. | Accept (Daemonettes added to the recruit pool); bind it in a gem (item); banish it (Winds of Magic bundle). |
| B4 | The Pleasure Barge | A captured pleasure barge, full of slaves and silks. | Keep it as a floating revel (income bundle); sell the slaves (gold +); sink it as an offering (Slaanesh corruption, growth bundle). |
| B5 | Silks of Cathay | A caravan brings silks and dream-smoke from the east. | Trade fairly (gold -, public order bundle); seize it (gold +, relations with Cathay -); keep the dream-smoke for the Sorceresses (XP, trait). |
| B6 | Lost to Excess | A Sorceress is losing herself to her own indulgences. | Indulge her further (trait, XP); purge her through pain (wound, bundle: Winds); give her a vow of abstinence (trait). |
| B7 | The Shrine of Khaine | A Khainite shrine in one of your cities preaches against the Cult. | Burn it (public order -, Slaanesh corruption +); win them over with a revel (gold -, public order +); hand them to Har Ganeth (relations with Har Ganeth +). |
| B8 | The Dancing Plague | A pleasure-sickness spreads: the afflicted dance until they die. | Quarantine (growth -, public order +); send the dancers to the enemy (bundle: attrition on enemies in your lands); celebrate it (Slaanesh corruption +, growth -). |
| B9 | The Handmaiden's Ambition | A handmaiden plots to take her mistress's place. | Reward her ambition (a new Sorceress hero); punish her (XP for the Sorceress); let them duel (wound, trait). |
| B10 | The Feast of Six Excesses | A Sorceress proposes a six-day festival in Morathi's honour. | Spare no expense (gold -, public order and growth bundle); keep it modest (small bundle); invite rival courts (relations +). |
| B11 | The Gift of Flesh | A Cultist's mutation has run wild; it is now a Spawn. | Keep it (Spawn of Slaanesh added to the recruit pool); put it down (XP); study it (research bundle). |
| B12 | Steeds of Slaanesh | Wild Steeds of Slaanesh roam near one of your camps. | Tame them (Seekers added to the recruit pool); hunt them for sport (XP, trait); offer them back (Slaanesh corruption). |
| B13 | The Portrait | A painter has captured Morathi too truly; her court is scandalised. | Reward him (gold -, public order +); blind him (item: the portrait); send the portrait to Naggarond (relations with Naggarond +). |
| B14 | N'Kari's Tithe | N'Kari's herald demands a tithe of souls. | Pay it (relations with N'Kari +, growth -); refuse (relations with N'Kari -); offer a rival's household (XP, Slaanesh corruption). |
| B15 | The Mirror of Vanity | An enchanted mirror shows each viewer their deepest desire. | Keep it (item); shatter it (bundle: leadership); gift it to Malekith (relations with Naggarond +). |
| B16 | Converts at the Gate | Refugees beg to join the Cult. | Accept them (Depraved Cultists added to the recruit pool); enslave them (gold +); sacrifice them at a revel (Slaanesh corruption, public order). |
| B17 | The Envoy from Har Ganeth | Hellebron's envoy mocks the Cult's decadence. | Seduce him (relations with Har Ganeth +); cut out his tongue (relations -, public order +); send him back with gifts (gold -, relations +). |
| B18 | The Velvet Debt | A noble house owes the Cult more than it can pay. | Collect in gold (gold +); collect in sons and daughters (units added to the recruit pool); collect in secrets (XP, trait). |
| B19 | A Taste of Perfection | A slave-chef serves a dish of exquisite agony. | Free the chef into your service (follower); keep the recipe secret (bundle: replenishment); serve it at a feast for rivals (relations +). |
| B20 | The Vision | A Sorceress has glimpsed the Dark Prince's face and no longer speaks. | Bring her back with pain (wound, XP); let her dream (trait: Winds); let the Cult worship her (public order and Slaanesh corruption bundle). |

## Notes

- New dilemmas go in the Dilemmas pack's Cult pool (Cult only), using the same picking and the turn 12 / every-6
  schedule; with 14 CA dilemmas + 6 new, the pool lasts 20 dilemmas (turn 12 to turn 126) before repeating.
- "Added to the recruit pool" uses CA's mercenary-pool payload (ADD_MERCENARY_TO_FACTION_POOL); the Cult's own copies
  are used (Daemonettes, Seekers, Depraved Cultists), never units the Cult can't field.
- Relations payloads use the dilemma's target faction (as the Sorcerer now does); a dilemma whose target faction is
  dead is skipped.

"""Write Druchii_Har-Ganeth_MOD's DB tables and loc file into a pack source folder (Crone Hellebron's faction).

Tullaris Dreadbringer (2026-12-03, author): a unique follower, Chosen of Khaine and Captain of the Har Ganeth
Executioners.
  - Lords only, Legendary Lords included, never Morathi: agent type general (ancillary_to_included_agents) and a
    whitelist of the Dark Elf lord subtypes without Morathi (ancillaries_included_agent_subtypes).
  - In his lord's army, Har Ganeth Executioners (CA set def_executioners: incl. Blades of the Blood Queen) get Frenzy
    and Causes Terror (scope character_to_force_own, the way a lord's follower reaches his army). A follower can't
    pick one unit the way a banner does, so every Executioner unit in that army gets it.
  - Set up like Malus's own followers (not flagged unique_to_world: see below); never dropped at random. The script (druchii_har_ganeth.lua, hand-written, in the mod folder)
    gives him to Crone Hellebron once Har Ganeth has conquered two provinces, with a popup for a human player
    (incident druchii_hg_incident_tullaris_returns).

Usage: build_har_ganeth.py <pack source folder>   (keep script/: hand-written Lua)
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twpack import Pack, DATA, table, encode_db, table_version

root = sys.argv[1]
FRAG = 'Druchii_Har-Ganeth_MOD'
db = Pack(DATA + r'\db.pack')
out_tables, loc = {}, {}


def add(table_name, **row):
    out_tables.setdefault(table_name, []).append(row)


effects_by_key = {r['effect']: r for r in table(db, 'effects_tables')}
subtypes = {r['key'] for r in table(db, 'agent_subtypes_tables')}
unit_sets = {r['key'] for r in table(db, 'unit_sets_tables')}

TULLARIS = 'druchii_hg_anc_follower_tullaris_dreadbringer'
FRENZY = 'druchii_hg_effect_tullaris_executioners_frenzy'
TERROR = 'druchii_hg_effect_tullaris_executioners_terror'
EXECUTIONERS = 'def_executioners'
ARMY = 'character_to_force_own'
LORDS = ['wh2_dlc10_def_crone_hellebron', 'wh2_dlc10_def_supreme_sorceress_beasts', 'wh2_dlc10_def_supreme_sorceress_dark',
         'wh2_dlc10_def_supreme_sorceress_death', 'wh2_dlc10_def_supreme_sorceress_fire',
         'wh2_dlc10_def_supreme_sorceress_shadow', 'wh2_dlc11_def_lokhir', 'wh2_dlc14_def_high_beastmaster',
         'wh2_dlc14_def_malus_darkblade', 'wh2_main_def_black_ark', 'wh2_main_def_black_ark_blessed_dread',
         'wh2_main_def_dreadlord', 'wh2_main_def_dreadlord_fem', 'wh2_main_def_malekith', 'wh2_twa03_def_rakarth']
assert all(s in subtypes for s in LORDS), [s for s in LORDS if s not in subtypes]
assert 'wh2_main_def_morathi' not in LORDS and EXECUTIONERS in unit_sets

# The follower: a copy of a Dark Elf follower row, unique in the world.
_follower = next(r for r in table(db, 'ancillaries_tables') if r['key'] == 'wh2_main_anc_follower_def_bodyguard')
# 2026-12-03 (author): set up like Malus Darkblade's own followers (Hauclir, Arleth Vann, ...): NOT unique_to_world
# (no CA ancillary uses that flag; with it, Tullaris couldn't be put back on a lord once unequipped), an empty
# subcategory, never dropped / stolen / destroyed, uniqueness 200. Only the Har Ganeth script hands him out, so he
# belongs to Hellebron's faction (and moves with her to a faction that confederates her).
add('ancillaries_tables', **dict(_follower, key=TULLARIS, unique_to_world=False, subcategory='', randomly_dropped=False, can_be_stolen=False,
                                 can_be_destroyed=False, uniqueness_score=200))
add('ancillary_info_tables', ancillary=TULLARIS)
add('ancillary_to_included_agents_tables', ancillary=TULLARIS, agent='general')
for s in LORDS:
    add('ancillaries_included_agent_subtypes_tables', agent_subtype=s, ancillary=TULLARIS)

# Frenzy (CA's unit passive) and Causes Terror for the Executioners in his lord's army.
add('effects_tables', **dict(effects_by_key['wh2_dlc13_effect_ability_enable_frenzy_kroxigors'], effect=FRENZY))
add('unit_set_unit_ability_junctions_tables', key=FRENZY, unit_ability='wh_main_unit_passive_frenzy', unit_set=EXECUTIONERS)
add('effect_bonus_value_unit_set_unit_ability_junctions_tables', bonus_value_id='enable', effect=FRENZY, unit_set_ability=FRENZY)
loc[f'effects_description_{FRENZY}'] = 'Passive ability: "Frenzy" for Har Ganeth Executioners units in this army'
add('effects_tables', **dict(effects_by_key['wh2_dlc13_effect_attribute_enable_causes_terror_lzd_kroxigors'], effect=TERROR))
add('unit_set_unit_attribute_junctions_tables', key=TERROR, unit_attribute='causes_terror', unit_set=EXECUTIONERS)
add('effect_bonus_value_unit_set_unit_attribute_junctions_tables', bonus_value_id='enable', effect=TERROR, unit_set_attribute=TERROR)
loc[f'effects_description_{TERROR}'] = 'Attribute: Causes Terror for Har Ganeth Executioners units in this army'
for effect in (FRENZY, TERROR):
    add('ancillary_to_effects_tables', ancillary=TULLARIS, effect=effect, effect_scope=ARMY, value=1.0)

loc[f'ancillaries_onscreen_name_{TULLARIS}'] = 'Tullaris Dreadbringer'
loc[f'ancillaries_colour_text_{TULLARIS}'] = (
    "Chosen of Khaine and Captain of the Har Ganeth Executioners. The rumour of his presence fills his enemies with "
    "dread, and the merest glimpse of his blood-encrusted armour has been known to rout them from the field.")
loc[f'ancillaries_explanation_text_{TULLARIS}'] = ''

# The popup (payload-less incident, the template of the Naggarond pack's incidents).
INCIDENT = 'druchii_hg_incident_tullaris_returns'
incident_template = next(r for r in table(db, 'incidents_tables') if r['key'] == 'wh2_main_incident_intercontinental_diplomacy')
add('incidents_tables', **dict(incident_template, key=INCIDENT))
loc[f'incidents_localised_title_{INCIDENT}'] = 'Tullaris Dreadbringer Returns'
loc[f'incidents_localised_description_{INCIDENT}'] = (
    "\"Lord Khaine. I send you this meagre offering, the first of many, on your night, Death Night. Let this be a sign "
    "of the compact between us, and lend your strength to me.\"\n\n"
    "Tullaris Dreadbringer, Chosen of Khaine and Captain of the Har Ganeth Executioners, has returned to the Hag Queen. "
    "He was but a stripling at the first great sacrifice of Har Ganeth, when he leapt onto the dais, tore the blade "
    "from a guard and slew his first captive; he was among the first ever made an Executioner, and Hellebron herself "
    "chose him to lead her bodyguard.\n\n"
    "Where Malekith claims to be Khaine's avatar for the power it brings, Tullaris is the Lord of Murder's true herald, "
    "and the voices in his head drive him to ever greater slaughter. Executioners who falter and Brides of Khaine who "
    "anger him find their necks on his block. Those who march behind him care not that their master hears voices, so "
    "long as the whispers lead them to victory.\n\n"
    "Tullaris Dreadbringer has joined Hellebron as a follower. Har Ganeth Executioners in her army fight in a holy "
    "Frenzy, and cause Terror.")
loc[f'incidents_button_text_{INCIDENT}'] = 'For Khaine!'

for table_name, rows in out_tables.items():
    path = os.path.join(root, 'db', table_name, FRAG)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(encode_db(table_name, table_version(db, table_name), rows))
d = b'\xff\xfeLOC\x00' + struct.pack('<II', 1, len(loc))
for k, v in loc.items():
    d += struct.pack('<H', len(k)) + k.encode('utf-16-le') + struct.pack('<H', len(v)) + v.encode('utf-16-le') + b'\x00'
os.makedirs(os.path.join(root, 'text', 'db'), exist_ok=True)
open(os.path.join(root, 'text', 'db', f'{FRAG}.loc'), 'wb').write(d)
print('har ganeth:', {t: len(r) for t, r in out_tables.items()}, len(loc), 'loc entries')

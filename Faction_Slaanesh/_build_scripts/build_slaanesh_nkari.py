"""Write Slaanesh_NKari_MOD's DB tables and loc file into a pack source folder (Faction_Slaanesh).

N'Kari's innate lord skill (wh3_main_skill_innate_sla_nkari), 2026-12-18 (author):
  New -> Attribute: Expendable for the non-daemonic units in N'Kari's own army (while they are in it).
  New -> Corruptor (text line + 4 popups here; the work is script/campaign/mod/slaanesh_nkari_mod.lua, which the pack
         source folder holds by hand, not this builder).

The units are CA's own set wh3_dlc27_sla_non_daemonic: the "mortal followers" of the Slaanesh tech tree (Mortal
Acolytes, wh3_dlc27_tech_sla_mortal_acolytes, uses it for its recruitment and upkeep effects): Marauders, Hellstriders,
the Spawn of Slaanesh, Devotees, Slaangors, Preytons, the Mark-of-Slaanesh Chaos Warriors, Chosen, Knights and
chariots, and their Regiments of Renown. Using CA's set keeps it in step with CA's list, and it is an explicit list of
unit records, which an attribute set must be (a class-based set with excludes, given Expendable, crashed the game;
docs/ENGINE_LESSONS.md, "Unit sets for attributes/abilities").

Same pattern as Druchii_Malekith_MOD's Formation Attack (Faction_Dark_Elves): attribute junction on a unit set, an
effect that enables it, and the effect on the lord's innate skill with scope general_to_force_own (his army only).
The row is ADDED to the vanilla innate skill (rows are keyed on skill + effect + level), so the faction screen shows
it too and no script is needed: unlike Malekith's mod, nothing CA has is changed or removed.

Usage: build_slaanesh_nkari.py <pack source folder>
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twpack import Pack, DATA, table, encode_db, table_version

root = sys.argv[1]
FRAG = 'Slaanesh_NKari_MOD'

db = Pack(DATA + r'\db.pack')
out_tables, loc = {}, {}


def add(table_name, **row):
    out_tables.setdefault(table_name, []).append(row)


NKARI_INNATE = 'wh3_main_skill_innate_sla_nkari'
ARMY = 'general_to_force_own'
NON_DAEMONIC_SET = 'wh3_dlc27_sla_non_daemonic'          # CA's set (not copied)

# --------------------------------------------------------------------------
# Expendable for the non-daemonic units in his army (template: CA's wh3_dlc20_attribute_expendable_marauders_marauder_cav)
# --------------------------------------------------------------------------
EXPENDABLE_EFFECT = 'slaanesh_nkari_effect_expendable_non_daemonic'
assert any(r['unit_set'] == NON_DAEMONIC_SET for r in table(db, 'unit_set_to_unit_junctions_tables')), NON_DAEMONIC_SET
add('unit_set_unit_attribute_junctions_tables', key=EXPENDABLE_EFFECT, unit_attribute='expendable',
    unit_set=NON_DAEMONIC_SET)
add('effect_bonus_value_unit_set_unit_attribute_junctions_tables', bonus_value_id='enable', effect=EXPENDABLE_EFFECT,
    unit_set_attribute=EXPENDABLE_EFFECT)
add('effects_tables', effect=EXPENDABLE_EFFECT, icon='attribute_expendable.png', priority=620,
    icon_negative='attribute_expendable.png', category='battle', is_positive_value_good=True)
loc[f'effects_description_{EXPENDABLE_EFFECT}'] = 'Attribute: Expendable for non-daemonic units'

# --------------------------------------------------------------------------
# The innate skill: one row added, CA's three rows untouched
# --------------------------------------------------------------------------
template = next(r for r in table(db, 'character_skill_level_to_effects_junctions_tables')
                if r['character_skill_key'] == NKARI_INNATE)
add('character_skill_level_to_effects_junctions_tables',
    **dict(template, effect_key=EXPENDABLE_EFFECT, effect_scope=ARMY, level=1, value=1))

# --------------------------------------------------------------------------
# Corruptor (author 2026-12-18): from turn 2, each turn a chance equal to half the Slaanesh corruption where his army
# stands that one random Devoted Marauder unit in it (any of the three kinds, not the Regiment of Renown) becomes a
# Spawn of Slaanesh; with no Devoted Marauders in the army, one random other mortal unit instead (author, later that
# day; the list is in the script). The work is done by script/campaign/mod/slaanesh_nkari_mod.lua; this is a text-only line (no
# bonus value) on the innate skill so the faction screen and his skill panel show it, as Morathi's sorcery line in
# build_morathi.py.
# --------------------------------------------------------------------------
CORRUPTOR_LINE = 'slaanesh_nkari_effect_corruptor'
add('effects_tables', effect=CORRUPTOR_LINE, icon='magic_character.png', priority=1,
    icon_negative='magic_character.png', category='campaign', is_positive_value_good=True)
loc[f'effects_description_{CORRUPTOR_LINE}'] = (
    'Corruptor: each turn, Devoted Marauders in his army may become a Spawn of Slaanesh (other mortal units, if he '
    'has no Devoted Marauders). The chance grows with the Slaanesh corruption where his army stands')
add('character_skill_level_to_effects_junctions_tables',
    **dict(template, effect_key=CORRUPTOR_LINE, effect_scope='character_to_character_own', level=1, value=1))

# The popups (6, author): one of these is picked at random when it happens (human player only). Large incidents in CA's
# is_large_incident layout (wh3_cp1_cth_khrone_invasion_tigers), payload-less, as Kouran's arrival popups
# (build_kouran.py, confirmed working). Keys must match CORRUPTOR_INCIDENTS in the script.
_large = next(r for r in table(db, 'incidents_tables') if r['key'] == 'wh3_cp1_cth_khrone_invasion_tigers')
assert _large['is_large_incident']
_images = {r['ui_image'] for r in table(db, 'incidents_tables')}
CORRUPTOR_DONE = 'One of his mortal units has become a Spawn of Slaanesh.'
CORRUPTOR_POPUPS = (
    ('slaanesh_nkari_incident_corruptor_presence', 'sla/decadence',
     'The Price of Proximity',
     "N'Kari does not have to want it. It is enough that he is there.\n\n"
     "The mortals who march closest to the Keeper of Secrets have stopped sleeping. They no longer need to. Their "
     "skin has taken on the sheen of oiled silk, their bones ache and lengthen in the night, and their laughter has "
     "a second voice inside it. When the change came at last it came all at once: one band of them woke as men and by "
     "noon was something else, a single heaving, many-limbed thing that wept with joy and could not stop.\n\n"
     "N'Kari did not even turn his head.\n\n"
     + CORRUPTOR_DONE,
     'Such is the touch of a god'),
    ('slaanesh_nkari_incident_corruptor_boredom', 'sla/faction',
     'A Diversion',
     "The march had gone on for three days without a single scream worth savouring, and N'Kari was bored.\n\n"
     "He called a band of his mortal followers to him, and they came eagerly, as mortals always do. He listened to their "
     "prayers for a while, head tilted, as though weighing a wine of poor vintage. Then he sighed, flexed one claw, "
     "and spoke a single word in the tongue of the Dark Prince.\n\n"
     "What was left of them is still singing. N'Kari has decided he rather likes the tune.\n\n"
     + CORRUPTOR_DONE,
     'How very entertaining'),
    ('slaanesh_nkari_incident_corruptor_gift', 'sla/decadence',
     'Gifts Unasked For',
     "His mortal followers dream of him now. Every night the same dream: the Keeper of Secrets leaning close, whispering what "
     "each of them wants most and has never dared to say aloud. Every morning they wake wanting it more.\n\n"
     "Some of them begged. N'Kari is, after all, a generous master, and a Greater Daemon of Slaanesh does not give "
     "what is asked for. He gives what is desired, which is always more, and always worse.\n\n"
     "Their flesh ran like wax and set into something new. They are very happy. They tell anyone who will listen.\n\n"
     + CORRUPTOR_DONE,
     'Excess has no ceiling'),
    ('slaanesh_nkari_incident_corruptor_sculptor', 'sla/faction',
     "The Sculptor's Whim",
     "Mortal flesh, N'Kari has often remarked, is a dreadfully unambitious material. So soft, so short-lived, so "
     "content with only two arms.\n\n"
     "Tonight he chose to improve on it. His Daemonettes laid wagers as he worked, shaping a band of his "
     "mortal followers the way a sculptor works clay: a twist here, a fold there, a few dozen bodies pressed together until "
     "they forgot they had ever been apart. The screaming was exquisite. The result was a masterpiece.\n\n"
     "By morning he had already lost interest.\n\n"
     + CORRUPTOR_DONE,
     'Art demands sacrifice'),
    ('slaanesh_nkari_incident_corruptor_dance', 'sla/masque_dance',
     'The Endless Dance',
     "When the army made camp, N'Kari demanded music, and a dance to go with it.\n\n"
     "His mortal followers obliged. They danced for him through the night, and when the musicians' fingers bled they "
     "danced on without them, to a rhythm only they could hear. By dawn they could no longer tell where one dancer "
     "ended and the next began, and neither could anyone watching. They had flowed together, limbs into limbs, and "
     "the thing they had become went on swaying long after the last drum fell silent.\n\n"
     "N'Kari applauded, slowly. It was, he said, the first honest performance he had seen in an age.\n\n"
     + CORRUPTOR_DONE,
     'Encore'),
    ('slaanesh_nkari_incident_corruptor_glance', 'sla/land_victory',
     'A Passing Glance',
     "It was a small thing. The Keeper of Secrets turned as he passed the column, and for one heartbeat his eyes met "
     "those of the mortals marching there.\n\n"
     "In that heartbeat each of them saw everything he had ever wanted, and everything he would become to get it. "
     "Their minds did not survive the revelation. Their bodies tried very hard to follow, and the shape they settled "
     "on was not one any mortal mother would recognise.\n\n"
     "N'Kari had already looked away. He had only been checking the weather.\n\n"
     + CORRUPTOR_DONE,
     'Never look a god in the eye'),
)
for key, image, title, text, button in CORRUPTOR_POPUPS:
    assert image in _images, image
    add('incidents_tables', **dict(_large, key=key, ui_image=image))
    loc[f'incidents_localised_title_{key}'] = title
    loc[f'incidents_localised_description_{key}'] = text
    loc[f'incidents_button_text_{key}'] = button

# --------------------------------------------------------------------------
# Write
# --------------------------------------------------------------------------
for table_name, rows in out_tables.items():
    path = os.path.join(root, 'db', table_name, FRAG)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(encode_db(table_name, table_version(db, table_name), rows))

d = b'\xff\xfeLOC\x00' + struct.pack('<II', 1, len(loc))
for k, v in loc.items():
    d += struct.pack('<H', len(k)) + k.encode('utf-16-le') + struct.pack('<H', len(v)) + v.encode('utf-16-le') + b'\x00'
os.makedirs(os.path.join(root, 'text', 'db'), exist_ok=True)
open(os.path.join(root, 'text', 'db', f'{FRAG}.loc'), 'wb').write(d)
print('nkari data:', {t: len(r) for t, r in out_tables.items()}, len(loc), 'loc entries')

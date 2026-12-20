"""Write Lizardmen_Geomancy_MOD's DB tables and loc file into a pack source folder (Faction_Lizardmen).

Geomantic Web levels 6..10 for all Lizardmen (author 2026-12-20). UNTESTED in game.

Vanilla: the web strength of a province can go above 5 (confirmed in game 2026-12-20: strength 8 in Hexoatl), but
provincial_initiative_strength_levels maps strengths 5..10 of each commandment to the same level-5 bundle, so
nothing more happens past 5.

1. Levels 6..10. For each of the four commandments (Alignment of Crafting / Monuments / Order / War) the strength rows
   6..10 (table key: initiative_record + strength) are overridden to point at new bundles
   lizardmen_geomancy_alignment_of_<X>_<strength>. Each one is a copy of CA's level-5 bundle (same title, icon and
   effects) plus the shared bonuses below, scaled by step n = strength - 5 (1..5):
     - casualty replenishment +n%                          (armies in the province)
     - ward save +n% vs armies that spread corruption      (armies in the province; author's pick #5)
     - leadership +n vs armies that spread corruption      (armies in the province; author's pick #8)
     - corruption in ADJACENT provinces -1 / -1 / -2 / -2 / -3 at levels 6..10 (author 2026-12-20, replacing a
       local corruption -n: "a bit much"). CA's own effect wh3_main_effect_corruption_reduction_adjacent_provinces
       ("Corruption in adjacent provinces"), with CA's scope for it, province_to_province_adjacent_any (every
       neighbouring province, whoever holds it).
     - upkeep -3n%                                         (armies in the province; -15% at level 10)
   The two "vs corruption" bonuses use CA's own effects (battle context fighting_culture_corruption_inducing:
   Chaos, the four gods, Daemons, Norsca, Beastmen, Skaven, Vampire Counts, Vampire Coast, Chaos Dwarfs) plus CA's
   _morathi twins for the Cult of Pleasure, used as a pair the way CA does (Slann fourth-generation innate, Kislev).
   The Order commandment keeps its own local corruption -5 unchanged.
   Army scopes are the ones CA uses in the same level-5 bundles (province_to_force_own_provincewide).
2. Temple cities (author 2026-12-20: "the three largest temple cities in the lore"): Hexoatl, Itza and Zlatlan.
   While one of them is held by a Lizardmen faction, script/campaign/mod/lizardmen_geomancy.lua puts the region
   bundle TEMPLE_BUNDLE on it: Geomantic Web +1 in its own province (CA's web effect, visible scope), and the region
   bundle TEMPLE_ADJ_BUNDLE: +1 in the provinces around it (CA has only an _unseen scope for region -> adjacent
   province, so this line is hidden and the bundle's description explains it; that scope's ownership is "any", so a
   neighbouring province of another Lizardmen faction is strengthened too).
   v2 (2026-12-20, after the author's test 6: the neighbours did not get the +1): the adjacent +1 used an own copy of
   CA's web effect inside the same bundle; it now uses CA's own effect key in a bundle of its own (one row per effect
   per bundle), so the only thing left in question is the region -> adjacent province scope itself.
   v3 (2026-12-20, author's test 7: Hexoatl 4 / 5 / 5 / 9): the own-province +1 and Slann Channelling +1 are
   CONFIRMED; the region -> adjacent province scope does NOT feed the web (CA never uses it). The neighbour +1 is now
   NEIGHBOUR_BUNDLE, the same own-province bonus (proven scope region_to_province_own), which the script puts on the
   capital of every province bordering a Lizardmen-held temple city's province, while a Lizardmen faction holds that
   capital. TEMPLE_ADJ_BUNDLE is kept in the data only so test saves that still carry it load; the script removes it.
   Zlatlan has no special building chain, so all three go through the script.

Usage: build_lizardmen_geomancy.py <pack source folder>
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twpack import Pack, DATA, table, encode_db, table_version

root = sys.argv[1]
FRAG = 'Lizardmen_Geomancy_MOD'

db = Pack(DATA + r'\db.pack')
out_tables, loc = {}, {}


def add(table_name, **row):
    out_tables.setdefault(table_name, []).append(row)


def one(table_name, **match):
    rows = [r for r in table(db, table_name) if all(r[k] == v for k, v in match.items())]
    assert len(rows) == 1, (table_name, match, len(rows))
    return rows[0]


# --------------------------------------------------------------------------
# 1. Levels 6..10
# --------------------------------------------------------------------------
ALIGNMENTS = ['crafting', 'monuments', 'order', 'war']
LEVELS = range(6, 11)
UPKEEP_STEP = -3.0                                       # author: -3% per step, -15% at level 10

FORCE = 'province_to_force_own_provincewide'
ADJACENT = 'province_to_province_adjacent_any'
ADJACENT_CORRUPTION = {1: -1.0, 2: -1.0, 3: -2.0, 4: -2.0, 5: -3.0}   # by step n (levels 6..10), author 2026-12-20
SHARED = [  # (effect, scope, value at step n)
    ('wh_main_effect_force_all_campaign_replenishment_rate', FORCE, lambda n: 1.0 * n),
    ('wh3_dlc24_effect_force_stat_ward_save_ksl_vs_corrupters', FORCE, lambda n: 1.0 * n),
    ('wh3_dlc24_effect_force_stat_ward_save_ksl_vs_corrupters_morathi', FORCE, lambda n: 1.0 * n),
    ('wh3_main_effect_force_stat_morale_vs_corrupting_factions', FORCE, lambda n: 1.0 * n),
    ('wh3_main_effect_force_stat_morale_vs_corrupting_factions_morathi', FORCE, lambda n: 1.0 * n),
    ('wh3_main_effect_corruption_reduction_adjacent_provinces', ADJACENT, lambda n: ADJACENT_CORRUPTION[n]),
    ('wh_main_effect_force_all_campaign_upkeep', FORCE, lambda n: UPKEEP_STEP * n),
]
# CA uses this effect with this scope (buildings); make sure that is still so.
assert any(r['effect'] == 'wh3_main_effect_corruption_reduction_adjacent_provinces' and r['effect_scope'] == ADJACENT
           for r in table(db, 'building_effects_junction_tables'))
known_effects = {r['effect'] for r in table(db, 'effects_tables')}
assert not {e for e, _, _ in SHARED} - known_effects
# The vs-corruption effects must still be CA's battle-context ones (culture list + Cult of Pleasure).
ctx = {(r['effect_key'], r['battle_context_key']) for r in table(db, 'effect_bonus_value_battle_context_junctions_tables')}
for e, _, _ in SHARED:
    if 'vs_corrupt' in e:
        want = 'fighting_faction_morathi' if e.endswith('_morathi') else 'fighting_culture_corruption_inducing'
        assert (e, want) in ctx, (e, want)

bundle_fx = table(db, 'effect_bundles_to_effects_junctions_tables')
bundles = {r['key']: r for r in table(db, 'effect_bundles_tables')}
levels = table(db, 'provincial_initiative_strength_levels_tables')

for a in ALIGNMENTS:
    record = f'wh2_main_edict_lzd_alignment_of_{a}'
    level5 = f'{record}_5'
    base_rows = [r for r in bundle_fx if r['effect_bundle_key'] == level5]
    assert base_rows, level5
    for strength in LEVELS:
        n = strength - 5
        vanilla_row = [r for r in levels if r['initiative_record'] == record and r['strength'] == strength]
        assert len(vanilla_row) == 1 and vanilla_row[0]['effect_bundle'] == level5, vanilla_row
        key = f'lizardmen_geomancy_alignment_of_{a}_{strength}'
        add('effect_bundles_tables', **dict(bundles[level5], key=key))
        loc[f'effect_bundles_localised_title_{key}'] = bundles[level5]['localised_title']
        loc[f'effect_bundles_localised_description_{key}'] = bundles[level5]['localised_description']
        rows = {r['effect_key']: dict(r, effect_bundle_key=key) for r in base_rows}
        for effect, scope, value in SHARED:
            assert effect not in rows, (key, effect)    # one row per effect in a bundle
            rows[effect] = dict(effect_bundle_key=key, effect_key=effect, effect_scope=scope,
                                value=value(n), advancement_stage='start_turn_completed')
        for r in rows.values():
            add('effect_bundles_to_effects_junctions_tables', **r)
        add('provincial_initiative_strength_levels_tables', **dict(vanilla_row[0], effect_bundle=key))

# --------------------------------------------------------------------------
# 2. Temple cities (bundle only; the script applies it)
# --------------------------------------------------------------------------
TEMPLE_BUNDLE = 'lizardmen_geomancy_temple_city'
WEB = 'wh2_main_effect_geomancy_building_dummy'           # basic bonus value "geomancy"
TEMPLE_ADJ_BUNDLE = 'lizardmen_geomancy_temple_city_adjacent'
NEIGHBOUR_BUNDLE = 'lizardmen_geomancy_temple_city_neighbour'    # key must match the script
assert ('geomancy' == one('effect_bonus_value_basic_junction_tables', effect=WEB)['bonus_value_id'])
TEMPLE_TITLE = 'Temple-City of the Old Ones'
for key, title, where, scope in (
        (TEMPLE_BUNDLE, TEMPLE_TITLE, 'in this province', 'region_to_province_own'),
        (TEMPLE_ADJ_BUNDLE, f'{TEMPLE_TITLE}: Neighbouring Provinces', 'in the provinces around this one',
         'region_to_province_adjacent_any_unseen'),                      # retired (v3), see above
        (NEIGHBOUR_BUNDLE, f'{TEMPLE_TITLE}: Neighbouring Province', 'in this neighbouring province',
         'region_to_province_own')):
    add('effect_bundles_tables', **dict(bundles['wh2_main_lzd_the_greater_good_first'], key=key,
                                        localised_title='', localised_description='',
                                        ui_icon='geomantic_web.png'))
    loc[f'effect_bundles_localised_title_{key}'] = title
    loc[f'effect_bundles_localised_description_{key}'] = (
        'One of the great temple-cities raised at the command of the Old Ones. While it is held by the Lizardmen, '
        f'its power reinforces the Geomantic Web {where}.')
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=key, effect_key=WEB,
        effect_scope=scope, value=1.0, advancement_stage='start_turn_completed')
loc[f'effect_bundles_localised_description_{NEIGHBOUR_BUNDLE}'] = (
    'A great temple-city raised at the command of the Old Ones lies close by. While both are held by the Lizardmen, '
    'its power reinforces the Geomantic Web in this province.')

# --------------------------------------------------------------------------
# 3. Reminder message (author 2026-12-20): an active commandment keeps the level it was issued at (CONFIRMED test 9:
#    crafting_8 stayed 8 with the web back at 9; re-issued -> crafting_9). The script shows this event message to a
#    human Lizardmen player when the web may have grown in a province with an active commandment below level 10.
#    Keys: campaign_localised_strings_string_<key> (as the Cult of Pleasure's messages).
# --------------------------------------------------------------------------
MSG = 'campaign_localised_strings_string_lizardmen_geomancy_reminder_'
loc[MSG + 'title'] = 'Geomantic Web'
loc[MSG + 'primary'] = 'The Geomantic Web may have grown stronger'
loc[MSG + 'secondary'] = (
    'The power of the Geomantic Web has shifted near this province. A commandment keeps the strength it was issued '
    'with: to draw on a stronger web, issue the commandment again. The new commandment takes effect the following '
    'turn.')
# v3 (author 2026-12-21): the same message when the web may have dropped (own text; the rise text is left as it is).
MSG_DOWN = 'campaign_localised_strings_string_lizardmen_geomancy_reminder_down_'   # prefix must match the script
loc[MSG_DOWN + 'title'] = 'Geomantic Web'
loc[MSG_DOWN + 'primary'] = 'The Geomantic Web may have weakened'
loc[MSG_DOWN + 'secondary'] = (
    'The power of the Geomantic Web has faded near this province. An active commandment may no longer draw on the '
    'strength it was issued with: check the Geomantic Web and the commandment in this province.')

# v2 (author 2026-12-20: "a similar popup as the population increase for a province"): an own event feed group, as
# CA's Glottkin plague gardens "list only" message (index 128): instant_open False, so it waits as a clickable,
# located icon in the event list like Population Surplus (whose province icon it borrows), instead of opening at once.
# Chain: index value -> campaign_group_member_criteria_values -> campaign_group_members -> campaign_groups ->
# event_feed_message_events (picture, icon, instant_open). REMINDER_INDEX must match the script; CA's values end at
# 1978 (2026-12-20), so a high, unusual number is used against clashes with other mods.
REMINDER_GROUP = 'lizardmen_geomancy_event_feed_reminder'
REMINDER_INDEX = 47851
TEMPLATE_GROUP = 'wh3_dlc29_event_feed_scripted_glottkin_garden_plague_spawned'
assert REMINDER_INDEX not in {r['value'] for r in table(db, 'campaign_group_member_criteria_values_tables')}
add('campaign_groups_tables', id=REMINDER_GROUP)
add('campaign_group_members_tables', group=REMINDER_GROUP, id=REMINDER_GROUP, priority=0.0)
add('campaign_group_member_criteria_values_tables', member=REMINDER_GROUP, value=REMINDER_INDEX)
template = one('event_feed_message_events_tables', event='scripted_persistent_located_event', group=TEMPLATE_GROUP)
assert template['instant_open'] is False, template
add('event_feed_message_events_tables', **dict(template, group=REMINDER_GROUP, image='lzd/civilisation_up',
                                               override_icon='event_province_positive.png'))

scopes = {r['key'] for r in table(db, 'campaign_effect_scopes_tables')}
for rows in out_tables['effect_bundles_to_effects_junctions_tables']:
    assert rows['effect_scope'] in scopes, rows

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
print('geomancy data:', {t: len(r) for t, r in out_tables.items()}, len(loc), 'loc entries')

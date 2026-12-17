"""The Cult of Pleasure's dilemmas (author 2026-12-17; docs/CULT_DILEMMAS_PROPOSAL.md, A0-A14 and B3, B4, B5, B6, B10, B18).

Used by build_dilemmas.py. Two parts:
  - CULT_TEXT / CULT_PAYLOADS: the Cult's own variant (key ..._cult) of each of CA's 14 court dilemmas in its pool.
    Text in Morathi's voice, aimed at a Sorceress ("she"; the script picks a Supreme Sorceress when it can). Every
    LOYALTY payload is dropped (A14); a CA loyalty loss of 3 or more becomes a short public-order malus instead
    (DISCONTENT), so those choices still cost something. CA's bundles that carry loyalty are swapped for Cult copies
    without it (BUNDLE_SWAP).
  - NEW_DILEMMAS: six Cult-only dilemmas. Units are granted by the script (GRANTS; Dark Elves have no mercenary
    pool), shown in the choice by a TEXT_DISPLAY line.
Custom texts use no hard numbers.
"""
NAG = 'wh2_main_def_naggarond'
CATHAY = ['wh3_main_cth_the_northern_provinces', 'wh3_main_cth_the_western_provinces', 'wh3_main_cth_imperial_wardens',
          'wh3_main_cth_celestial_loyalists', 'wh3_main_cth_eastern_river_lords', 'wh3_main_cth_the_jade_custodians',
          'wh3_dlc24_cth_the_celestial_court']
PO = ('wh_main_effect_public_order_events', 'faction_to_province_own')
GROWTH = ('wh_main_effect_province_growth_events', 'faction_to_province_own')
GDP = ('wh_main_effect_economy_gdp_mod_all', 'faction_to_region_own')
CORRUPTION = ('wh3_main_effect_corruption_slaanesh_events', 'faction_to_province_own')
WINDS_BUNDLE = 'wh2_main_dilemma_loyalty_def_sorceror_delinquent_payload'   # CA's: Winds of Magic for the armies

# Own effect bundles (faction bundles): key -> (title, description, [(effect, scope), value]).
B = 'druchii_dilemma_cult_'
CULT_BUNDLES = {
    B + 'discontent_1': ('Discontent in the Cult', 'Your choice has not pleased your Sorceresses, and their sulking '
                         'spreads to the streets.', [(PO, -2.0)]),
    B + 'discontent_2': ('Seething Discontent', 'Your Sorceresses seethe at your choice, and the Cult seethes with '
                         'them.', [(PO, -4.0)]),
    # Copies of CA's bundles without their loyalty effect (BUNDLE_SWAP); loyalty becomes public order where it was
    # the bundle's only effect.
    B + 'tribute_3': (None, None, [(GDP, 10.0)]),
    B + 'curse_of_kurnous_2': (None, None, [(PO, 3.0)]),
    B + 'curse_of_kurnous_3': (None, None, [(PO, 2.0)]),
    B + 'wrongly_accused_2': (None, None, [(PO, -2.0)]),
    B + 'wrongly_accused_4': (None, None, [(PO, 3.0)]),
    # A2: the soul given to the Dark Prince
    B + 'soul_offering': ('An Offering to the Dark Prince', 'A proud soul, given up in ecstasy. The Dark Prince '
                          'is pleased, and His touch lingers on your lands.', [(CORRUPTION, 4.0)]),
    # New dilemmas
    B + 'barge_revel': ('The Floating Revel', 'The captured pleasure barge lies moored in your harbour, and the '
                        'curious pay well to come aboard.', [(GDP, 8.0)]),
    B + 'barge_offering': ('The Burning Barge', 'The barge went down in flames with all its slaves aboard. The '
                           'Dark Prince was delighted, and so were the crowds.', [(CORRUPTION, 5.0), (GROWTH, 15.0)]),
    B + 'silks': ('Silks of Cathay', 'Fine eastern silk on every back has put your people in a generous mood.',
                  [(PO, 3.0)]),
    B + 'feast_lavish': ('The Feast of Six Excesses', 'Six days and six nights of every pleasure: the Cult will '
                         'speak of nothing else for a long time.', [(PO, 4.0), (GROWTH, 15.0)]),
    B + 'feast_modest': ('A Modest Feast', 'A single night of revelry, enjoyed by all who were invited.',
                         [(PO, 2.0)]),
}
BUNDLE_SWAP = {
    'wh2_main_dilemma_loyalty_positive_def_tribute_3': B + 'tribute_3',
    'wh2_main_dilemma_loyalty_positive_def_curse_of_kurnous_2': B + 'curse_of_kurnous_2',
    'wh2_main_dilemma_loyalty_positive_def_curse_of_kurnous_3': B + 'curse_of_kurnous_3',
    'wh2_main_dilemma_loyalty_positive_def_wrongly_accused_2': B + 'wrongly_accused_2',
    'wh2_main_dilemma_loyalty_positive_def_wrongly_accused_4': B + 'wrongly_accused_4',
}
# CA loyalty loss -> stand-in bundle (5 turns); smaller losses and all loyalty gains are simply dropped.
DISCONTENT = {'subtract3': B + 'discontent_1', 'subtract4': B + 'discontent_1',
              'subtract5': B + 'discontent_2', 'subtract6': B + 'discontent_2'}
DISCONTENT_TURNS = 5

# ---------------------------------------------------------------------------------------------------------------
# A1-A13: the Cult's text for CA's dilemmas. Keys: 'title', 'description', a choice (FIRST, ...) for its text,
# CHOICE + '_label' for its button. Anything not given is CA's.
# ---------------------------------------------------------------------------------------------------------------
CULT_TEXT = {
    'black_dragon_egg': {
        'description': 'A Black Dragon egg appears to have rolled from its nest to lie before you. Your son will '
                       'surely covet such a thing, but if you were to keep it… just think of the power that could '
                       'be yours to command!',
        'FIRST': 'Let Malekith have his accursed egg. A gift keeps a son pliant, and a pliant son is a useful thing.',
        'FIRST_label': 'Send it to Naggarond',
        'SECOND': "The egg's strength is rightfully yours. Let your son sulk; the Hag Queen answers to no one!",
    },
    'price_of_treachery': {
        'description': 'On the march, one of your Sorceresses came upon the remains of an utterly beaten Lizardmen '
                       'army. Their general, surprisingly not yet dead, begged her for mercy, offering mysterious '
                       'power in exchange. That power could be yours, my Queen…',
        'FIRST': 'The weak deserve nothing but death, and the Dark Prince savours the deaths of the proud. Let his '
                 'soul be offered up in ecstasy!',
        'FIRST_label': 'Give his soul to the Dark Prince',
    },
    'sorcerer_delinquent': {
        'description': 'One of your Sorceresses has dragged a rare prize before your throne: a male Sorcerer, that '
                       'most pitiful and distrusted of creatures. Your son has decreed that every such wretch be sent '
                       'to Naggarond to die by his hand, yet this one grovels at your feet, whispering of forbidden '
                       'secrets he would trade for his freedom…',
        'FIRST': 'Malekith has always feared these conjurers. Send this one to Naggarond in chains: a small gift keeps '
                 'the Witch King agreeable, and an agreeable son is a useful thing.',
        'FIRST_label': 'Send him to Malekith',
        'SECOND': 'Let the Witch King keep his fears. Secrets offered at your feet belong to you alone, and if Naggarond '
                  'hears of it, let it sulk.',
    },
    'tribute': {
        'description': 'During one of your revels, a Sorceress lays a chest of gold at your feet: a tribute to the '
                       'Hag Queen, she purrs. Of course, she hopes for a glimpse of your favour, and the envy it will '
                       'stir among her sisters.',
        'SECOND_label': 'Raise her tithes',
        'SECOND': 'It seems this Sorceress already has more than she needs! Clearly an accounting is due. Let us see '
                  'what else she can be made to give…',
        'THIRD_label': "Raise everyone's tithes",
        'THIRD': "This Sorceress has the right idea! Why aren't her sisters making similar offerings to the Cult?",
    },
    'assassin': {
        'description': 'During a particularly debauched revel, an assassin suddenly dashes out from behind a silken '
                       'curtain. He leaps at you, poisoned dagger clenched in his fist; with a graceful sweep of her '
                       'blade, one of your Sorceresses strikes at him, severing his outstretched arm. Guards quickly '
                       'seize the would-be killer, but your Sorceress demands the pleasure of the kill.',
        'FIRST': 'There will be no quick deaths at your revels! Drag the assassin to the altars and have his soul '
                 "bound into an artefact for the Dark Prince's amusement, to be savoured for all eternity!",
    },
    'alchemist': {
        'description': 'An Asur Mage has been captured in a recent raid. One of your Sorceresses desperately wants him '
                       'as her pleasure-slave. However, this Mage has a gift for prophecy, so it might be beneficial '
                       'to claim him as your own…',
        'FIRST': "Such a mind is wasted on one Sorceress's bed! Have the slave dragged to the dungeons and tortured "
                 'until he reveals everything he knows!',
        'SECOND': 'An Asur slave is priceless and brings great prestige. The Sorceress can have him if she wishes, but '
                  'not without paying his weight in riches!',
    },
    'audience': {
        'description': 'One of your Sorceresses answers an invitation to your private revels. Is that fear you spy '
                       'in her eyes, or eager anticipation of what the night may bring?',
        'FIRST': 'Such devotion is rare; it is best to keep this one close by granting her a pleasure-house of her own.',
        'SECOND': 'This Sorceress would be of more use if only one of her sisters could be persuaded to part with '
                  'some dark secrets…',
        'THIRD': 'This Sorceress will soon be too busy fighting your wars to enjoy her holdings. When the time comes, '
                 'relieve her of them.',
        'FOURTH': 'As a test of devotion, have her give up anyone who has so much as whispered against the Cult… '
                  'starting with her own sisters!',
    },
    'curse_of_kurnous': {
        'description': 'A curse has befallen the local forest. One of your Sorceresses begged the help of Kurnous, a '
                       'God of the Hunt, to track down some slaves that escaped her estate. However, she neglected to '
                       'carry out the required sacrifice first…',
        'FIRST': "Kurnous demands blood? How quaint! There is an ample supply! Executioners, slay this Sorceress's "
                 'family! Have something fitting fashioned from their bones!',
        'SECOND': 'Kurnous is not worshipped here! Have the forest burned along with the estate… and its mistress!',
        'THIRD': 'Release some slaves! Whoever returns with the most heads shall have a reward!',
    },
    'dagger': {
        'description': "One of your Sorceresses has been caught secretly commissioning one of the Cult's smiths to "
                       'forge a sublime dagger enchanted with curses.',
        'SECOND_label': 'Stab the Sorceress!',
    },
    'hermit': {
        'description': 'A powerful Sorceress who lives as a hermit in the black forests is the sister of one of your '
                       'own Sorceresses. She has been accused of sheltering traitors, and your servant pleads for her '
                       'life. This reeks of concern, which makes her weak and fallible, yet ripe for manipulation at '
                       'a later time…',
        'SECOND': 'Treason cannot go unanswered, lest it make you appear weak. Have the Sorceress choose some '
                  "undesirable kin to die in her sister's stead!",
    },
    'relic': {
        'description': 'During a revel, one of your Sorceresses lets slip, between gasps, that some of her noble kin '
                       'possess a priceless relic!',
    },
    'statue': {
        'description': 'One of your Sorceresses has arrogantly erected a giant brass statue of Khaine, the '
                       "Bloody-Handed God, in one of the Cult's cities without your permission. Worse, you can see the "
                       'scowling eyesore from your balcony. What should be done?',
        'FIRST': 'Melt it down to make something useful. Khaine is not worshipped here.',
        'SECOND': 'Let us not provoke the Khainites by defacing their god. The Sorceress will pay a hefty fine for '
                  'this transgression instead.',
        'THIRD_label': 'Let the Dark Prince enjoy the show',
        'THIRD': 'Why waste such a fine statue? Have the Sorceress tied to it and publicly flogged; the Dark Prince '
                 'delights in such a spectacle!',
    },
    'traitors': {
        'description': 'One of your Sorceresses has uncovered a plot against the Hag Queen and brings the conspirators '
                       'before you in chains. How should this be dealt with?',
        'SECOND': "These so-called traitors just happen to be this Sorceress's rivals. Punish them all! Execute the "
                  'traitors and brand the Sorceress with the mark of pain! Have their possessions confiscated at once!',
    },
    'wrongly_accused': {
        'description': 'The politics of the Cult are devious and deadly. One of your Sorceresses has fallen victim to '
                       'a plot by rivals seeking to claim her wealth and titles. Treason is the charge, but during the '
                       'trial the case falls apart. The other Sorceresses in the room shuffle uneasily, avoiding your '
                       'wrathful gaze. What is your sentence?',
        'FOURTH_label': 'Call for a revel',
        'FOURTH': "Politics are boring and this farce of a trial isn't even remotely amusing. This case is dismissed: "
                  'let the revels begin!',
    },
}
# Extra payload rows per Cult variant and choice: (payload key, value, target). (LOYALTY is dropped everywhere.)
CULT_PAYLOADS = {
    'black_dragon_egg': {'FIRST': [('DIPLOMATIC_STANDING', 'AMOUNT[3]', 'target_faction_1')],
                         'SECOND': [('DIPLOMATIC_STANDING', 'AMOUNT[-2]', 'target_faction_1')]},
    'price_of_treachery': {'FIRST': [('EFFECT_BUNDLE', f'KEY[{B}soul_offering];DURATION[5]', 'default')]},
    'sorcerer_delinquent': {'FIRST': [('DIPLOMATIC_STANDING', 'AMOUNT[3]', 'target_faction_1')],
                            'SECOND': [('DIPLOMATIC_STANDING', 'AMOUNT[-2]', 'target_faction_1')]},
}
# The target faction(s) the script passes (the first one alive); a dilemma is skipped while none is alive.
POOL_TARGETS = {'black_dragon_egg': [NAG], 'sorcerer_delinquent': [NAG],
                'cult_silks_of_cathay': CATHAY, 'cult_feast_of_six_excesses': [NAG]}

# ---------------------------------------------------------------------------------------------------------------
# New Cult-only dilemmas (pool short name -> spec). Choices: (label, text, [(payload key, value, target)]).
# 'show': TEXT_DISPLAY line for a script grant, (component, text).
# ---------------------------------------------------------------------------------------------------------------
D = 'dummy_druchii_dilemma_cult_'
NEW_DILEMMAS = {
    'cult_daemonettes_bargain': dict(
        title="A Daemonette's Bargain",
        description="For three nights a Daemonette has walked in one of your Sorceresses' dreams, all silk and claws "
                    "and honeyed promises. She offers her sisters' service to the Cult, for a price only the Dark "
                    'Prince knows. Your Sorceress awaits your word.',
        choices=[
            ('Accept her service', "Let them come. The Dark Prince's handmaidens will dance for the Cult, and the "
             'price can be argued later.',
             [('TEXT_DISPLAY', f'LOOKUP[{D}daemonettes]', 'default')]),
            ('Bind her in a gem', 'A daemon that offers itself so freely is a daemon worth keeping. Trap her in a '
             'jewel, and let her hunger serve whoever wears it.',
             [('ADD_ANCILLARY', 'ANCILLARY_KEY[wh3_main_anc_talisman_jewel_of_denial];TARGET_OWNING_FACTION', 'default')]),
            ('Banish her', 'No daemon bargains with the Cult on its own terms. Tear her from the dream and drink the '
             'power she leaves behind.',
             [('EFFECT_BUNDLE', f'KEY[{WINDS_BUNDLE}];DURATION[10];GLOBAL', 'default')]),
        ],
        show=[(f'{D}daemonettes', "Daemonettes of Slaanesh join the Sorceress's army (or another army with room)")]),
    'cult_pleasure_barge': dict(
        title='The Pleasure Barge',
        description='Your corsairs have taken a pleasure barge off the coast: a floating palace of silks, perfumes '
                    'and drugged slaves, its owner long since drowned in his own wine. One of your Sorceresses asks '
                    'what is to become of it.',
        choices=[
            ('Keep it as a floating revel', "Moor it in the harbour and open its doors. Let the Cult's revels spill "
             'onto the water, and let the curious pay for the privilege.',
             [('EFFECT_BUNDLE', f'KEY[{B}barge_revel];DURATION[10]', 'default')]),
            ('Sell the slaves', 'Silks fade and perfumes sour. Slaves, however, always fetch a fine price.',
             [('TREASURY', 'AMOUNT[3000]', 'default')]),
            ('Sink it as an offering', 'Fill it with its slaves, set it ablaze and let it sink in sight of the shore: '
             'a gift to the Dark Prince, and a spectacle the people will not soon forget.',
             [('EFFECT_BUNDLE', f'KEY[{B}barge_offering];DURATION[6]', 'default')]),
        ]),
    'cult_silks_of_cathay': dict(
        title='Silks of Cathay',
        description='A caravan from distant Cathay has reached one of your cities, laden with silks, jade and a '
                    'sweet-smelling dream-smoke your Sorceresses have never tasted before. Its merchants are nervous, '
                    'and with good reason.',
        choices=[
            ('Trade fairly', "Pay them their price. Fine silk on every back will put your people in a generous mood, "
             "and the merchants will tell others of the Cult's hospitality.",
             [('TREASURY', 'AMOUNT[-1500]', 'default'), ('EFFECT_BUNDLE', f'KEY[{B}silks];DURATION[8]', 'default')]),
            ('Seize the caravan', 'Why pay for what you can simply take? Let the merchants run home and complain to '
             'their Dragon-Emperor.',
             [('TREASURY', 'AMOUNT[3000]', 'default'), ('DIPLOMATIC_STANDING', 'AMOUNT[-3]', 'target_faction_1')]),
            ('Keep the dream-smoke', 'Let the merchants keep their silks. The smoke is what interests you, and your '
             'Sorceress is eager to see where it takes her.',
             [('CHARACTER_EXPERIENCE', 'AMOUNT[1500]', 'default'),
              ('GIVE_TRAIT', 'TRAIT_LEVEL_KEY[wh3_main_trait_sla_left_slaanesh_sixth]', 'default')]),
        ]),
    'cult_lost_to_excess': dict(
        title='Lost to Excess',
        description='One of your Sorceresses has not left her chambers in days. Wine, smoke and the attentions of '
                    'her slaves have dulled her wits and swollen her appetites, and her sisters are beginning to '
                    'whisper. Even the Cult knows that pleasure can devour the one who seeks it.',
        choices=[
            ('Indulge her further', 'Whispers? Let her sisters whisper. Excess is a path to the Dark Prince, and she '
             'walks it more boldly than any of them.',
             [('GIVE_TRAIT', 'TRAIT_LEVEL_KEY[wh3_main_trait_dilemma_sla_intoxicating_presence]', 'default'),
              ('CHARACTER_EXPERIENCE', 'AMOUNT[2000]', 'default')]),
            ('Purge her through pain', 'Pain is the sharpest pleasure of all. Have her scourged until her mind is '
             'clear, and the Winds will flow all the more sweetly through her.',
             [('WOUND_CHARACTER', '', 'default'),
              ('EFFECT_BUNDLE', f'KEY[{WINDS_BUNDLE}];DURATION[10];GLOBAL', 'default')]),
            ('A vow of abstinence', 'Let her deny herself everything for a season. Hunger sharpened by denial is a '
             'fearsome thing, and her foes will feel it.',
             [('GIVE_TRAIT', 'TRAIT_LEVEL_KEY[wh3_main_trait_dilemma_sla_avatar_of_agony]', 'default')]),
        ]),
    'cult_feast_of_six_excesses': dict(
        title='The Feast of Six Excesses',
        description='One of your Sorceresses proposes a festival in your honour: six days and six nights, one for '
                    "each of the Dark Prince's excesses. The Cult is eager, the cooks are terrified, and the treasury "
                    'is about to be tested.',
        choices=[
            ('Spare no expense', 'Six days of wine, music, flesh and wonder. Let all of Ulthuan hear of it and weep '
             'with envy!',
             [('TREASURY', 'AMOUNT[-4000]', 'default'), ('EFFECT_BUNDLE', f'KEY[{B}feast_lavish];DURATION[8]', 'default')]),
            ('Keep it modest', 'One night will do. The Dark Prince appreciates restraint… occasionally.',
             [('TREASURY', 'AMOUNT[-1000]', 'default'), ('EFFECT_BUNDLE', f'KEY[{B}feast_modest];DURATION[5]', 'default')]),
            ("Invite your son's court", "Send invitations to Naggarond. Let Malekith's courtiers taste what they have "
             'been missing; a little indulgence makes for pliant guests.',
             [('TREASURY', 'AMOUNT[-2000]', 'default'), ('DIPLOMATIC_STANDING', 'AMOUNT[3]', 'target_faction_1')]),
        ]),
    'cult_velvet_debt': dict(
        title='The Velvet Debt',
        description='A noble house of Naggaroth has borrowed lavishly from the Cult to pay for its pleasures, and now '
                    'it cannot pay. Its matriarch kneels before one of your Sorceresses, offering whatever the Cult '
                    'will take.',
        choices=[
            ('Collect in gold', 'Gold, every last coin of it. Let them sell their silks and slaves to find it.',
             [('TREASURY', 'AMOUNT[4000]', 'default')]),
            ('Collect in sons and daughters', "Their children will serve the Cult in arms. Let the house's young learn "
             'the dance of blades in your ranks.',
             [('TEXT_DISPLAY', f'LOOKUP[{D}velvet_debt_units]', 'default')]),
            ('Collect in secrets', 'Coin is spent and soldiers die, but secrets are forever. Let the matriarch whisper '
             "everything she knows into your Sorceress's ear.",
             [('CHARACTER_EXPERIENCE', 'AMOUNT[2500]', 'default'),
              ('GIVE_TRAIT', 'TRAIT_LEVEL_KEY[wh3_main_trait_sla_left_slaanesh_fourth]', 'default')]),
        ],
        show=[(f'{D}velvet_debt_units', "Coven Guard and Darkshards of the Cult join the Sorceress's army (or another "
                                         'army with room)')]),
}
# Script grants: dilemma key -> {choice index (0 = FIRST): [units]} (the Cult's own copies).
GRANTS = {
    'druchii_dilemma_cult_daemonettes_bargain': {0: ['druchii_cult_sla_inf_daemonette_0', 'druchii_cult_sla_inf_daemonette_0']},
    'druchii_dilemma_cult_velvet_debt': {1: ['druchii_cult_def_inf_dreadspears_0', 'druchii_cult_def_inf_dreadspears_0',
                                             'druchii_cult_def_inf_darkshards_0']},
}

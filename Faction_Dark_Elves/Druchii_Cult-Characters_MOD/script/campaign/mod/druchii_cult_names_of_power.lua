-- Cult of Pleasure Names of Power for the AI (built by cult_names_of_power.py).
-- CA's script gives AI lords a random Name of Power for the vanilla skills only. From turn 2, at the start
-- of an AI Cult faction's turn, any lord who has one of the Cult's Names of Power skills but none of its
-- names gets a random one. (No character work on turn 1: see the Cult mod's script rule.)
local CULT = { wh2_main_def_cult_of_pleasure = true, wh2_main_def_cult_of_pleasure_separatists = true }
local NAMES = {
    druchii_cult_skill_names_of_power_arcane = {
        "druchii_cult_trait_name_of_power_arc_01_soulsipper",
        "druchii_cult_trait_name_of_power_arc_02_soulreaver",
        "druchii_cult_trait_name_of_power_arc_03_silvertongue",
        "druchii_cult_trait_name_of_power_arc_04_pyrelust",
        "druchii_cult_trait_name_of_power_arc_05_the_endless_rapture",
        "druchii_cult_trait_name_of_power_arc_06_deathsigh",
        "druchii_cult_trait_name_of_power_arc_07_daemonkissed",
        "druchii_cult_trait_name_of_power_arc_08_witherkiss",
        "druchii_cult_trait_name_of_power_arc_09_witchbane",
        "druchii_cult_trait_name_of_power_arc_10_frostkiss",
        "druchii_cult_trait_name_of_power_arc_11_the_silken_veil",
        "druchii_cult_trait_name_of_power_arc_12_the_burning_embrace",
    },
    druchii_cult_skill_names_of_power_revered = {
        "druchii_cult_trait_name_of_power_rev_01_lifequencher",
        "druchii_cult_trait_name_of_power_rev_02_the_exquisite_agony",
        "druchii_cult_trait_name_of_power_rev_03_shadowdart",
        "druchii_cult_trait_name_of_power_rev_04_dark_alchymist",
        "druchii_cult_trait_name_of_power_rev_05_the_grey_vanquisher",
        "druchii_cult_trait_name_of_power_rev_06_the_swift_delight",
        "druchii_cult_trait_name_of_power_rev_07_beastbinder",
        "druchii_cult_trait_name_of_power_rev_08_spawnmother",
        "druchii_cult_trait_name_of_power_rev_09_velvetvoice",
        "druchii_cult_trait_name_of_power_rev_10_painbound",
        "druchii_cult_trait_name_of_power_rev_11_the_sirens_call",
        "druchii_cult_trait_name_of_power_rev_12_the_flayed_smile",
    },
    druchii_cult_skill_names_of_power_aristocratic = {
        "druchii_cult_trait_name_of_power_ari_01_the_plunderer_of_pleasures",
        "druchii_cult_trait_name_of_power_ari_02_the_tormentor",
        "druchii_cult_trait_name_of_power_ari_03_darkpath",
        "druchii_cult_trait_name_of_power_ari_04_the_endless_revel",
        "druchii_cult_trait_name_of_power_ari_05_the_fleshmonger",
        "druchii_cult_trait_name_of_power_ari_06_the_velvet_chain",
        "druchii_cult_trait_name_of_power_ari_07_the_feastmistress",
        "druchii_cult_trait_name_of_power_ari_08_the_silken_purse",
        "druchii_cult_trait_name_of_power_ari_09_the_temptress_of_kings",
        "druchii_cult_trait_name_of_power_ari_10_the_painwright",
        "druchii_cult_trait_name_of_power_ari_11_the_unsated",
        "druchii_cult_trait_name_of_power_ari_12_the_herald_of_excess",
    },
}

local function has_any(char, list)
    for _, t in ipairs(list) do
        if char:has_trait(t) then return true end
    end
    return false
end

core:add_listener("druchii_cult_names_of_power_ai", "FactionTurnStart",
    function(context)
        local f = context:faction()
        return CULT[f:name()] and not f:is_human() and cm:model():turn_number() >= 2
    end,
    function(context)
        local award = {}
        local chars = context:faction():character_list()
        for i = 0, chars:num_items() - 1 do
            local char = chars:item_at(i)
            if char:character_type("general") then
                for skill, list in pairs(NAMES) do
                    if char:has_skill(skill) and not has_any(char, list) then
                        table.insert(award, { cm:char_lookup_str(char:cqi()), list[cm:random_number(#list)] })
                    end
                end
            end
        end
        for _, a in ipairs(award) do
            cm:force_add_trait(a[1], a[2], false)
        end
    end,
    true)

-- SLAANESH-NKARI_MOD (2026-12-18, author)
-- 1. Corruptor: from turn 2, at the start of each of his faction's turns, a chance equal to half the Slaanesh
--    corruption where N'Kari's army stands that ONE random Devoted Marauder unit in his army becomes a Spawn of
--    Slaanesh. With no Devoted Marauders in his army, one random other mortal unit instead (only then). The human
--    player gets one of six popups, picked at random.
-- (His Expendable effect needs no script: it is a DB row on his innate skill, see build_slaanesh_nkari.py.)

-- While true, what the script does is written to slaanesh_nkari_mod_log.txt in the game folder, so the mod can be
-- checked without CA's script-debug tools.
local DEBUG_LOG = false
local LOG_FILE = "slaanesh_nkari_mod_log.txt"

local function log(msg)
	if DEBUG_LOG then
		local ok, file = pcall(io.open, LOG_FILE, "a")
		if ok and file then
			local turn_ok, turn = pcall(function() return cm:model():turn_number() end)
			file:write("[turn " .. tostring(turn_ok and turn or "?") .. "] " .. tostring(msg) .. "\n")
			file:close()
		end
	end
	pcall(out, "SLAANESH-NKARI_MOD: " .. tostring(msg))
end

---------------------------------------------------------------------------
-- 1. Corruptor
---------------------------------------------------------------------------
local NKARI_SUBTYPE = "wh3_main_sla_nkari"
local SLAANESH_CULTURE = "wh3_main_sla_slaanesh"
local SLAANESH_CORRUPTION = "wh3_main_corruption_slaanesh"
local SPAWN_KEY = "wh3_main_sla_mon_spawn_of_slaanesh_0" -- recruited from Slaanesh buildings

-- Devoted Marauders: base, Spears and Hellscourges. The Regiment of Renown (Princes of Perfection,
-- wh3_twa10_sla_inf_marauders_spears_ror) is left out on purpose: it can't be recruited again once lost.
local MARAUDER_KEYS = {
	["wh3_main_sla_inf_marauders_0"] = true,
	["wh3_main_sla_inf_marauders_1"] = true,
	["wh3_main_sla_inf_marauders_2"] = true,
}

-- Only when his army has no Devoted Marauders (author 2026-12-18): the other mortal units. This is CA's set
-- wh3_dlc27_sla_non_daemonic (the one his Expendable effect uses) minus the Marauders above, the Spawn itself, every
-- Regiment of Renown and the quest-reward Preyton (wh3_dlc27_sla_mon_preyton_monst_arcanum_reward), which, like an
-- RoR, can't be had again. No characters are in the set.
local OTHER_MORTAL_KEYS = {
	["wh3_dlc20_chs_cav_chaos_chariot_msla"] = true,
	["wh3_dlc20_chs_cav_chaos_knights_msla"] = true,
	["wh3_dlc20_chs_cav_chaos_knights_msla_lances"] = true,
	["wh3_dlc20_chs_cav_marauder_horsemen_msla_javelins"] = true,
	["wh3_dlc20_chs_inf_chaos_warriors_msla"] = true,
	["wh3_dlc20_chs_inf_chaos_warriors_msla_hellscourges"] = true,
	["wh3_dlc20_chs_inf_chosen_msla"] = true,
	["wh3_dlc20_chs_inf_chosen_msla_hellscourges"] = true,
	["wh3_dlc20_chs_inf_forsaken_msla"] = true,
	["wh3_dlc20_chs_mon_warshrine_msla"] = true,
	["wh3_dlc27_sla_inf_devotees_of_slaanesh"] = true,
	["wh3_dlc27_sla_inf_devotees_of_slaanesh_crossbows"] = true,
	["wh3_dlc27_sla_inf_slaangors"] = true,
	["wh3_dlc27_sla_mon_champions_of_slaanesh"] = true,
	["wh3_dlc27_sla_mon_preyton"] = true,
	["wh3_dlc27_sla_mon_preyton_monst_arcanum"] = true,
	["wh3_main_sla_cav_hellstriders_0"] = true,
	["wh3_main_sla_cav_hellstriders_1"] = true,
}

-- Must match the incident keys in build_slaanesh_nkari.py (CORRUPTOR_POPUPS).
local CORRUPTOR_INCIDENTS = {
	"slaanesh_nkari_incident_corruptor_presence",
	"slaanesh_nkari_incident_corruptor_boredom",
	"slaanesh_nkari_incident_corruptor_gift",
	"slaanesh_nkari_incident_corruptor_sculptor",
	"slaanesh_nkari_incident_corruptor_dance",
	"slaanesh_nkari_incident_corruptor_glance",
}

-- Same checker as Morathi's sorcery (Druchii_Cult-of-Pleasure_MOD, druchii_cult_events.lua): the Slaanesh corruption
-- of the province the character stands in, 0..100. No region (at sea) counts as 0.
local function slaanesh_corruption_at(character)
	if not character:has_region() then
		return 0
	end
	local ok, value = pcall(function()
		return cm:get_corruption_value_in_region(character:region(), SLAANESH_CORRUPTION)
	end)
	if ok and type(value) == "number" then
		return value
	end
	return 0
end

-- N'Kari with an army in this faction, or nil. Searched by subtype, not faction leader, so it still works if he ends
-- up in another Slaanesh faction (confederation).
local function find_nkari(faction)
	local characters = faction:character_list()
	for i = 0, characters:num_items() - 1 do
		local character = characters:item_at(i)
		if character:character_subtype(NKARI_SUBTYPE) and character:has_military_force() then
			return character
		end
	end
	return nil
end

local function corruptor(faction)
	local nkari = find_nkari(faction)
	if not nkari then
		return
	end

	local corruption = slaanesh_corruption_at(nkari)
	local chance = math.floor(corruption / 2)
	if chance <= 0 then
		return
	end

	-- Collect the candidates first (CQI; health and rank only for the log), then change the army: removing a unit while walking the
	-- live unit list is unsafe (CA's own comment in wh3_dlc29_nag_mortarchs.lua).
	local marauders, others = {}, {}
	local units = nkari:military_force():unit_list()
	for i = 0, units:num_items() - 1 do
		local unit = units:item_at(i)
		local key = unit:unit_key()
		local list = (MARAUDER_KEYS[key] and marauders) or (OTHER_MORTAL_KEYS[key] and others) or nil
		if list then
			list[#list + 1] = {
				cqi = unit:command_queue_index(),
				key = key,
				health = unit:percentage_proportion_of_full_strength() / 100,
				rank = unit:experience_level(),
			}
		end
	end
	-- Other mortal units only if there are no Devoted Marauders at all.
	local candidates, kind = marauders, "Marauder"
	if #marauders == 0 then
		candidates, kind = others, "other mortal"
	end
	if #candidates == 0 then
		return
	end

	local roll = cm:random_number(100)
	log(faction:name() .. ": corruption " .. tostring(corruption) .. ", chance " .. chance .. "%, roll " .. roll
		.. ", " .. #candidates .. " " .. kind .. " unit(s)")
	if roll > chance then
		return
	end

	local victim = candidates[cm:random_number(#candidates)]
	cm:remove_unit_by_cqi(victim.cqi)
	-- The new Spawn starts at full health and unranked (author 2026-12-18): nothing carries over from the old unit.
	-- Allied-recruited units may be picked too (author): the old unit is removed and a new one is granted to N'Kari,
	-- so the Spawn is always his faction's own unit (the Slaanesh roster Spawn, not Norsca's dlc27 altar copy).
	cm:grant_unit_to_character(cm:char_lookup_str(nkari), SPAWN_KEY)
	log("Corruptor: " .. victim.key .. " (health " .. string.format("%.2f", victim.health) .. ", rank " .. victim.rank
		.. ") became " .. SPAWN_KEY)

	-- The popup, for a human player only (incidents do nothing for the AI).
	if faction:is_human() then
		local incident = CORRUPTOR_INCIDENTS[cm:random_number(#CORRUPTOR_INCIDENTS)]
		local shown = pcall(cm.trigger_incident, cm, faction:name(), incident, true)
		log("Corruptor popup " .. incident .. (shown and "" or " FAILED"))
	end
end

-- FactionTurnStart comes after the turn's recruitment and building completions, so units finished from last turn's
-- queue are already in his army. From turn 2 only: turn-1 character work is unsafe (CRASH 16 notes).
core:add_listener(
	"slaanesh_nkari_mod_corruptor",
	"FactionTurnStart",
	function(context)
		local faction = context:faction()
		return faction:culture() == SLAANESH_CULTURE and cm:model():turn_number() >= 2
	end,
	function(context)
		local ok, err = pcall(corruptor, context:faction())
		if not ok then
			log("ERROR in Corruptor: " .. tostring(err))
		end
	end,
	true
)

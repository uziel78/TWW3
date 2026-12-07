-- Druchii_Hag-Graef_MOD (author 2026-12-03): Malus Darkblade's faction.
-- Data: _build_scripts/build_hag_graef.py.
--
-- Gift to the Witch King: CA's dilemma wh2_dlc14_def_witch_king_agent_select gets a fifth choice, the Slavemaster
-- (druchii_units_slavemaster, engineer; Druchii_Units_MOD). CA's handler in wh2_dlc14_malus_malekiths_favour.lua
-- treats every choice past the third as the Master and calls the global rite_agent_spawn (wh2_campaign_rites.lua).
-- This script:
--   1. listens for choice 5 (index 4) of that dilemma. Its listener is added when this file loads, before CA adds
--      its own at the start of the campaign, so it runs first and marks the faction;
--   2. wraps rite_agent_spawn: a Master spawn for a marked faction becomes a Slavemaster spawn (same function, so
--      CA's placement and rank-up logic still apply). The mark is cleared right after, so a later Master choice
--      is never affected.
-- CA's files are not touched. Nothing here reads or changes characters during turn 1.
--
-- Starting army (2026-12-07, author): see "Starting army" at the end. It swaps units in Malus's army on the first tick of
-- a new campaign (units only, no character created or removed), as Druchii_Naggarond_MOD does for Malekith.

local DILEMMA = "wh2_dlc14_def_witch_king_agent_select"
local SLAVEMASTER_CHOICE = 4                            -- FIFTH (choices count from 0)
local MASTER_SUBTYPE = "wh2_dlc14_def_master"
local SLAVEMASTER_TYPE = "engineer"
local SLAVEMASTER_SUBTYPE = "druchii_units_slavemaster"

local DEBUG_LOG = true
local LOG_FILE = "druchii_hag_graef_log.txt"

local function log(msg)
	out("Druchii_Hag-Graef_MOD: " .. msg)
	if not DEBUG_LOG then
		return
	end
	local ok, file = pcall(io.open, LOG_FILE, "a")
	if ok and file then
		local turn = "?"
		pcall(function() turn = tostring(cm:model():turn_number()) end)
		file:write("[turn " .. turn .. "] " .. msg .. "\n")
		file:close()
	end
end

local slavemaster_pending = {}                           -- [faction_key] = true while choice 5 is being handled

core:add_listener("druchii_hg_witch_king_slavemaster_choice", "DilemmaChoiceMadeEvent",
	function(context)
		return context:dilemma() == DILEMMA and context:choice() == SLAVEMASTER_CHOICE
	end,
	function(context)
		local faction_key = context:faction():name()
		slavemaster_pending[faction_key] = true
		log("Gift to the Witch King: " .. faction_key .. " chose the Slavemaster")
		-- Clear the mark shortly after (CA's handler runs in the same event), whatever happened.
		cm:callback(function() slavemaster_pending[faction_key] = nil end, 0.5)
	end, true)

local function wrap_rite_agent_spawn()
	if type(rite_agent_spawn) ~= "function" then
		return false
	end
	if druchii_hg_rite_agent_spawn_wrapped then
		return true
	end
	local original = rite_agent_spawn
	rite_agent_spawn = function(faction_key, type_key, subtype_key)
		if slavemaster_pending[faction_key] and subtype_key == MASTER_SUBTYPE then
			slavemaster_pending[faction_key] = nil
			log("Gift to the Witch King: spawning a Slavemaster instead of a Master for " .. tostring(faction_key))
			return original(faction_key, SLAVEMASTER_TYPE, SLAVEMASTER_SUBTYPE)
		end
		return original(faction_key, type_key, subtype_key)
	end
	druchii_hg_rite_agent_spawn_wrapped = true
	log("rite_agent_spawn wrapped")
	return true
end

-- wh2_campaign_rites.lua normally loads before mod scripts; if not, wrap on the first tick.
if not wrap_rite_agent_spawn() then
	cm:add_first_tick_callback(function()
		if not wrap_rite_agent_spawn() then
			log("ERROR: rite_agent_spawn not found, the Slavemaster choice will spawn a Master")
		end
	end)
end


---------------------------------------------------------------------------
-- Starting army (author 2026-12-07)
---------------------------------------------------------------------------
-- Malus's starting army in Immortal Empires (startpos, read with tools/startpos_armies.py): Dreadspears x2,
-- Bleakswords, Darkshards x2, Cold One Knights x2, Scourgerunner Chariots, Bloodwrack Medusa.
-- New army: the Medusa and the Scourgerunner Chariots become Cold One Chariots and Reaper Bolt Throwers, and every
-- Darkshards unit becomes Darkshards (Shields). Units are swapped on the first tick of a new campaign, as in
-- Druchii_Naggarond_MOD (startpos files are not edited); a saved game is never touched. Only Malus's own army.
-- If this changes, update the faction-screen preview list in script/frontend/mod/druchii_hag_graef_frontend.lua too.
local HAG_GRAEF = "wh2_main_def_hag_graef"
local ARMY_SWAPS = {
	{ from = "wh2_dlc14_def_mon_bloodwrack_medusa_0", to = "wh2_main_def_cav_cold_one_chariot" },
	{ from = "wh2_dlc14_def_cav_scourgerunner_chariot_0", to = "wh2_main_def_art_reaper_bolt_thrower" },
	{ from = "wh2_main_def_inf_darkshards_0", to = "wh2_main_def_inf_darkshards_1", all = true },
}

local function count_units(force, unit_key)
	local units = force:unit_list()
	local n = 0
	for i = 0, units:num_items() - 1 do
		if units:item_at(i):unit_key() == unit_key then
			n = n + 1
		end
	end
	return n
end

local function starting_army()
	local faction = cm:get_faction(HAG_GRAEF)
	if not faction or faction:is_null_interface() then
		log("starting army: faction " .. HAG_GRAEF .. " not found, army unchanged")
		return
	end
	local malus = faction:faction_leader()
	if malus:is_null_interface() or not malus:has_military_force() then
		log("starting army: Malus has no army at start, army unchanged")
		return
	end
	local force = malus:military_force()
	local char_str = cm:char_lookup_str(malus)
	for _, swap in ipairs(ARMY_SWAPS) do
		local n = count_units(force, swap.from)
		if not swap.all and n > 1 then
			n = 1
		end
		for _ = 1, n do
			cm:remove_unit_from_character(char_str, swap.from)
			cm:grant_unit_to_character(char_str, swap.to)
		end
		log("starting army: " .. n .. " x " .. swap.from .. " -> " .. swap.to)
	end
end

cm:add_first_tick_callback_new(function()
	if cm:get_campaign_name() ~= "main_warhammer" then
		return                                          -- Immortal Empires only
	end
	local ok, err = pcall(starting_army)
	if not ok then
		log("ERROR in starting army: " .. tostring(err))
	end
end)

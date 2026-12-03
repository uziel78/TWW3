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

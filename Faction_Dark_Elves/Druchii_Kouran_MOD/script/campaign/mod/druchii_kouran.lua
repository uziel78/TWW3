-- Druchii_Kouran_MOD (campaign): Kouran Darkhand, Captain of the Black Guard.
-- v2 (author 2026-12-06): Kouran no longer starts on the map. He joins Naggarond (human or AI) the first time either:
--   a) Naggarond takes the Altar of Ultimate Darkness (GarrisonOccupiedEvent: captured, or a ruin settled), or
--   b) a Naggarond lord defeats a legendary lord who gives a "defeated" trait (CA's wh2_campaign_traits.lua fires
--      ScriptEventCharacterDefeatedLegendaryLord, character = the winner, right after it gives that trait).
-- He is created next to the army that did it (fallback: the faction leader, then the capital), named, given his two
-- items (CA's Crimson Death and the Armour of Grief), and a human player gets a large lore popup (an incident).
--
-- Turn-1 rule (docs/ENGINE_LESSONS.md, CRASH 8/9/11): no character work after a character is killed on turn 1. Both
-- triggers need a battle or a conquest, and the spawn waits 0.5 s after the event.

local FACTION_KEY = "wh2_main_def_naggarond"
local KOURAN_TYPE = "champion"
local KOURAN_SUBTYPE = "druchii_kouran_darkhand"
local ALTAR_REGION = "wh3_main_combi_region_altar_of_ultimate_darkness"
local ITEMS = {
	"wh2_main_anc_weapon_crimson_death",
	"druchii_kouran_anc_armour_armour_of_grief",
}
local INCIDENT_ALTAR = "druchii_kouran_incident_arrives_altar"
local INCIDENT_VICTORY = "druchii_kouran_incident_arrives_victory"
local SPAWNED_KEY = "druchii_kouran_spawned"
local LOG_FILE = "druchii_kouran_log.txt"
local pending = false -- a spawn is already queued (both triggers in the same moment)

local function log(msg)
	out("DRUCHII_KOURAN: " .. msg)
	local ok, file = pcall(io.open, LOG_FILE, "a")
	if ok and file then
		file:write("[turn " .. tostring(cm:model():turn_number()) .. "] " .. msg .. "\n")
		file:close()
	end
end

local function usable(char)
	return char and not char:is_null_interface() and char:faction():name() == FACTION_KEY and not char:is_wounded()
end

-- A free spot next to a position, or nil.
local function spot_near(x, y)
	local sx, sy = cm:find_valid_spawn_location_for_character_from_position(FACTION_KEY, x, y, false)
	if sx and sx >= 0 then
		return sx, sy
	end
end

local function spawn_spot(faction, cqi)
	local char = cqi and cm:get_character_by_cqi(cqi)
	if usable(char) then
		local x, y = spot_near(char:logical_position_x(), char:logical_position_y())
		if x then
			return x, y, "next to the army that did it (cqi " .. cqi .. ")"
		end
	end
	local leader = faction:faction_leader()
	if leader and not leader:is_null_interface() and not leader:is_wounded() then
		local x, y = spot_near(leader:logical_position_x(), leader:logical_position_y())
		if x then
			return x, y, "next to the faction leader (fallback)"
		end
	end
	if faction:has_home_region() then
		local settlement = faction:home_region():settlement()
		local x, y = spot_near(settlement:logical_position_x(), settlement:logical_position_y())
		if x then
			return x, y, "next to the capital (fallback)"
		end
	end
end

local function spawn_kouran(cqi, incident, reason)
	if cm:get_saved_value(SPAWNED_KEY) then
		return
	end
	local faction = cm:get_faction(FACTION_KEY)
	if not faction or faction:is_null_interface() or faction:is_dead() then
		log("faction " .. FACTION_KEY .. " not found, no Kouran")
		return
	end
	local x, y, where = spawn_spot(faction, cqi)
	if not x then
		log("no valid spot for Kouran (" .. reason .. "), will try again at the next trigger")
		return
	end
	local kouran = cm:create_agent(FACTION_KEY, KOURAN_TYPE, KOURAN_SUBTYPE, x, y, true)
	if not kouran or kouran:is_null_interface() then
		log("ERROR: Kouran could not be created at " .. x .. ", " .. y)
		return
	end
	cm:set_saved_value(SPAWNED_KEY, true)
	local kouran_cqi = kouran:command_queue_index()
	log("Kouran created " .. where .. " at " .. x .. ", " .. y .. " (cqi " .. kouran_cqi .. "), trigger: " .. reason)
	local ok, err = pcall(cm.change_character_custom_name, cm, kouran, "Kouran", "Darkhand", "", "")
	log(ok and "named Kouran Darkhand" or ("ERROR naming Kouran: " .. tostring(err)))
	for _, item in ipairs(ITEMS) do
		ok, err = pcall(cm.force_add_ancillary, cm, kouran, item, true, true)
		log(ok and ("item given: " .. item) or ("ERROR giving " .. item .. ": " .. tostring(err)))
	end
	if faction:is_human() then
		ok, err = pcall(cm.trigger_incident, cm, FACTION_KEY, incident, true)
		log(ok and ("popup " .. incident) or ("ERROR showing " .. incident .. ": " .. tostring(err)))
	end
	-- A created character starts without action points; CA refills them a moment later (rite_agent_spawn).
	cm:callback(function()
		local ok2, err2 = pcall(function() cm:replenish_action_points(cm:char_lookup_str(kouran_cqi)) end)
		log(ok2 and "action points refilled" or ("ERROR refilling action points: " .. tostring(err2)))
	end, 0.2)
end

local function queue_spawn(cqi, incident, reason)
	if pending or cm:get_saved_value(SPAWNED_KEY) then
		return
	end
	pending = true
	log("trigger: " .. reason)
	cm:callback(function()
		pending = false
		local ok, err = pcall(spawn_kouran, cqi, incident, reason)
		if not ok then
			log("ERROR spawning Kouran: " .. tostring(err))
		end
	end, 0.5)
end

-- a) The Altar of Ultimate Darkness taken by Naggarond.
core:add_listener("druchii_kouran_altar", "GarrisonOccupiedEvent",
	function(context)
		return not cm:get_saved_value(SPAWNED_KEY) and context:character():faction():name() == FACTION_KEY
			and context:garrison_residence():region():name() == ALTAR_REGION
	end,
	function(context)
		queue_spawn(context:character():command_queue_index(), INCIDENT_ALTAR, "took the Altar of Ultimate Darkness")
	end, true)

-- b) A legendary lord defeated by a Naggarond lord (CA's defeated-trait event).
core:add_listener("druchii_kouran_legendary_lord", "ScriptEventCharacterDefeatedLegendaryLord",
	function(context)
		return not cm:get_saved_value(SPAWNED_KEY) and context:character():faction():name() == FACTION_KEY
	end,
	function(context)
		local ok, subtype = pcall(function() return context:string() end)
		queue_spawn(context:character():command_queue_index(), INCIDENT_VICTORY,
			"defeated legendary lord " .. (ok and tostring(subtype) or "?"))
	end, true)

-- Log who holds the Altar when a new campaign starts (if Naggarond already does, trigger a can't happen there).
cm:add_first_tick_callback_new(function()
	local ok, err = pcall(function()
		local region = cm:get_region(ALTAR_REGION)
		if region and not region:is_null_interface() then
			log("campaign start: " .. ALTAR_REGION .. " held by "
				.. (region:is_abandoned() and "nobody (ruin)" or region:owning_faction():name()))
		else
			log("campaign start: no region " .. ALTAR_REGION .. " in this campaign")
		end
	end)
	if not ok then
		log("ERROR at campaign start: " .. tostring(err))
	end
end)

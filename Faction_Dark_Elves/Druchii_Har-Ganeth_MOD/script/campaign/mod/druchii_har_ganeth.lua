-- Druchii_Har-Ganeth_MOD (author 2026-12-03): Crone Hellebron's faction.
-- Data: _build_scripts/build_har_ganeth.py.
--
-- Tullaris Dreadbringer returns: once Har Ganeth has conquered two provinces (complete provinces it owns that it
-- did not own at the start of the campaign), the follower druchii_hg_anc_follower_tullaris_dreadbringer goes to
-- Crone Hellebron (or, if she is gone, into the faction's items), once per campaign. A human player gets the popup
-- (incident druchii_hg_incident_tullaris_returns). AI Har Ganeth gets him too, silently.
-- The starting provinces are recorded on the first tick of a new campaign (regions only). Characters are only
-- touched from turn 2 (the turn-1 rule of these mods).
--
-- Starting army (2026-12-03, author): Hellebron's army swaps 3 Dreadspears and the Sisters of Slaughter for 2 Witch
-- Elves and The Hellebronai, on the first tick of a new Immortal Empires campaign (see "Starting army" below).

local FACTION_KEY = "wh2_main_def_har_ganeth"
local HELLEBRON = "wh2_dlc10_def_crone_hellebron"
local TULLARIS = "druchii_hg_anc_follower_tullaris_dreadbringer"
local INCIDENT = "druchii_hg_incident_tullaris_returns"
local PROVINCES_NEEDED = 2
local SAVED_START = "druchii_hg_start_provinces"
local SAVED_GIVEN = "druchii_hg_tullaris_given"

local DEBUG_LOG = true
local LOG_FILE = "druchii_har_ganeth_log.txt"

local function log(msg)
	out("Druchii_Har-Ganeth_MOD: " .. msg)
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

-- Complete provinces the faction owns: { [province key] = true }.
local function complete_provinces(faction)
	local result, checked = {}, {}
	local name = faction:name()
	local regions = faction:region_list()
	for i = 0, regions:num_items() - 1 do
		local region = regions:item_at(i)
		local province = region:province()
		local key = province:key()
		if not checked[key] then
			checked[key] = true
			local all_owned = true
			local province_regions = province:regions()
			for j = 0, province_regions:num_items() - 1 do
				local r = province_regions:item_at(j)
				if r:is_abandoned() or r:owning_faction():is_null_interface() or r:owning_faction():name() ~= name then
					all_owned = false
					break
				end
			end
			if all_owned then
				result[key] = true
			end
		end
	end
	return result
end

local function count_keys(t)
	local n = 0
	for _ in pairs(t) do
		n = n + 1
	end
	return n
end

-- Starting army (2026-12-03, author): Immortal Empires only, first tick of a new campaign (the Naggarond pack's way:
-- the startpos can't be edited, and the pre-game faction screen preview stays vanilla).
-- Vanilla: Hellebron, 3 Dreadspears, 1 Bleakswords, 1 Har Ganeth Executioners, 1 Sisters of Slaughter, 2 Darkshards.
-- Result:  Hellebron, 1 Bleakswords, 1 Har Ganeth Executioners, 2 Witch Elves, The Hellebronai, 2 Darkshards.
-- If this changes, update the faction-screen preview list in script/frontend/mod/druchii_har_ganeth_frontend.lua too.
local UNITS_TO_REMOVE = {
	"wh2_main_def_inf_dreadspears_0",
	"wh2_main_def_inf_dreadspears_0",
	"wh2_main_def_inf_dreadspears_0",
	"wh2_dlc10_def_inf_sisters_of_slaughter",
}
local UNITS_TO_ADD = {
	"wh2_main_def_inf_witch_elves_0",
	"wh2_main_def_inf_witch_elves_0",
	"wh2_dlc10_def_inf_the_hellebronai_ror_0",   -- The Hellebronai (Dreadspears regiment of renown)
}

cm:add_first_tick_callback_new(function()
	if cm:get_campaign_name() ~= "main_warhammer" then
		return
	end
	local ok, err = pcall(function()
		local faction = cm:get_faction(FACTION_KEY)
		if not faction or faction:is_null_interface() then
			return
		end
		local hellebron = faction:faction_leader()
		if hellebron:is_null_interface() or hellebron:character_subtype_key() ~= HELLEBRON or not hellebron:has_military_force() then
			log("Hellebron has no army at start, army unchanged")
			return
		end
		local char_str = cm:char_lookup_str(hellebron)
		for _, unit_key in ipairs(UNITS_TO_REMOVE) do
			cm:remove_unit_from_character(char_str, unit_key)
		end
		for _, unit_key in ipairs(UNITS_TO_ADD) do
			cm:grant_unit_to_character(char_str, unit_key)
		end
		log("starting army updated: " .. hellebron:military_force():unit_list():num_items() .. " units")
	end)
	if not ok then
		log("ERROR changing the starting army: " .. tostring(err))
	end
end)

cm:add_first_tick_callback_new(function()
	local ok, err = pcall(function()
		local faction = cm:get_faction(FACTION_KEY)
		if not faction or faction:is_null_interface() then
			return
		end
		local start = complete_provinces(faction)
		cm:set_saved_value(SAVED_START, start)
		log("starting complete provinces: " .. count_keys(start))
	end)
	if not ok then
		log("ERROR recording the starting provinces: " .. tostring(err))
	end
end)

local function give_tullaris(faction)
	local leader = faction:faction_leader()
	if not leader:is_null_interface() and leader:character_subtype_key() == HELLEBRON then
		cm:force_add_ancillary(leader, TULLARIS, true, false)
		log("Tullaris Dreadbringer given to Hellebron")
	else
		cm:add_ancillary_to_faction(faction, TULLARIS, false)
		log("Hellebron is not the faction leader: Tullaris Dreadbringer added to the faction's items")
	end
	cm:set_saved_value(SAVED_GIVEN, true)
	if faction:is_human() then
		cm:trigger_incident(FACTION_KEY, INCIDENT, true)
	end
end

core:add_listener("druchii_hg_tullaris_check", "FactionTurnStart",
	function(context)
		return context:faction():name() == FACTION_KEY and cm:model():turn_number() >= 2
			and not cm:get_saved_value(SAVED_GIVEN)
	end,
	function(context)
		local ok, err = pcall(function()
			local faction = context:faction()
			local start = cm:get_saved_value(SAVED_START) or {}
			local conquered = 0
			for key in pairs(complete_provinces(faction)) do
				if not start[key] then
					conquered = conquered + 1
				end
			end
			if conquered >= PROVINCES_NEEDED then
				log("Har Ganeth has conquered " .. conquered .. " provinces")
				give_tullaris(faction)
			end
		end)
		if not ok then
			log("ERROR in the Tullaris check: " .. tostring(err))
		end
	end, true)

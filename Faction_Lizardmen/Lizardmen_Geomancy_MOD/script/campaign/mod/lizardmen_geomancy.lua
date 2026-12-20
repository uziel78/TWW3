-- Lizardmen_Geomancy_MOD: temple cities of the Old Ones (author 2026-12-20).
--
-- Hexoatl, Itza and Zlatlan strengthen the Geomantic Web while a Lizardmen faction holds them (bundles built by
-- build_lizardmen_geomancy.py):
--   - lizardmen_geomancy_temple_city on the temple city itself: +1 in its own province (CONFIRMED in game 2026-12-20);
--   - lizardmen_geomancy_temple_city_neighbour on the capital of every province bordering the temple city's
--     province, while a Lizardmen faction holds that capital: +1 in that province (same own-province bonus;
--     UNTESTED). v3 (2026-12-20): CA's region -> adjacent-province scope was tried first and does not feed the web
--     (author's test 7), so the script now picks the neighbouring capitals itself.
--   - lizardmen_geomancy_temple_city_adjacent: retired (that scope); removed wherever this script sees it.
-- A capital next to two temple cities gets the +1 once (a bundle doesn't stack).
-- Everything is rechecked when any region changes owner, at the start of each Lizardmen faction's turn and on load.
-- Works the same for the AI and a human player (no popups). Regions missing from the current campaign are skipped.
-- Levels 6..10 of the web are pure data (the same builder); nothing in this script reads web strength.
--
-- Reminder (author 2026-12-20, UNTESTED): an active commandment keeps the level it was issued at (confirmed in game).
-- Scripts can't read web strength, but they can see the commandment's bundle on the province. So when something may
-- have raised the web (a Geomantic building completed, a temple-city bundle gained, a province changing hands, or
-- Lizardmen_Hexoatl_MOD's Slann Channelling starting, which calls lizardmen_geomancy_web_may_rise), every province of
-- a HUMAN Lizardmen player there and next to it with an active commandment below level 10 gets an event message, at
-- most once per province per turn. The AI never gets it (no popups, no dilemmas). The message does not open by
-- itself: it waits in the event list as a province icon, like Population Surplus (author 2026-12-20).
-- v2 (author 2026-12-21): the same message, with its own text, when the web may have DROPPED: a Lizardmen region lost
-- (for the losing player's provinces there and next to it), a temple-city bundle removed, a Geomantic building
-- demolished, or Hexoatl's Slann Channelling ending (lizardmen_geomancy_web_may_drop). Rise and drop are throttled
-- separately (once per province per turn each). Author's test 2026-12-20: commandments follow the web at the next
-- turn start; the commandment text is left as it is (author's call).

local OWN_BUNDLE = "lizardmen_geomancy_temple_city"
local NEIGHBOUR_BUNDLE = "lizardmen_geomancy_temple_city_neighbour"
local RETIRED_BUNDLE = "lizardmen_geomancy_temple_city_adjacent"
local CULTURE = "wh2_main_lzd_lizardmen"
local DEBUG_LOG = false                  -- Workshop release 2026-12-21 (true for local tests)

local TEMPLE_CITIES = {
	"wh3_main_combi_region_hexoatl",
	"wh3_main_combi_region_itza",
	"wh3_main_combi_region_zlatlan",
}

local function log(msg)
	if not DEBUG_LOG then return end
	local f = io.open("lizardmen_geomancy_log.txt", "a")
	if f then
		f:write("[turn " .. tostring(cm:model():turn_number()) .. "] " .. msg .. "\n")
		f:close()
	end
end

local function lizardmen_held(region)
	if not region or region:is_null_interface() or region:is_abandoned() then
		return false
	end
	local owner = region:owning_faction()
	return not owner:is_null_interface() and owner:culture() == CULTURE
end

---------------------------------------------------------------------------
-- Reminder
---------------------------------------------------------------------------
local MSG = "campaign_localised_strings_string_lizardmen_geomancy_reminder_"
local MSG_DOWN = "campaign_localised_strings_string_lizardmen_geomancy_reminder_down_"
-- Own event feed group (build_lizardmen_geomancy.py): not instant-open, so it waits in the event list as a located
-- province icon, like Population Surplus, instead of popping up.
local MSG_INDEX = 47851
local ALIGNMENTS = { "crafting", "monuments", "order", "war" }
local reminded = {}                      -- province key .. direction -> turn number of the last reminder

-- Level of the active commandment of the faction province, or nil.
local function commandment_level(faction_province)
	for _, a in ipairs(ALIGNMENTS) do
		for level = 1, 10 do
			local key = level <= 5 and ("wh2_main_edict_lzd_alignment_of_" .. a .. "_" .. level)
				or ("lizardmen_geomancy_alignment_of_" .. a .. "_" .. level)
			if faction_province:has_effect_bundle(key) then
				return level
			end
		end
	end
	return nil
end

-- down: true for a possible drop (own text; nothing to do at level 1), false for a possible rise (level 10 skipped).
-- only_owner: a faction key, or nil for any human Lizardmen owner.
local function remind_capital(capital, down, only_owner)
	if not capital or capital:is_null_interface() or capital:is_abandoned() then return end
	local owner = capital:owning_faction()
	if owner:is_null_interface() or not owner:is_human() or owner:culture() ~= CULTURE then return end
	if only_owner and owner:name() ~= only_owner then return end
	local province_key = capital:province_name()
	local turn = cm:model():turn_number()
	local throttle = province_key .. (down and "_down" or "_up")
	if reminded[throttle] == turn then return end
	local level = commandment_level(capital:faction_province())
	if not level or (down and level <= 1) or (not down and level >= 10) then return end
	reminded[throttle] = turn
	local text = down and MSG_DOWN or MSG
	local settlement = capital:settlement()
	cm:show_message_event_located(owner:name(), text .. "title", text .. "primary", text .. "secondary",
		settlement:logical_position_x(), settlement:logical_position_y(), true, MSG_INDEX)
	log("reminder (" .. (down and "drop" or "rise") .. "): " .. province_key .. " (" .. owner:name()
		.. "), active commandment level " .. level)
end

-- The web may have changed in the province of this region: check it and the provinces next to it.
local function web_may_change(region, down, only_owner)
	if not region or region:is_null_interface() then return end
	local province = region:province()
	remind_capital(province:capital_region(), down, only_owner)
	local adjacent = province:adjacent_provinces()
	for i = 0, adjacent:num_items() - 1 do
		remind_capital(adjacent:item_at(i):capital_region(), down, only_owner)
	end
end

local function web_may_rise(region)
	web_may_change(region, false, nil)
end

local function web_may_drop(region, only_owner)
	web_may_change(region, true, only_owner)
end

-- Globals, so Lizardmen_Hexoatl_MOD can call them (region key of the channelling army).
function lizardmen_geomancy_web_may_rise(region_key)
	local ok, err = pcall(function()
		web_may_rise(cm:get_region(region_key))
	end)
	if not ok then
		log("ERROR in web_may_rise: " .. tostring(err))
	end
end

function lizardmen_geomancy_web_may_drop(region_key)
	local ok, err = pcall(function()
		web_may_drop(cm:get_region(region_key), nil)
	end)
	if not ok then
		log("ERROR in web_may_drop: " .. tostring(err))
	end
end

local function set_bundle(region, bundle, want)
	local key = region:name()
	local has = region:has_effect_bundle(bundle)
	if want and not has then
		cm:apply_effect_bundle_to_region(bundle, key, 0)
		log(bundle .. " added to " .. key .. " (" .. region:owning_faction():name() .. ")")
		if bundle ~= RETIRED_BUNDLE then
			web_may_rise(region)
		end
	elseif has and not want then
		cm:remove_effect_bundle_from_region(bundle, key)
		log(bundle .. " removed from " .. key)
		if bundle ~= RETIRED_BUNDLE then
			web_may_drop(region, nil)
		end
	end
end

local function update_all()
	local neighbours = {}            -- capital region key -> { region = ..., want = bool }
	local order = {}                 -- the same keys in a fixed order (multiplayer-safe: no pairs())
	for _, key in ipairs(TEMPLE_CITIES) do
		local region = cm:get_region(key)
		if region and not region:is_null_interface() then
			local held = lizardmen_held(region)
			set_bundle(region, OWN_BUNDLE, held)
			set_bundle(region, RETIRED_BUNDLE, false)
			local adjacent = region:province():adjacent_provinces()
			for i = 0, adjacent:num_items() - 1 do
				local capital = adjacent:item_at(i):capital_region()
				if capital and not capital:is_null_interface() and capital:name() ~= key then
					local entry = neighbours[capital:name()]
					if not entry then
						entry = { region = capital, want = false }
						neighbours[capital:name()] = entry
						order[#order + 1] = capital:name()
					end
					entry.want = entry.want or (held and lizardmen_held(capital))
				end
			end
		end
	end
	for _, name in ipairs(order) do
		local entry = neighbours[name]
		set_bundle(entry.region, NEIGHBOUR_BUNDLE, entry.want)
		set_bundle(entry.region, RETIRED_BUNDLE, false)
	end
end

local function safe_update(where)
	local ok, err = pcall(update_all)
	if not ok then
		log("ERROR in " .. where .. ": " .. tostring(err))
	end
end

-- Any owner change can matter (a temple city or one of its neighbouring capitals).
core:add_listener("lizardmen_geomancy_temple_city_owner", "RegionFactionChangeEvent",
	true,
	function(context)
		safe_update("owner change")
		local key = context:region():name()
		lizardmen_geomancy_web_may_rise(key)
		-- The faction that lost the region: its provinces there and next to it may have dropped.
		local ok, err = pcall(function()
			local previous = context:previous_faction()
			if previous and not previous:is_null_interface() and previous:culture() == CULTURE then
				web_may_drop(cm:get_region(key), previous:name())
			end
		end)
		if not ok then
			log("ERROR in owner change (drop): " .. tostring(err))
		end
	end,
	true)

-- A Geomantic building demolished (read a moment later, outside the event).
core:add_listener("lizardmen_geomancy_reminder_demolished", "BuildingDemolished",
	function(context)
		local ok, result = pcall(function()
			local building = context:building()
			return building:faction():is_human() and building:faction():culture() == CULTURE
				and string.sub(building:name(), 1, 19) == "wh2_main_lzd_energy"
		end)
		return ok and result == true
	end,
	function(context)
		local ok, key = pcall(function() return context:garrison_residence():region():name() end)
		if not ok then
			log("ERROR in demolished: " .. tostring(key))
			return
		end
		cm:callback(function()
			lizardmen_geomancy_web_may_drop(key)
		end, 0.2)
	end,
	true)

-- A Geomantic building (Pylon / Spire / Locus, or a minor settlement's) completed.
core:add_listener("lizardmen_geomancy_reminder_building", "BuildingCompleted",
	function(context)
		local building = context:building()
		return building:faction():is_human() and building:faction():culture() == CULTURE
			and string.sub(building:chain(), 1, 19) == "wh2_main_lzd_energy"
	end,
	function(context)
		lizardmen_geomancy_web_may_rise(context:building():region():name())
	end,
	true)

core:add_listener("lizardmen_geomancy_temple_city_turn", "FactionTurnStart",
	function(context)
		return context:faction():culture() == CULTURE
	end,
	function()
		safe_update("turn start")
	end,
	true)

cm:add_first_tick_callback(function()
	safe_update("first tick")
end)

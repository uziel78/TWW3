-- =====================================================================================================
-- TEST SCRIPT (author, 2026-11-29). For testing only: delete this file when the author says
-- "remove TEST script". Nothing else depends on it.
--
-- New Immortal Empires campaign, Cult of Pleasure only:
--   1. The Ancient City of Quintex starts as a tier 5 settlement; every building that can reach tier 5
--      (needs a tier 5 settlement for its top level) is built there at its top level, and buildings
--      already in the city are raised to their top level.
--   2. The Cult starts with +100000 gold and +5000 slaves.
--   3. Every Cult character is raised to level 30: the starting characters a moment after the first
--      tick (same timing as the Cult of Excess veterans), recruits at the start of the next Cult turn
--      (turn 2 on: no character work during turn 1).
-- Results are written to druchii_cult_of_pleasure_log.txt in the game folder, prefixed "TEST:".
-- =====================================================================================================

local FACTION_KEY = "wh2_main_def_cult_of_pleasure"
local QUINTEX = "wh3_main_combi_region_ancient_city_of_quintex"
local GOLD, SLAVES, LEVEL = 100000, 5000, 30

local function log(msg)
	out("Druchii_Cult-of-Pleasure_MOD TEST: " .. msg)
	local ok, file = pcall(io.open, "druchii_cult_of_pleasure_log.txt", "a")
	if ok and file then
		file:write("[turn " .. tostring(cm:model():turn_number()) .. "] TEST: " .. msg .. "\n")
		file:close()
	end
end

-- Top level of each chain that can be in the city (chain key -> building level key).
local TOP = {
	wh2_main_def_settlement_major = "wh2_main_def_settlement_major_5",
	wh2_main_def_pleasure_cult = "wh2_main_def_pleasure_cult_5",
	druchii_cult_beasts = "druchii_cult_beasts_3",
	druchii_cult_coldones = "druchii_cult_coldones_2",
	druchii_cult_murder = "druchii_cult_murder_2",
	druchii_cult_defence_major = "druchii_cult_defence_major_3",
	druchii_cult_barracks = "druchii_cult_barracks_3",
	druchii_cult_allied_outpost = "druchii_cult_allied_outpost_3",
	wh2_main_def_sorcery = "wh2_main_def_sorcery_2",
	wh2_main_def_port = "wh2_main_def_port_3",
	wh2_main_special_quintex = "wh2_main_special_quintex_2",
	wh2_main_def_barracks = "wh2_main_def_barracks_3",
	wh2_main_def_beasts = "wh2_main_def_beasts_3",
	wh2_main_def_coldones = "wh2_main_def_coldones_2",
	wh2_main_def_murder = "wh2_main_def_murder_2",
	wh2_main_def_defence_major = "wh2_main_def_defence_major_3",
	wh2_main_def_worship = "wh2_main_def_worship_3",
	wh2_main_def_order = "wh2_main_def_order_3",
	wh2_main_def_slaves = "wh2_main_def_slaves_2",
	wh2_main_def_industry = "wh2_main_def_industry_3",
	wh2_main_def_farm = "wh2_main_def_farm_3",
}
-- The buildings whose top level needs a tier 5 settlement, put into empty slots (Cult versions of the
-- chains; one each, skipped if the chain is already in the city).
local TIER5 = {
	{ chain = "wh2_main_def_pleasure_cult", building = "wh2_main_def_pleasure_cult_5" },   -- House of Ecstasy line
	{ chain = "druchii_cult_beasts", building = "druchii_cult_beasts_3" },                 -- Preyton's Pen
	{ chain = "druchii_cult_coldones", building = "druchii_cult_coldones_2" },
	{ chain = "wh2_main_def_slaves", building = "wh2_main_def_slaves_2" },                 -- Slave Market (was the Executioner's Hall, 2026-11-29)
	{ chain = "druchii_cult_defence_major", building = "druchii_cult_defence_major_3" },
	{ chain = "wh2_main_def_sorcery", building = "wh2_main_def_sorcery_2" },               -- Sorceress' Abode
}
local PORT_TOP = "wh2_main_def_port_3"

local function slot_info(slot)
	local t = "?"
	pcall(function() t = slot:type() end)
	local b = slot:has_building() and slot:building():name() or "empty"
	return t, b
end

local function quintex_region()
	local region = cm:get_region(QUINTEX)
	if not region or region:is_null_interface() or region:owning_faction():name() ~= FACTION_KEY then
		log("Quintex not owned by the Cult, settlement unchanged")
		return nil
	end
	return region
end

-- Step 1: the settlement itself to tier 5 (its new slots open after this).
local function quintex_tier5()
	local region = quintex_region()
	if not region then
		return
	end
	local slots = region:slot_list()
	for i = 0, slots:num_items() - 1 do
		local slot = slots:item_at(i)
		local t, b = slot_info(slot)
		if t == "primary" or i == 0 then
			local chain = slot:has_building() and slot:building():chain() or "?"
			log("Quintex primary slot: " .. b .. " (chain " .. chain .. ")")
			local target = TOP[chain] or "wh2_main_def_settlement_major_5"
			local ok, err = pcall(function() cm:region_slot_instantly_upgrade_building(slot, target) end)
			local now = slot:has_building() and slot:building():name() or "nothing"
			log("Quintex primary -> " .. target .. ": " .. (ok and "ok" or ("FAILED " .. tostring(err))) .. ", now " .. now)
			return
		end
	end
end

-- Step 2: raise every building to its top level and fill the empty slots with the tier 5 buildings.
local function quintex_buildings()
	local region = quintex_region()
	if not region then
		return
	end
	local slots = region:slot_list()
	local present = {}
	for i = 0, slots:num_items() - 1 do
		local slot = slots:item_at(i)
		if slot:has_building() then
			present[slot:building():chain()] = true
		end
	end
	local queue = {}
	for _, entry in ipairs(TIER5) do
		if not present[entry.chain] then
			table.insert(queue, entry.building)
		end
	end
	for i = 0, slots:num_items() - 1 do
		local slot = slots:item_at(i)
		local t, b = slot_info(slot)
		local target
		if slot:has_building() then
			local top = TOP[slot:building():chain()]
			if top and top ~= b then
				target = top
			end
		elseif t == "port" then
			target = PORT_TOP
		elseif t ~= "primary" and #queue > 0 then
			target = table.remove(queue, 1)
		end
		if target then
			local ok, err = pcall(function() cm:region_slot_instantly_upgrade_building(slot, target) end)
			local now = slot:has_building() and slot:building():name() or "nothing"
			log("Quintex slot " .. i .. " (" .. t .. ", was " .. b .. ") -> " .. target .. ": "
				.. (ok and "ok" or ("FAILED " .. tostring(err))) .. ", now " .. now)
		else
			log("Quintex slot " .. i .. " (" .. t .. "): " .. b .. " kept")
		end
	end
	if #queue > 0 then
		log("no free slot for: " .. table.concat(queue, ", "))
	end
end

local function raise_characters(when)
	local faction = cm:get_faction(FACTION_KEY)
	if not faction or faction:is_null_interface() then
		return
	end
	local done = 0
	local characters = faction:character_list()
	for i = 0, characters:num_items() - 1 do
		local character = characters:item_at(i)
		local levels = LEVEL - character:rank()
		if levels > 0 then
			local ok, err = pcall(function() cm:add_agent_experience(cm:char_lookup_str(character), levels, true) end)
			if ok then
				done = done + 1
			else
				log("level for " .. character:character_subtype_key() .. " FAILED: " .. tostring(err))
			end
		end
	end
	if done > 0 or when == "first tick" then
		log(when .. ": " .. done .. " characters raised to level " .. LEVEL)
	end
end

cm:add_first_tick_callback_new(function()
	if cm:get_campaign_name() ~= "main_warhammer" then
		return
	end
	local ok, err = pcall(function()
		cm:treasury_mod(FACTION_KEY, GOLD)
		cm:faction_add_pooled_resource(FACTION_KEY, "def_slaves", "raiding", SLAVES)
		log("+" .. GOLD .. " gold, +" .. SLAVES .. " slaves")
	end)
	if not ok then
		log("ERROR (gold / slaves): " .. tostring(err))
	end
	ok, err = pcall(quintex_tier5)
	if not ok then
		log("ERROR (Quintex tier 5): " .. tostring(err))
	end
	-- After the Cult script's own first-tick building swap and the new slots of tier 5.
	cm:callback(function()
		local ok2, err2 = pcall(quintex_buildings)
		if not ok2 then
			log("ERROR (Quintex buildings): " .. tostring(err2))
		end
	end, 0.5)
	-- After the starting heroes are spawned (Cult script) and the Cult of Excess veterans step.
	cm:callback(function()
		local ok3, err3 = pcall(raise_characters, "first tick")
		if not ok3 then
			log("ERROR (levels): " .. tostring(err3))
		end
	end, 2)
end)

-- Recruits: raised at the start of each Cult turn from turn 2 (turn check first, before any character).
core:add_listener(
	"druchii_cult_TEST_levels",
	"FactionTurnStart",
	function(context) return cm:model():turn_number() >= 2 and context:faction():name() == FACTION_KEY end,
	function()
		local ok, err = pcall(raise_characters, "turn start")
		if not ok then
			log("ERROR (levels, turn start): " .. tostring(err))
		end
	end,
	true
)

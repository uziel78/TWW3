-- =====================================================================================================
-- TEST SCRIPT (author, 2026-11-29; v2 2026-11-30: any faction). For testing only: delete the TEST pack
-- when the author says "remove TEST script". Nothing else depends on it.
-- Source: _build_scripts/test_template.lua; build_test.py fills in the building table and writes it to
-- Druchii_Cult-TEST_MOD. KEEP IT UPDATED: when a feature is in progress, add what it needs to be tested
-- quickly (buildings in FILL, resources, characters) and note it under "Features in progress".
--
-- New campaign (any campaign), for the human faction being played (the first human in multiplayer):
--   1. Its test settlement starts at tier 5 (the top level of its main building): the Cult's Ancient
--      City of Quintex, otherwise the faction's capital. Every building there is raised to the top
--      level of its chain (chains that branch are left alone), and the empty slots are filled with the
--      faction's FILL list (only factions with a list: the Cult and the other Dark Elves; add a list
--      when another race is being worked on).
--   2. +100000 gold; Dark Elves also +5000 slaves.
--   3. Every character of the faction is raised to level 30: the starting ones a moment after the first
--      tick, recruits at the start of each of its turns from turn 2 (no character work during turn 1).
--   4. (2026-12-01) The faction has EVERY technology researched: on the first tick and again at the start of
--      each of its turns from turn 2 (CA's cm:instantly_research_all_technologies, as in its crisis scripts),
--      so techs added by a mod later, or a save from before, are covered too. For testing tech trees.
-- Results: druchii_TEST_log.txt in the game folder.
--
-- Features in progress (2026-11-30):
--   - Depraved Noble (Cult): the Halls of Ravaging (druchii_cult_barracks_3, unlock + capacity) is in the Cult's FILL
--     list, in the Slave Market's slot (Quintex has 7 slots and all are used).
--   - Slavemaster (vanilla version): the Slave Market (wh2_main_def_slaves_2) is in the other Dark Elves' FILL list.
--     The Cult version is confirmed, so the Cult's list no longer has it.
--   - Ghrond Cult of Pleasure Minor Cult (Cult): nothing needed here (placed by the Cult script).
-- =====================================================================================================

local GOLD, SLAVES, LEVEL = 100000, 5000, 30
local DEF_SUBCULTURE = "wh2_main_sc_def_dark_elves"
local CULT = "wh2_main_def_cult_of_pleasure"
local SETTLEMENT_OVERRIDE = { [CULT] = "wh3_main_combi_region_ancient_city_of_quintex" }

-- Buildings for empty slots, by faction (first) or subculture; skipped if the chain is already there.
local DEF_FILL = {
	"wh2_main_def_slaves_2",          -- Slave Market (Slavemaster)
	"wh2_main_def_murder_2",
	"wh2_main_def_sorcery_2",
	"wh2_main_def_beasts_3",
	"wh2_main_def_coldones_2",
	"wh2_main_def_worship_3",
	"wh2_main_def_barracks_3",
	"wh2_main_def_defence_major_3",
}
local FILL = {
	[CULT] = {                        -- the Cult's own chains (its script swaps the vanilla ones)
		"wh2_main_def_pleasure_cult_5",
		"druchii_cult_beasts_3",
		"druchii_cult_coldones_2",
		"druchii_cult_barracks_3",        -- Halls of Ravaging (Depraved Noble; replaced the Slave Market 2026-11-30)
		"druchii_cult_defence_major_3",
		"wh2_main_def_sorcery_2",
	},
	[DEF_SUBCULTURE] = DEF_FILL,
}

--@TOP@

local function log(msg)
	out("Druchii TEST: " .. msg)
	local ok, file = pcall(io.open, "druchii_TEST_log.txt", "a")
	if ok and file then
		file:write("[turn " .. tostring(cm:model():turn_number()) .. "] " .. msg .. "\n")
		file:close()
	end
end

local function test_faction()
	local humans = cm:get_human_factions()
	if not humans or not humans[1] then
		return nil
	end
	local faction = cm:get_faction(humans[1])
	if not faction or faction:is_null_interface() or faction:is_dead() then
		return nil
	end
	return faction
end

local function test_region(faction)
	local key = SETTLEMENT_OVERRIDE[faction:name()]
	if key then
		local region = cm:get_region(key)
		if region and not region:is_null_interface() and region:owning_faction():name() == faction:name() then
			return region
		end
	end
	if faction:has_home_region() then
		return faction:home_region()
	end
	log(faction:name() .. " has no capital, buildings unchanged")
	return nil
end

local function chain_of_building(key)
	for chain, top in pairs(TOP) do
		if top == key then
			return chain
		end
	end
	return key
end

local function upgrade(slot, target, label)
	local before = slot:has_building() and slot:building():name() or "empty"
	local ok, err = pcall(function() cm:region_slot_instantly_upgrade_building(slot, target) end)
	local now = slot:has_building() and slot:building():name() or "nothing"
	log(label .. " (was " .. before .. ") -> " .. target .. ": " .. (ok and "ok" or ("FAILED " .. tostring(err))) .. ", now " .. now)
end

-- Step 1: the main building to its top level (the new slots open after this).
local function settlement_top(faction)
	local region = test_region(faction)
	if not region then
		return
	end
	local slot = region:slot_list():item_at(0)
	if slot:has_building() then
		local top = TOP[slot:building():chain()]
		if top and top ~= slot:building():name() then
			upgrade(slot, top, region:name() .. " main building")
			return
		end
	end
	log(region:name() .. " main building kept: " .. (slot:has_building() and slot:building():name() or "empty"))
end

-- Step 2: every building to its top level, the faction's FILL list into the empty slots.
local function settlement_buildings(faction)
	local region = test_region(faction)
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
	for _, building in ipairs(FILL[faction:name()] or FILL[faction:subculture()] or {}) do
		if not present[chain_of_building(building)] then
			queue[#queue + 1] = building
		end
	end
	for i = 1, slots:num_items() - 1 do
		local slot = slots:item_at(i)
		local slot_type = "?"
		pcall(function() slot_type = slot:type() end)
		if slot:has_building() then
			local top = TOP[slot:building():chain()]
			if top and top ~= slot:building():name() then
				upgrade(slot, top, "slot " .. i)
			end
		elseif slot_type ~= "port" and slot_type ~= "primary" and #queue > 0 then
			upgrade(slot, table.remove(queue, 1), "slot " .. i)
		end
	end
	if #queue > 0 then
		log("no free slot for: " .. table.concat(queue, ", "))
	end
end

local function raise_characters(faction, when)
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

-- Step 4: every technology researched (tech tree testing).
local function research_all(key, when)
	cm:instantly_research_all_technologies(key)
	log(when .. ": all technologies researched for " .. key)
end

local function step(name, fn, ...)
	local ok, err = pcall(fn, ...)
	if not ok then
		log("ERROR (" .. name .. "): " .. tostring(err))
	end
end

cm:add_first_tick_callback_new(function()
	local faction = test_faction()
	if not faction then
		log("no human faction found, nothing done")
		return
	end
	local key = faction:name()
	log("test faction " .. key)
	step("gold / slaves", function()
		cm:treasury_mod(key, GOLD)
		if faction:subculture() == DEF_SUBCULTURE then
			cm:faction_add_pooled_resource(key, "def_slaves", "raiding", SLAVES)
			log("+" .. GOLD .. " gold, +" .. SLAVES .. " slaves")
		else
			log("+" .. GOLD .. " gold")
		end
	end)
	step("all technologies", research_all, key, "first tick")
	step("settlement tier", settlement_top, faction)
	-- After the faction scripts' own first-tick building work and the new slots of the top tier.
	cm:callback(function() step("buildings", settlement_buildings, cm:get_faction(key)) end, 0.5)
	-- After the starting characters scripts spawn (the Cult's heroes, the Cult of Excess veterans).
	cm:callback(function() step("levels", raise_characters, cm:get_faction(key), "first tick") end, 2)
end)

-- Recruits: raised at the start of each of the test faction's turns from turn 2 (turn check first).
core:add_listener(
	"druchii_TEST_levels",
	"FactionTurnStart",
	function(context) return cm:model():turn_number() >= 2 and context:faction():is_human() end,
	function(context)
		step("all technologies, turn start", research_all, context:faction():name(), "turn start")
		step("levels, turn start", raise_characters, context:faction(), "turn start")
	end,
	true
)

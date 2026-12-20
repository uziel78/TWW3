-- LIZARDMEN_TEST_MOD (v4, 2026-12-20, author). TEST ONLY: never ship this pack.
--
-- v2 answered (2026-12-20): bundle web strength ADDS to the buildings (8 seen). v3 tests Lizardmen_Geomancy_MOD
-- (web levels 6..10, temple-city bonus) and gives the author a comfortable start to look around.
--
-- Only acts when Hexoatl (Mazdamundi) is played by a human, in a NEW Immortal Empires campaign:
--   First tick: +100,000 gold; every settlement of Hexoatl's own province is given to Hexoatl; the province capitals
--     nearest to Hexoatl are given to Hexoatl too (a node is held down by its strongest neighbour, so the web can only
--     go past 5 with strong neighbours); Hexoatl and those capitals get main building level 5 and a Geomantic Locus
--     (5); every Hexoatl character is raised to rank 3; Mazdamundi gets his legendary items (Cobra Mace, Sunburst
--     Standard of Hexoatl).
--   v4 (author 2026-12-20): every Slaanesh army standing in Hexoatl's province is removed first; all technologies
--     are researched; EVERY Hexoatl settlement gets its main building at the top level (5 / minor 3), every building
--     already there is raised to the top of its chain, and the empty slots are filled with top-level buildings, the
--     defence building (Energy Dome / Saurus Garrison) always first. Buildings the game refuses (wrong settlement
--     type, one-per-province, slot locked) are skipped and logged.
--   v5 (2026-12-20, after test 6 read 5 / 7 / 9 / 9 = Locus 5 + the faction test bundle: every neighbour was as strong
--     as Hexoatl, so the neighbour cap hid the temple-city and Channelling +1s). Hexoatl now gets a Geomantic PYLON (3)
--     and each neighbour capital gets a Locus (5) plus the region bundle "TEST: Geomantic Web +3 (this province)", so
--     the neighbours stay above Hexoatl. One change per turn; read Hexoatl's web strength at each turn start:
--       turn 1: 4  = Pylon 3 + temple city +1 (own province)            [3 = the own-province +1 does not work]
--       turn 2: 5  = + Slann Channelling +1 (channel with Mazdamundi IN Hexoatl's province from turn 1 on)
--       turn 3: 5  = no change (v6: the turn-3 step is gone, see below)
--       turn 4: 9  = + "TEST: Geomantic Web +4" on every Hexoatl province
--     Author's test 7 (v5) read 4 / 5 / 5 / 9: own +1 and Channelling +1 CONFIRMED; the "neighbouring provinces"
--     bundle put on Skeggi on turn 3 did not reach Hexoatl (that scope doesn't feed the web).
--   v6 (2026-12-20): Lizardmen_Geomancy_MOD v3 now puts its own-province +1 ("Temple-City of the Old Ones:
--     Neighbouring Province") on the capitals of the provinces bordering a temple city: check it on Skeggi's settlement
--     from turn 1 (the log lists it per capital).
--   v7 (2026-12-20): can a script SEE the active commandment? At every Hexoatl turn start AND turn end the log lists,
--     per province, which commandment bundle (CA's levels 1..5, ours 6..10) the province has, read with
--     faction_province:has_effect_bundle. "none seen" with a commandment active = scripts can't see it (no reminder
--     popup possible that way). A bundle seen = it tells whether the level really stays fixed after the web grows
--     (compare with the strength you read), and a reminder popup can be built on it.
--     The neighbours read 8 (5 + 3) from turn 1 if the region bundle works; if they read 5, Hexoatl is capped at 5.
--   v8 (author 2026-12-20): start at web 8 so the level 6+ effects show from turn 1. "TEST: Geomantic Web +4" now
--     goes on every Hexoatl province during setup (was turn 4): Hexoatl = Pylon 3 + temple city +1 + 4 = 8; the
--     neighbours (Locus 5 + 3 + 4 + temple neighbour +1) stay above it. Then Channelling: 8 -> 9 next turn, off -> 8.
--     Question: does the ACTIVE commandment follow (8 -> 9 -> 8 in the commandment log lines) without re-issuing it?
--   v9 (author 2026-12-20): Rite of Tepok on turn 1. The Scrying Pool is now second in the capitals' build list
--     (after the defence building), and once the buildings are up the Hexoatl script's lock check is called at once
--     (global lizardmen_hexoatl_check_tepok_lock), so the rite is unlocked on turn 1 (no cooldown, 100,000 gold).
--     The log lists the Skaven-held regions of Lustria and the Southlands for comparison with the rite's markers;
--     the Hexoatl log (lizardmen_hexoatl_log.txt) shows what the rite revealed.
-- Everything is written to lizardmen_test_log.txt in the game folder.

local FACTION_KEY = "wh2_main_lzd_hexoatl"
local HOME_REGION = "wh3_main_combi_region_hexoatl"
local WEB_4 = "lizardmen_test_web_strength_4"
local TEMPLE_BUNDLE = "lizardmen_geomancy_temple_city"
local GOLD = 100000
local RANK = 3
local LEGENDARY_ITEMS = {
	"wh2_main_anc_weapon_cobra_mace_of_mazdamundi",
	"wh2_main_anc_magic_standard_sunburst_standard_of_hexoatl",
}
local SLANN_BUNDLE = "lizardmen_hexoatl_slann_channelling"
local ENERGY_PREFIX = "wh2_main_lzd_energy"
local NEIGHBOURS = 3
local SETUP_DONE = "lizardmen_test_v9_setup_done"
local NEIGHBOUR_KEYS = "lizardmen_test_v5_neighbours"
local REGION_WEB_3 = "lizardmen_test_web_region_3"
local NEIGHBOUR_BUNDLE = "lizardmen_geomancy_temple_city_neighbour"
local PYLON = "wh2_main_lzd_energy_3"
local LOG_FILE = "lizardmen_test_log.txt"
local SLAANESH = "wh3_main_sla_slaanesh"

-- Empty slots are filled from these lists, in this order, skipping a chain the settlement already has.
local FILL_MAJOR = {
	"wh2_main_lzd_defence_major_3", "wh2_main_lzd_scrying_1", "wh2_main_lzd_energy_5", "wh2_main_lzd_order_5",
	"wh2_main_lzd_worship_sotek_4",
	"wh2_main_lzd_saurus_3", "wh2_main_lzd_beasts_4", "wh2_main_lzd_skinks_3", "wh2_main_lzd_slann_1",
	"wh2_main_lzd_worship_oldones_3", "wh2_main_lzd_farm_3", "wh2_main_lzd_industry_3", "wh2_main_lzd_smith_1",
	"wh2_dlc12_lzd_terradons_2", "wh2_main_lzd_coldones_1", "wh2_main_lzd_port_3",
}
local FILL_MINOR = {
	"wh2_main_lzd_defence_minor_2", "wh2_main_lzd_energy_2", "wh2_main_lzd_farm_3", "wh2_main_lzd_industry_3",
	"wh2_main_lzd_worship_oldones_3", "wh2_main_lzd_skinks_3", "wh2_main_lzd_saurus_3", "wh2_main_lzd_coldones_1",
	"wh2_main_lzd_port_3",
}

local CHAIN_TOP = {   -- generated from the game data 2026-12-20: building level -> top level of its chain
	wh2_main_lzd_beasts_1 = "wh2_main_lzd_beasts_4",
	wh2_main_lzd_beasts_2 = "wh2_main_lzd_beasts_4",
	wh2_main_lzd_beasts_3 = "wh2_main_lzd_beasts_4",
	wh2_main_lzd_coldones_0 = "wh2_main_lzd_coldones_1",
	wh2_main_lzd_defence_major_1 = "wh2_main_lzd_defence_major_3",
	wh2_main_lzd_defence_major_2 = "wh2_main_lzd_defence_major_3",
	wh2_main_lzd_defence_minor_1 = "wh2_main_lzd_defence_minor_2",
	wh2_main_lzd_energy_3 = "wh2_main_lzd_energy_5",
	wh2_main_lzd_energy_4 = "wh2_main_lzd_energy_5",
	wh2_main_lzd_energy_1 = "wh2_main_lzd_energy_2",
	wh2_main_lzd_farm_1 = "wh2_main_lzd_farm_3",
	wh2_main_lzd_farm_2 = "wh2_main_lzd_farm_3",
	wh2_main_lzd_industry_1 = "wh2_main_lzd_industry_3",
	wh2_main_lzd_industry_2 = "wh2_main_lzd_industry_3",
	wh2_main_lzd_order_1 = "wh2_main_lzd_order_5",
	wh2_main_lzd_order_2 = "wh2_main_lzd_order_5",
	wh2_main_lzd_order_3 = "wh2_main_lzd_order_5",
	wh2_main_lzd_order_4 = "wh2_main_lzd_order_5",
	wh2_main_lzd_port_ruin = "wh2_main_lzd_port_3",
	wh2_main_lzd_port_1 = "wh2_main_lzd_port_3",
	wh2_main_lzd_port_2 = "wh2_main_lzd_port_3",
	wh2_main_lzd_resource_animals_1 = "wh2_main_lzd_resource_animals_3",
	wh2_main_lzd_resource_animals_2 = "wh2_main_lzd_resource_animals_3",
	wh2_main_lzd_resource_dyes_1 = "wh2_main_lzd_resource_dyes_3",
	wh2_main_lzd_resource_dyes_2 = "wh2_main_lzd_resource_dyes_3",
	wh2_main_lzd_resource_furs_1 = "wh2_main_lzd_resource_furs_3",
	wh2_main_lzd_resource_furs_2 = "wh2_main_lzd_resource_furs_3",
	wh2_main_lzd_resource_gems_1 = "wh2_main_lzd_resource_gems_3",
	wh2_main_lzd_resource_gems_2 = "wh2_main_lzd_resource_gems_3",
	wh2_main_lzd_resource_gold_1 = "wh2_main_lzd_resource_gold_3",
	wh2_main_lzd_resource_gold_2 = "wh2_main_lzd_resource_gold_3",
	wh2_main_lzd_resource_iron_1 = "wh2_main_lzd_resource_iron_3",
	wh2_main_lzd_resource_iron_2 = "wh2_main_lzd_resource_iron_3",
	wh2_main_lzd_resource_marble_1 = "wh2_main_lzd_resource_marble_3",
	wh2_main_lzd_resource_marble_2 = "wh2_main_lzd_resource_marble_3",
	wh2_main_lzd_resource_medicine_1 = "wh2_main_lzd_resource_medicine_3",
	wh2_main_lzd_resource_medicine_2 = "wh2_main_lzd_resource_medicine_3",
	wh2_main_lzd_resource_obsidian_1 = "wh2_main_lzd_resource_obsidian_3",
	wh2_main_lzd_resource_obsidian_2 = "wh2_main_lzd_resource_obsidian_3",
	wh2_main_lzd_resource_pasture_1 = "wh2_main_lzd_resource_pasture_3",
	wh2_main_lzd_resource_pasture_2 = "wh2_main_lzd_resource_pasture_3",
	wh2_main_lzd_resource_pottery_1 = "wh2_main_lzd_resource_pottery_3",
	wh2_main_lzd_resource_pottery_2 = "wh2_main_lzd_resource_pottery_3",
	wh2_main_lzd_resource_salt_1 = "wh2_main_lzd_resource_salt_3",
	wh2_main_lzd_resource_salt_2 = "wh2_main_lzd_resource_salt_3",
	wh2_main_lzd_resource_spices_1 = "wh2_main_lzd_resource_spices_3",
	wh2_main_lzd_resource_spices_2 = "wh2_main_lzd_resource_spices_3",
	wh2_main_lzd_resource_wine_1 = "wh2_main_lzd_resource_wine_3",
	wh2_main_lzd_resource_wine_2 = "wh2_main_lzd_resource_wine_3",
	wh2_main_lzd_resource_wood_1 = "wh2_main_lzd_resource_wood_3",
	wh2_main_lzd_resource_wood_2 = "wh2_main_lzd_resource_wood_3",
	wh2_main_lzd_saurus_1 = "wh2_main_lzd_saurus_3",
	wh2_main_lzd_saurus_2 = "wh2_main_lzd_saurus_3",
	wh2_main_lzd_skinks_1 = "wh2_main_lzd_skinks_3",
	wh2_main_lzd_skinks_2 = "wh2_main_lzd_skinks_3",
	wh2_main_lzd_terradons_1 = "wh2_dlc12_lzd_terradons_2",
	wh2_main_lzd_terradons_1_tiktakto = "wh2_main_lzd_terradons_2_tiktakto",
	wh2_main_lzd_worship_oldones_1 = "wh2_main_lzd_worship_oldones_3",
	wh2_main_lzd_worship_oldones_2 = "wh2_main_lzd_worship_oldones_3",
	wh2_main_lzd_worship_sotek_1 = "wh2_main_lzd_worship_sotek_4",
	wh2_main_lzd_worship_sotek_2 = "wh2_main_lzd_worship_sotek_4",
	wh2_main_lzd_worship_sotek_3 = "wh2_main_lzd_worship_sotek_4",
	wh3_main_lzd_resource_ivory_1 = "wh3_main_lzd_resource_ivory_3",
	wh3_main_lzd_resource_ivory_2 = "wh3_main_lzd_resource_ivory_3",
}

local function log(msg)
	local ok, file = pcall(io.open, LOG_FILE, "a")
	if ok and file then
		local turn_ok, turn = pcall(function() return cm:model():turn_number() end)
		file:write("[turn " .. tostring(turn_ok and turn or "?") .. "] " .. tostring(msg) .. "\n")
		file:close()
	end
	pcall(out, "LIZARDMEN_TEST: " .. tostring(msg))
end

local function hexoatl_if_human()
	local faction = cm:get_faction(FACTION_KEY)
	if not faction or faction:is_null_interface() or faction:is_dead() or not faction:is_human() then
		return nil
	end
	return faction
end

-- Plain prefix test without string.find (docs/ENGINE_LESSONS.md: never use find's plain argument).
local function starts_with(text, prefix)
	return string.sub(text, 1, string.len(prefix)) == prefix
end

-- The Geomantic building in a region, or "none".
local function energy_building(region)
	local slots = region:slot_list()
	for i = 0, slots:num_items() - 1 do
		local slot = slots:item_at(i)
		if slot:has_building() and starts_with(slot:building():name(), ENERGY_PREFIX) then
			return slot:building():name()
		end
	end
	return "none"
end

local function province_capitals(faction)
	local list = {}
	local regions = faction:region_list()
	for i = 0, regions:num_items() - 1 do
		local region = regions:item_at(i)
		if region:is_province_capital() then
			list[#list + 1] = region
		end
	end
	return list
end

-- The province capitals nearest to Hexoatl (other provinces), nearest first.
local function nearest_capitals(home, count)
	local hx, hy = home:settlement():logical_position_x(), home:settlement():logical_position_y()
	local found = {}
	local regions = cm:model():world():region_manager():region_list()
	for i = 0, regions:num_items() - 1 do
		local region = regions:item_at(i)
		if region:is_province_capital() and region:province_name() ~= home:province_name() then
			local s = region:settlement()
			local dx, dy = s:logical_position_x() - hx, s:logical_position_y() - hy
			found[#found + 1] = { region = region, d = dx * dx + dy * dy }
		end
	end
	table.sort(found, function(a, b) return a.d < b.d end)
	local list = {}
	for i = 1, math.min(count, #found) do
		list[i] = found[i].region
	end
	return list
end

-- Chain of a building key: the key without its trailing level number.
local function chain_of(key)
	return (string.gsub(key, "_%d+$", ""))
end

local function region_chains(region)
	local chains = {}
	local slots = region:slot_list()
	for i = 0, slots:num_items() - 1 do
		local slot = slots:item_at(i)
		if slot:has_building() then
			chains[chain_of(slot:building():name())] = true
		end
	end
	return chains
end

local function empty_slots(region)
	local count = 0
	local slots = region:slot_list()
	for i = 0, slots:num_items() - 1 do
		if not slots:item_at(i):has_building() then
			count = count + 1
		end
	end
	return count
end

-- Raise what is there to the top of its chain, then fill the empty slots (defence first).
local function max_out(region_key)
	local region = cm:get_region(region_key)
	local slots = region:slot_list()
	for i = 0, slots:num_items() - 1 do
		local slot = slots:item_at(i)
		if slot:has_building() then
			local current = slot:building():name()
			local top = CHAIN_TOP[current]
			if region_key == HOME_REGION and starts_with(current, ENERGY_PREFIX) then
				top = PYLON
			end
			if top then
				cm:instantly_upgrade_building_in_region(slot, top)
				log("    upgraded " .. current .. " -> " .. top)
			end
		end
	end
	local list = region:is_province_capital() and FILL_MAJOR or FILL_MINOR
	for _, key in ipairs(list) do
		if region_key == HOME_REGION and key == "wh2_main_lzd_energy_5" then
			key = PYLON                                   -- v5: Hexoatl stays below its neighbours
		end
		region = cm:get_region(region_key)
		local free = empty_slots(region)
		if free == 0 then
			break
		end
		if not region_chains(region)[chain_of(key)] then
			cm:add_building_to_settlement(region_key, key)
			local now = empty_slots(cm:get_region(region_key))
			log("    " .. key .. (now < free and " built" or " refused (skipped)"))
		end
	end
	log("  " .. region_key .. ": done, empty slots left " .. empty_slots(cm:get_region(region_key)))
end

local function set_main_levels(faction)
	local regions = faction:region_list()
	for i = 0, regions:num_items() - 1 do
		local region = regions:item_at(i)
		local level = region:is_province_capital() and 5 or 3
		cm:instantly_set_settlement_primary_slot_level(region:settlement(), level)
		log("  " .. region:name() .. ": main building level " .. level)
	end
end

local function max_out_all(faction)
	local keys = {}
	local regions = faction:region_list()
	for i = 0, regions:num_items() - 1 do
		keys[#keys + 1] = regions:item_at(i):name()
	end
	for _, key in ipairs(keys) do
		local ok, err = pcall(max_out, key)
		if not ok then
			log("ERROR in buildings of " .. key .. ": " .. tostring(err))
		end
	end
end

-- Every Slaanesh army whose general stands in Hexoatl's province is destroyed (author: the "Carnality" armies).
local function remove_slaanesh_armies(home)
	local factions = cm:model():world():faction_list()
	for i = 0, factions:num_items() - 1 do
		local faction = factions:item_at(i)
		if faction:culture() == SLAANESH then
			local forces = faction:military_force_list()
			for j = 0, forces:num_items() - 1 do
				local mf = forces:item_at(j)
				if mf:has_general() and not mf:is_armed_citizenry() then
					local general = mf:general_character()
					local region = general:region()
					if region and not region:is_null_interface() and region:province_name() == home:province_name() then
						log("  removed Slaanesh army of " .. faction:name() .. " (general " .. general:character_subtype_key()
							.. ") in " .. region:name())
						cm:kill_character(cm:char_lookup_str(general), true)
					end
				end
			end
		end
	end
end

local ALIGNMENTS = { "crafting", "monuments", "order", "war" }

-- Which commandment bundle each Hexoatl province carries, as far as the script can see.
local function log_commandments(faction, when)
	local provinces = faction:provinces()
	for i = 0, provinces:num_items() - 1 do
		local fp = provinces:item_at(i)
		local name = fp:regions():item_at(0):province_name()
		local seen = {}
		for _, a in ipairs(ALIGNMENTS) do
			for level = 1, 10 do
				local key = level <= 5 and ("wh2_main_edict_lzd_alignment_of_" .. a .. "_" .. level)
					or ("lizardmen_geomancy_alignment_of_" .. a .. "_" .. level)
				if fp:has_effect_bundle(key) then
					seen[#seen + 1] = key
				end
			end
		end
		log("  commandment (" .. when .. ") " .. name .. ": "
			.. (#seen > 0 and table.concat(seen, ", ") or "none seen"))
	end
end

local function log_state(faction)
	log("TEST +4 on Hexoatl: " .. tostring(faction:has_effect_bundle(WEB_4)) .. "; temple-city bundles on Hexoatl: own "
		.. tostring(cm:get_region(HOME_REGION):has_effect_bundle(TEMPLE_BUNDLE)))
	for _, region in ipairs(province_capitals(faction)) do
		log("  capital " .. region:name() .. " (province " .. region:province_name() .. "): main building level "
			.. tostring(region:settlement():primary_slot():building():building_level()) .. ", geomantic building "
			.. energy_building(region) .. ", TEST +3 " .. tostring(region:has_effect_bundle(REGION_WEB_3))
			.. ", temple neighbour bundle " .. tostring(region:has_effect_bundle(NEIGHBOUR_BUNDLE)))
	end
	local leader = faction:faction_leader()
	if not leader:is_null_interface() and leader:has_military_force() then
		local mf = leader:military_force()
		local region = leader:region()
		log("  Mazdamundi: stance " .. tostring(mf:active_stance()) .. ", Slann bundle "
			.. tostring(mf:has_effect_bundle(SLANN_BUNDLE)) .. ", in region "
			.. ((region and not region:is_null_interface()) and (region:name() .. " (province " .. region:province_name() .. ")") or "none (at sea?)"))
	end
end

local function own_province(home)
	local list = {}
	local regions = cm:model():world():region_manager():region_list()
	for i = 0, regions:num_items() - 1 do
		local region = regions:item_at(i)
		if region:province_name() == home:province_name() and region:name() ~= home:name() then
			list[#list + 1] = region
		end
	end
	return list
end

local function raise_characters(faction)
	local list = faction:character_list()
	for i = 0, list:num_items() - 1 do
		local character = list:item_at(i)
		local missing = RANK - character:rank()
		if missing > 0 then
			cm:add_agent_experience(cm:char_lookup_str(character), missing, true)
			log("  " .. character:character_subtype_key() .. " (cqi " .. character:command_queue_index() .. ") rank "
				.. character:rank() .. " -> " .. RANK)
		end
	end
end

local function give_items(faction)
	local leader = faction:faction_leader()
	if leader:is_null_interface() then
		log("  no faction leader, items not given")
		return
	end
	for _, key in ipairs(LEGENDARY_ITEMS) do
		cm:force_add_ancillary(leader, key, true, false)
		log("  " .. key .. " given to " .. leader:character_subtype_key())
	end
end

-- First tick: Slaanesh armies out, technologies, gold, Hexoatl's whole province, strong neighbours, every
-- settlement maxed out, rank 3, legendary items.
-- Skaven-held regions in Lustria and the Southlands (the Rite of Tepok's area), with their climate.
local function log_skaven_regions()
	local regions = cm:model():world():region_manager():region_list()
	log("  Skaven-held regions in Lustria / the Southlands:")
	local n = 0
	for i = 0, regions:num_items() - 1 do
		local region = regions:item_at(i)
		if (region:is_contained_in_region_group("cai_region_hint_area_lustria")
				or region:is_contained_in_region_group("cai_region_hint_area_southlands"))
			and not region:is_abandoned() and region:owning_faction():culture() == "wh2_main_skv_skaven" then
			n = n + 1
			log("    " .. region:name() .. " (" .. region:owning_faction():name() .. ", "
				.. region:settlement():get_climate() .. ")")
		end
	end
	log("    " .. n .. " found")
end

-- New campaign only.
cm:add_first_tick_callback(function()
	local ok, err = pcall(function()
		local faction = hexoatl_if_human()
		if not faction then
			return
		end
		if cm:get_saved_value(SETUP_DONE) then
			log_state(faction)
			return
		end
		cm:set_saved_value(SETUP_DONE, true)
		log("=== TEST v9 setup ===")
		cm:treasury_mod(FACTION_KEY, GOLD)
		log("  +" .. GOLD .. " gold")
		local home = cm:get_region(HOME_REGION)
		remove_slaanesh_armies(home)
		cm:instantly_research_all_technologies(FACTION_KEY)
		log("  all technologies researched")
		cm:apply_effect_bundle(WEB_4, FACTION_KEY, 0)
		log("  " .. WEB_4 .. " (+4 web strength on every Hexoatl province)")
		for _, region in ipairs(own_province(home)) do
			if region:is_abandoned() or region:owning_faction():name() ~= FACTION_KEY then
				log("  transfer " .. region:name() .. " (own province) to Hexoatl")
				cm:transfer_region_to_faction(region:name(), FACTION_KEY)
			end
		end
		local keys = {}
		for _, region in ipairs(nearest_capitals(home, NEIGHBOURS)) do
			keys[#keys + 1] = region:name()
			log("  transfer " .. region:name() .. " (province " .. region:province_name() .. ", owner "
				.. region:owning_faction():name() .. ") to Hexoatl")
			cm:transfer_region_to_faction(region:name(), FACTION_KEY)
		end
		cm:set_saved_value(NEIGHBOUR_KEYS, table.concat(keys, ","))
		-- Buildings, ranks and items a moment later, once the transfers are through.
		cm:callback(function()
			local ok2, err2 = pcall(function()
				local f = cm:get_faction(FACTION_KEY)
				set_main_levels(f)
				raise_characters(f)
				give_items(f)
			end)
			if not ok2 then
				log("ERROR in setup (main buildings / ranks / items): " .. tostring(err2))
			end
			-- The other buildings once the main buildings have opened their slots.
			cm:callback(function()
				local ok3, err3 = pcall(function()
					local f = cm:get_faction(FACTION_KEY)
					log("  buildings:")
					max_out_all(f)
					if lizardmen_hexoatl_check_tepok_lock then
						lizardmen_hexoatl_check_tepok_lock()
						log("  Rite of Tepok lock checked (Scrying Pool built: see the Hexoatl log)")
					else
						log("  Hexoatl mod not loaded: Rite of Tepok not checked")
					end
					log_skaven_regions()
					for _, key in ipairs(keys) do
						cm:apply_effect_bundle_to_region(REGION_WEB_3, key, 0)
						log("  " .. REGION_WEB_3 .. " on " .. key)
					end
					log_state(f)
				end)
				if not ok3 then
					log("ERROR in setup (buildings): " .. tostring(err3))
				end
			end, 0.5)
		end, 0.5)
	end)
	if not ok then
		log("ERROR in setup: " .. tostring(err))
	end
end)

-- Commandments at turn end too (after any re-issue during the turn).
core:add_listener(
	"lizardmen_test_commandments_turn_end",
	"FactionTurnEnd",
	function(context)
		return context:faction():name() == FACTION_KEY and context:faction():is_human()
	end,
	function(context)
		local ok, err = pcall(log_commandments, context:faction(), "turn end")
		if not ok then
			log("ERROR in commandment log: " .. tostring(err))
		end
	end,
	true
)

-- v8: +4 from setup; re-applied here if ever missing.
core:add_listener(
	"lizardmen_test_web_strength",
	"FactionTurnStart",
	function(context)
		return context:faction():name() == FACTION_KEY and context:faction():is_human()
	end,
	function(context)
		local ok, err = pcall(function()
			local faction = context:faction()
			if not faction:has_effect_bundle(WEB_4) then
				cm:apply_effect_bundle(WEB_4, FACTION_KEY, 0)
				log("=== applied " .. WEB_4 .. " (+4 web strength) ===")
			end
			log_state(faction)
			log_commandments(faction, "turn start")
		end)
		if not ok then
			log("ERROR at turn start: " .. tostring(err))
		end
	end,
	true
)

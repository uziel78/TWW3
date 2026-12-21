-- Lizardmen_Hexoatl_MOD: Slann Channelling (author 2026-12-20)
--
-- A Hexoatl army led by a Slann Mage-Priest or Mazdamundi that is in the Channelling stance gets the force bundle
-- lizardmen_hexoatl_slann_channelling (built by build_lizardmen_hexoatl.py): extra Winds of Magic reserve, corruption
-- reduction and Geomantic Web strength in its province. The game's data can't check who leads an army, so this
-- script adds the bundle to qualifying armies and removes it from armies that no longer qualify:
--   - whenever a Hexoatl army changes stance (read a moment later, once the new stance is set);
--   - at the start of each Hexoatl turn and on load (catches new generals, merged or disbanded armies).
-- Works for the AI as well as a human player (no popups).
-- v4 (author 2026-12-21): an army led by Mazdamundi himself gets lizardmen_hexoatl_slann_channelling_mazdamundi
-- instead (Geomantic Web +2, otherwise the same); other Slann keep +1. A force never holds both bundles, and a
-- Mazdamundi army in an older save is moved to his bundle at the next Hexoatl turn start or on load.
--
-- Starting army (author 2026-12-20): Mazdamundi's Bastiladon (Revivification Crystal) and Kroxigor are replaced by
-- one Feral Carnosaur, on the first tick of a new Immortal Empires campaign (startpos files are not edited; a saved
-- game is never touched). Keep the frontend preview list (script/frontend/mod/lizardmen_hexoatl_frontend.lua) in sync.

local FACTION_KEY = "wh2_main_lzd_hexoatl"
local BUNDLE = "lizardmen_hexoatl_slann_channelling"
local BUNDLE_MAZDA = "lizardmen_hexoatl_slann_channelling_mazdamundi"   -- v4: Web +2 for Mazdamundi himself
local MAZDAMUNDI = "wh2_main_lzd_lord_mazdamundi"
local CHANNELLING = "MILITARY_FORCE_ACTIVE_STANCE_TYPE_CHANNELING"
local DEBUG_LOG = false                  -- Workshop release 2026-12-21 (true for local tests)

local SLANN = {
	wh2_main_lzd_lord_mazdamundi = true,
	wh2_main_lzd_slann_mage_priest = true,
	wh2_main_lzd_slann_mage_priest_horde = true,
}
for _, lore in ipairs({ "beasts", "death", "fire", "heavens", "high", "life", "metal", "shadows" }) do
	SLANN["wh2_dlc13_lzd_slann_mage_priest_" .. lore] = true
	SLANN["wh2_dlc13_lzd_slann_mage_priest_" .. lore .. "_horde"] = true
end

local function log(msg)
	if not DEBUG_LOG then return end
	local f = io.open("lizardmen_hexoatl_log.txt", "a")
	if f then
		f:write("[turn " .. tostring(cm:model():turn_number()) .. "] " .. msg .. "\n")
		f:close()
	end
end

local function qualifies(mf)
	if mf:is_null_interface() or mf:is_armed_citizenry() or not mf:has_general() then
		return false
	end
	return SLANN[mf:general_character():character_subtype_key()] == true and mf:active_stance() == CHANNELLING
end

-- The Channelling bundle this force should have: Mazdamundi's own, the Slann one, or nil.
local function wanted_bundle(mf)
	if not qualifies(mf) then return nil end
	if mf:general_character():character_subtype_key() == MAZDAMUNDI then return BUNDLE_MAZDA end
	return BUNDLE
end

local function update_force(mf)
	if not mf or mf:is_null_interface() then return end
	local want = wanted_bundle(mf)
	local cqi = mf:command_queue_index()
	local removed = false
	-- Fixed order (BUNDLE, then BUNDLE_MAZDA): drop whichever bundle the force should not hold.
	for _, key in ipairs({ BUNDLE, BUNDLE_MAZDA }) do
		if key ~= want and mf:has_effect_bundle(key) then
			cm:remove_effect_bundle_from_force(key, cqi)
			log(key .. " removed from force " .. cqi)
			removed = true
		end
	end
	if want and not mf:has_effect_bundle(want) then
		cm:apply_effect_bundle_to_force(want, cqi, 0)
		log(want .. " added to force " .. cqi .. " (" .. mf:general_character():character_subtype_key() .. ")")
		-- Lizardmen_Geomancy_MOD's commandment reminder, if that mod is loaded (its web bonus may lift the commandment).
		if lizardmen_geomancy_web_may_rise then
			local region = mf:general_character():region()
			if region and not region:is_null_interface() then
				lizardmen_geomancy_web_may_rise(region:name())
			end
		end
	elseif removed and not want then
		-- Lizardmen_Geomancy_MOD's reminder for a possible drop (author 2026-12-21), if that mod is loaded.
		if lizardmen_geomancy_web_may_drop and mf:has_general() then
			local region = mf:general_character():region()
			if region and not region:is_null_interface() then
				lizardmen_geomancy_web_may_drop(region:name())
			end
		end
	end
end

local function update_faction()
	local faction = cm:get_faction(FACTION_KEY)
	if not faction or faction:is_null_interface() or faction:is_dead() then return end
	local list = faction:military_force_list()
	for i = 0, list:num_items() - 1 do
		update_force(list:item_at(i))
	end
end

local function safe(where, fn, ...)
	local ok, err = pcall(fn, ...)
	if not ok then
		log("ERROR in " .. where .. ": " .. tostring(err))
	end
end

core:add_listener("lizardmen_hexoatl_channelling_stance", "ForceAdoptsStance",
	function(context)
		return context:military_force():faction():name() == FACTION_KEY
	end,
	function(context)
		local mf = context:military_force()
		local cqi = mf:command_queue_index()
		log("stance change: force " .. cqi .. ", stance_adopted " .. tostring(context:stance_adopted())
			.. ", active_stance now " .. tostring(mf:active_stance()))
		cm:callback(function()
			safe("stance change", function()
				local force = cm:get_military_force_by_cqi(cqi)
				if force and not force:is_null_interface() then
					log("  0.2 s later: force " .. cqi .. " active_stance " .. tostring(force:active_stance())
						.. ", general " .. (force:has_general() and force:general_character():character_subtype_key() or "none"))
				end
				update_force(force)
			end)
		end, 0.2)
	end,
	true)

core:add_listener("lizardmen_hexoatl_channelling_turn", "FactionTurnStart",
	function(context)
		return context:faction():name() == FACTION_KEY
	end,
	function()
		safe("turn start", update_faction)
	end,
	true)

cm:add_first_tick_callback(function()
	safe("first tick", update_faction)
end)

---------------------------------------------------------------------------
-- Slann spell range (author 2026-12-20): every Hexoatl Slann Mage-Priest (not Mazdamundi, whose innate has its own
-- range) gets the character bundle lizardmen_hexoatl_slann_spell_range (+25% spell targeting range). Data can't limit
-- a faction effect to one kind of lord, so the script puts it on: on load, at each Hexoatl turn start, and when a
-- character is created or recruited. Only Hexoatl characters are checked.
---------------------------------------------------------------------------
local RANGE_BUNDLE = "lizardmen_hexoatl_slann_spell_range"

local function update_character_range(character)
	if not character or character:is_null_interface() then return end
	if character:faction():name() ~= FACTION_KEY then return end
	local subtype = character:character_subtype_key()
	if not SLANN[subtype] or subtype == "wh2_main_lzd_lord_mazdamundi" then return end
	if not character:has_effect_bundle(RANGE_BUNDLE) then
		cm:apply_effect_bundle_to_character(RANGE_BUNDLE, character, 0)
		log("spell range bundle added to " .. subtype .. " (cqi " .. character:command_queue_index() .. ")")
	end
end

local function update_range_all()
	local faction = cm:get_faction(FACTION_KEY)
	if not faction or faction:is_null_interface() or faction:is_dead() then return end
	local list = faction:character_list()
	for i = 0, list:num_items() - 1 do
		update_character_range(list:item_at(i))
	end
end

core:add_listener("lizardmen_hexoatl_slann_range_turn", "FactionTurnStart",
	function(context)
		return context:faction():name() == FACTION_KEY
	end,
	function()
		safe("slann range turn start", update_range_all)
	end,
	true)

for _, event in ipairs({ "CharacterCreated", "CharacterRecruited" }) do
	core:add_listener("lizardmen_hexoatl_slann_range_" .. event, event,
		function(context)
			return context:character():faction():name() == FACTION_KEY
		end,
		function(context)
			local cqi = context:character():command_queue_index()
			cm:callback(function()
				safe("slann range " .. event, function()
					update_character_range(cm:get_character_by_cqi(cqi))
				end)
			end, 0.2)
		end,
		true)
end

cm:add_first_tick_callback(function()
	safe("slann range first tick", update_range_all)
end)

---------------------------------------------------------------------------
-- Starting army (new Immortal Empires campaign only)
---------------------------------------------------------------------------
local ARMY_REMOVE = { "wh2_main_lzd_mon_bastiladon_1", "wh2_main_lzd_mon_kroxigors" }
local ARMY_ADD = { "wh2_main_lzd_mon_carnosaur_0" }   -- Feral Carnosaur

local function has_unit(force, unit_key)
	local units = force:unit_list()
	for i = 0, units:num_items() - 1 do
		if units:item_at(i):unit_key() == unit_key then
			return true
		end
	end
	return false
end

local function starting_army()
	local faction = cm:get_faction(FACTION_KEY)
	if not faction or faction:is_null_interface() then return end
	local leader = faction:faction_leader()
	if leader:is_null_interface() or leader:character_subtype_key() ~= "wh2_main_lzd_lord_mazdamundi"
		or not leader:has_military_force() then
		log("starting army: Mazdamundi has no army at start, army unchanged")
		return
	end
	local force = leader:military_force()
	local char_str = cm:char_lookup_str(leader)
	for _, key in ipairs(ARMY_REMOVE) do
		if has_unit(force, key) then
			cm:remove_unit_from_character(char_str, key)
			log("starting army: removed " .. key)
		else
			log("starting army: " .. key .. " not in his army")
		end
	end
	for _, key in ipairs(ARMY_ADD) do
		cm:grant_unit_to_character(char_str, key)
		log("starting army: added " .. key)
	end
end

cm:add_first_tick_callback_new(function()
	if cm:get_campaign_name() ~= "main_warhammer" then
		return                                          -- Immortal Empires only
	end
	safe("starting army", starting_army)
end)

---------------------------------------------------------------------------
-- Rite of Tepok (author 2026-12-20, v3; replaces the Rite of Sotek in Hexoatl's own rite group, see
-- build_lizardmen_hexoatl.py section 8). While its faction bundle is active (5 turns), every jungle region of
-- Lustria and the Southlands is made visible to Hexoatl: right after the rite and again each round, as CA's
-- Bloodgrounds do (shroud visibility from script lasts only until the shroud is next updated).
-- Locked for a human Hexoatl until it owns a Scrying Pool, the way the Cult of Pleasure's rite is handled
-- (druchii_cult_events.lua): locked on load, unlocked (saved, with CA's "Rite unlocked" message) once one stands.
-- The AI is not locked (CA doesn't lock rites for the AI either).
---------------------------------------------------------------------------
local TEPOK_RITUAL = "lizardmen_hexoatl_ritual_tepok"          -- must match build_lizardmen_hexoatl.py
local TEPOK_BUNDLE = "lizardmen_hexoatl_ritual_tepok"
local TEPOK_UNLOCKED = "lizardmen_hexoatl_ritual_tepok_unlocked"
local SCRYING_CHAIN = "wh2_main_lzd_scrying"
local TEPOK_REGION_GROUPS = { "cai_region_hint_area_lustria", "cai_region_hint_area_southlands" }
local JUNGLE = "climate_jungle"
local SKAVEN = "wh2_main_skv_skaven"
-- v2 (author 2026-12-20): Skaven. Under-Cities in the area are revealed every round (as CA's Vermintide does); when
-- the rite is performed, every Skaven-held settlement in the area gets a located event message (human only), since
-- no script call lifts the "ruin" disguise itself. Build: build_lizardmen_hexoatl.py section 8 (TMSG, index).
local TEPOK_MSG = "campaign_localised_strings_string_lizardmen_hexoatl_tepok_skaven_"
local TEPOK_MSG_INDEX = 47852

local function tepok_regions()
	local out = {}
	local regions = cm:model():world():region_manager():region_list()
	for i = 0, regions:num_items() - 1 do
		local region = regions:item_at(i)
		local in_area = false
		for j = 1, #TEPOK_REGION_GROUPS do
			if region:is_contained_in_region_group(TEPOK_REGION_GROUPS[j]) then
				in_area = true
				break
			end
		end
		if in_area and region:settlement():get_climate() == JUNGLE then
			out[#out + 1] = region:name()
		end
	end
	return out
end

local function tepok_reveal(reason)
	local faction = cm:get_faction(FACTION_KEY)
	if not faction or faction:is_null_interface() or faction:is_dead() or not faction:has_effect_bundle(TEPOK_BUNDLE) then
		return
	end
	local keys = tepok_regions()
	local under_cities, lairs = 0, 0
	for i = 1, #keys do
		cm:make_region_visible_in_shroud(FACTION_KEY, keys[i])
		local region = cm:get_region(keys[i])
		local managers = region:foreign_slot_managers()
		for j = 0, managers:num_items() - 1 do
			local manager = managers:item_at(j)
			if manager:faction():culture() == SKAVEN then
				cm:foreign_slot_set_reveal_to_faction(faction, manager)
				under_cities = under_cities + 1
			end
		end
		if reason == "rite performed" and faction:is_human() and not region:is_abandoned()
			and region:owning_faction():culture() == SKAVEN then
			local settlement = region:settlement()
			cm:show_message_event_located(FACTION_KEY, TEPOK_MSG .. "title", TEPOK_MSG .. "primary",
				TEPOK_MSG .. "secondary", settlement:logical_position_x(), settlement:logical_position_y(), true,
				TEPOK_MSG_INDEX)
			lairs = lairs + 1
			log("  Skaven settlement marked: " .. keys[i] .. " (" .. region:owning_faction():name() .. ")")
		end
	end
	log("Rite of Tepok: " .. #keys .. " jungle regions revealed, " .. under_cities .. " Under-Cities revealed, "
		.. lairs .. " Skaven settlements marked (" .. reason .. ")")
end

core:add_listener("lizardmen_hexoatl_tepok_performed", "RitualCompletedEvent",
	function(context)
		return context:performing_faction():name() == FACTION_KEY and context:ritual():ritual_key() == TEPOK_RITUAL
	end,
	function()
		cm:callback(function()                          -- once the payload bundle is on
			safe("Rite of Tepok", function() tepok_reveal("rite performed") end)
		end, 0.5)
	end,
	true)

core:add_listener("lizardmen_hexoatl_tepok_round", "WorldStartRound", true,
	function()
		safe("Rite of Tepok", function() tepok_reveal("round start") end)
	end,
	true)

core:add_listener("lizardmen_hexoatl_tepok_turn", "FactionTurnStart",
	function(context)
		return context:faction():name() == FACTION_KEY
	end,
	function()
		safe("Rite of Tepok", function() tepok_reveal("turn start") end)
	end,
	true)

local function has_scrying_pool(faction)
	local regions = faction:region_list()
	for i = 0, regions:num_items() - 1 do
		local slots = regions:item_at(i):slot_list()
		for j = 0, slots:num_items() - 1 do
			local slot = slots:item_at(j)
			if slot:has_building() and slot:building():chain() == SCRYING_CHAIN then
				return true
			end
		end
	end
	return false
end

local function unlock_tepok(show_message)
	local faction = cm:get_faction(FACTION_KEY)
	cm:unlock_ritual(faction, TEPOK_RITUAL)
	if not cm:get_saved_value(TEPOK_UNLOCKED) then
		cm:set_saved_value(TEPOK_UNLOCKED, true)
		log("Rite of Tepok unlocked")
		if show_message and type(show_rite_unlocked_event) == "function" then
			pcall(show_rite_unlocked_event, FACTION_KEY, TEPOK_RITUAL)
		end
	end
end

-- Locked until a Scrying Pool stands (human only); checked on load and at each Hexoatl turn start.
local function check_tepok_lock(reason)
	local faction = cm:get_faction(FACTION_KEY)
	if not faction or faction:is_null_interface() or faction:is_dead() or not faction:is_human() then
		return
	end
	if cm:get_saved_value(TEPOK_UNLOCKED) then
		cm:unlock_ritual(faction, TEPOK_RITUAL)
	elseif has_scrying_pool(faction) then
		unlock_tepok(true)
	elseif reason == "load" then
		cm:lock_ritual(faction, TEPOK_RITUAL)
		log("Rite of Tepok locked until a Scrying Pool is built")
	end
end

cm:add_first_tick_callback(function()
	safe("Rite of Tepok lock", function() check_tepok_lock("load") end)
end)

-- For Lizardmen_TEST_MOD: re-check the lock at once (after it builds a Scrying Pool on turn 1).
function lizardmen_hexoatl_check_tepok_lock()
	safe("Rite of Tepok lock", function() check_tepok_lock("test") end)
end

core:add_listener("lizardmen_hexoatl_tepok_lock_turn", "FactionTurnStart",
	function(context)
		return context:faction():name() == FACTION_KEY and not cm:get_saved_value(TEPOK_UNLOCKED)
	end,
	function()
		safe("Rite of Tepok lock", function() check_tepok_lock("turn start") end)
	end,
	true)

-- A Scrying Pool finished: unlock a moment later, outside the event.
core:add_listener("lizardmen_hexoatl_tepok_building", "BuildingCompleted",
	function(context)
		local building = context:building()
		return not cm:get_saved_value(TEPOK_UNLOCKED) and building:faction():name() == FACTION_KEY
			and building:chain() == SCRYING_CHAIN
	end,
	function()
		cm:callback(function()
			safe("Rite of Tepok lock", function() check_tepok_lock("building") end)
		end, 0.2)
	end,
	true)

---------------------------------------------------------------------------
-- No gifts from corruption (author 2026-12-20): factions that spread corruption, and Morathi's Cult of Pleasure,
-- cannot offer Hexoatl settlements, payments or gifts of gold, so they can't buy their way out of his -150 relations
-- penalty (build_lizardmen_hexoatl.py section 1; the two lists below must match it). Only that direction is blocked:
-- Hexoatl can still offer or demand them. Set again on every load (harmless to repeat; covers older saves).
---------------------------------------------------------------------------
local NO_GIFT_TYPES = "regions,payments,state gift,state gift unilateral"
local CORRUPTING_SUBCULTURES = {
	"wh_main_sc_chs_chaos",
	"wh3_main_sc_dae_daemons",
	"wh3_main_sc_kho_khorne",
	"wh3_main_sc_nur_nurgle",
	"wh3_main_sc_sla_slaanesh",
	"wh3_main_sc_tze_tzeentch",
	"wh_dlc08_sc_nor_norsca",
	"wh_dlc03_sc_bst_beastmen",
	"wh2_main_sc_skv_skaven",
	"wh_main_sc_vmp_vampire_counts",
	"wh2_dlc11_sc_cst_vampire_coast",
	"wh3_dlc29_sc_nag_undead_legions",
	"wh3_dlc23_sc_chd_chaos_dwarfs",
}
local CORRUPTING_FACTIONS = {
	"wh2_main_def_cult_of_pleasure",
}

local function block_corruption_gifts()
	local target = "faction:" .. FACTION_KEY
	for i = 1, #CORRUPTING_SUBCULTURES do
		cm:force_diplomacy("subculture:" .. CORRUPTING_SUBCULTURES[i], target, NO_GIFT_TYPES, false, false, false)
	end
	for i = 1, #CORRUPTING_FACTIONS do
		cm:force_diplomacy("faction:" .. CORRUPTING_FACTIONS[i], target, NO_GIFT_TYPES, false, false, false)
	end
	log("gifts from corruption factions blocked (" .. NO_GIFT_TYPES .. ")")
end

cm:add_first_tick_callback(function()
	safe("no gifts from corruption", block_corruption_gifts)
end)

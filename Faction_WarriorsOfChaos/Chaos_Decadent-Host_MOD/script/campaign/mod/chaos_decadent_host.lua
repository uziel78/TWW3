-- Chaos_Decadent-Host_MOD (2026-12-26): Sigvald's faction, the Decadent Host. Data:
-- _build_scripts/build_chaos_decadent_host.py. Changes to Sigvald himself belong in Chaos_Sigvald_MOD.
--
-- 1. Starting army with the Mark of Slaanesh (author 2026-12-26).
-- 2. Starting hero: the Chaos Sorcerer becomes a Chaos Sorcerer of Slaanesh, Lore of Slaanesh (author 2026-12-26).

local FACTION_KEY = "wh3_dlc20_chs_sigvald"

-- Set to false for a Workshop release.
local DEBUG_LOG = true
local LOG_FILE = "chaos_decadent_host_log.txt"

local function log(msg)
	if DEBUG_LOG then
		local ok, file = pcall(io.open, LOG_FILE, "a")
		if ok and file then
			local turn_ok, turn = pcall(function() return cm:model():turn_number() end)
			file:write("[turn " .. tostring(turn_ok and turn or "?") .. "] " .. tostring(msg) .. "\n")
			file:close()
		end
	end
	pcall(out, "CHAOS-DECADENT-HOST_MOD: " .. tostring(msg))
end

---------------------------------------------------------------------------
-- 1. Starting army
---------------------------------------------------------------------------
-- The startpos file can't be safely edited, so units are swapped on the first tick of a new campaign, as in
-- Druchii_Hag-Graef_MOD. add_first_tick_callback_new never fires on a loaded save.
--
-- Vanilla army (Immortal Empires startpos, tools/startpos_armies.py, 2026-12-26): Chaos Warriors x4, Chaos Marauders
-- x2, Chaos Chariot, Hellstriders of Slaanesh (Hellscourges), Spawn of Slaanesh. The infantry has no Mark of Slaanesh.
-- Sigvald's faction is not in the Realm of Chaos campaign.
--
-- New army (author 2026-12-26): his infantry and chariot carry the Mark of Slaanesh, so his lord effects reach them.
--   Chaos Warriors x4 -> Chaos Warriors of Slaanesh x2 + the same with Hellscourges x2
--   Marauders x2 -> Marauders of Slaanesh x2;  Chaos Chariots -> Chaos Chariots of Slaanesh
--   Hellstriders (Hellscourges) -> Hellstriders (regular).  The Spawn of Slaanesh stays.
-- Applies to an AI Sigvald too.
--
-- count = how many units to swap (left out: all of them); entries run in order.
-- champions = true: the new unit belongs to Champions of Chaos (CA's main_unit_ownership_content_pack_junctions). A
-- human player without that DLC keeps the vanilla unit. The Hellscourge Warriors are core Warriors of Chaos content.
-- Keep script/frontend/mod/chaos_decadent_host_frontend.lua in sync.
local ARMY_SWAPS = {
	{ from = "wh_main_chs_inf_chaos_warriors_0", to = "wh3_dlc20_chs_inf_chaos_warriors_msla_hellscourges", count = 2 },
	{ from = "wh_main_chs_inf_chaos_warriors_0", to = "wh3_dlc20_chs_inf_chaos_warriors_msla", champions = true },
	{ from = "wh_main_chs_inf_chaos_marauders_0", to = "wh3_dlc20_chs_inf_chaos_marauders_msla", champions = true },
	{ from = "wh_main_chs_cav_chaos_chariot", to = "wh3_dlc20_chs_cav_chaos_chariot_msla", champions = true },
	{ from = "wh3_main_sla_cav_hellstriders_1", to = "wh3_main_sla_cav_hellstriders_0" },
	-- He already starts with a Spawn of Slaanesh, in CA's and in Mixu's startpos (2026-12-26). This only acts if another
	-- mod gives him the plain Chaos Spawn (author: it must be a Spawn of Slaanesh).
	{ from = "wh_main_chs_mon_chaos_spawn", to = "wh3_main_sla_mon_spawn_of_slaanesh_0" },
}

local CHAMPIONS_PRODUCT = "TW_WH3_DLC20_CHAMPIONS"

-- AI factions always have DLC units, as in CA's own scripts. If the check itself fails, nothing is withheld (same rule
-- as Druchii_Units_MOD's druchii_dlc_ownership.lua).
local function owns_champions(faction)
	if not faction:is_human() then
		return true
	end
	local ok, owned = pcall(function() return cm:is_dlc_flag_enabled(CHAMPIONS_PRODUCT, FACTION_KEY) end)
	if not ok then
		log("ERROR checking " .. CHAMPIONS_PRODUCT .. ": " .. tostring(owned) .. " (treated as owned)")
		return true
	end
	return owned
end

local function count_units(force, unit_key)
	local units, n = force:unit_list(), 0
	for i = 0, units:num_items() - 1 do
		if units:item_at(i):unit_key() == unit_key then
			n = n + 1
		end
	end
	return n
end

local function army_text(force)
	local units, list = force:unit_list(), {}
	for i = 0, units:num_items() - 1 do
		list[#list + 1] = units:item_at(i):unit_key()
	end
	return #list .. " units: " .. table.concat(list, ", ")
end

local function starting_army()
	local faction = cm:get_faction(FACTION_KEY)
	if not faction or faction:is_null_interface() or faction:is_dead() then
		log("starting army: faction " .. FACTION_KEY .. " not found, army unchanged")
		return
	end
	local sigvald = faction:faction_leader()
	if sigvald:is_null_interface() or not sigvald:has_military_force() then
		log("starting army: Sigvald has no army at start, army unchanged")
		return
	end
	local force = sigvald:military_force()
	log("starting army before: " .. army_text(force))
	local champions = owns_champions(faction)
	log("human player: " .. tostring(faction:is_human()) .. ", Champions of Chaos units: " .. tostring(champions))
	local char_str = cm:char_lookup_str(sigvald)
	for _, swap in ipairs(ARMY_SWAPS) do
		if swap.champions and not champions then
			log("starting army: " .. swap.from .. " kept (no Champions of Chaos)")
		else
			local n = count_units(force, swap.from)
			if swap.count and n > swap.count then
				n = swap.count
			end
			for _ = 1, n do
				cm:remove_unit_from_character(char_str, swap.from)
				cm:grant_unit_to_character(char_str, swap.to)
			end
			log("starting army: " .. n .. " x " .. swap.from .. " -> " .. swap.to)
		end
	end
end

---------------------------------------------------------------------------
-- 2. Starting hero
---------------------------------------------------------------------------
-- Same method as Druchii_Naggarond_MOD's Sorceress -> Slavemaster: the new hero is created first, next to the old one,
-- and the old one is removed only if that worked. No character list is read after the removal (crash, ENGINE_LESSONS).
-- The subtype is not in Sigvald's faction_agent_permitted_subtypes; create_agent doesn't need that, CA's own "devote to
-- Slaanesh" conversion (wh3_campaign_character_upgrading.lua) creates it the same way. The old hero is the Lore of Shadows
-- Sorcerer (author), Sigvald's only starting wizard. The new one belongs to Champions of Chaos: a human player without
-- that DLC keeps the old one.
local SORCERER_TYPE = "wizard"
local SORCERER_SUBTYPE = "wh3_dlc20_chs_sorcerer_slaanesh_msla"

local function replace_sorcerer()
	local faction = cm:get_faction(FACTION_KEY)
	if not faction or faction:is_null_interface() or faction:is_dead() then
		return
	end
	if not owns_champions(faction) then
		log("starting hero: Chaos Sorcerer kept (no Champions of Chaos)")
		return
	end
	local sigvald = faction:faction_leader()
	if sigvald:is_null_interface() then
		log("starting hero: no faction leader, nothing replaced")
		return
	end
	local sorcerer, best = nil, nil
	local characters = faction:character_list()
	for i = 0, characters:num_items() - 1 do
		local character = characters:item_at(i)
		if character:character_type(SORCERER_TYPE) and not character:is_faction_leader() and not character:has_military_force() then
			local dx = character:logical_position_x() - sigvald:logical_position_x()
			local dy = character:logical_position_y() - sigvald:logical_position_y()
			local distance = dx * dx + dy * dy
			if not best or distance < best then
				sorcerer, best = character, distance
			end
		end
	end
	if not sorcerer then
		log("starting hero: no Chaos Sorcerer found, nothing replaced")
		return
	end
	local x, y = sorcerer:logical_position_x(), sorcerer:logical_position_y()
	local old_subtype = sorcerer:character_subtype_key()
	if old_subtype == SORCERER_SUBTYPE then
		log("starting hero: already a Sorcerer of Slaanesh, nothing replaced")
		return
	end
	local lookup = cm:char_lookup_str(sorcerer)
	local sx, sy = x, y
	local ok, vx, vy = pcall(function()
		return cm:find_valid_spawn_location_for_character_from_position(FACTION_KEY, x, y, false)
	end)
	if ok and type(vx) == "number" and vx >= 0 and type(vy) == "number" and vy >= 0 then
		sx, sy = vx, vy
	end
	-- A script-made hero starts with no action points; the refill only sticks a moment after he is created.
	core:add_listener("chaos_decadent_host_sorcerer_created", "CharacterCreated",
		function(context)
			return context:character():faction():name() == FACTION_KEY
				and context:character():character_subtype_key() == SORCERER_SUBTYPE
		end,
		function(context)
			local cqi = context:character():command_queue_index()
			cm:callback(function()
				cm:replenish_action_points(cm:char_lookup_str(cqi))
				log("starting hero: action points refilled")
			end, 0.2)
		end, false)
	-- The turn-1 "hero recruited" World Event of a script-made hero crashed the game when hovered (Faction_Dark_Elves
	-- CRASH 13), so character and agent messages are off during the swap.
	cm:disable_event_feed_events(true, "wh_event_category_character", "", "")
	cm:disable_event_feed_events(true, "wh_event_category_agent", "", "")
	cm:callback(function()
		cm:disable_event_feed_events(false, "wh_event_category_character", "", "")
		cm:disable_event_feed_events(false, "wh_event_category_agent", "", "")
		log("starting hero: character and agent messages switched back on")
	end, 2)
	local new_sorcerer = cm:create_agent(FACTION_KEY, SORCERER_TYPE, SORCERER_SUBTYPE, sx, sy, true)
	if not new_sorcerer or new_sorcerer:is_null_interface() then
		core:remove_listener("chaos_decadent_host_sorcerer_created")
		log("ERROR: the Sorcerer of Slaanesh could not be created at " .. sx .. ", " .. sy .. "; " .. old_subtype .. " kept")
		return
	end
	cm:kill_character(lookup, false, true)
	log("starting hero: " .. old_subtype .. " at " .. x .. ", " .. y .. " -> " .. SORCERER_SUBTYPE .. " at " .. sx .. ", " .. sy)
end

cm:add_first_tick_callback_new(function()
	if cm:get_campaign_name() ~= "main_warhammer" then
		return                                          -- Immortal Empires only
	end
	local ok, err = pcall(starting_army)
	if not ok then
		log("ERROR in the starting army: " .. tostring(err))
	end
	-- A moment later, so the army changes are done first (as in Druchii_Naggarond_MOD).
	cm:callback(function()
		local hero_ok, hero_err = pcall(replace_sorcerer)
		if not hero_ok then
			log("ERROR replacing the starting Sorcerer: " .. tostring(hero_err))
		end
	end, 0.3)
end)

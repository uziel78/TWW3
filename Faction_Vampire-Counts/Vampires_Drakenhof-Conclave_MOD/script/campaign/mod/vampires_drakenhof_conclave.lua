-- Vampires_Drakenhof-Conclave_MOD (2026-12-26): Mannfred's faction, the Drakenhof Conclave. Data:
-- _build_scripts/build_vampires_drakenhof_conclave.py. Changes to Mannfred himself belong in Vampires_Mannfred_MOD.
--
-- 1. Starting army: no Zombies or Vargheists, a Black Coach and Skeleton Spearmen instead (author 2026-12-26).

local FACTION_KEY = "wh_main_vmp_vampire_counts"

-- Set to false for a Workshop release.
local DEBUG_LOG = true
local LOG_FILE = "vampires_drakenhof_conclave_log.txt"

local function log(msg)
	if DEBUG_LOG then
		local ok, file = pcall(io.open, LOG_FILE, "a")
		if ok and file then
			local turn_ok, turn = pcall(function() return cm:model():turn_number() end)
			file:write("[turn " .. tostring(turn_ok and turn or "?") .. "] " .. tostring(msg) .. "\n")
			file:close()
		end
	end
	pcall(out, "VAMPIRES-DRAKENHOF-CONCLAVE_MOD: " .. tostring(msg))
end

---------------------------------------------------------------------------
-- 1. Starting army
---------------------------------------------------------------------------
-- The startpos file can't be safely edited, so units are swapped on the first tick of a new campaign, as in
-- Chaos_Decadent-Host_MOD. add_first_tick_callback_new never fires on a loaded save.
--
-- Vanilla army (Immortal Empires startpos, tools/startpos_armies.py, 2026-12-26): Grave Guard x2, Skeleton Warriors,
-- Zombies x2, Black Knights x2, Dire Wolves, Vargheists.
--
-- New army (author 2026-12-26): both Zombies and the Vargheists go; one Skeleton Spearmen and a Black Coach come in, so he
-- starts with one unit less. Both new units are base Vampire Counts content (no DLC check needed). An AI Mannfred too.
--
-- Entries: { from = "<unit>", to = "<unit>", count = <how many; left out: all> }, run in order. Without `to` the unit is
-- only removed. For units from a DLC, copy
-- the ownership check from chaos_decadent_host.lua. To replace a starting hero, copy replace_sorcerer from there.
-- Keep script/frontend/mod/vampires_drakenhof_conclave_frontend.lua in sync.
local ARMY_SWAPS = {
	{ from = "wh_main_vmp_inf_zombie", to = "wh_main_vmp_inf_skeleton_warriors_1", count = 1 },
	{ from = "wh_main_vmp_mon_vargheists", to = "wh_main_vmp_veh_black_coach" },
	{ from = "wh_main_vmp_inf_zombie" },                     -- the second Zombies unit
}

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
	local mannfred = faction:faction_leader()
	if mannfred:is_null_interface() or not mannfred:has_military_force() then
		log("starting army: Mannfred has no army at start, army unchanged")
		return
	end
	local force = mannfred:military_force()
	log("starting army before: " .. army_text(force))
	local characters = faction:character_list()
	for i = 0, characters:num_items() - 1 do
		local character = characters:item_at(i)
		log("starting character: " .. character:character_type_key() .. ", " .. character:character_subtype_key())
	end
	local char_str = cm:char_lookup_str(mannfred)
	for _, swap in ipairs(ARMY_SWAPS) do
		local n = count_units(force, swap.from)
		if swap.count and n > swap.count then
			n = swap.count
		end
		for _ = 1, n do
			cm:remove_unit_from_character(char_str, swap.from)
			if swap.to then
				cm:grant_unit_to_character(char_str, swap.to)
			end
		end
		log("starting army: " .. n .. " x " .. swap.from .. " -> " .. (swap.to or "removed"))
	end
end

cm:add_first_tick_callback_new(function()
	if cm:get_campaign_name() ~= "main_warhammer" then
		return                                          -- Immortal Empires only
	end
	local ok, err = pcall(starting_army)
	if not ok then
		log("ERROR in the starting army: " .. tostring(err))
	end
end)

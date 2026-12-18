-- SLAANESH-SEDUCERS_MOD (2026-12-18, author)
-- 1. N'Kari's starting army gets a Spawn of Slaanesh, in Immortal Empires and the Realm of Chaos.
-- Same approach as Druchii_Naggarond_MOD's Malekith army (Faction_Dark_Elves).

local FACTION_KEY = "wh3_main_sla_seducers_of_slaanesh"

-- While true, what the script does is written to slaanesh_seducers_mod_log.txt in the game folder, so the mod can be
-- checked without CA's script-debug tools.
local DEBUG_LOG = true
local LOG_FILE = "slaanesh_seducers_mod_log.txt"

local function log(msg)
	if not DEBUG_LOG then
		pcall(out, "SLAANESH-SEDUCERS_MOD: " .. tostring(msg))
		return
	end
	local ok, file = pcall(io.open, LOG_FILE, "a")
	if ok and file then
		local turn_ok, turn = pcall(function() return cm:model():turn_number() end)
		file:write("[turn " .. tostring(turn_ok and turn or "?") .. "] " .. tostring(msg) .. "\n")
		file:close()
	end
	pcall(out, "SLAANESH-SEDUCERS_MOD: " .. tostring(msg))
end

---------------------------------------------------------------------------
-- 1. Starting army
---------------------------------------------------------------------------
-- Starting armies live in the campaign startpos file, which can't be safely edited, so units are added on the first
-- tick of a new campaign instead (the same approach CA's own custom starts use). add_first_tick_callback_new only
-- fires on a brand-new campaign, so loading a save never touches the army again.

-- Vanilla army (startpos, Immortal Empires and Realm of Chaos alike): 3 Marauders (2 + 1 with great weapons),
-- 2 Daemonettes, 1 Hellflayer, 1 Hellstriders, 1 Fiends of Slaanesh. Nothing is removed.
-- Result: the same plus 1 Spawn of Slaanesh (2026-12-18, author). The core unit, which every Slaanesh player has
-- (CA's core Slaanesh content packs), not the Tides of Torment copy (wh3_dlc27_sla_mon_spawn_of_slaanesh_0).
-- If this changes, update the faction-screen preview list in
-- script/frontend/mod/slaanesh_seducers_mod_frontend.lua too.
local UNITS_TO_ADD = {
	"wh3_main_sla_mon_spawn_of_slaanesh_0",
}

local function army_text(force)
	local units, list = force:unit_list(), {}
	for i = 0, units:num_items() - 1 do
		list[#list + 1] = units:item_at(i):unit_key()
	end
	return #list .. " units: " .. table.concat(list, ", ")
end

cm:add_first_tick_callback_new(function()
	local ok, err = pcall(function()
		local faction = cm:get_faction(FACTION_KEY)
		if not faction or faction:is_null_interface() or faction:is_dead() then
			log("faction " .. FACTION_KEY .. " not found, army unchanged")
			return
		end

		local nkari = faction:faction_leader()
		if nkari:is_null_interface() or not nkari:has_military_force() then
			log("N'Kari has no army at start, army unchanged")
			return
		end

		log(cm:get_campaign_name() .. ": N'Kari's army before, " .. army_text(nkari:military_force()))
		local char_str = cm:char_lookup_str(nkari)
		for _, unit_key in ipairs(UNITS_TO_ADD) do
			cm:grant_unit_to_character(char_str, unit_key)
		end
		log("starting army updated: " .. table.concat(UNITS_TO_ADD, ", ") .. " added")
	end)
	if not ok then
		log("ERROR in the starting army: " .. tostring(err))
	end
end)

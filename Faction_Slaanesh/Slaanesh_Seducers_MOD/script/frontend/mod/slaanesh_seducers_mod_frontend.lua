-- SLAANESH-SEDUCERS_MOD (frontend)
-- Shows N'Kari's modded starting army on the campaign faction-select screen.
--
-- The vanilla screen reads the preview army straight from the campaign startpos file, which this mod doesn't touch
-- (the real army is changed by the campaign script). Mixu's Unlocker ships its own version of that screen with a hook
-- for overriding the preview per faction, so this only works while it is enabled. Without it,
-- mixer_add_starting_unit_list_for_faction doesn't exist, this does nothing, and the screen keeps showing the vanilla
-- army. The hook replaces the whole list, so it holds the vanilla army as well as the added unit.
--
-- Mixu's screen shows one card per unit type, so the counts aren't shown.

-- Keep in sync with the army in script/campaign/mod/slaanesh_seducers_mod.lua.
local FACTION_KEY = "wh3_main_sla_seducers_of_slaanesh"
local STARTING_UNITS = {
	"wh3_main_sla_inf_marauders_0",          -- Marauders x2
	"wh3_main_sla_inf_marauders_0",
	"wh3_main_sla_inf_marauders_2",          -- Marauders (great weapons)
	"wh3_main_sla_inf_daemonette_0",         -- Daemonettes x2
	"wh3_main_sla_inf_daemonette_0",
	"wh3_main_sla_veh_hellflayer_0",         -- Hellflayer
	"wh3_main_sla_cav_hellstriders_0",       -- Hellstriders
	"wh3_main_sla_mon_fiends_of_slaanesh_0", -- Fiends of Slaanesh
	"wh3_main_sla_mon_spawn_of_slaanesh_0",  -- Spawn of Slaanesh (2026-12-18, author)
}

core:add_ui_created_callback(function()
	if type(mixer_add_starting_unit_list_for_faction) ~= "function" then
		out("SLAANESH-SEDUCERS_MOD: Mixu's Unlocker not loaded, faction screen keeps the vanilla army")
		return
	end

	mixer_add_starting_unit_list_for_faction(FACTION_KEY, STARTING_UNITS)
	out("SLAANESH-SEDUCERS_MOD: faction screen starting units overridden via Mixu's Unlocker")
end)

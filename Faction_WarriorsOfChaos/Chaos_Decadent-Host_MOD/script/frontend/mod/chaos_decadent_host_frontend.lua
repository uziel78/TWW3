-- Chaos_Decadent-Host_MOD (frontend, 2026-12-26)
-- Shows Sigvald's modded starting army on the campaign faction-select screen, through Mixu's Unlocker's hook
-- (mixer_add_starting_unit_list_for_faction). Without Mixu's Unlocker the screen keeps the vanilla army.
-- The hook replaces the whole list, so it must hold every unit, not only the changed ones.

-- Mixu's screen shows one card per unit type, so counts aren't shown.
-- Players without Champions of Chaos see this list too, though the campaign gives them CA's units for three of the types.

-- Keep in sync with ARMY_SWAPS in script/campaign/mod/chaos_decadent_host.lua.
local FACTION_KEY = "wh3_dlc20_chs_sigvald"
local STARTING_UNITS = {
	"wh3_dlc20_chs_inf_chaos_warriors_msla",              -- Chaos Warriors of Slaanesh x2 (were Chaos Warriors)
	"wh3_dlc20_chs_inf_chaos_warriors_msla",
	"wh3_dlc20_chs_inf_chaos_warriors_msla_hellscourges", -- the same with Hellscourges x2 (were Chaos Warriors)
	"wh3_dlc20_chs_inf_chaos_warriors_msla_hellscourges",
	"wh3_dlc20_chs_inf_chaos_marauders_msla",             -- Marauders of Slaanesh x2 (were Marauders)
	"wh3_dlc20_chs_inf_chaos_marauders_msla",
	"wh3_dlc20_chs_cav_chaos_chariot_msla",               -- Chaos Chariots of Slaanesh (were Chaos Chariots)
	"wh3_main_sla_cav_hellstriders_0",                    -- Hellstriders (were Hellstriders with Hellscourges)
	"wh3_main_sla_mon_spawn_of_slaanesh_0",               -- Spawn of Slaanesh (unchanged)
}

core:add_ui_created_callback(function()
	if type(mixer_add_starting_unit_list_for_faction) ~= "function" then
		out("CHAOS-DECADENT-HOST_MOD: Mixu's Unlocker not loaded, faction screen keeps the vanilla army")
		return
	end
	mixer_add_starting_unit_list_for_faction(FACTION_KEY, STARTING_UNITS)
	out("CHAOS-DECADENT-HOST_MOD: faction screen starting units overridden via Mixu's Unlocker")
end)

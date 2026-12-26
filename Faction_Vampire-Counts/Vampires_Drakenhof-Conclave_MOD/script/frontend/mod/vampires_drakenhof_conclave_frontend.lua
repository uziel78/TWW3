-- Vampires_Drakenhof-Conclave_MOD (frontend, 2026-12-26)
-- Shows Mannfred's modded starting army on the campaign faction-select screen, through Mixu's Unlocker's hook
-- (mixer_add_starting_unit_list_for_faction). Without Mixu's Unlocker the screen keeps the vanilla army.
-- The hook replaces the whole list, so it must hold every unit, not only the changed ones. Mixu's screen shows one card
-- per unit type, so counts aren't shown.
-- Players without the Nagash DLC see this list too, though the campaign lets them keep the Black Knights.

-- Keep in sync with ARMY_SWAPS in script/campaign/mod/vampires_drakenhof_conclave.lua.
local FACTION_KEY = "wh_main_vmp_vampire_counts"
local STARTING_UNITS = {
	"wh_main_vmp_inf_grave_guard_0",         -- Grave Guard x2 (unchanged)
	"wh_main_vmp_inf_grave_guard_0",
	"wh_main_vmp_inf_skeleton_warriors_0",   -- Skeleton Warriors (unchanged)
	"wh_main_vmp_inf_skeleton_warriors_1",   -- Skeleton Spearmen (new; both Zombies are gone)
	"wh3_dlc29_vmp_cav_drakenhof_templars",  -- Drakenhof Templars (were Black Knights x2)
	"wh_main_vmp_mon_dire_wolves",           -- Dire Wolves (unchanged)
	"wh_main_vmp_veh_black_coach",           -- Black Coach (was Vargheists)
}

core:add_ui_created_callback(function()
	if type(mixer_add_starting_unit_list_for_faction) ~= "function" then
		out("VAMPIRES-DRAKENHOF-CONCLAVE_MOD: Mixu's Unlocker not loaded, faction screen keeps the vanilla army")
		return
	end
	mixer_add_starting_unit_list_for_faction(FACTION_KEY, STARTING_UNITS)
	out("VAMPIRES-DRAKENHOF-CONCLAVE_MOD: faction screen starting units overridden via Mixu's Unlocker")
end)

-- Lizardmen_Hexoatl_MOD (frontend, author 2026-12-20)
-- Shows Mazdamundi's modded starting army on the campaign faction-select screen.
--
-- The vanilla screen reads the preview army from the startpos file, which this mod doesn't touch (the real army is
-- changed by script/campaign/mod/lizardmen_hexoatl.lua). Mixu's Unlocker ships its own version of that screen with a
-- hook for overriding the preview per faction, so this only works while it is enabled; without it this does nothing
-- and the screen shows the vanilla army. As in the Druchii mods.

-- Keep in sync with the starting army change in script/campaign/mod/lizardmen_hexoatl.lua.
local FACTION_KEY = "wh2_main_lzd_hexoatl"
local STARTING_UNITS = {
	"wh2_main_lzd_inf_temple_guards",       -- Temple Guard
	"wh2_main_lzd_inf_saurus_warriors_0",   -- Saurus Warriors x2
	"wh2_main_lzd_inf_saurus_warriors_0",
	"wh2_main_lzd_inf_skink_cohort_1",      -- Skink Cohort (Javelins) x2
	"wh2_main_lzd_inf_skink_cohort_1",
	"wh2_main_lzd_mon_carnosaur_0",         -- Feral Carnosaur (was Bastiladon + Kroxigor)
}

core:add_ui_created_callback(function()
	if type(mixer_add_starting_unit_list_for_faction) ~= "function" then
		out("Lizardmen_Hexoatl_MOD: Mixu's Unlocker not loaded, faction screen keeps the vanilla army")
		return
	end
	mixer_add_starting_unit_list_for_faction(FACTION_KEY, STARTING_UNITS)
	out("Lizardmen_Hexoatl_MOD: faction screen starting units overridden via Mixu's Unlocker")
end)

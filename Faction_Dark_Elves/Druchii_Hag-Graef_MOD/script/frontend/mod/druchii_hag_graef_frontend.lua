-- Druchii_Hag-Graef_MOD (frontend, author 2026-12-07)
-- Shows Malus Darkblade's modded starting army on the campaign faction-select screen.
--
-- The vanilla screen reads the preview army from the campaign startpos file, which this mod doesn't touch (the real
-- army is swapped by script/campaign/mod/druchii_hag_graef.lua). Mixu's Unlocker ships its own version of that screen
-- with a hook for overriding the preview per faction, so this only works while it is enabled. Without it,
-- mixer_add_starting_unit_list_for_faction doesn't exist, this does nothing, and the screen shows the vanilla army.
-- Mixu's screen shows one card per unit type, so counts aren't shown. As in Druchii_Naggarond_MOD.

-- Keep in sync with the army swaps in script/campaign/mod/druchii_hag_graef.lua.
local FACTION_KEY = "wh2_main_def_hag_graef"
local STARTING_UNITS = {
	"wh2_main_def_inf_dreadspears_0",        -- Dreadspears x2
	"wh2_main_def_inf_dreadspears_0",
	"wh2_main_def_inf_bleakswords_0",        -- Bleakswords
	"wh2_main_def_inf_darkshards_1",         -- Darkshards (Shields) x2 (were Darkshards)
	"wh2_main_def_inf_darkshards_1",
	"wh2_main_def_cav_cold_one_knights_0",   -- Cold One Knights x2
	"wh2_main_def_cav_cold_one_knights_0",
	"wh2_main_def_cav_cold_one_chariot",     -- Cold One Chariots (was the Bloodwrack Medusa)
	"wh2_main_def_art_reaper_bolt_thrower",  -- Reaper Bolt Throwers (were the Scourgerunner Chariots)
}

core:add_ui_created_callback(function()
	if type(mixer_add_starting_unit_list_for_faction) ~= "function" then
		out("Druchii_Hag-Graef_MOD: Mixu's Unlocker not loaded, faction screen keeps the vanilla army")
		return
	end
	mixer_add_starting_unit_list_for_faction(FACTION_KEY, STARTING_UNITS)
	out("Druchii_Hag-Graef_MOD: faction screen starting units overridden via Mixu's Unlocker")
end)

-- Druchii_Har-Ganeth_MOD (frontend, author 2026-12-03)
-- Shows Crone Hellebron's modded starting army on the campaign faction-select screen.
--
-- The vanilla screen reads the preview army straight from the campaign startpos file, which this mod doesn't touch
-- (the real army is swapped by the campaign script, druchii_har_ganeth.lua). Mixu's Unlocker ships its own version of
-- that screen with a hook for overriding the preview per faction, so this only works while it is enabled (the same
-- way as Druchii_Naggarond_MOD's Malekith preview). Without it, mixer_add_starting_unit_list_for_faction doesn't exist,
-- this does nothing, and the screen keeps showing the vanilla army.
--
-- Mixu's screen shows one card per unit type, so the counts (2 / 2) aren't shown.

-- Keep in sync with the army in script/campaign/mod/druchii_har_ganeth.lua.
local FACTION_KEY = "wh2_main_def_har_ganeth"
local STARTING_UNITS = {
	"wh2_main_def_inf_bleakswords_0",                -- Bleakswords
	"wh2_main_def_inf_har_ganeth_executioners_0",    -- Har Ganeth Executioners
	"wh2_main_def_inf_witch_elves_0",                -- Witch Elves x2
	"wh2_main_def_inf_witch_elves_0",
	"wh2_dlc10_def_inf_the_hellebronai_ror_0",       -- The Hellebronai
	"wh2_main_def_inf_darkshards_0",                 -- Darkshards x2
	"wh2_main_def_inf_darkshards_0",
}

core:add_ui_created_callback(function()
	if type(mixer_add_starting_unit_list_for_faction) ~= "function" then
		out("Druchii_Har-Ganeth_MOD: Mixu's Unlocker not loaded, faction screen keeps the vanilla army")
		return
	end

	mixer_add_starting_unit_list_for_faction(FACTION_KEY, STARTING_UNITS)
	out("Druchii_Har-Ganeth_MOD: faction screen starting units overridden via Mixu's Unlocker")
end)

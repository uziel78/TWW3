-- Druchii_Malekith_MOD: give Malekith the clean copy of his innate skill.
--
-- The vanilla innate skill (wh2_main_skill_innate_def_malekith) is baked into the campaign
-- startpos, and a mod can't delete its "Construction cost" row, only set it to 0. So once the
-- campaign is running, Malekith's background skill is swapped for druchii_malekith_skill_innate.
-- 2026-12-17 (author): construction cost -15% is kept after all (the zeroed row showed as a red
-- "+0%" on the faction screen), so the copy now has the same effects as the vanilla skill shows;
-- the swap stays so saves that already have the copy keep a matching skill. The swap follows CA's own
-- wh3_campaign_innate_trait_reset.lua. It's checked on the first tick (covers new campaigns and
-- existing saves) and at the start of every Dark Elf faction's turn (covers a Malekith who
-- respawns or joins another faction).
--
-- Eternal Hatred (2026-12-03, author): Malekith also gets the skill wh2_main_skill_def_generic_eternal_hatred for free
-- with CA's cm:character_details_add_skill_point (as CA's victory objectives give the Immortality skill, and as the
-- innate swap above), once, in the same checks. v1 used cm:force_add_skill (not a CA function); v2 used cm:add_skill,
-- which ran but left him without the skill (log: "has it now: false").

local MALEKITH_SUBTYPE = "wh2_main_def_malekith"
local VANILLA_INNATE = "wh2_main_skill_innate_def_malekith"
local NEW_INNATE = "druchii_malekith_skill_innate"
local DARK_ELF_SUBCULTURE = "wh2_main_sc_def_dark_elves"
local ETERNAL_HATRED = "wh2_main_skill_def_generic_eternal_hatred"

local LOG_FILE = "druchii_malekith_log.txt"           -- 2026-12-03: a log file, to see what happens in game

local function log(msg)
	if out then
		out("[Druchii_Malekith_MOD] " .. msg)
	end
	local ok, file = pcall(io.open, LOG_FILE, "a")
	if ok and file then
		local turn = "?"
		pcall(function() turn = tostring(cm:model():turn_number()) end)
		file:write("[turn " .. turn .. "] " .. msg .. "\n")
		file:close()
	end
end

local function swap_innate(character)
	if character:is_null_interface() or not character:character_subtype(MALEKITH_SUBTYPE) then
		return
	end
	local details = character:character_details()
	if details:background_skill() ~= VANILLA_INNATE then
		return
	end
	cm:remove_skill_point(cm:char_lookup_str(character), VANILLA_INNATE, false)
	cm:character_details_pick_background_skill(details, NEW_INNATE, false)
	cm:character_details_add_skill_point(details, NEW_INNATE)
	log("innate skill swapped for " .. character:faction():name() .. " (cqi " .. character:cqi() .. ")")
end

local function give_eternal_hatred(character)
	if character:is_null_interface() or not character:character_subtype(MALEKITH_SUBTYPE) or character:has_skill(ETERNAL_HATRED) then
		return
	end
	cm:character_details_add_skill_point(character:character_details(), ETERNAL_HATRED)
	log("Eternal Hatred given to Malekith (" .. character:faction():name() .. "); has it now: "
		.. tostring(character:has_skill(ETERNAL_HATRED)))
end

-- 2026-12-06 (author: CA's "+50% Allegiance points" still listed on Malekith's character panel in game): the
-- Naggarond faction has only naggarond_mod_faction_effects (naggarond log), so check whether CA's lord bundle sits on
-- Malekith himself, log it, and remove it from him if so. Same character pass as the innate swap (no new reads).
local VANILLA_LORD_BUNDLE = "wh2_main_lord_trait_malekith"
local function check_lord_bundle(character)
	if character:is_null_interface() or not character:character_subtype(MALEKITH_SUBTYPE) then
		return
	end
	local has_vanilla = character:has_effect_bundle(VANILLA_LORD_BUNDLE)
	log("lord bundle on Malekith (" .. character:faction():name() .. "): " .. VANILLA_LORD_BUNDLE .. " "
		.. tostring(has_vanilla) .. ", naggarond_mod_faction_effects " .. tostring(character:has_effect_bundle("naggarond_mod_faction_effects")))
	if has_vanilla then
		cm:remove_effect_bundle_from_character(VANILLA_LORD_BUNDLE, cm:char_lookup_str(character))
		log("lord bundle removed from Malekith; still there: " .. tostring(character:has_effect_bundle(VANILLA_LORD_BUNDLE)))
	end
end

local function check_faction(faction, with_hatred)
	local characters = faction:character_list()
	for i = 0, characters:num_items() - 1 do
		local character = characters:item_at(i)
		swap_innate(character)
		local ok_b, err_b = pcall(check_lord_bundle, character)
		if not ok_b then
			log("ERROR checking the lord bundle: " .. tostring(err_b))
		end
		if with_hatred then
			local ok, err = pcall(give_eternal_hatred, character)
			if not ok then
				log("ERROR giving Eternal Hatred: " .. tostring(err))
			end
		end
	end
end

local function hatred_pass()
	local factions = cm:model():world():faction_list()
	for i = 0, factions:num_items() - 1 do
		local faction = factions:item_at(i)
		if faction:subculture() == DARK_ELF_SUBCULTURE then
			local characters = faction:character_list()
			for j = 0, characters:num_items() - 1 do
				local ok, err = pcall(give_eternal_hatred, characters:item_at(j))
				if not ok then
					log("ERROR giving Eternal Hatred: " .. tostring(err))
				end
			end
		end
	end
end

cm:add_first_tick_callback(function()
	local ok, err = pcall(function()
		local factions = cm:model():world():faction_list()
		for i = 0, factions:num_items() - 1 do
			local faction = factions:item_at(i)
			if faction:subculture() == DARK_ELF_SUBCULTURE then
				check_faction(faction, false)
			end
		end
	end)
	if not ok then
		log("ERROR on first tick: " .. tostring(err))
	end
	-- Eternal Hatred a moment after the first tick: CA adds skills to starting characters in a 0.2 s callback too
	-- (wh_dlc06_karak_eight_peaks.lua); on the first tick itself nothing showed.
	cm:callback(function()
		local ok3, err3 = pcall(hatred_pass)
		if not ok3 then
			log("ERROR in the Eternal Hatred pass: " .. tostring(err3))
		end
	end, 0.5)

	core:add_listener(
		"druchii_malekith_innate_swap",
		"FactionTurnStart",
		function(context)
			return context:faction():subculture() == DARK_ELF_SUBCULTURE
		end,
		function(context)
			local ok2, err2 = pcall(check_faction, context:faction(), true)
			if not ok2 then
				log("ERROR on turn start: " .. tostring(err2))
			end
		end,
		true
	)
end)

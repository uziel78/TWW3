-- Druchii_Tech-Tree_MOD (author 2026-11-30): the parts of the Dark Elf tech tree that need a script.
-- Data: _build_scripts/build_tech_tree.py. Every Dark Elf faction (human and AI) that has researched the tech.
--
-- Battle as Business (druchii_tech_def_0_2_0, replaces wh2_main_tech_def_0_2_0):
--   1. Flesh is Coin: each Black Ark army (force type SEA_LOCKED_HORDE, as Naggarond's Glorious Torment) carries the
--      bundle druchii_tech_bundle_black_ark_captives (casualties captured post-battle +10%), refreshed at the
--      faction's turn start for 2 turns and right after the research.
--   2. Raiding slaves: +25% of every slave gain from raiding (pooled resource def_slaves, factor "raiding"), paid
--      through the mod's own factor, so the grant never re-triggers the listener.
-- Faction and army work only (no characters touched), so it's safe on any turn.

local DARK_ELF_SUBCULTURE = "wh2_main_sc_def_dark_elves"
local BATTLE_AS_BUSINESS = "druchii_tech_def_0_2_0"
local BLACK_ARK_BUNDLE = "druchii_tech_bundle_black_ark_captives"
local BLACK_ARK_FORCE_TYPE = "SEA_LOCKED_HORDE"
local SLAVES_KEY = "def_slaves"
local RAIDING_FACTOR = "druchii_tech_battle_as_business_raiding"
local RAIDING_RATE = 0.25

local DEBUG_LOG = true
local LOG_FILE = "druchii_tech_tree_log.txt"

local function log(msg)
	out("Druchii_Tech-Tree_MOD: " .. msg)
	if not DEBUG_LOG then
		return
	end
	local ok, file = pcall(io.open, LOG_FILE, "a")
	if ok and file then
		file:write("[turn " .. tostring(cm:model():turn_number()) .. "] " .. msg .. "\n")
		file:close()
	end
end

-- Researched? CA's faction:has_technology, with a saved flag (set on ResearchCompleted) as fallback.
local function has_tech(faction, tech_key)
	local ok, result = pcall(function() return faction:has_technology(tech_key) end)
	if ok and result then
		return true
	end
	return cm:get_saved_value("druchii_tech_" .. tech_key .. "_" .. faction:name()) == true
end

local function is_dark_elf(faction)
	return faction and not faction:is_null_interface() and faction:subculture() == DARK_ELF_SUBCULTURE
end

-- Puts a force bundle on every Black Ark army of the faction for 2 turns (refreshed each turn start).
-- Used by Flesh is Coin (Battle as Business) and, since v27, the Black Ark sight of Supremacy & Treachery.
local function refresh_black_arks(faction, reason, bundle, label)
	bundle, label = bundle or BLACK_ARK_BUNDLE, label or "Flesh is Coin"
	local forces = faction:military_force_list()
	local count = 0
	for i = 0, forces:num_items() - 1 do
		local force = forces:item_at(i)
		if force:force_type():key() == BLACK_ARK_FORCE_TYPE then
			cm:apply_effect_bundle_to_force(bundle, force:command_queue_index(), 2)
			count = count + 1
		end
	end
	if count > 0 then
		log(label .. " (" .. reason .. "): " .. faction:name() .. ", " .. count .. " Black Ark(s)")
	end
end

-- Supremacy & Treachery (Era 3 Beasts & Plunder, v27, author 2026-12-01): Black Ark armies get campaign line of
-- sight +25% (force bundle druchii_tech_bundle_black_ark_sight, effect on the Black Ark's lord).
local SUPREMACY = "druchii_tech_def_2_2_1"
local BLACK_ARK_SIGHT_BUNDLE = "druchii_tech_bundle_black_ark_sight"

local CITY_GUARD_TECH = "druchii_tech_def_2_0_0"   -- Upgrade II (remapped copy; see City Guard below)
local CAMPAIGN_VETERANS = "druchii_tech_def_2_3_1"   -- Era 3 Society (see Frontier Punishment Duty below)
local TRACKED_TECHS = { [BATTLE_AS_BUSINESS] = "Druchii Slave Raids", [CITY_GUARD_TECH] = "Dread Citadels (City Guard)",
	[CAMPAIGN_VETERANS] = "Frontier Punishment Duty", [SUPREMACY] = "Supremacy & Treachery" }
local update_campaign_veterans   -- defined below

core:add_listener("druchii_tech_research_completed", "ResearchCompleted",
	function(context)
		return is_dark_elf(context:faction()) and TRACKED_TECHS[context:technology()] ~= nil
	end,
	function(context)
		local ok, err = pcall(function()
			local faction, tech = context:faction(), context:technology()
			cm:set_saved_value("druchii_tech_" .. tech .. "_" .. faction:name(), true)
			log(faction:name() .. " researched " .. TRACKED_TECHS[tech])
			if tech == BATTLE_AS_BUSINESS then
				refresh_black_arks(faction, "research")
			elseif tech == CAMPAIGN_VETERANS then
				update_campaign_veterans(faction, "research")
			elseif tech == SUPREMACY then
				refresh_black_arks(faction, "research", BLACK_ARK_SIGHT_BUNDLE, "Black Ark sight")
			end
		end)
		if not ok then
			log("ERROR after research: " .. tostring(err))
		end
	end, true)

core:add_listener("druchii_tech_black_arks_turn", "FactionTurnStart",
	function(context)
		return is_dark_elf(context:faction()) and has_tech(context:faction(), BATTLE_AS_BUSINESS)
	end,
	function(context)
		local ok, err = pcall(refresh_black_arks, context:faction(), "turn start")
		if not ok then
			log("ERROR refreshing Black Arks: " .. tostring(err))
		end
	end, true)

core:add_listener("druchii_tech_black_ark_sight_turn", "FactionTurnStart",
	function(context)
		return is_dark_elf(context:faction()) and has_tech(context:faction(), SUPREMACY)
	end,
	function(context)
		local ok, err = pcall(refresh_black_arks, context:faction(), "turn start", BLACK_ARK_SIGHT_BUNDLE, "Black Ark sight")
		if not ok then
			log("ERROR refreshing Black Ark sight: " .. tostring(err))
		end
	end, true)

core:add_listener("druchii_tech_raiding_slaves", "PooledResourceChanged",
	function(context)
		if context:amount() <= 0 or not context:has_faction() or not is_dark_elf(context:faction()) then
			return false
		end
		local resource, factor = context:resource(), context:factor()
		return not resource:is_null_interface() and resource:key() == SLAVES_KEY
			and factor and not factor:is_null_interface() and factor:key() == "raiding"
			and has_tech(context:faction(), BATTLE_AS_BUSINESS)
	end,
	function(context)
		local ok, err = pcall(function()
			local bonus = math.ceil(context:amount() * RAIDING_RATE)
			cm:pooled_resource_factor_transaction(context:resource(), RAIDING_FACTOR, bonus)
			log("Druchii Slave Raids: " .. context:faction():name() .. " raided " .. context:amount() .. " slaves -> +" .. bonus)
		end)
		if not ok then
			log("ERROR in raiding slaves bonus: " .. tostring(err))
		end
	end, true)

---------------------------------------------------------------------------
-- City Guard (Upgrade II, author 2026-12-01)
---------------------------------------------------------------------------
-- When a Dark Elf faction that has Upgrade II defends a settlement, its defending forces in that battle (the
-- settlement's garrison and its armies on the defending side) get the force bundle druchii_tech_bundle_city_guard:
-- Formation Attack for Bleakswords, Darkshards and Dreadspears (+ The Hellebronai, The Bolt-fiends) and ammunition
-- +20% for Darkshards. Applied at PendingBattle, then cm:update_pending_battle() (as Morathi's sorcery in the Cult
-- mod and CA's chaos invasion script); removed after the battle, and it expires after 1 turn in any case.
-- The game's battle contexts can't combine "these units" with "defending a settlement", hence the script.
-- Not on turn 1 (the turn-1 rule of these mods: no character reads during the first turn).
local CITY_GUARD_BUNDLE = "druchii_tech_bundle_city_guard"
local city_guard_forces = {}   -- force cqis given the bundle for the current battle

local function city_guard_add(force, label)
	if not force or force:is_null_interface() then
		return
	end
	local cqi = force:command_queue_index()
	if city_guard_forces[cqi] then
		return
	end
	cm:apply_effect_bundle_to_force(CITY_GUARD_BUNDLE, cqi, 1)
	city_guard_forces[cqi] = true
	log("City Guard: " .. label .. " (force " .. cqi .. ")")
end

core:add_listener("druchii_tech_city_guard_battle", "PendingBattle", true,
	function()
		if cm:model():turn_number() < 2 then
			return
		end
		local ok, err = pcall(function()
			local pb = cm:model():pending_battle()
			if not pb:has_contested_garrison() then
				return                                   -- not a settlement battle
			end
			local garrison = pb:contested_garrison()
			local faction = garrison:faction()
			if not is_dark_elf(faction) or not has_tech(faction, CITY_GUARD_TECH) then
				return
			end
			local name = faction:name()
			log("City Guard: " .. name .. " defends " .. garrison:region():name())
			local ok_g, err_g = pcall(function() city_guard_add(garrison:army(), "garrison") end)
			if not ok_g then
				log("City Guard: garrison army not reachable: " .. tostring(err_g))
			end
			local defenders = {}
			if pb:has_defender() then
				defenders[#defenders + 1] = pb:defender()
			end
			local secondary = pb:secondary_defenders()
			for i = 0, secondary:num_items() - 1 do
				defenders[#defenders + 1] = secondary:item_at(i)
			end
			for _, character in ipairs(defenders) do
				if not character:is_null_interface() and character:faction():name() == name and character:has_military_force() then
					city_guard_add(character:military_force(), "defending army")
				end
			end
			if next(city_guard_forces) then
				cm:update_pending_battle()
			end
		end)
		if not ok then
			log("ERROR in City Guard: " .. tostring(err))
		end
	end, true)

core:add_listener("druchii_tech_city_guard_cleanup", "BattleCompleted", true,
	function()
		for cqi in pairs(city_guard_forces) do
			pcall(function() cm:remove_effect_bundle_from_force(CITY_GUARD_BUNDLE, cqi) end)
		end
		if next(city_guard_forces) then
			log("City Guard: removed after the battle")
		end
		city_guard_forces = {}
	end, true)

---------------------------------------------------------------------------
-- Frontier Punishment Duty (Era 3 Society, druchii_tech_def_2_3_1, author 2026-12-01)
---------------------------------------------------------------------------
-- 1. Upkeep -5% for the units of every army led by a generic Dreadlord (male or female): the force bundle
--    druchii_tech_bundle_dreadlord_upkeep, refreshed at the faction's turn start for 2 turns and taken off armies
--    whose general is no longer a Dreadlord. All Dark Elf factions with the tech.
-- 2. The northern watchtowers of Naggaroth (Dargoth, Kauark, Nagrar, Shagrath; Ghrond excluded) get +50% campaign
--    line of sight (region bundle druchii_tech_bundle_watchtower_sight) while held by a HUMAN Dark Elf player with
--    the tech, or by one of that player's vassals. Checked at the player's turn start; removed when no longer held.
-- Characters are only read from turn 2 (the turn-1 rule of these mods).
local DREADLORD_UPKEEP_BUNDLE = "druchii_tech_bundle_dreadlord_upkeep"
local DREADLORD_SUBTYPES = { wh2_main_def_dreadlord = true, wh2_main_def_dreadlord_fem = true }
local WATCHTOWER_SIGHT_BUNDLE = "druchii_tech_bundle_watchtower_sight"
local WATCHTOWER_REGIONS = {
	"wh3_main_combi_region_dargoth", "wh3_main_combi_region_kauark",
	"wh3_main_combi_region_nagrar", "wh3_main_combi_region_shagrath",
}

local function refresh_dreadlord_upkeep(faction, reason)
	local forces = faction:military_force_list()
	local given = 0
	for i = 0, forces:num_items() - 1 do
		local force = forces:item_at(i)
		if not force:is_armed_citizenry() then
			local led = force:has_general() and DREADLORD_SUBTYPES[force:general_character():character_subtype_key()]
			if led then
				cm:apply_effect_bundle_to_force(DREADLORD_UPKEEP_BUNDLE, force:command_queue_index(), 2)
				given = given + 1
			elseif force:has_effect_bundle(DREADLORD_UPKEEP_BUNDLE) then
				cm:remove_effect_bundle_from_force(DREADLORD_UPKEEP_BUNDLE, force:command_queue_index())
			end
		end
	end
	log("Frontier Punishment Duty (" .. reason .. "): " .. faction:name() .. ", " .. given .. " Dreadlord army(ies) upkeep -5%")
end

local function held_by(region, player)
	if region:is_null_interface() or region:is_abandoned() then
		return false
	end
	local owner = region:owning_faction()
	if owner:is_null_interface() then
		return false
	end
	if owner:name() == player:name() then
		return true
	end
	local ok, vassal = pcall(function() return owner:is_vassal_of(player) end)
	return ok and vassal == true
end

local function refresh_watchtowers(player, reason)
	for _, key in ipairs(WATCHTOWER_REGIONS) do
		local region = cm:get_region(key)
		if region and not region:is_null_interface() then
			local held = held_by(region, player)
			local has = region:has_effect_bundle(WATCHTOWER_SIGHT_BUNDLE)
			if held and not has then
				cm:apply_effect_bundle_to_region(WATCHTOWER_SIGHT_BUNDLE, key, 0)
				log("Frontier Punishment Duty (" .. reason .. "): watchtower sight on " .. key)
			elseif not held and has then
				cm:remove_effect_bundle_from_region(WATCHTOWER_SIGHT_BUNDLE, key)
				log("Frontier Punishment Duty (" .. reason .. "): watchtower sight off " .. key)
			end
		end
	end
end

update_campaign_veterans = function(faction, reason)
	if cm:model():turn_number() < 2 then
		return
	end
	local ok, err = pcall(refresh_dreadlord_upkeep, faction, reason)
	if not ok then
		log("ERROR in Frontier Punishment Duty upkeep: " .. tostring(err))
	end
	if faction:is_human() then
		ok, err = pcall(refresh_watchtowers, faction, reason)
		if not ok then
			log("ERROR in Frontier Punishment Duty watchtowers: " .. tostring(err))
		end
	end
end

core:add_listener("druchii_tech_campaign_veterans_turn", "FactionTurnStart",
	function(context)
		return is_dark_elf(context:faction()) and has_tech(context:faction(), CAMPAIGN_VETERANS)
	end,
	function(context)
		update_campaign_veterans(context:faction(), "turn start")
	end, true)

---------------------------------------------------------------------------
-- Mounted characters (v32, author 2026-12-01)
---------------------------------------------------------------------------
-- A character shares one unit card across all his mounts, and a tech's tooltip draws a card for every unit its
-- effects name. So the tech effects name only the first variant (Dreadlord, female Dreadlord, Master, Death Hag on
-- foot), and the other mounts get the same bonus from a force bundle: druchii_tech_bundle_mounts_<tech>, put on
-- every army of a Dark Elf faction that has the tech, at its turn start for 2 turns and right after the research.
-- Army work only (no characters read), so it is safe on any turn.
local MOUNT_TECHS = {
	druchii_tech_def_2_3_1 = "druchii_tech_bundle_mounts_def_2_3_1",    -- Frontier Punishment Duty: leadership
	druchii_tech_def_2_3_2 = "druchii_tech_bundle_mounts_def_2_3_2",    -- Khainite Fervour: Death Hag speed
	wh2_main_tech_def_2_1_1 = "druchii_tech_bundle_mounts_def_2_1_1",   -- Black Iron Armour: armour
}

local function refresh_mounts(faction, tech, reason)
	local bundle = MOUNT_TECHS[tech]
	local forces = faction:military_force_list()
	local count = 0
	for i = 0, forces:num_items() - 1 do
		local force = forces:item_at(i)
		if not force:is_armed_citizenry() then
			cm:apply_effect_bundle_to_force(bundle, force:command_queue_index(), 2)
			count = count + 1
		end
	end
	log("Mounted characters (" .. reason .. "): " .. faction:name() .. ", " .. tech .. " on " .. count .. " army(ies)")
end

core:add_listener("druchii_tech_mounts_research", "ResearchCompleted",
	function(context)
		return is_dark_elf(context:faction()) and MOUNT_TECHS[context:technology()] ~= nil
	end,
	function(context)
		local ok, err = pcall(function()
			local faction, tech = context:faction(), context:technology()
			cm:set_saved_value("druchii_tech_" .. tech .. "_" .. faction:name(), true)
			refresh_mounts(faction, tech, "research")
		end)
		if not ok then
			log("ERROR in mounted characters (research): " .. tostring(err))
		end
	end, true)

core:add_listener("druchii_tech_mounts_turn", "FactionTurnStart",
	function(context)
		return is_dark_elf(context:faction())
	end,
	function(context)
		local faction = context:faction()
		for tech in pairs(MOUNT_TECHS) do
			local ok, err = pcall(function()
				if has_tech(faction, tech) then
					refresh_mounts(faction, tech, "turn start")
				end
			end)
			if not ok then
				log("ERROR in mounted characters (" .. tech .. "): " .. tostring(err))
			end
		end
	end, true)

-- v48: an army raised during the turn (a newly recruited lord) gets the mount bundles at once, not next turn.
core:add_listener("druchii_tech_mounts_new_army", "MilitaryForceCreated",
	function(context)
		local force = context:military_force_created()
		return not force:is_null_interface() and is_dark_elf(force:faction()) and not force:is_armed_citizenry()
	end,
	function(context)
		local ok, err = pcall(function()
			local force = context:military_force_created()
			local faction = force:faction()
			for tech, bundle in pairs(MOUNT_TECHS) do
				if has_tech(faction, tech) then
					cm:apply_effect_bundle_to_force(bundle, force:command_queue_index(), 2)
				end
			end
			log("Mounted characters (new army): " .. faction:name() .. ", force " .. force:command_queue_index())
		end)
		if not ok then
			log("ERROR in mounted characters (new army): " .. tostring(err))
		end
	end, true)

-- The Exiles (Era 4 Beasts & Plunder, v56, author 2026-12-06): per-unit army bonuses. No data mechanism counts units
-- in an army, so each army of a Dark Elf faction with the tech carries a custom force bundle (druchii_tech_bundle_exiles)
-- whose values follow its units: per Dark Riders unit campaign line of sight +5% (on the general) and ambush defence
-- chance +5%; per Shades unit ambush success chance +3%. The bundle is removed from an army with neither.
-- Refreshed at the faction's turn start, right after the research, when an army is raised, when units are trained,
-- and when a human player selects an army (catches units moved between armies). Army work only.
local EXILES = "druchii_tech_def_3_2_2"
local EXILES_BUNDLE = "druchii_tech_bundle_exiles"
local EXILES_RIDERS = {
	wh2_main_def_cav_dark_riders_0 = true, wh2_main_def_cav_dark_riders_1 = true, wh2_main_def_cav_dark_riders_2 = true,
	wh2_dlc10_def_cav_raven_heralds_ror_0 = true,
}
local EXILES_SHADES = { wh2_main_def_inf_shades_0 = true, wh2_main_def_inf_shades_1 = true, wh2_main_def_inf_shades_2 = true }
local EXILES_PER_RIDER, EXILES_PER_SHADE = 5, 3

local function exiles_refresh_force(force)
	if force:is_null_interface() or force:is_armed_citizenry() then
		return 0, 0
	end
	local riders, shades = 0, 0
	local units = force:unit_list()
	for i = 0, units:num_items() - 1 do
		local key = units:item_at(i):unit_key()
		if EXILES_RIDERS[key] then
			riders = riders + 1
		elseif EXILES_SHADES[key] then
			shades = shades + 1
		end
	end
	local cqi = force:command_queue_index()
	if force:has_effect_bundle(EXILES_BUNDLE) then
		cm:remove_effect_bundle_from_force(EXILES_BUNDLE, cqi)
	end
	if riders + shades == 0 then
		return 0, 0
	end
	local bundle = cm:create_new_custom_effect_bundle(EXILES_BUNDLE)
	if riders > 0 then
		bundle:add_effect("wh_main_effect_agent_field_line_of_sight_mod", "force_to_general_own", riders * EXILES_PER_RIDER)
		bundle:add_effect("wh_main_effect_force_army_campaign_ambush_defence_success_chance", "force_to_force_own",
			riders * EXILES_PER_RIDER)
	end
	if shades > 0 then
		bundle:add_effect("wh_main_effect_force_army_campaign_ambush_attack_success_chance", "force_to_force_own",
			shades * EXILES_PER_SHADE)
	end
	bundle:set_duration(0)
	cm:apply_custom_effect_bundle_to_force(bundle, force)
	return riders, shades
end

local function exiles_refresh_faction(faction, reason)
	local forces = faction:military_force_list()
	local armies = 0
	for i = 0, forces:num_items() - 1 do
		local riders, shades = exiles_refresh_force(forces:item_at(i))
		if riders + shades > 0 then
			armies = armies + 1
		end
	end
	log("The Exiles (" .. reason .. "): " .. faction:name() .. ", bundle on " .. armies .. " army(ies)")
end

local function exiles_safe(label, fn)
	local ok, err = pcall(fn)
	if not ok then
		log("ERROR in The Exiles (" .. label .. "): " .. tostring(err))
	end
end

core:add_listener("druchii_tech_exiles_research", "ResearchCompleted",
	function(context)
		return is_dark_elf(context:faction()) and context:technology() == EXILES
	end,
	function(context)
		exiles_safe("research", function()
			local faction = context:faction()
			cm:set_saved_value("druchii_tech_" .. EXILES .. "_" .. faction:name(), true)
			exiles_refresh_faction(faction, "research")
		end)
	end, true)

core:add_listener("druchii_tech_exiles_turn", "FactionTurnStart",
	function(context)
		return is_dark_elf(context:faction())
	end,
	function(context)
		exiles_safe("turn start", function()
			local faction = context:faction()
			if has_tech(faction, EXILES) then
				exiles_refresh_faction(faction, "turn start")
			end
		end)
	end, true)

local function exiles_refresh_one(force, label)
	exiles_safe(label, function()
		if force and not force:is_null_interface() and is_dark_elf(force:faction()) and has_tech(force:faction(), EXILES) then
			local riders, shades = exiles_refresh_force(force)
			if label == "army selected" then
				return                                  -- no log line on every click
			end
			log("The Exiles (" .. label .. "): force " .. force:command_queue_index() .. ", " .. riders
				.. " Dark Riders, " .. shades .. " Shades")
		end
	end)
end

core:add_listener("druchii_tech_exiles_new_army", "MilitaryForceCreated", true,
	function(context)
		exiles_refresh_one(context:military_force_created(), "new army")
	end, true)

core:add_listener("druchii_tech_exiles_unit_trained", "UnitTrained", true,
	function(context)
		local unit = context:unit()
		if unit and not unit:is_null_interface() and unit:has_military_force() then
			exiles_refresh_one(unit:military_force(), "unit trained")
		end
	end, true)

core:add_listener("druchii_tech_exiles_selected", "CharacterSelected",
	function(context)
		local character = context:character()
		return character:has_military_force() and character:faction():is_human()
	end,
	function(context)
		exiles_refresh_one(context:character():military_force(), "army selected")
	end, true)

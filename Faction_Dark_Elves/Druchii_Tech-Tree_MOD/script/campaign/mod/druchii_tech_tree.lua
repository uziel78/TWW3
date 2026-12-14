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
-- The Cult's Chains of Velvet (druchii_tech_cult_def_0_3_3, author 2026-12-12): +50% of every raiding slave gain, same
-- factor. The Cult has no Battle as Business (its node is the Cult's Merchants of Flesh), so the rates never stack in practice.
local RAIDING_TECH_RATES = {
	{ tech = BATTLE_AS_BUSINESS, rate = RAIDING_RATE },
	{ tech = "druchii_tech_cult_def_0_3_3", rate = 0.5 },
}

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

local function raiding_rate(faction)
	local rate = 0
	for _, t in ipairs(RAIDING_TECH_RATES) do
		if has_tech(faction, t.tech) then
			rate = rate + t.rate
		end
	end
	return rate
end

core:add_listener("druchii_tech_raiding_slaves", "PooledResourceChanged",
	function(context)
		if context:amount() <= 0 or not context:has_faction() or not is_dark_elf(context:faction()) then
			return false
		end
		local resource, factor = context:resource(), context:factor()
		return not resource:is_null_interface() and resource:key() == SLAVES_KEY
			and factor and not factor:is_null_interface() and factor:key() == "raiding"
			and raiding_rate(context:faction()) > 0
	end,
	function(context)
		local ok, err = pcall(function()
			local bonus = math.ceil(context:amount() * raiding_rate(context:faction()))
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
	-- 2026-12-14: the Cult's The Sorceress's Pupils: ward save for the Cultist of Slaanesh's second variant (the tech
	-- names only her first, so her picture shows once)
	druchii_tech_cult_def_0_3_2 = "druchii_tech_bundle_mounts_cult_def_0_3_2",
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


---------------------------------------------------------------------------
-- Supremacy of the Seas (Era 4 Beasts & Plunder, v57, author 2026-12-07): Kharibdyss unit capacity +1 per Black Ark
-- of the faction. No data mechanism counts Black Arks, so a Dark Elf faction with the tech carries a custom faction
-- bundle (druchii_tech_bundle_supremacy_of_the_seas) whose unit-cap effect equals its number of Black Arks (forces of
-- type SEA_LOCKED_HORDE). The bundle is removed while the faction has none. Refreshed at the faction's turn start,
-- right after the research and when a Black Ark is raised; a lost Black Ark counts from the next turn start.
-- Faction work only (no characters).
local SEAS = "druchii_tech_def_3_2_3"
local SEAS_BUNDLE = "druchii_tech_bundle_supremacy_of_the_seas"
local SEAS_CAP_EFFECT = "druchii_tech_effect_kharibdyss_cap_per_black_ark"

local function seas_count_black_arks(faction)
	local forces = faction:military_force_list()
	local count = 0
	for i = 0, forces:num_items() - 1 do
		if forces:item_at(i):force_type():key() == BLACK_ARK_FORCE_TYPE then
			count = count + 1
		end
	end
	return count
end

local function seas_refresh(faction, reason)
	local arks = seas_count_black_arks(faction)
	if faction:has_effect_bundle(SEAS_BUNDLE) then
		cm:remove_effect_bundle(SEAS_BUNDLE, faction:name())
	end
	if arks > 0 then
		local bundle = cm:create_new_custom_effect_bundle(SEAS_BUNDLE)
		bundle:add_effect(SEAS_CAP_EFFECT, "faction_to_faction_own_unseen", arks)
		bundle:set_duration(0)
		cm:apply_custom_effect_bundle_to_faction(bundle, faction)
	end
	log("Supremacy of the Seas (" .. reason .. "): " .. faction:name() .. ", " .. arks
		.. " Black Ark(s), Kharibdyss capacity +" .. arks)
end

local function seas_safe(label, fn)
	local ok, err = pcall(fn)
	if not ok then
		log("ERROR in Supremacy of the Seas (" .. label .. "): " .. tostring(err))
	end
end

core:add_listener("druchii_tech_seas_research", "ResearchCompleted",
	function(context)
		return is_dark_elf(context:faction()) and context:technology() == SEAS
	end,
	function(context)
		seas_safe("research", function()
			local faction = context:faction()
			cm:set_saved_value("druchii_tech_" .. SEAS .. "_" .. faction:name(), true)
			seas_refresh(faction, "research")
		end)
	end, true)

core:add_listener("druchii_tech_seas_turn", "FactionTurnStart",
	function(context)
		return is_dark_elf(context:faction())
	end,
	function(context)
		seas_safe("turn start", function()
			local faction = context:faction()
			if has_tech(faction, SEAS) then
				seas_refresh(faction, "turn start")
			end
		end)
	end, true)

core:add_listener("druchii_tech_seas_new_ark", "MilitaryForceCreated",
	function(context)
		local force = context:military_force_created()
		return force and not force:is_null_interface() and force:force_type():key() == BLACK_ARK_FORCE_TYPE
	end,
	function(context)
		seas_safe("new Black Ark", function()
			local faction = context:military_force_created():faction()
			if is_dark_elf(faction) and has_tech(faction, SEAS) then
				seas_refresh(faction, "new Black Ark")
			end
		end)
	end, true)


---------------------------------------------------------------------------
-- Death Night Cometh! (Era 4 Society, v64, author 2026-12-07): while CA's Sacrifice to Khaine bundle is on a Dark Elf
-- faction that has the tech, the faction carries druchii_tech_bundle_death_night_cometh (Khainite Assassin hero action
-- success chance +20%, Stalk for Witch Elves). Checked at the faction's turn start, after any rite completes (a moment
-- later, once CA's bundle is on) and right after the research; the bundle goes when the rite's bundle is gone.
-- Faction work only (no characters).
local DEATH_NIGHT = "druchii_tech_def_3_3_3"
local DEATH_NIGHT_BUNDLE = "druchii_tech_bundle_death_night_cometh"
local KHAINE_RITE_BUNDLE = "wh2_main_ritual_def_khaine"
-- v67 (author 2026-12-07): Brides of Khaine (druchii_tech_def_3_3_2, v68 name; was Placeholder 3) works the same way: its bundle (charge +20% for Witch
-- Elves, Sisters of Slaughter, Death Hags and Hellebron; v69 + armour-piercing +20%) is on while Sacrifice to Khaine is active.
local KHAINE_RITE_TECHS = {
	{ tech = DEATH_NIGHT, bundle = DEATH_NIGHT_BUNDLE, label = "Death Night Cometh!" },
	{ tech = "druchii_tech_def_3_3_2", bundle = "druchii_tech_bundle_khaine_rite_charge", label = "Brides of Khaine" },
}

local function death_night_refresh(faction, reason)
	if not is_dark_elf(faction) or faction:is_dead() then
		return
	end
	local rite = faction:has_effect_bundle(KHAINE_RITE_BUNDLE)
	for _, t in ipairs(KHAINE_RITE_TECHS) do
		local active = rite and has_tech(faction, t.tech)
		local has = faction:has_effect_bundle(t.bundle)
		if active and not has then
			cm:apply_effect_bundle(t.bundle, faction:name(), 0)
			log(t.label .. " (" .. reason .. "): " .. faction:name() .. ", Sacrifice to Khaine active, bundle on")
		elseif has and not active then
			cm:remove_effect_bundle(t.bundle, faction:name())
			log(t.label .. " (" .. reason .. "): " .. faction:name() .. ", Sacrifice to Khaine over, bundle off")
		end
	end
end

local function death_night_safe(label, fn)
	local ok, err = pcall(fn)
	if not ok then
		log("ERROR in Death Night Cometh! (" .. label .. "): " .. tostring(err))
	end
end

core:add_listener("druchii_tech_death_night_turn", "FactionTurnStart",
	function(context)
		return is_dark_elf(context:faction())
	end,
	function(context)
		death_night_safe("turn start", function()
			death_night_refresh(context:faction(), "turn start")
		end)
	end, true)

core:add_listener("druchii_tech_death_night_research", "ResearchCompleted",
	function(context)
		if not is_dark_elf(context:faction()) then
			return false
		end
		for _, t in ipairs(KHAINE_RITE_TECHS) do
			if context:technology() == t.tech then
				return true
			end
		end
		return false
	end,
	function(context)
		death_night_safe("research", function()
			local faction = context:faction()
			cm:set_saved_value("druchii_tech_" .. context:technology() .. "_" .. faction:name(), true)
			death_night_refresh(faction, "research")
		end)
	end, true)

core:add_listener("druchii_tech_death_night_rite", "RitualCompletedEvent",
	true,
	function()
		-- Any rite: a moment later, once its bundle is on, every Dark Elf faction is checked (cheap, and no reliance on
		-- the event's accessors).
		cm:callback(function()
			death_night_safe("rite completed", function()
				local factions = cm:model():world():faction_list()
				for i = 0, factions:num_items() - 1 do
					death_night_refresh(factions:item_at(i), "rite completed")
				end
			end)
		end, 0.5)
	end, true)

cm:add_first_tick_callback(function()
	death_night_safe("first tick", function()
		local factions = cm:model():world():faction_list()
		for i = 0, factions:num_items() - 1 do
			death_night_refresh(factions:item_at(i), "first tick")
		end
	end)
end)


---------------------------------------------------------------------------
-- Era 5 (v60, author 2026-12-07): the Era 5 gate (druchii_tech_def_4_0_0) can only be researched while the faction
-- holds Lothern, capital of Eataine. CA's tech lock (cm:lock_technology / cm:unlock_technology, as the Beastmen
-- Herdstone techs; the red lock reason is a technology_script_lock_reasons row). Checked for every Dark Elf faction on
-- the first tick, at each of its turn starts and when Lothern changes hands. Once researched it stays researched, even
-- if Lothern is lost later. If the campaign has no Lothern region the gate is left unlocked. Faction work only.
local ERA5_GATE = "druchii_tech_def_4_0_0"
-- The Cult of Pleasure has its own copy of the gate (author 2026-12-07, build_tech_tree.py "Cult of Pleasure versions":
-- it needs the Cult's Cult of Khaine Ascends *), on the same spot; the Cult's gate gets the same lock.
local ERA5_GATE_CULT = "druchii_tech_cult_def_4_0_0"
local CULT_OF_PLEASURE = "wh2_main_def_cult_of_pleasure"
-- v63 (author 2026-12-07): Era 5 is TBA, so the gate stays locked for every faction, Lothern or not. Set to false to
-- bring back the Lothern lock (and restore its lock reason text in build_tech_tree.py).
local ERA5_CLOSED = true
-- v72 (author 2026-12-07): while ERA5_CLOSED, the twelve techs below the gate are locked too (padlock, "TBA" reason).
-- When it is set to false they are unlocked again and the gate alone follows Lothern.
local ERA5_TECHS = {}
for b = 1, 3 do
	for i = 0, 3 do
		table.insert(ERA5_TECHS, "druchii_tech_def_4_" .. b .. "_" .. i)
	end
end
local LOTHERN_REGION = "wh3_main_combi_region_lothern"

local function era5_holds_lothern(faction)
	local region = cm:get_region(LOTHERN_REGION)
	if not region or region:is_null_interface() then
		return nil                                      -- no Lothern in this campaign
	end
	return not region:is_abandoned() and region:owning_faction():name() == faction:name()
end

local function era5_update(faction, reason)
	if not is_dark_elf(faction) or faction:is_dead() then
		return
	end
	local key = faction:name()
	local gate = key == CULT_OF_PLEASURE and ERA5_GATE_CULT or ERA5_GATE
	if ERA5_CLOSED then
		cm:lock_technology(key, gate)
		for _, tech in ipairs(ERA5_TECHS) do
			cm:lock_technology(key, tech)
		end
		if reason == "first tick" then
			log("Era 5 (" .. reason .. "): " .. key .. ", all Era 5 techs locked (Era 5 is TBA)")
		end
		return
	end
	if reason == "first tick" then
		for _, tech in ipairs(ERA5_TECHS) do
			cm:unlock_technology(key, tech)             -- undo the v72 lock on saves from then
		end
	end
	if has_tech(faction, gate) then
		return
	end
	local holds = era5_holds_lothern(faction)
	local was_open = cm:get_saved_value("druchii_tech_era5_open_" .. key) == true
	if holds == false then
		cm:lock_technology(key, gate)
		if was_open or reason == "first tick" then
			log("Era 5 (" .. reason .. "): " .. key .. " does not hold Lothern, gate locked")
		end
		cm:set_saved_value("druchii_tech_era5_open_" .. key, false)
	else
		cm:unlock_technology(key, gate)
		if not was_open then
			log("Era 5 (" .. reason .. "): " .. key .. (holds and " holds Lothern, gate unlocked" or " (no Lothern region), gate unlocked"))
		end
		cm:set_saved_value("druchii_tech_era5_open_" .. key, true)
	end
end

local function era5_safe(label, fn)
	local ok, err = pcall(fn)
	if not ok then
		log("ERROR in Era 5 (" .. label .. "): " .. tostring(err))
	end
end

cm:add_first_tick_callback(function()
	era5_safe("first tick", function()
		local factions = cm:model():world():faction_list()
		for i = 0, factions:num_items() - 1 do
			era5_update(factions:item_at(i), "first tick")
		end
	end)
end)

core:add_listener("druchii_tech_era5_turn", "FactionTurnStart",
	function(context)
		return is_dark_elf(context:faction())
	end,
	function(context)
		era5_safe("turn start", function()
			era5_update(context:faction(), "turn start")
		end)
	end, true)

core:add_listener("druchii_tech_era5_lothern", "RegionFactionChangeEvent",
	function(context)
		return context:region():name() == LOTHERN_REGION
	end,
	function()
		-- A moment later, once the new owner is in place; every Dark Elf faction (the old owner may be one).
		cm:callback(function()
			era5_safe("Lothern changed hands", function()
				local factions = cm:model():world():faction_list()
				for i = 0, factions:num_items() - 1 do
					era5_update(factions:item_at(i), "Lothern changed hands")
				end
			end)
		end, 0.5)
	end, true)

-- The Cult's The Sorceress's Pupils (druchii_tech_cult_def_0_3_2, author 2026-12-12): Slaanesh corruption +1 from each
-- Slaanesh Sorceress and Supreme Sorceress (the Cult-Characters pack's subtypes). The effect needs a character source,
-- so the script puts a permanent character bundle on each of them, at turn start and right after the research.
-- Never on turn 1 (no character changes on the first turn); turn 2's turn start catches up.
local PUPILS_TECH = "druchii_tech_cult_def_0_3_2"
local PUPILS_BUNDLE = "druchii_tech_bundle_cult_pupils_corruption"
local PUPILS_SUBTYPES = {
	druchii_cult_sorceress_slaanesh = true,
	druchii_cult_supreme_sorceress_slaanesh = true,
}

local function pupils_refresh(faction, reason)
	if cm:model():turn_number() <= 1 or not is_dark_elf(faction) or faction:is_dead() then
		return
	end
	if not has_tech(faction, PUPILS_TECH) then
		return
	end
	local added = 0
	local characters = faction:character_list()
	for i = 0, characters:num_items() - 1 do
		local character = characters:item_at(i)
		if PUPILS_SUBTYPES[character:character_subtype_key()] and not character:is_wounded()
			and not character:has_effect_bundle(PUPILS_BUNDLE) then
			cm:apply_effect_bundle_to_character(PUPILS_BUNDLE, character, 0)
			added = added + 1
		end
	end
	if added > 0 then
		log("The Sorceress's Pupils (" .. reason .. "): " .. faction:name() .. ", corruption bundle on " .. added
			.. " Slaanesh Sorceress(es)")
	end
end

local function pupils_safe(label, fn)
	local ok, err = pcall(fn)
	if not ok then
		log("ERROR in The Sorceress's Pupils (" .. label .. "): " .. tostring(err))
	end
end

core:add_listener("druchii_tech_pupils_turn", "FactionTurnStart",
	function(context)
		return is_dark_elf(context:faction())
	end,
	function(context)
		pupils_safe("turn start", function()
			pupils_refresh(context:faction(), "turn start")
		end)
	end, true)

core:add_listener("druchii_tech_pupils_research", "ResearchCompleted",
	function(context)
		return context:technology() == PUPILS_TECH and is_dark_elf(context:faction())
	end,
	function(context)
		pupils_safe("research", function()
			local faction = context:faction()
			cm:set_saved_value("druchii_tech_" .. PUPILS_TECH .. "_" .. faction:name(), true)
			pupils_refresh(faction, "research")
		end)
	end, true)

-- The Cult's Secrets of the Convent (druchii_tech_cult_def_1_3_0, author 2026-12-14): research rate +12 for each Book
-- of Nagash the faction's armies hold. CA's Books of Nagash script keeps the owner of each book and counts them per
-- faction (get_count_of_books_owned_by_faction; also saved as books_of_nagash_count_<faction>). One faction bundle per
-- count (druchii_tech_bundle_cult_books_1 .. _9, +12 each step; flat, not %); the matching one is put on, the others taken off.
-- Refreshed at turn start, right after the research and whenever CA's script reports a book changing hands.
local BOOKS_TECH = "druchii_tech_cult_def_1_3_0"
local BOOKS_BUNDLE_PREFIX = "druchii_tech_bundle_cult_books_"
local BOOKS_MAX = 9

local function books_count(faction)
	local ok, count = pcall(function() return get_count_of_books_owned_by_faction(faction:name()) end)
	if ok and type(count) == "number" then
		return count
	end
	return cm:get_saved_value("books_of_nagash_count_" .. faction:name()) or 0
end

local function books_refresh(faction, reason)
	if not is_dark_elf(faction) or faction:is_dead() then
		return
	end
	local count = has_tech(faction, BOOKS_TECH) and math.min(books_count(faction), BOOKS_MAX) or 0
	local changed = false
	for n = 1, BOOKS_MAX do
		local key = BOOKS_BUNDLE_PREFIX .. n
		local has = faction:has_effect_bundle(key)
		if n == count and not has then
			cm:apply_effect_bundle(key, faction:name(), 0)
			changed = true
		elseif n ~= count and has then
			cm:remove_effect_bundle(key, faction:name())
			changed = true
		end
	end
	if changed then
		log("Secrets of the Convent (" .. reason .. "): " .. faction:name() .. " holds " .. count
			.. " Book(s) of Nagash -> research +" .. (count * 12))
	end
end

local function books_safe(label, fn)
	local ok, err = pcall(fn)
	if not ok then
		log("ERROR in Secrets of the Convent (" .. label .. "): " .. tostring(err))
	end
end

core:add_listener("druchii_tech_books_turn", "FactionTurnStart",
	function(context)
		return is_dark_elf(context:faction())
	end,
	function(context)
		books_safe("turn start", function()
			books_refresh(context:faction(), "turn start")
		end)
	end, true)

core:add_listener("druchii_tech_books_research", "ResearchCompleted",
	function(context)
		return context:technology() == BOOKS_TECH and is_dark_elf(context:faction())
	end,
	function(context)
		books_safe("research", function()
			local faction = context:faction()
			cm:set_saved_value("druchii_tech_" .. BOOKS_TECH .. "_" .. faction:name(), true)
			books_refresh(faction, "research")
		end)
	end, true)

-- CA fires this (one tick after the count is updated) whenever a faction's books change.
core:add_listener("druchii_tech_books_changed", "ScriptEventBookOfNagashUpdated", true,
	function(context)
		books_safe("book changed hands", function()
			local factions = cm:model():world():faction_list()
			for i = 0, factions:num_items() - 1 do
				local faction = factions:item_at(i)
				if is_dark_elf(faction) and not faction:is_dead() and has_tech(faction, BOOKS_TECH) then
					books_refresh(faction, "book changed hands")
				end
			end
		end)
	end, true)

-- The Cult's Revels of the Dark Prince (CA's Festivals of Ruin node, renamed; author 2026-12-14): its effects only while
-- the Cult's Sacrifice to Slaanesh rite lasts. One faction bundle (druchii_tech_bundle_cult_revels: Slaanesh corruption
-- in own and adjacent provinces, leadership and ward save for the Cult's Anointed, Brides, Cultists, Sorceresses and
-- Morathi), put on with the rite bundle's remaining turns, so both end together. Checked when the rite completes, at the
-- Cult's turn start and right after the research.
local REVELS_TECH = "druchii_tech_def_1_3_3_slaanesh"
local REVELS_BUNDLE = "druchii_tech_bundle_cult_revels"
local REVELS_RITE_BUNDLE = "druchii_cult_rite_slaanesh_bundle"   -- Cult pack (build_cult.py section 18)
local REVELS_RITE = "druchii_cult_ritual_slaanesh"
local REVELS_RITE_TURNS = 6                                       -- the rite bundle's duration, if it can't be read
local REVELS_FACTION = "wh2_main_def_cult_of_pleasure"

local function bundle_turns(faction, key)
	local ok, turns = pcall(function()
		local list = faction:effect_bundles()
		for i = 0, list:num_items() - 1 do
			local bundle = list:item_at(i)
			if bundle:key() == key then
				return bundle:duration()
			end
		end
	end)
	if ok then
		return turns
	end
end

local function revels_refresh(faction, reason)
	if faction:is_null_interface() or faction:is_dead() or faction:name() ~= REVELS_FACTION then
		return
	end
	local name = faction:name()
	local turns = 0
	if has_tech(faction, REVELS_TECH) and faction:has_effect_bundle(REVELS_RITE_BUNDLE) then
		turns = bundle_turns(faction, REVELS_RITE_BUNDLE) or REVELS_RITE_TURNS
	end
	if turns > 0 then
		if bundle_turns(faction, REVELS_BUNDLE) ~= turns then
			cm:apply_effect_bundle(REVELS_BUNDLE, name, turns)
			log("Revels of the Dark Prince (" .. reason .. "): " .. name .. ", " .. turns .. " turn(s)")
		end
	elseif faction:has_effect_bundle(REVELS_BUNDLE) then
		cm:remove_effect_bundle(REVELS_BUNDLE, name)
		log("Revels of the Dark Prince (" .. reason .. "): " .. name .. ", rite over, removed")
	end
end

local function revels_safe(label, fn)
	local ok, err = pcall(fn)
	if not ok then
		log("ERROR in Revels of the Dark Prince (" .. label .. "): " .. tostring(err))
	end
end

core:add_listener("druchii_tech_revels_turn", "FactionTurnStart",
	function(context)
		return context:faction():name() == REVELS_FACTION
	end,
	function(context)
		revels_safe("turn start", function()
			revels_refresh(context:faction(), "turn start")
		end)
	end, true)

core:add_listener("druchii_tech_revels_rite", "RitualCompletedEvent",
	function(context)
		return context:succeeded() and context:ritual():ritual_key() == REVELS_RITE
			and context:performing_faction():name() == REVELS_FACTION
	end,
	function()
		-- a moment later, once the rite's payload bundle is on the faction
		cm:callback(function()
			revels_safe("rite", function()
				revels_refresh(cm:get_faction(REVELS_FACTION), "rite")
			end)
		end, 0.5)
	end, true)

core:add_listener("druchii_tech_revels_research", "ResearchCompleted",
	function(context)
		return context:technology() == REVELS_TECH and context:faction():name() == REVELS_FACTION
	end,
	function(context)
		revels_safe("research", function()
			local faction = context:faction()
			cm:set_saved_value("druchii_tech_" .. REVELS_TECH .. "_" .. faction:name(), true)
			revels_refresh(faction, "research")
		end)
	end, true)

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

-- 2026-12-18 (CRASH 16, also CRASH 12): the game's Lua breaks on string.find's fourth (plain) argument: it damages the
-- Lua state and the game crashes soon after (CA's own scripts never use it; their two such lines are commented out,
-- "uncomment if we move to a later version of lua"). Plain-text search with two arguments only, magic characters escaped.
local function contains(text, part)
	return string.find(text, (string.gsub(part, "[%^%$%(%)%%%.%[%]%*%+%-%?]", "%%%0"))) ~= nil
end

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
	-- 2026-12-16: the Cult's Mantles of the Coven: the lore auras of its Sorceresses and Supreme Sorceresses (the bundle
	-- switches the abilities on; the tech itself only shows text lines, so no unit cards)
	druchii_tech_cult_def_2_3_1 = "druchii_tech_bundle_cult_auras",
	druchii_tech_cult_def_3_3_1 = "druchii_tech_bundle_cult_supremacy",   -- Sorcerous Supremacy (2026-12-16)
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

-- 2026-12-18 (CRASH 16): the unit interface has no has_military_force(); the old check raised an error on every unit
-- trained (147 over turns 1-2 of a TEST Cult campaign), and an error escaping an event handler in the released game
-- damages the script state (the turn-2 start crash). CA's own scripts use unit:military_force(); protected besides.
core:add_listener("druchii_tech_exiles_unit_trained", "UnitTrained", true,
	function(context)
		local ok, err = pcall(function()
			local unit = context:unit()
			if not unit or unit:is_null_interface() then
				return
			end
			local force = unit:military_force()
			if force and not force:is_null_interface() then
				exiles_refresh_one(force, "unit trained")
			end
		end)
		if not ok then
			log("ERROR (exiles, unit trained): " .. tostring(err))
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

---------------------------------------------------------------------------
-- The Cult's root tech (2026-12-17, author): the startpos gives every Dark Elf faction the vanilla root
-- (wh2_main_tech_def_0_0_0) researched, but the Cult's node holds its own copy (The Cult Settles,
-- druchii_tech_cult_def_0_0_0), which the startpos doesn't know, so the Cult had to research it. Researched here on the
-- first tick if the Cult doesn't have it yet (new campaigns and older saves alike), with CA's
-- cm:instantly_research_technology, as in CA's wh3_dlc29_vampire_technology.lua. Faction work only.
local CULT_ROOT_TECH = "druchii_tech_cult_def_0_0_0"

-- 2026-12-18 (CRASH 16): once per campaign only (saved value), never again on a later load. The first test campaign
-- logged the research twice (new game, then its reloaded turn-1 autosave), so has_technology did not see it and the
-- tech was pushed in again; the turn-2 crash followed. Whether it took is logged at once and at the Cult's turn start.
local CULT_ROOT_DONE = "druchii_tech_cult_root_done"

cm:add_first_tick_callback(function()
	era5_safe("Cult root tech", function()
		local faction = cm:get_faction(CULT_OF_PLEASURE)
		if not faction or faction:is_null_interface() or faction:is_dead() then
			return
		end
		if cm:get_saved_value(CULT_ROOT_DONE) then
			log("Cult root tech: already done this campaign (has_technology " .. tostring(faction:has_technology(CULT_ROOT_TECH)) .. ")")
			return
		end
		cm:set_saved_value(CULT_ROOT_DONE, true)
		if faction:has_technology(CULT_ROOT_TECH) then
			log("Cult root tech: " .. CULT_ROOT_TECH .. " already researched")
			return
		end
		cm:instantly_research_technology(CULT_OF_PLEASURE, CULT_ROOT_TECH, false)
		log("Cult root tech: " .. CULT_ROOT_TECH .. " researched for " .. CULT_OF_PLEASURE .. " (has_technology now "
			.. tostring(faction:has_technology(CULT_ROOT_TECH)) .. ")")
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

-- The Cult's Seductive Diplomacy (druchii_tech_cult_def_2_3_0; 2026-12-12 to 12-15 The Sorceress's Pupils, author): Slaanesh corruption +1 from each
-- Slaanesh Sorceress and Supreme Sorceress (the Cult-Characters pack's subtypes). The effect needs a character source,
-- so the script puts a permanent character bundle on each of them, at turn start and right after the research.
-- Never on turn 1 (no character changes on the first turn); turn 2's turn start catches up.
local PUPILS_TECH = "druchii_tech_cult_def_2_3_0"   -- 2026-12-15: Seductive Diplomacy (was The Sorceress's Pupils)
local PUPILS_BUNDLE = "druchii_tech_bundle_cult_pupils_corruption"
local PUPILS_SUBTYPES = {
	druchii_cult_sorceress_slaanesh = true,
	druchii_cult_supreme_sorceress_slaanesh = true,
	wh2_main_def_morathi = true,   -- 2026-12-16 (author): Morathi counts as Lore of Slaanesh here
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

-- The Cult's Gilded Invitations (druchii_tech_cult_def_1_3_2, author 2026-12-15): relations with each High Elf faction
-- follow the Slaanesh corruption in its lands, both ways. Value = average Slaanesh corruption over all the faction's
-- regions / 10, rounded up (corruption tops out at 100, so +10 at most; no regions = 0). Recomputed at the Cult's turn
-- start and right after the research (so it lags a turn). Two custom faction bundles, empty in the data:
--   * on the Cult: one diplomacy effect per High Elf faction (druchii_tech_effect_cult_seduction_<faction>);
--   * on each High Elf faction: druchii_tech_effect_cult_seduced_by_cult (towards the Cult).
-- Data and the faction list: _build_scripts/cult_tech_tree.py (SEDUCTION_*). Faction bundles only; safe on any turn.
local SEDUCTION_TECH = "druchii_tech_cult_def_1_3_2"
local SEDUCTION_FACTION = "wh2_main_def_cult_of_pleasure"
-- 2026-12-16 (author): Morathi's Favour (druchii_tech_cult_def_3_3_0) does the same for the Dark Elf factions, with its
-- own effects and bundles (FAVOUR_* in cult_tech_tree.py): SEDUCTION_GROUPS below, one entry per tech.
local SEDUCTION = {
	corruption = "wh3_main_corruption_slaanesh",
	scope = "faction_to_faction_own",
	max = 10,
}
local SEDUCTION_GROUPS = {
	{
		name = "Gilded Invitations",
		tech = SEDUCTION_TECH,
		factions = {
			"wh2_dlc15_hef_imrik", "wh2_main_hef_avelorn", "wh2_main_hef_caledor", "wh2_main_hef_chrace",
			"wh2_main_hef_citadel_of_dusk", "wh2_main_hef_cothique", "wh2_main_hef_eataine", "wh2_main_hef_ellyrion",
			"wh2_main_hef_fortress_of_dawn", "wh2_main_hef_high_elves", "wh2_main_hef_nagarythe",
			"wh2_main_hef_order_of_loremasters", "wh2_main_hef_saphery", "wh2_main_hef_tiranoc", "wh2_main_hef_tor_elasor",
			"wh2_main_hef_yvresse", "wh3_dlc27_hef_aislinn", "wh3_dlc27_hef_aislinn_confederation_owner",
		},
		effect_prefix = "druchii_tech_effect_cult_seduction_",
		reverse_effect = "druchii_tech_effect_cult_seduced_by_cult",
		bundle = "druchii_tech_bundle_cult_seduction",
		reverse_bundle = "druchii_tech_bundle_cult_seduced",
		saved = "druchii_tech_seduction_state",
	},
	{
		name = "Morathi's Favour",
		tech = "druchii_tech_cult_def_3_3_0",
		factions = {
			"wh2_dlc10_def_blood_voyage", "wh2_dlc11_def_the_blessed_dread", "wh2_dlc11_def_the_blessed_dread_separatists",
			"wh2_main_def_bleak_holds", "wh2_main_def_blood_hall_coven", "wh2_main_def_clar_karond",
			"wh2_main_def_cult_of_excess", "wh2_main_def_dark_elves", "wh2_main_def_deadwood_sentinels",
			"wh2_main_def_drackla_coven", "wh2_main_def_ghrond", "wh2_main_def_hag_graef", "wh2_main_def_hag_graef_separatists",
			"wh2_main_def_har_ganeth", "wh2_main_def_har_ganeth_separatists", "wh2_main_def_karond_kar",
			"wh2_main_def_naggarond", "wh2_main_def_naggarond_separatists", "wh2_main_def_scourge_of_khaine",
			"wh2_main_def_ssildra_tor", "wh2_main_def_the_forgebound", "wh2_twa03_def_rakarth",
			"wh2_twa03_def_rakarth_separatists",
		},
		effect_prefix = "druchii_tech_effect_cult_favour_",
		reverse_effect = "druchii_tech_effect_cult_favoured_by_cult",
		bundle = "druchii_tech_bundle_cult_favour",
		reverse_bundle = "druchii_tech_bundle_cult_favoured",
		saved = "druchii_tech_favour_state",
	},
}

local function seduction_value(target)
	if not target or target:is_null_interface() or target:is_dead() then
		return 0
	end
	local regions = target:region_list()
	local count = regions:num_items()
	if count == 0 then
		return 0
	end
	local total = 0
	for i = 0, count - 1 do
		total = total + (cm:get_corruption_value_in_region(regions:item_at(i), SEDUCTION.corruption) or 0)
	end
	return math.min(SEDUCTION.max, math.max(0, math.ceil(total / count / 10)))
end

local function seduction_refresh_group(cult, group, reason)
	local researched = has_tech(cult, group.tech)
	local values, parts = {}, {}
	for _, key in ipairs(group.factions) do
		local value = researched and seduction_value(cm:get_faction(key)) or 0
		values[key] = value
		parts[#parts + 1] = key .. "=" .. value
	end
	local state = table.concat(parts, ";")
	if cm:get_saved_value(group.saved) == state then
		return
	end
	-- Cult side: one effect per target faction with a value above 0.
	cm:remove_effect_bundle(group.bundle, SEDUCTION_FACTION)
	local bundle, shown = nil, {}
	for _, key in ipairs(group.factions) do
		if values[key] > 0 then
			bundle = bundle or cm:create_new_custom_effect_bundle(group.bundle)
			bundle:add_effect(group.effect_prefix .. key, SEDUCTION.scope, values[key])
			shown[#shown + 1] = key .. " +" .. values[key]
		end
	end
	if bundle then
		bundle:set_duration(0)
		cm:apply_custom_effect_bundle_to_faction(bundle, cult)
	end
	-- Target side: the reverse effect towards the Cult, same value.
	for _, key in ipairs(group.factions) do
		local target = cm:get_faction(key)
		if target and not target:is_null_interface() then
			cm:remove_effect_bundle(group.reverse_bundle, key)
			if values[key] > 0 and not target:is_dead() then
				local reverse = cm:create_new_custom_effect_bundle(group.reverse_bundle)
				reverse:add_effect(group.reverse_effect, SEDUCTION.scope, values[key])
				reverse:set_duration(0)
				cm:apply_custom_effect_bundle_to_faction(reverse, target)
			end
		end
	end
	cm:set_saved_value(group.saved, state)
	log(group.name .. " (" .. reason .. "): " .. (researched and "" or "not researched, ")
		.. (#shown > 0 and table.concat(shown, ", ") or "no relations"))
end

local function seduction_refresh(cult, reason)
	for _, group in ipairs(SEDUCTION_GROUPS) do
		local ok, err = pcall(seduction_refresh_group, cult, group, reason)
		if not ok then
			log("ERROR in " .. group.name .. " (" .. reason .. "): " .. tostring(err))
		end
	end
end

core:add_listener("druchii_tech_seduction_turn", "FactionTurnStart",
	function(context)
		return context:faction():name() == SEDUCTION_FACTION
	end,
	function(context)
		seduction_refresh(context:faction(), "turn start")
	end, true)

core:add_listener("druchii_tech_seduction_research", "ResearchCompleted",
	function(context)
		local tech = context:technology()
		return (tech == SEDUCTION_TECH or tech == SEDUCTION_GROUPS[2].tech) and context:faction():name() == SEDUCTION_FACTION
	end,
	function(context)
		local faction = context:faction()
		cm:set_saved_value("druchii_tech_" .. context:technology() .. "_" .. faction:name(), true)
		seduction_refresh(faction, "research")
	end, true)

-- The Cult's Bloodwrack Visions (druchii_tech_cult_def_2_3_3, author 2026-12-16): at the human Cult's turn start,
-- 6% chance per Bloodwrack Shrine in its armies (vanilla unit or the Cult's copy; garrisons not counted). On a hit, a
-- random faction is picked: alive, holds regions, not the Cult, not rebels, not a quest-battle or invasion faction. All
-- its regions are made visible in the shroud (lasts until the shroud updates, about a turn), and a message names it
-- (primary line = the faction's own screen name; click to go to its capital). AI Cult: nothing (shroud means nothing).
local VISIONS = {
	tech = "druchii_tech_cult_def_2_3_3",
	faction = "wh2_main_def_cult_of_pleasure",
	per_shrine = 6,
	shrines = { wh2_dlc14_def_veh_bloodwrack_shrine_0 = true, druchii_cult_def_veh_bloodwrack_shrine_0 = true },
	excluded_names = { "_qb", "invasion", "incursion", "_intervention" },
	title = "campaign_localised_strings_string_druchii_tech_visions_title",
	detail = "campaign_localised_strings_string_druchii_tech_visions_detail",
	picture = 703,
}

local function visions_count_shrines(cult)
	local count = 0
	local forces = cult:military_force_list()
	for i = 0, forces:num_items() - 1 do
		local force = forces:item_at(i)
		if not force:is_armed_citizenry() then
			local units = force:unit_list()
			for j = 0, units:num_items() - 1 do
				if VISIONS.shrines[units:item_at(j):unit_key()] then
					count = count + 1
				end
			end
		end
	end
	return count
end

local function visions_targets(cult)
	local targets = {}
	local factions = cm:model():world():faction_list()
	for i = 0, factions:num_items() - 1 do
		local faction = factions:item_at(i)
		local name = faction:name()
		local ok = name ~= cult:name() and not faction:is_dead() and not faction:is_rebel()
			and faction:region_list():num_items() > 0
		if ok then
			local qb_ok, is_qb = pcall(function() return faction:is_quest_battle_faction() end)
			ok = not (qb_ok and is_qb)
		end
		if ok then
			for _, pattern in ipairs(VISIONS.excluded_names) do
				if contains(name, pattern) then
					ok = false
					break
				end
			end
		end
		if ok then
			targets[#targets + 1] = faction
		end
	end
	return targets
end

local function visions_turn(cult)
	if not cult:is_human() or not has_tech(cult, VISIONS.tech) then
		return
	end
	local shrines = visions_count_shrines(cult)
	if shrines == 0 then
		return
	end
	local chance = math.min(100, shrines * VISIONS.per_shrine)
	local roll = cm:random_number(100)
	if roll > chance then
		log("Bloodwrack Visions: " .. shrines .. " Shrine(s), " .. chance .. "% chance, rolled " .. roll .. ", no vision")
		return
	end
	local targets = visions_targets(cult)
	if #targets == 0 then
		log("Bloodwrack Visions: vision rolled but no faction to reveal")
		return
	end
	local target = targets[cm:random_number(#targets)]
	local regions = target:region_list()
	for i = 0, regions:num_items() - 1 do
		cm:make_region_visible_in_shroud(cult:name(), regions:item_at(i):name())
	end
	log("Bloodwrack Visions: " .. shrines .. " Shrine(s), " .. chance .. "% chance, rolled " .. roll .. ", revealed "
		.. target:name() .. " (" .. regions:num_items() .. " regions)")
	local primary = "factions_screen_name_" .. target:name()
	local shown = false
	if target:has_home_region() then
		local settlement = target:home_region():settlement()
		shown = pcall(function()
			cm:show_message_event_located(cult:name(), VISIONS.title, primary, VISIONS.detail,
				settlement:logical_position_x(), settlement:logical_position_y(), false, VISIONS.picture)
		end)
	end
	if not shown then
		cm:show_message_event(cult:name(), VISIONS.title, primary, VISIONS.detail, false, VISIONS.picture)
	end
end

core:add_listener("druchii_tech_visions_turn", "FactionTurnStart",
	function(context)
		return context:faction():name() == VISIONS.faction
	end,
	function(context)
		local ok, err = pcall(function()
			visions_turn(context:faction())
		end)
		if not ok then
			log("ERROR in Bloodwrack Visions: " .. tostring(err))
		end
	end, true)

core:add_listener("druchii_tech_visions_research", "ResearchCompleted",
	function(context)
		return context:technology() == VISIONS.tech and context:faction():name() == VISIONS.faction
	end,
	function(context)
		cm:set_saved_value("druchii_tech_" .. VISIONS.tech .. "_" .. context:faction():name(), true)
	end, true)

-- The Cult's Converts of the Battlefield (druchii_tech_cult_def_2_3_2, author 2026-12-16): after a battle won by a Cult
-- lord who led it (the first attacker or first defender in CA's pending battle cache, so reinforcing armies don't roll
-- too), chance = 20% + Slaanesh corruption in his region / 5, at most 40% (at sea: 20%). On a hit, a Depraved Cultists
-- unit joins his army if it has room (fewer than 20 units). Human and AI Cult; the human gets a message. Army change
-- only, never on turn 1.
local CONVERTS = {
	tech = "druchii_tech_cult_def_2_3_2",
	faction = "wh2_main_def_cult_of_pleasure",
	unit = "druchii_cult_inf_depraved_cultists",
	unit_without_dlc = "druchii_cult_def_inf_dreadspears_0",   -- Coven Guard, the Cult's Dreadspears (2026-12-18, DLC ownership)
	base = 20,
	per_corruption = 5,     -- corruption points per +1%
	max = 40,
	army_size = 20,
	corruption = "wh3_main_corruption_slaanesh",
	title = "campaign_localised_strings_string_druchii_tech_converts_title",
	primary = "campaign_localised_strings_string_druchii_tech_converts_primary",
	detail = "campaign_localised_strings_string_druchii_tech_converts_detail",
	detail_without_dlc = "campaign_localised_strings_string_druchii_tech_converts_detail_base",
	picture = 703,
}

local function converts_led_battle(character)
	local cqi = character:command_queue_index()
	for _, getter in ipairs({ "pending_battle_cache_get_attacker", "pending_battle_cache_get_defender" }) do
		local ok, char_cqi = pcall(function() return cm[getter](cm, 1) end)
		if ok and char_cqi == cqi then
			return true
		end
	end
	return false
end

local function converts_battle(character)
	if cm:model():turn_number() <= 1 or not has_tech(character:faction(), CONVERTS.tech) then
		return
	end
	if not character:won_battle() or not character:has_military_force() or not converts_led_battle(character) then
		return
	end
	local force = character:military_force()
	local units = force:unit_list():num_items()
	if units >= CONVERTS.army_size then
		log("Converts: " .. character:command_queue_index() .. " won, but the army is full")
		return
	end
	local chance = CONVERTS.base
	local region = character:region()
	if region and not region:is_null_interface() then
		local corruption = cm:get_corruption_value_in_region(region, CONVERTS.corruption) or 0
		chance = math.min(CONVERTS.max, CONVERTS.base + math.floor(corruption / CONVERTS.per_corruption))
	end
	local roll = cm:random_number(100)
	if roll > chance then
		log("Converts: lord " .. character:command_queue_index() .. " won, " .. chance .. "% chance, rolled " .. roll
			.. ", no converts")
		return
	end
	-- 2026-12-18: Depraved Cultists are built from Tides of Torment's Devotees; a human Cult without it gets the
	-- stand-in (Druchii_Units_MOD's druchii_dlc_ownership.lua) and a message that names it.
	local faction = character:faction()
	local unit, detail = CONVERTS.unit, CONVERTS.detail
	if druchii_dlc_unit_ok and not druchii_dlc_unit_ok(faction:name(), unit) then
		unit, detail = CONVERTS.unit_without_dlc, CONVERTS.detail_without_dlc
	end
	cm:grant_unit_to_character(cm:char_lookup_str(character), unit)
	log("Converts: lord " .. character:command_queue_index() .. " won, " .. chance .. "% chance, rolled " .. roll
		.. ", " .. unit .. " joined (" .. units .. " -> " .. (units + 1) .. " units)")
	if faction:is_human() then
		cm:show_message_event_located(faction:name(), CONVERTS.title, CONVERTS.primary, detail,
			character:logical_position_x(), character:logical_position_y(), false, CONVERTS.picture)
	end
end

core:add_listener("druchii_tech_converts_battle", "CharacterCompletedBattle",
	function(context)
		local character = context:character()
		return character:faction():name() == CONVERTS.faction and character:character_type("general")
	end,
	function(context)
		local ok, err = pcall(function()
			converts_battle(context:character())
		end)
		if not ok then
			log("ERROR in Converts of the Battlefield: " .. tostring(err))
		end
	end, true)

core:add_listener("druchii_tech_converts_research", "ResearchCompleted",
	function(context)
		return context:technology() == CONVERTS.tech and context:faction():name() == CONVERTS.faction
	end,
	function(context)
		cm:set_saved_value("druchii_tech_" .. CONVERTS.tech .. "_" .. context:faction():name(), true)
	end, true)

-- Climate popups (author 2026-12-16): when the human Cult researches The Verdant Covens (jungle) or Empire of Pleasure
-- (savanna), CA's dialog box (ui/common ui/dialogue_box) explains that the climate change is a campaign-map one and
-- battles stay as they are. A checkbox (CA's ui/templates/checkbox_toggle) under the text: ticked when OK is pressed =
-- the popup's id goes into POPUP_FILE (next to the game's logs), and that popup never shows again, in any campaign.
-- If the dialog can't be built, an event message with the same text instead. UI only, no game state touched.
local CLIMATE_POPUPS = {
	druchii_tech_cult_def_1_0_0 = { id = "verdant_covens", text = "campaign_localised_strings_string_druchii_tech_popup_verdant" },
	druchii_tech_cult_def_3_0_0 = { id = "empire_of_pleasure", text = "campaign_localised_strings_string_druchii_tech_popup_empire" },
}
local POPUP = {
	file = "druchii_tech_tree_popups.txt",
	title = "campaign_localised_strings_string_druchii_tech_popup_title",
	checkbox = "campaign_localised_strings_string_druchii_tech_popup_checkbox",
	faction = "wh2_main_def_cult_of_pleasure",
	box = "druchii_tech_climate_popup",
	tick = "druchii_tech_climate_popup_dont_show",
}

local function popup_hidden(id)
	local ok, file = pcall(io.open, POPUP.file, "r")
	if not ok or not file then
		return false
	end
	for line in file:lines() do
		if line == id then
			file:close()
			return true
		end
	end
	file:close()
	return false
end

local function popup_hide(id)
	local ok, file = pcall(io.open, POPUP.file, "a")
	if ok and file then
		file:write(id .. "\n")
		file:close()
	end
end

-- 2026-12-16 (author: the popup came back every turn, ticked or not): the tick is now tracked from its own clicks (its
-- state name wasn't "selected" when ticked), the two popups queue (they shared one box), and each shows at most once per
-- campaign (saved value), so the TEST script's per-turn research can't bring it back.
local popup_queue, popup_open, popup_ticked = {}, false, false

local function popup_next()
	if popup_open or #popup_queue == 0 then
		return
	end
	local entry = table.remove(popup_queue, 1)
	popup_open, popup_ticked = true, false
	local box = core:get_or_create_component(POPUP.box, "ui/common ui/dialogue_box")
	box:SetVisible(true)
	box:LockPriority()
	box:RegisterTopMost()
	-- the leading blank line is top padding: without it the text sits flush against the box's top edge
	local text = "\n" .. common.get_localised_string(entry.text)
	find_uicomponent(box, "DY_text"):SetStateText(text, entry.text)
	for _, group in ipairs({ "both_group", "purchase_options" }) do
		local uic = find_uicomponent(box, group)
		if uic then
			uic:SetVisible(false)
		end
	end
	find_uicomponent(box, "ok_group"):SetVisible(true)
	local tick = core:get_or_create_component(POPUP.tick, "ui/templates/checkbox_toggle", box)
	local x, y = box:Position()
	local _, h = box:Bounds()
	tick:MoveTo(x + 30, y + h - 62)
	tick:SetState("active")
	tick:SetTooltipText(common.get_localised_string(POPUP.checkbox), true)
	core:add_listener("druchii_tech_climate_popup_tick", "ComponentLClickUp",
		function(context) return context.string == POPUP.tick end,
		function()
			popup_ticked = not popup_ticked
		end, true)
	core:add_listener("druchii_tech_climate_popup_ok", "ComponentLClickUp",
		function(context)
			return context.string == "button_tick" and uicomponent_descended_from(UIComponent(context.component), POPUP.box)
		end,
		function()
			local ok, err = pcall(function()
				core:remove_listener("druchii_tech_climate_popup_tick")
				local uic = find_uicomponent(core:get_ui_root(), POPUP.box)
				if uic then
					uic:UnLockPriority()
					uic:Destroy()
				end
				if popup_ticked then
					popup_hide(entry.id)
				end
				log("Climate popup " .. entry.id .. " closed" .. (popup_ticked and ", do not show again" or ""))
			end)
			if not ok then
				log("ERROR closing climate popup: " .. tostring(err))
			end
			popup_open = false
			cm:callback(function() pcall(popup_next) end, 0.3)
		end, false)
end

core:add_listener("druchii_tech_climate_popup_research", "ResearchCompleted",
	function(context)
		return CLIMATE_POPUPS[context:technology()] ~= nil and context:faction():name() == POPUP.faction
			and context:faction():is_human()
	end,
	function(context)
		local entry = CLIMATE_POPUPS[context:technology()]
		local ok, err = pcall(function()
			local saved = "druchii_tech_popup_shown_" .. entry.id
			if cm:get_saved_value(saved) then
				return
			end
			cm:set_saved_value(saved, true)
			if cm:get_local_faction_name(true) ~= POPUP.faction or popup_hidden(entry.id) then
				return
			end
			popup_queue[#popup_queue + 1] = entry
			cm:callback(function()
				local shown, err2 = pcall(popup_next)
				if not shown then
					popup_open = false
					log("Climate popup " .. entry.id .. ": dialog failed (" .. tostring(err2) .. "), event message instead")
					cm:show_message_event(POPUP.faction, POPUP.title, POPUP.title, entry.text, false, 703)
				end
			end, 0.5)
		end)
		if not ok then
			log("ERROR in climate popup: " .. tostring(err))
		end
	end, true)

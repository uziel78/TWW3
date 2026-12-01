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

local function refresh_black_arks(faction, reason)
	local forces = faction:military_force_list()
	local count = 0
	for i = 0, forces:num_items() - 1 do
		local force = forces:item_at(i)
		if force:force_type():key() == BLACK_ARK_FORCE_TYPE then
			cm:apply_effect_bundle_to_force(BLACK_ARK_BUNDLE, force:command_queue_index(), 2)
			count = count + 1
		end
	end
	if count > 0 then
		log("Flesh is Coin (" .. reason .. "): " .. faction:name() .. ", " .. count .. " Black Ark(s)")
	end
end

local CITY_GUARD_TECH = "druchii_tech_def_2_0_0"   -- Upgrade II (remapped copy; see City Guard below)
local TRACKED_TECHS = { [BATTLE_AS_BUSINESS] = "Battle as Business", [CITY_GUARD_TECH] = "Upgrade II (City Guard)" }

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
			log("Battle as Business: " .. context:faction():name() .. " raided " .. context:amount() .. " slaves -> +" .. bonus)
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

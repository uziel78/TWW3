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

core:add_listener("druchii_tech_research_completed", "ResearchCompleted",
	function(context)
		return is_dark_elf(context:faction()) and context:technology() == BATTLE_AS_BUSINESS
	end,
	function(context)
		local ok, err = pcall(function()
			local faction = context:faction()
			cm:set_saved_value("druchii_tech_" .. BATTLE_AS_BUSINESS .. "_" .. faction:name(), true)
			log(faction:name() .. " researched Battle as Business")
			refresh_black_arks(faction, "research")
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

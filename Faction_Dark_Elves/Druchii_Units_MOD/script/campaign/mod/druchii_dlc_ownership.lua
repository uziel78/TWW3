-- Vengeance of Naggaroth: DLC ownership (2026-12-18, author).
--
-- The mod's own copies of DLC units have no DLC-ownership rows (new rows in CA's ownership tables crash the game, see
-- build_cult_characters.py), so the game would offer them to every player. This file keeps them, and the DLC units
-- and the DLC hero the mod's scripts hand out, to players who own the DLC they come from:
--   - every load, for every human faction: the units below are locked (CA's event restriction, with a tooltip naming
--     the DLC) when the player owns none of their products; a lock from an earlier load is lifted once they do;
--   - druchii_dlc_owned / druchii_dlc_unit_ok / druchii_dlc_subtype_ok / druchii_dlc_lock_tooltip for the other
--     scripts (starting armies, Morathi's starting hero, Converts of the Battlefield).
-- AI factions always have everything, as with CA's own DLC content (CA's cm:faction_has_dlc_or_is_ai).
-- CA's own DLC units need nothing here: the game hides them from players who don't own them.
--
-- The products are CA's keys (db ownership_products). For each copy: the products that unlock its source unit in
-- CA's tables (main_unit_ownership_content_pack_junctions -> ownership_content_pack_requirements ->
-- ownership_content_pack_required_products; checked 2026-12-18). A group lists alternatives: any one is enough.
-- Not gated (author 2026-12-18): the mod's own heroes and lords (Slavers, Depraved Nobles, Supreme Sorceresses of
-- Slaanesh, Slavemaster, Kouran), though built from DLC characters (Master, High Beastmaster, Supreme Sorceress) and
-- using their models and art: their skills, effects and names are the mod's own.

local LOG_FILE = "druchii_dlc_ownership_log.txt"

local function log(msg)
	out("Druchii DLC ownership: " .. msg)
	local f = io.open(LOG_FILE, "a")
	if f then
		f:write("[" .. os.date("%H:%M:%S") .. "] " .. msg .. "\n")
		f:close()
	end
end

-- Group -> products (alternatives). The tooltip of a locked unit is druchii_requires_dlc_<group>
-- (campaign_localised_strings, build_units.py).
DRUCHII_DLC_GROUPS = {
	queen_crone = { "TW_WH2_DLC10_QUEEN_CRONE" },                         -- The Queen & The Crone
	shadow = { "TW_WH2_DLC14_SHADOW" },                                   -- The Shadow & The Blade
	tides_sla = { "TW_WH3_TIDES_OF_TORMENT_SLA" },                        -- Tides of Torment: Dechala
	tides_nor = { "TW_WH3_TIDES_OF_TORMENT_NOR" },                        -- Tides of Torment: Sayl
	champions = { "TW_WH3_DLC20_CHAMPIONS" },                             -- Champions of Chaos
}
-- Not gated: copies of CA's core Slaanesh units (Seekers, Daemonettes, Cultists, the Daemon Prince). CA's tables tie
-- them to TW_WH3_ROC_UPDATE (a Warhammer III product) or Dechala's pack, but they come with the base game, and a check
-- on that product could lock them for players who have them.

-- Main unit key -> group.
DRUCHII_DLC_UNITS = {
	-- The Cult of Pleasure's copies (cult_unit_copies.py, build_cult.py)
	druchii_cult_def_inf_sisters_of_slaughter = "queen_crone",
	druchii_cult_def_mon_bloodwrack_medusa_0 = "shadow",
	druchii_cult_def_veh_bloodwrack_shrine_0 = "shadow",
	druchii_cult_inf_depraved_cultists = "tides_sla",                    -- from the Devotees of Slaanesh
	druchii_cult_sla_cav_pleasureseekers = "tides_sla",
	druchii_cult_chs_cav_chaos_knights_msla = "champions",
	druchii_cult_chs_inf_chaos_warriors_msla = "champions",
	-- CA's DLC units the mod's scripts hand out (the game already hides them from recruitment for non-owners)
	wh3_dlc27_sla_inf_devotees_of_slaanesh_crossbows = "tides_sla",      -- Morathi's starting army
	wh2_dlc10_def_cav_doomfire_warlocks_0 = "queen_crone",               -- Malekith's starting army
	wh3_dlc27_sla_mon_champions_of_slaanesh_ror = "tides_sla",          -- the Cult's Regiments of Renown
	wh3_dlc27_nor_cav_marauder_horsemen_ror = "tides_nor",
}

-- Agent subtype key -> group, for CA's DLC characters the scripts create.
DRUCHII_DLC_SUBTYPES = {
	wh3_dlc27_sla_druchii_anointed = "tides_sla",                         -- the Cult's starting hero
}

local owned_cache = {}

-- True if the faction may have content from the group: always for an AI faction (or an unknown group), for a human
-- player only if they own one of its products. If the game's check fails, nothing is withheld.
function druchii_dlc_owned(faction_key, group)
	local products = DRUCHII_DLC_GROUPS[group]
	if not products then
		return true
	end
	local faction = cm:get_faction(faction_key)
	if not faction or faction:is_null_interface() or not faction:is_human() then
		return true
	end
	local cache_key = faction_key .. "|" .. group
	if owned_cache[cache_key] == nil then
		local owned = false
		for _, product in ipairs(products) do
			local ok, result = pcall(function() return cm:is_dlc_flag_enabled(product, faction_key) end)
			-- DRUCHII_TEST_MOD only (TEST_DLC_MISSING there): treat these products as not owned, to test the stand-ins.
			if ok and DRUCHII_DLC_TEST_MISSING and DRUCHII_DLC_TEST_MISSING[product] then
				result = false
			end
			if not ok then
				log("ERROR checking " .. product .. " for " .. faction_key .. ": " .. tostring(result) .. " (treated as owned)")
				owned = true
				break
			end
			if result then
				owned = true
				break
			end
		end
		owned_cache[cache_key] = owned
		log(faction_key .. ": " .. group .. (owned and " owned" or " NOT owned"))
	end
	return owned_cache[cache_key]
end

function druchii_dlc_unit_ok(faction_key, unit_key)
	local group = DRUCHII_DLC_UNITS[unit_key]
	return not group or druchii_dlc_owned(faction_key, group)
end

function druchii_dlc_subtype_ok(faction_key, subtype_key)
	local group = DRUCHII_DLC_SUBTYPES[subtype_key]
	return not group or druchii_dlc_owned(faction_key, group)
end

-- The tooltip key to lock a unit with for this faction, or nil if it may have the unit.
function druchii_dlc_lock_tooltip(faction_key, unit_key)
	local group = DRUCHII_DLC_UNITS[unit_key]
	if group and not druchii_dlc_owned(faction_key, group) then
		return "druchii_requires_dlc_" .. group
	end
	return nil
end

-- Every load, every human faction. The restriction is dropped and set again each time (as CA's Regiments of Renown
-- script does), so it never stacks; the saved value remembers which locks to lift once the player owns the DLC.
cm:add_first_tick_callback(function()
	local ok, err = pcall(function()
		for _, faction_key in ipairs(cm:get_human_factions()) do
			local locked, lifted = 0, 0
			for unit_key in pairs(DRUCHII_DLC_UNITS) do
				local saved = "druchii_dlc_locked_" .. faction_key .. "_" .. unit_key
				local tooltip = druchii_dlc_lock_tooltip(faction_key, unit_key)
				if tooltip then
					cm:remove_event_restricted_unit_record_for_faction(unit_key, faction_key)
					cm:add_event_restricted_unit_record_for_faction(unit_key, faction_key, tooltip)
					cm:set_saved_value(saved, true)
					locked = locked + 1
				elseif cm:get_saved_value(saved) then
					cm:remove_event_restricted_unit_record_for_faction(unit_key, faction_key)
					cm:set_saved_value(saved, false)
					lifted = lifted + 1
				end
			end
			log(faction_key .. ": " .. locked .. " unit(s) locked, " .. lifted .. " lock(s) lifted")
		end
	end)
	if not ok then
		log("ERROR on first tick: " .. tostring(err))
	end
end)

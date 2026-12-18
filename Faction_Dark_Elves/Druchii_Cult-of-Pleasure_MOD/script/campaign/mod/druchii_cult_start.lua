-- Druchii_Cult-of-Pleasure_MOD (campaign), start: the new-campaign setup. Starting army (1), the
-- Druchii Anointed (2), the Quintex building (3), the pacts with N'Kari and the Cult of Excess, the
-- extra starting heroes, the Cult of Excess army and Ghrond's relations (9).
-- Section numbers and the full overview: druchii_cult_core.lua. Shares its top-level names with
-- the other three files through druchii_cult_env (made in druchii_cult_core.lua, which loads first).
setfenv(1, druchii_cult_env)

---------------------------------------------------------------------------
-- 1. Starting army
---------------------------------------------------------------------------
local UNITS_TO_REMOVE = {
	"wh2_main_def_inf_dreadspears_0",
	"wh2_main_def_inf_dreadspears_0",
	"wh2_main_def_inf_witch_elves_0",
	"wh2_main_def_inf_witch_elves_0",
	"wh2_main_def_inf_shades_0",
	"wh2_main_def_inf_shades_0",
	"wh3_main_sla_inf_daemonette_0",   -- v43: replaced by the Cult's own Daemonettes (below)
}

-- Result: see the header (v43: the vanilla Daemonettes are swapped for the Cult's own copy).
-- If this changes, update the faction-screen preview list in
-- script/frontend/mod/druchii_cult_of_pleasure_frontend.lua too.
-- 2026-12-10 (author): the two Devotees of Slaanesh became Depraved Cultists, and the Dark Riders (Repeater
-- Crossbows) an Anointed Blade Maidens unit (the Cult's Witch Elves copy).
local UNITS_TO_ADD = {
	"druchii_cult_inf_depraved_cultists",   -- Depraved Cultists x2
	"druchii_cult_inf_depraved_cultists",
	"wh3_dlc27_sla_inf_devotees_of_slaanesh_crossbows",
	"wh2_main_def_cav_dark_riders_1",   -- Dark Riders (Shields)
	"druchii_cult_def_inf_witch_elves_0",   -- Anointed Blade Maidens
	"druchii_cult_sla_inf_daemonette_0",   -- v43: the Cult's own Daemonettes (capped by the game)
}
-- 2026-12-18 (DLC ownership, druchii_dlc_ownership.lua): a human Cult without Tides of Torment (Dechala) gets base
-- units in place of its units: the Cultists become Anointed Blade Maidens, the Devotees (Crossbows) Darkshards
-- (Shields), as in Morathi's vanilla army.
local UNITS_WITHOUT_DLC = {
	druchii_cult_inf_depraved_cultists = "druchii_cult_def_inf_witch_elves_0",
	wh3_dlc27_sla_inf_devotees_of_slaanesh_crossbows = "wh2_main_def_inf_darkshards_1",
}

-- The unit to give the faction in place of unit_key: itself, or its base stand-in if the player lacks its DLC.
local function unit_or_base(faction_key, unit_key, stand_ins)
	if druchii_dlc_unit_ok and not druchii_dlc_unit_ok(faction_key, unit_key) and stand_ins[unit_key] then
		log(unit_key .. ": DLC not owned, " .. stand_ins[unit_key] .. " instead")
		return stand_ins[unit_key]
	end
	return unit_key
end

function find_morathi(faction)
	local leader = faction:faction_leader()
	-- Key comparison, not character:character_subtype(key): that call crashed natively on a
	-- recruited Cult Supreme Sorceress (CRASH 10, test 38).
	if not leader:is_null_interface() and leader:character_subtype_key() == MORATHI_SUBTYPE then
		return leader
	end
	local characters = faction:character_list()
	for i = 0, characters:num_items() - 1 do
		local character = characters:item_at(i)
		if character:character_subtype_key() == MORATHI_SUBTYPE then
			return character
		end
	end
	return nil
end

local function reshape_army(morathi)
	if not morathi:has_military_force() then
		log("Morathi has no army at start, army unchanged")
		return
	end
	local char_str = cm:char_lookup_str(morathi)
	for _, unit_key in ipairs(UNITS_TO_REMOVE) do
		cm:remove_unit_from_character(char_str, unit_key)
	end
	for _, unit_key in ipairs(UNITS_TO_ADD) do
		cm:grant_unit_to_character(char_str, unit_or_base(FACTION_KEY, unit_key, UNITS_WITHOUT_DLC))
	end
	log("starting army updated")
end

-- v42 (author, 2026-11-29): Morathi starts with the Banner of Ghrond (the Cult pack's own enchanted
-- item: range +20%, reload time reduction +20% and Formation Attack for whoever carries it). Equipped at
-- once; part of the new-campaign first tick, before the starting Assassin is replaced.
local BANNER_OF_GHROND = "druchii_cult_anc_enchanted_item_banner_of_ghrond"

local function give_banner_of_ghrond(morathi)
	if morathi:has_ancillary(BANNER_OF_GHROND) then
		return
	end
	cm:force_add_ancillary(morathi, BANNER_OF_GHROND, true, true)
	log("Banner of Ghrond given to Morathi")
end

---------------------------------------------------------------------------
-- 9. New campaign: the pacts with N'Kari and the Cult of Excess, and the extra starting heroes
--    (all called from the first tick)
---------------------------------------------------------------------------
local PACT_CULT_BUNDLE = "druchii_cult_pact_nkari"                    -- Cult: relations +75 towards the Seducers
local PACT_NKARI_BUNDLE = "druchii_cult_pact_nkari_seducers"          -- Seducers: relations +75 towards the Cult
local PACT_EXCESS_BUNDLE = "druchii_cult_pact_excess"                 -- Cult: relations +75 towards the Cult of Excess
local PACT_EXCESS_VASSAL_BUNDLE = "druchii_cult_pact_excess_vassal"   -- Cult of Excess: relations +75 towards the Cult
local EXCESS_FACTION_KEY = "wh2_main_def_cult_of_excess"              -- starts as the Cult's vassal
local PACT_INCIDENT = "druchii_cult_incident_pact_nkari"              -- to the Cult
local PACT_ALLY_INCIDENT = "druchii_cult_incident_pact_ally"          -- to N'Kari and to the Cult of Excess
local PACT_ALLEGIANCE = 66

-- Extra starting heroes: { region next to which it starts, agent type, subtype, name for the log }
local STARTING_HEROES = {
	-- Lore of Slaanesh (2026-11-28, author; the subtype is Druchii_Cult-Characters_MOD's, Lore of Dark Magic
	-- if that pack is missing: see spawn_starting_heroes).
	{ "wh3_main_combi_region_white_tower_of_hoeth", "wizard", "druchii_cult_sorceress_slaanesh", "Sorceress (Slaanesh) near the White Tower of Hoeth",
	  "wh2_main_def_sorceress_dark" },
	-- 2026-12-06 (author): a Coven Assassin (Druchii_Cult-Characters_MOD), the Khainite Assassin if that pack is missing.
	{ "wh3_main_combi_region_ghrond", "spy", "druchii_cult_coven_assassin", "Coven Assassin near Ghrond", ASSASSIN_SUBTYPE },
}

local function spawn_hero_near(region_key, agent_type, subtype, label)
	-- A valid spot near the settlement, as CA's invasion scripts find one (in the region first).
	local x, y = cm:find_valid_spawn_location_for_character_from_settlement(FACTION_KEY, region_key, false, true, 9)
	if not x or x < 0 then
		x, y = cm:find_valid_spawn_location_for_character_from_settlement(FACTION_KEY, region_key, false, false, 9)
	end
	if not x or x < 0 then
		log("no valid spot found near " .. region_key .. ", no " .. label)
		return
	end
	local hero = cm:create_agent(FACTION_KEY, agent_type, subtype, x, y, true)
	if hero then
		log(label .. " spawned at " .. x .. ", " .. y)
	else
		log("ERROR: " .. label .. " could not be spawned at " .. x .. ", " .. y)
	end
	return hero
end

local function spawn_starting_heroes()
	for _, hero in ipairs(STARTING_HEROES) do
		local ok, err = pcall(function()
			local spawned = spawn_hero_near(hero[1], hero[2], hero[3], hero[4])
			if not spawned and hero[5] then
				log(hero[4] .. ": falling back to " .. hero[5])
				spawn_hero_near(hero[1], hero[2], hero[5], hero[4] .. " (fallback)")
			end
		end)
		if not ok then
			log("ERROR on first tick (" .. hero[4] .. "): " .. tostring(err))
		end
	end
end

-- The Cult of Excess becomes the Cult's vassal (peace first, as CA's Hellebron/Nakai scripts do
-- with force_make_vassal), with the same relations bonus both ways as the N'Kari pact.
-- Arathar (the Cult of Excess faction leader, a Dreadlord) starts with a stronger army.
-- (2026-11-26, author: was 2 Bleakswords, 1 Darkshards, 2 Dark Riders (Repeater Crossbows).)
-- 2026-11-28 (author): one Darkshards (Shields) -> Devotees of Slaanesh (granted by script, so the
-- Cult of Excess needs no recruitment access; fixed rank 3 in make_excess_veterans).
-- 2026-12-10 (author): the 2 Devotees became 4 Depraved Cultists, and in each starting army every second Bleakswords
-- (the 2nd, 4th, ...) is swapped for Depraved Cultists too (swap_excess_bleakswords below).
local EXCESS_DEPRAVED = "druchii_cult_inf_depraved_cultists"
local EXCESS_BLEAKSWORDS = "wh2_main_def_inf_bleakswords_0"
local EXCESS_EXTRA_UNITS = {
	"wh2_main_def_inf_darkshards_1",          -- Darkshards (Shields) x2
	"wh2_main_def_inf_darkshards_1",
	EXCESS_DEPRAVED,                          -- Depraved Cultists x4 (were 2 Devotees of Slaanesh, 2026-12-10)
	EXCESS_DEPRAVED,
	EXCESS_DEPRAVED,
	EXCESS_DEPRAVED,
	"wh2_main_def_cav_dark_riders_0",         -- Dark Riders x2
	"wh2_main_def_cav_dark_riders_0",
	"wh2_main_def_art_reaper_bolt_thrower",   -- Reaper Bolt Throwers x2
	"wh2_main_def_art_reaper_bolt_thrower",
}
local ARMY_SIZE_MAX = 20

-- (N'Kari's extra starting units and income were removed 2026-11-26, author: they go into a
-- later N'Kari faction mod. The alliance, relations, trade and Allegiance with him stay.)

-- Cult of Excess veterans (2026-11-26, author): on a new campaign every unit in its armies gets a
-- random rank from 1 to 4 (4 = the first silver chevron), rolled fresh each campaign, and every
-- lord and hero is raised to level 6. Garrisons are left alone; a lord's own unit is skipped
-- (his level covers it).
local EXCESS_UNIT_RANK_MIN = 1
local EXCESS_UNIT_RANK_MAX = 4
local EXCESS_CHARACTER_LEVEL = 6
-- 2026-11-28 (author): fixed ranks for some units (Devotees: rank 3, the third bronze chevron; since 2026-12-10 the
-- Depraved Cultists that replaced them, and the ones swapped in for Bleakswords), and
-- Arathar (the faction leader) at level 3 instead of 6.
local EXCESS_FIXED_RANK = { [EXCESS_DEPRAVED] = 3 }
local EXCESS_LEADER_LEVEL = 6   -- 2026-11-28 (author): back to 6 (was 3 for one build)

-- In each of the Cult of Excess's starting armies (garrisons left alone), every second Bleakswords unit (the 2nd, 4th,
-- ...; the first stays) becomes a Depraved Cultists unit in the same army (2026-12-10, author). New campaign only,
-- before the veterans step.
local function swap_excess_bleakswords()
	local faction = cm:get_faction(EXCESS_FACTION_KEY)
	if not faction or faction:is_null_interface() or faction:is_dead() then
		log("Cult of Excess not found, Bleakswords unchanged")
		return
	end
	local found, swaps = 0, {}
	local forces = faction:military_force_list()
	for i = 0, forces:num_items() - 1 do
		local force = forces:item_at(i)
		if not force:is_armed_citizenry() and force:has_general() then
			local units = force:unit_list()
			local in_army = 0
			for j = 0, units:num_items() - 1 do
				if units:item_at(j):unit_key() == EXCESS_BLEAKSWORDS then
					found = found + 1
					in_army = in_army + 1
					if in_army % 2 == 0 then
						table.insert(swaps, cm:char_lookup_str(force:general_character()))
					end
				end
			end
		end
	end
	for _, char_str in ipairs(swaps) do
		cm:remove_unit_from_character(char_str, EXCESS_BLEAKSWORDS)
		cm:grant_unit_to_character(char_str, EXCESS_DEPRAVED)
	end
	log("Cult of Excess: " .. found .. " Bleakswords found, " .. #swaps .. " swapped for Depraved Cultists")
end

-- Bael'Sammon's army (the Cult of Excess's second starting army, outside Lothern; 2026-12-17, author): its 2 Dark
-- Riders are removed and 3 Depraved Cultists granted instead. New campaign first tick, before the veterans step (which
-- gives the Depraved their fixed rank 3), so the army is right on turn 1.
-- CRASH 15 (2026-12-17): the first version walked the faction's force list and read the army's unit list before
-- removing, and the game crashed there while loading. This version follows reshape_army (Morathi's army, which has
-- always worked): the general found through the character list, a fixed list of unit keys removed by key, no unit
-- list read. Each engine call is logged first, so a crash shows which call it was.
local BAEL_REMOVE = { "wh2_main_def_cav_dark_riders_0", "wh2_main_def_cav_dark_riders_0" }   -- startpos army 2
local BAEL_ADD = { EXCESS_DEPRAVED, EXCESS_DEPRAVED, EXCESS_DEPRAVED }
local function reshape_bael_sammon_army()
	local faction = cm:get_faction(EXCESS_FACTION_KEY)
	if not faction or faction:is_null_interface() or faction:is_dead() then
		log("Cult of Excess not found, Bael'Sammon's army unchanged")
		return
	end
	local bael
	local characters = faction:character_list()
	for i = 0, characters:num_items() - 1 do
		local character = characters:item_at(i)
		if not character:is_faction_leader() and cm:char_is_general_with_army(character) then
			bael = character
			break
		end
	end
	if not bael then
		log("Cult of Excess second army not found, unchanged")
		return
	end
	local char_str = cm:char_lookup_str(bael)
	log("Cult of Excess second army: general " .. char_str)
	for _, unit_key in ipairs(BAEL_REMOVE) do
		log("  removing " .. unit_key)
		cm:remove_unit_from_character(char_str, unit_key)
	end
	for _, unit_key in ipairs(BAEL_ADD) do
		log("  granting " .. unit_key)
		cm:grant_unit_to_character(char_str, unit_key)
	end
	log("Cult of Excess second army: Dark Riders -> Depraved Cultists done")
end

local function make_excess_veterans()
	local faction = cm:get_faction(EXCESS_FACTION_KEY)
	if not faction or faction:is_null_interface() or faction:is_dead() then
		log("Cult of Excess not found, no veterans")
		return
	end
	local units_done, chars_done = 0, 0
	local forces = faction:military_force_list()
	for i = 0, forces:num_items() - 1 do
		local force = forces:item_at(i)
		if not force:is_armed_citizenry() then
			local units = force:unit_list()
			for j = 0, units:num_items() - 1 do
				local unit = units:item_at(j)
				if unit:unit_class() ~= "com" then
					local target = EXCESS_FIXED_RANK[unit:unit_key()] or cm:random_number(EXCESS_UNIT_RANK_MAX, EXCESS_UNIT_RANK_MIN)
					local delta = target - unit:experience_level()
					if delta > 0 then
						local ok, err = pcall(function() cm:add_experience_to_unit(unit, delta) end)
						if ok then
							units_done = units_done + 1
						else
							log("Cult of Excess: rank for " .. unit:unit_key() .. " FAILED: " .. tostring(err))
						end
					end
				end
			end
		end
	end
	local characters = faction:character_list()
	for i = 0, characters:num_items() - 1 do
		local character = characters:item_at(i)
		local target_level = character:is_faction_leader() and EXCESS_LEADER_LEVEL or EXCESS_CHARACTER_LEVEL
		local levels = target_level - character:rank()
		if levels > 0 then
			local ok, err = pcall(function()
				cm:add_agent_experience(cm:char_lookup_str(character), levels, true)
			end)
			if ok then
				chars_done = chars_done + 1
			else
				log("Cult of Excess: level for " .. character:character_subtype_key() .. " FAILED: " .. tostring(err))
			end
		end
	end
	log("Cult of Excess veterans: " .. units_done .. " units ranked " .. EXCESS_UNIT_RANK_MIN .. "-"
		.. EXCESS_UNIT_RANK_MAX .. ", " .. chars_done .. " lords/heroes to level " .. EXCESS_CHARACTER_LEVEL)
end

-- Adds units to a faction leader's army (up to the 20-unit limit).
local function reinforce_faction_leader(faction_key, units, label)
	local faction = cm:get_faction(faction_key)
	if not faction or faction:is_null_interface() or faction:is_dead() or not faction:has_faction_leader() then
		log(label .. " not found, army unchanged")
		return
	end
	local leader = faction:faction_leader()
	if leader:is_null_interface() or not leader:has_military_force() then
		log(label .. " has no army, army unchanged")
		return
	end
	local char_str = cm:char_lookup_str(leader)
	local size = leader:military_force():unit_list():num_items()
	local added = 0
	for _, unit_key in ipairs(units) do
		if size + added >= ARMY_SIZE_MAX then
			log(label .. "'s army is full, not all units added")
			break
		end
		cm:grant_unit_to_character(char_str, unit_key)
		added = added + 1
	end
	log(label .. "'s army: +" .. added .. " units (was " .. size .. ")")
end

-- Allies' extra income at the start of each of their turns (cm:treasury_mod, as CA's scripts add
-- gold; the game has no faction-wide flat income effect). 2026-11-26, author: Cult of Excess only
-- (N'Kari's removed).
local ALLY_INCOME = {
	[EXCESS_FACTION_KEY] = { gold = 600, label = "Cult of Excess" },
}
core:add_listener("druchii_cult_nkari_income", "FactionTurnStart",
	function(context) return ALLY_INCOME[context:faction():name()] ~= nil end,
	function(context)
		local faction_key = context:faction():name()
		local income = ALLY_INCOME[faction_key]
		local ok, err = pcall(function() cm:treasury_mod(faction_key, income.gold) end)
		if not ok then
			log("ERROR adding " .. income.label .. "'s income: " .. tostring(err))
		else
			log(income.label .. " +" .. income.gold .. " gold")
		end
	end, true)

local function make_excess_vassal()
	local excess = cm:get_faction(EXCESS_FACTION_KEY)
	if not excess or excess:is_null_interface() or excess:is_dead() then
		log("Cult of Excess not found, no vassal")
		return
	end
	cm:force_make_peace(FACTION_KEY, EXCESS_FACTION_KEY)
	cm:force_make_vassal(FACTION_KEY, EXCESS_FACTION_KEY)
	log("Cult of Excess made a vassal (" .. EXCESS_FACTION_KEY .. ")")
	cm:apply_effect_bundle(PACT_EXCESS_BUNDLE, FACTION_KEY, 0)
	cm:apply_effect_bundle(PACT_EXCESS_VASSAL_BUNDLE, EXCESS_FACTION_KEY, 0)
	log("Cult of Excess relations bundles applied")
end

-- Ghrond's relations towards the Cult raised to about 60. A "relations +n with X" effect on faction
-- A raises X's attitude towards A, so the bonus is on the Cult ("with Ghrond"; v1 put it on Ghrond,
-- which raised the Cult's attitude instead and left Ghrond at -10). Ghrond's attitude is measured
-- and the difference set on a custom copy of druchii_cult_courting_ghrond. Done once per campaign
-- (any save; a load step), and v1's bundle is removed from Ghrond.
local GHROND_FACTION_KEY = "wh2_main_def_ghrond"
local GHROND_OLD_BUNDLE = "druchii_cult_ghrond_courtship"   -- v1, on Ghrond
local CULT_GHROND_BUNDLE = "druchii_cult_courting_ghrond"   -- on the Cult
local GHROND_TARGET = 60
local GHROND_FALLBACK = 70   -- if the attitude can't be read (Ghrond starts at -10)
local GHROND_DONE_KEY = "druchii_cult_ghrond_v2"

function court_ghrond()
	if cm:get_saved_value(GHROND_DONE_KEY) then
		return
	end
	local ghrond = cm:get_faction(GHROND_FACTION_KEY)
	local cult = cm:get_faction(FACTION_KEY)
	if not ghrond or ghrond:is_null_interface() or ghrond:is_dead() then
		log("Ghrond not found, relations unchanged")
		return
	end
	if ghrond:has_effect_bundle(GHROND_OLD_BUNDLE) then
		cm:remove_effect_bundle(GHROND_OLD_BUNDLE, GHROND_FACTION_KEY)
		log("Ghrond: old (wrong-way) relations bundle removed")
	end
	local start = nil
	pcall(function() start = ghrond:diplomatic_attitude_towards(FACTION_KEY) end)
	local bonus = GHROND_FALLBACK
	if type(start) == "number" then
		bonus = math.floor(GHROND_TARGET - start + 0.5)
	end
	cm:set_saved_value(GHROND_DONE_KEY, true)
	cm:set_saved_value("druchii_cult_ghrond_start", start)
	cm:set_saved_value("druchii_cult_ghrond_check_turns", 2)
	if bonus <= 0 then
		log("Ghrond already at " .. tostring(start) .. " towards the Cult, no bonus")
		return
	end
	local bundle = cm:create_new_custom_effect_bundle(CULT_GHROND_BUNDLE)
	local effects = bundle:effects()
	for i = 0, effects:num_items() - 1 do
		bundle:set_effect_value(effects:item_at(i), bonus)
	end
	bundle:set_duration(0)
	cm:apply_custom_effect_bundle_to_faction(bundle, cult)
	log("Ghrond towards the Cult: " .. tostring(start) .. ", Cult gets relations +" .. bonus
		.. " with Ghrond (target " .. GHROND_TARGET .. ")")
end

-- Check at the next two Cult turn starts after it was applied (log only).
core:add_listener("druchii_cult_ghrond_check", "FactionTurnStart",
	function(context)
		return context:faction():name() == FACTION_KEY and (cm:get_saved_value("druchii_cult_ghrond_check_turns") or 0) > 0
	end,
	function()
		pcall(function()
			cm:set_saved_value("druchii_cult_ghrond_check_turns", cm:get_saved_value("druchii_cult_ghrond_check_turns") - 1)
			local ghrond = cm:get_faction(GHROND_FACTION_KEY)
			local cult = cm:get_faction(FACTION_KEY)
			log("Ghrond towards the Cult now " .. tostring(ghrond:diplomatic_attitude_towards(FACTION_KEY))
				.. ", Cult towards Ghrond " .. tostring(cult:diplomatic_attitude_towards(GHROND_FACTION_KEY))
				.. " (start " .. tostring(cm:get_saved_value("druchii_cult_ghrond_start")) .. ")")
		end)
	end, true)

-- Trade agreements with both pact partners.
local function make_pact_trade_agreements()
	for _, key in ipairs({ NKARI_FACTION_KEY, EXCESS_FACTION_KEY }) do
		local other = cm:get_faction(key)
		if other and not other:is_null_interface() and not other:is_dead() then
			cm:force_make_trade_agreement(FACTION_KEY, key)
			log("trade agreement with " .. key)
		end
	end
end

-- Allegiance comes only through payloads (favour_points), so it's sent as incidents:
-- the Cult gets +66 with N'Kari and +66 with the Cult of Excess (one incident), and N'Kari and
-- the Cult of Excess each get +66 with the Cult (an incident each; AI factions see no message).
local function send_allegiance(incident_key, receiver_key, towards_keys)
	local receiver = cm:get_faction(receiver_key)
	if not receiver or receiver:is_null_interface() or receiver:is_dead() then
		return
	end
	local incident_builder = cm:create_incident_builder(incident_key)
	local payload_builder = cm:create_payload()
	local names = {}
	for _, key in ipairs(towards_keys) do
		local towards = cm:get_faction(key)
		if towards and not towards:is_null_interface() and not towards:is_dead() then
			payload_builder:favour_points(towards, PACT_ALLEGIANCE)
			names[#names + 1] = key
		end
	end
	if #names == 0 then
		return
	end
	incident_builder:set_payload(payload_builder)
	cm:launch_custom_incident_from_builder(incident_builder, receiver)
	payload_builder:clear()
	log("Allegiance +" .. PACT_ALLEGIANCE .. " for " .. receiver_key .. " with " .. table.concat(names, ", ")
		.. " sent (incident " .. incident_key .. ")")
end

-- 2026-11-26 (author): no popup for this at the start; the Allegiance still applies. Incident
-- messages are switched off while the incidents are sent (CA's disable_event_feed_events, as its
-- scripts hide messages during scripted set-up) and switched back on a moment later.
local INCIDENT_SUBCATEGORY = "wh_event_subcategory_faction_event_dilemma_incident"

local function grant_pact_allegiance()
	cm:disable_event_feed_events(true, "", INCIDENT_SUBCATEGORY, "")
	cm:callback(function()
		cm:disable_event_feed_events(false, "", INCIDENT_SUBCATEGORY, "")
		log("incident messages switched back on")
	end, 2)
	local steps = {
		{ PACT_INCIDENT, FACTION_KEY, { NKARI_FACTION_KEY, EXCESS_FACTION_KEY } },
		{ PACT_ALLY_INCIDENT, NKARI_FACTION_KEY, { FACTION_KEY } },
		{ PACT_ALLY_INCIDENT, EXCESS_FACTION_KEY, { FACTION_KEY } },
	}
	for _, step in ipairs(steps) do
		local ok, err = pcall(send_allegiance, step[1], step[2], step[3])
		if not ok then
			log("ERROR granting Allegiance (" .. step[2] .. "): " .. tostring(err))
		end
	end
end

---------------------------------------------------------------------------
-- 2. Starting hero: Khainite Assassin -> Druchii Anointed
---------------------------------------------------------------------------
local function replace_assassin(faction, morathi)
	-- The starting assassin closest to Morathi (there is normally just the one).
	local assassin, best = nil, nil
	local characters = faction:character_list()
	for i = 0, characters:num_items() - 1 do
		local character = characters:item_at(i)
		if character:character_subtype(ASSASSIN_SUBTYPE) then
			local dx = character:logical_position_x() - morathi:logical_position_x()
			local dy = character:logical_position_y() - morathi:logical_position_y()
			local distance = dx * dx + dy * dy
			if not best or distance < best then
				assassin, best = character, distance
			end
		end
	end
	if not assassin then
		log("no starting Khainite Assassin found, nothing replaced")
		return
	end
	-- 2026-12-18: the Druchii Anointed is Tides of Torment (Dechala) content; a human Cult without it keeps the Assassin.
	if druchii_dlc_subtype_ok and not druchii_dlc_subtype_ok(FACTION_KEY, ANOINTED_SUBTYPE) then
		log("Druchii Anointed: DLC not owned, the starting Khainite Assassin stays")
		return
	end

	local x, y = assassin:logical_position_x(), assassin:logical_position_y()
	log("step: removing the starting Khainite Assassin at " .. x .. ", " .. y)
	cm:kill_character(cm:char_lookup_str(assassin), false, true)
	log("step: Assassin removed, finding a spot for the Druchii Anointed")

	-- Spawn on the freed spot, or the nearest valid one.
	local sx, sy = x, y
	local ok, vx, vy = pcall(function()
		return cm:find_valid_spawn_location_for_character_from_position(FACTION_KEY, x, y, false)
	end)
	if ok and type(vx) == "number" and vx >= 0 and type(vy) == "number" and vy >= 0 then
		sx, sy = vx, vy
	end
	log("step: creating the Druchii Anointed at " .. sx .. ", " .. sy)
	local anointed = cm:create_agent(FACTION_KEY, ANOINTED_TYPE, ANOINTED_SUBTYPE, sx, sy, true)
	if anointed then
		log("Khainite Assassin at " .. x .. ", " .. y .. " replaced by a Druchii Anointed at " .. sx .. ", " .. sy)
	else
		log("ERROR: the Druchii Anointed could not be spawned at " .. sx .. ", " .. sy)
	end
end

---------------------------------------------------------------------------
-- 3. Starting building: Conscription Halls -> Cultist Gathering at Quintex (tier 1 since 2026-12-16, author; was the
--    tier 2 Den of Indulgence)
---------------------------------------------------------------------------
-- Same instant swap CA uses (wh3_dlc27_nor_generic.lua): dismantle the slot, then place the
-- new building in it. Only if the Cult of Pleasure owns Quintex at the start.
local QUINTEX = "wh3_main_combi_region_ancient_city_of_quintex"
local OLD_BUILDING = "wh2_main_def_barracks_1"        -- Conscription Halls
local NEW_BUILDING = "wh2_main_def_pleasure_cult_1"   -- Cultist Gathering

local function swap_quintex_building()
	local region = cm:get_region(QUINTEX)
	if not region or region:is_null_interface() or region:owning_faction():name() ~= FACTION_KEY then
		log("Quintex not owned by the Cult of Pleasure at start, building unchanged")
		return
	end
	local slots = region:slot_list()
	for i = 0, slots:num_items() - 1 do
		local slot = slots:item_at(i)
		-- Either version of the Halls: the conversion in section 7 may already have run.
		if slot:has_building() and (slot:building():name() == OLD_BUILDING
				or slot:building():name() == "druchii_cult_barracks_1") then
			cm:region_slot_instantly_dismantle_building(slot)
			cm:region_slot_instantly_upgrade_building(slot, NEW_BUILDING)
			local now = slot:has_building() and slot:building():name() or "nothing"
			log("Quintex slot " .. i .. ": " .. OLD_BUILDING .. " replaced, now holds " .. now)
			return
		end
	end
	log("no " .. OLD_BUILDING .. " found at Quintex, building unchanged")
end

local DIPLOMACY_PENDING = "druchii_cult_start_diplomacy_pending"

local function faction_is_human(key)
	local f = cm:get_faction(key)
	return f and not f:is_null_interface() and f:is_human()
end

-- The Cult's starting diplomacy (was inline in the first tick until 2026-12-03).
local function start_diplomacy(when)
	log("start diplomacy (" .. when .. ")")
	-- 2026-12-16 crash fix: opening the "Military Alliance with Seducers of Slaanesh" message that force_alliance
	-- posts at the first tick crashed the game (Warhammer3.exe+0x1eb7d2c). The diplomacy messages are switched off
	-- while the treaties are made and back on a moment later, as CA's scripts do around scripted treaties
	-- (disable_event_feed_events on wh_event_category_diplomacy).
	cm:disable_event_feed_events(true, "wh_event_category_diplomacy", "", "")
	cm:callback(function()
		cm:disable_event_feed_events(false, "wh_event_category_diplomacy", "", "")
		log("diplomacy messages switched back on")
	end, 2)
	local ok, err
	-- Start allied with N'Kari (Seducers of Slaanesh): peace first, then a military alliance,
	-- the way CA's Chaos invasion episode allies factions.
	ok, err = pcall(function()
		local nkari = cm:get_faction(NKARI_FACTION_KEY)
		if not nkari or nkari:is_null_interface() or nkari:is_dead() then
			log("N'Kari's faction not found, no alliance")
			return
		end
		cm:force_make_peace(FACTION_KEY, NKARI_FACTION_KEY)
		cm:force_alliance(FACTION_KEY, NKARI_FACTION_KEY, true)
		log("allied with N'Kari (" .. NKARI_FACTION_KEY .. ")")
		-- Permanent relations bonus both ways (+75 each, DB bundles), so the alliance holds.
		cm:apply_effect_bundle(PACT_CULT_BUNDLE, FACTION_KEY, 0)
		cm:apply_effect_bundle(PACT_NKARI_BUNDLE, NKARI_FACTION_KEY, 0)
		log("pact relations bundles applied")
	end)
	if not ok then
		log("ERROR on first tick (N'Kari pact): " .. tostring(err))
	end
	-- The Cult of Excess starts as the Cult's vassal.
	ok, err = pcall(make_excess_vassal)
	if not ok then
		log("ERROR on first tick (Cult of Excess vassal): " .. tostring(err))
	end
	-- Trade agreements with N'Kari and the Cult of Excess.
	ok, err = pcall(make_pact_trade_agreements)
	if not ok then
		log("ERROR on first tick (trade agreements): " .. tostring(err))
	end
	-- Starting Allegiance both ways with N'Kari and the Cult of Excess: CA grants Allegiance only
	-- through payloads, so it comes as incidents. A moment after the first tick, once the
	-- alliance and vassalage are in place.
	cm:callback(function()
		local ok2, err2 = pcall(grant_pact_allegiance)
		if not ok2 then
			log("ERROR granting Allegiance: " .. tostring(err2))
		end
	end, 1)
	cm:set_saved_value(DIPLOMACY_PENDING, false)
end

core:add_listener("druchii_cult_start_diplomacy_deferred", "FactionTurnEnd",
	function(context)
		return context:faction():is_human() and cm:get_saved_value(DIPLOMACY_PENDING) == true
	end,
	function(context)
		local ok, err = pcall(start_diplomacy, "end of " .. context:faction():name() .. "'s turn")
		if not ok then
			log("ERROR in the deferred start diplomacy: " .. tostring(err))
		end
	end, true)

cm:add_first_tick_callback_new(function()
	-- Only Immortal Empires.
	if cm:get_campaign_name() ~= "main_warhammer" then
		return
	end
	-- 2026-12-16 crash fix (CRASH 13, Warhammer3.exe+0x1eb7d2c): opening the turn-1 "hero recruited" messages of the
	-- heroes made here (Druchii Anointed, Sorceress, Coven Assassin, the Cult of Excess's Sorceress, who is embedded
	-- in Arathar's army right after) crashed the game. Character and agent messages are off during this set-up and
	-- back on a moment later, as CA's scripts do around their own spawns (wh_event_category_character / _agent).
	-- Province messages too: the Quintex building swap's "Demolition complete" (a dismantled slot rebuilt at once).
	cm:disable_event_feed_events(true, "wh_event_category_character", "", "")
	cm:disable_event_feed_events(true, "wh_event_category_agent", "", "")
	cm:disable_event_feed_events(true, "wh_event_category_provinces", "", "")
	cm:callback(function()
		cm:disable_event_feed_events(false, "wh_event_category_character", "", "")
		cm:disable_event_feed_events(false, "wh_event_category_agent", "", "")
		cm:disable_event_feed_events(false, "wh_event_category_provinces", "", "")
		log("character, agent and province messages switched back on")
	end, 2)
	local ok, err = pcall(function()
		local faction = cm:get_faction(FACTION_KEY)
		if not faction or faction:is_null_interface() or faction:is_dead() then
			log("faction " .. FACTION_KEY .. " not found, nothing changed")
			return
		end
		local morathi = find_morathi(faction)
		if not morathi then
			log("Morathi not found, nothing changed")
			return
		end
		reshape_army(morathi)
		local ok_banner, err_banner = pcall(give_banner_of_ghrond, morathi)
		if not ok_banner then
			log("ERROR on first tick (Banner of Ghrond): " .. tostring(err_banner))
		end
		replace_assassin(faction, morathi)
		swap_quintex_building()
	end)
	if not ok then
		log("ERROR on first tick: " .. tostring(err))
	end
	-- Diplomacy (N'Kari alliance, Cult of Excess vassal, trade, Allegiance): see start_diplomacy below. Now if the Cult
	-- is a human player's; otherwise when the human player ends turn 1, so its war popups for other players (e.g.
	-- Eataine asked about the war with the Cult's vassal) no longer come before the intro (2026-12-03, author).
	if faction_is_human(FACTION_KEY) then
		start_diplomacy("first tick")
	else
		cm:set_saved_value(DIPLOMACY_PENDING, true)
		log("start diplomacy deferred to the end of the human player's turn 1")
	end
	-- Arathar's army: +2 Darkshards (Shields), +4 Depraved Cultists, +2 Dark Riders, +2 Reaper Bolt Throwers; then every second Bleakswords in each army becomes Depraved Cultists.
	ok, err = pcall(reinforce_faction_leader, EXCESS_FACTION_KEY, EXCESS_EXTRA_UNITS, "Cult of Excess leader")
	if not ok then
		log("ERROR on first tick (Cult of Excess army): " .. tostring(err))
	end
	ok, err = pcall(swap_excess_bleakswords)
	if not ok then
		log("ERROR on first tick (Cult of Excess Bleakswords): " .. tostring(err))
	end
	ok, err = pcall(reshape_bael_sammon_army)
	if not ok then
		log("ERROR on first tick (Bael'Sammon's army): " .. tostring(err))
	end
	-- Cult of Excess (2026-11-28, author): a Sorceress (Lore of Dark Magic) in Arathar's army (created and
	-- embedded, CA's calls; the veterans step below raises her to level 6), and Arathar is
	-- renamed "Arathar the Depraved" (CA's custom-name call). Same first-tick sequence as the other
	-- starting characters, after the Cult's own character work.
	ok, err = pcall(function()
		local excess = cm:get_faction(EXCESS_FACTION_KEY)
		if not excess or excess:is_null_interface() or excess:is_dead() or not excess:has_faction_leader() then
			log("Cult of Excess leader not found, no Sorceress / name")
			return
		end
		local arathar = excess:faction_leader()
		if arathar:has_military_force() then
			-- Created at Arathar's position and embedded in his army (2026-11-28: spawn_agent_at_military_force
			-- only placed her next to it).
			local x, y = cm:find_valid_spawn_location_for_character_from_position(EXCESS_FACTION_KEY,
				arathar:logical_position_x(), arathar:logical_position_y(), true)
			local sorceress = (x and x >= 0) and cm:create_agent(EXCESS_FACTION_KEY, "wizard", "wh2_main_def_sorceress_dark", x, y, true)
			if sorceress then
				cm:embed_agent_in_force(sorceress, arathar:military_force())
				log("Cult of Excess: Sorceress (Dark) embedded in Arathar's army")
			else
				log("Cult of Excess: Sorceress (Dark) could not be created near Arathar")
			end
		end
		cm:change_character_custom_name(arathar, "Arathar", "the Depraved", "", "")
		log("Cult of Excess leader renamed Arathar the Depraved")
	end)
	if not ok then
		log("ERROR on first tick (Cult of Excess Sorceress / name): " .. tostring(err))
	end
	-- Cult of Excess veterans: a moment later, so the units just granted are in the army.
	cm:callback(function()
		local ok3, err3 = pcall(make_excess_veterans)
		if not ok3 then
			log("ERROR on first tick (Cult of Excess veterans): " .. tostring(err3))
		end
	end, 0.5)
	-- Bael'Sammon and his army are kept again (2026-11-29, author): the removal from v36 is undone, since
	-- the army outside Lothern may be part of other factions' opening missions (e.g. Eltharion / Tyrion).
	-- Extra starting heroes: a Sorceress (Dark) in Saphery, a Khainite Assassin near Ghrond.
	spawn_starting_heroes()
end)

local SLAANESH_CORRUPTION_KEY = "wh3_main_corruption_slaanesh"
-- The Faithful of Ghrond (author 2026-11-30, reworked 2026-12-16): on a new campaign the Slaanesh corruption of
-- Ghrond's province is raised to GHROND_CORRUPTION (CA's change_corruption_in_province_by, "events" factor) and the
-- Cult gets a popup (builder section 39). Until 2026-12-16 CA's Minor Cult "Cult of Pleasure" was placed in Ghrond
-- with a target-less copy of CA's Minor Cult intro, whose World Events entry crashed the game when hovered (CRASH 13).
local GHROND_REGION = "wh3_main_combi_region_ghrond"
local GHROND_CORRUPTION = 60
local GHROND_INCIDENT = "druchii_cult_incident_ghrond_minor_cult"

local function seed_ghrond_corruption()
	local region = cm:get_region(GHROND_REGION)
	if not region or region:is_null_interface() then
		log("Faithful of Ghrond: no region " .. GHROND_REGION .. ", skipped")
		return
	end
	local current = cm:get_corruption_value_in_region(region, SLAANESH_CORRUPTION_KEY) or 0
	if current < GHROND_CORRUPTION then
		cm:change_corruption_in_province_by(region:province_name(), SLAANESH_CORRUPTION_KEY, GHROND_CORRUPTION - current, "events")
	end
	log("Faithful of Ghrond: Slaanesh corruption in " .. region:province_name() .. " " .. tostring(current) .. " -> "
		.. tostring(cm:get_corruption_value_in_region(region, SLAANESH_CORRUPTION_KEY)))
	if faction_is_human(FACTION_KEY) then
		cm:trigger_incident(FACTION_KEY, GHROND_INCIDENT, true)
		log("Faithful of Ghrond: popup sent")
	end
end

cm:add_first_tick_callback_new(function()
	if cm:get_campaign_name() ~= "main_warhammer" then
		return
	end
	cm:callback(function()
		local ok, err = pcall(seed_ghrond_corruption)
		if not ok then
			log("ERROR on first tick (Faithful of Ghrond): " .. tostring(err))
		end
	end, 4)   -- after the set-up's messages are switched back on (pact incidents 1 s + 2 s)
end)

---------------------------------------------------------------------------
-- 10. No confederation between the Cult and the other Dark Elves (author 2026-12-08)
---------------------------------------------------------------------------
-- Neither side can offer or accept "form confederation" between the Cult and any other Dark Elf faction (the
-- whole subculture, modded factions included). The Cult's own offshoots stay open: the Cult of Excess (its vassal at
-- the start) and its separatist rebels. Applied on every load and again at each Dark Elf faction's turn start, as
-- some CA scripts switch confederation back on for a subculture. Diplomacy setting only, safe on any turn.
local CONFED_SUBCULTURE = "wh2_main_sc_def_dark_elves"
local CONFED_OPEN = { "wh2_main_def_cult_of_excess", "wh2_main_def_cult_of_pleasure_separatists" }

local function block_cult_confederation()
	local cult = "faction:" .. FACTION_KEY
	cm:force_diplomacy(cult, "subculture:" .. CONFED_SUBCULTURE, "form confederation", false, false, true)
	for _, key in ipairs(CONFED_OPEN) do
		cm:force_diplomacy(cult, "faction:" .. key, "form confederation", true, true, true)
	end
end

cm:add_first_tick_callback(function()
	local ok, err = pcall(block_cult_confederation)
	log(ok and "confederation with other Dark Elves blocked (both ways)" or ("ERROR blocking confederation: " .. tostring(err)))
end)

core:add_listener("druchii_cult_no_confederation", "FactionTurnStart",
	function(context) return context:faction():subculture() == CONFED_SUBCULTURE end,
	function()
		local ok, err = pcall(block_cult_confederation)
		if not ok then
			log("ERROR blocking confederation: " .. tostring(err))
		end
	end,
	true)

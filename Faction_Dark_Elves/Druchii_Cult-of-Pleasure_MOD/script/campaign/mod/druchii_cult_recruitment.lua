-- Druchii_Cult-of-Pleasure_MOD (campaign), recruitment: daemon caps (4), unit limits (5), levy caps
-- (6), the Cult's own building chains (7, with the Beastmaster follower) and the Regiments of
-- Renown (16).
-- Section numbers and the full overview: druchii_cult_core.lua. Shares its top-level names with
-- the other three files through druchii_cult_env (made in druchii_cult_core.lua, which loads first).
setfenv(1, druchii_cult_env)

---------------------------------------------------------------------------
-- 4. Daemonette caps from Dens of Indulgence
---------------------------------------------------------------------------
-- Base cap of 5 Daemonettes and 2 Exalted Daemonettes (set here, in DEN_BUNDLE). On top:
-- +1 Daemonettes for every Den of Indulgence (Pleasure Cult tier 2) and +1 Exalted Daemonettes
-- for every Halls of Hedonism (tier 4). Higher tiers keep counting (a Den upgraded to a House
-- still counts as a Den), so upgrading never loses a bonus. Recounted at the start of every Cult
-- turn and on load. Only region slots are read (no characters: see the crash notes below).
local DEN_BUNDLE = "druchii_cult_den_daemonette_caps"
local CAP_DAEMONETTES = "druchii_cult_effect_unit_cap_daemonettes"
local CAP_EXALTED = "druchii_cult_effect_unit_cap_exalted_daemonettes"
-- 2026-11-26 (author): Seekers of Slaanesh (3 +1 per House of Pleasure, tier 3+, between the
-- Daemonettes and the Exalted) and the Summoned Daemon Prince of Slaanesh (1 per tier 5). 2026-12-10: both fixed now, 6 Seekers and 3 Princes.
local CAP_SEEKERS = "druchii_cult_effect_unit_cap_seekers"
local CAP_PRINCE = "druchii_cult_effect_unit_cap_daemon_prince"
local PLEASURE_CULT_TIER = {
	wh2_main_def_pleasure_cult_1 = 1,
	wh2_main_def_pleasure_cult_2 = 2,
	wh2_main_def_pleasure_cult_3 = 3,
	wh2_main_def_pleasure_cult_4 = 4,
	wh2_main_def_pleasure_cult_5 = 5,
}

-- 2026-12-10 (author): Seekers and the Daemon Prince now have fixed caps (6 and 3), no longer raised by the temples.
local BASE_DAEMONETTES, BASE_EXALTED, BASE_SEEKERS, BASE_PRINCE = 5, 2, 6, 3
local ASSASSIN_CAP = "druchii_cult_effect_agent_cap_increase_coven_assassin"   -- 2026-12-06: Coven wording (build_cult.py section 9)
local EXECUTIONERS_HALL = "druchii_cult_murder_2"   -- only counted for the log (no longer built since 2026-12-06)

-- Returns the number of Dens (tier 2+), Houses of Pleasure (tier 3+), Halls of Hedonism (tier 4+),
-- tier 5 temples and Executioner's Halls.
local function count_dens(faction)
	local dens, houses, halls, palaces, executioners = 0, 0, 0, 0, 0
	local regions = faction:region_list()
	for i = 0, regions:num_items() - 1 do
		local slots = regions:item_at(i):slot_list()
		for j = 0, slots:num_items() - 1 do
			local slot = slots:item_at(j)
			local tier = slot:has_building() and PLEASURE_CULT_TIER[slot:building():name()]
			if tier and tier >= 2 then
				dens = dens + 1
			end
			if tier and tier >= 3 then
				houses = houses + 1
			end
			if tier and tier >= 4 then
				halls = halls + 1
			end
			if tier and tier >= 5 then
				palaces = palaces + 1
			end
			if slot:has_building() and slot:building():name() == EXECUTIONERS_HALL then
				executioners = executioners + 1
			end
		end
	end
	return dens, houses, halls, palaces, executioners
end

local refresh_locks   -- section 5: province-cap card locks
local set_recruit_cards_hidden   -- section 5b

-- The caps the temples allow (saved by update_den_caps): Daemonettes, Exalted, Seekers, Prince.
local function base_caps()
	local saved = cm:get_saved_value("druchii_cult_den_caps_base")
	if type(saved) == "table" and saved.d and saved.e and saved.s and saved.p then
		return saved.d, saved.e, saved.s, saved.p
	end
	return BASE_DAEMONETTES, BASE_EXALTED, BASE_SEEKERS, BASE_PRINCE
end

-- Writes the caps onto the custom bundle (shown in the faction effects; the limit itself is
-- enforced by the auto-cancel in section 5); does nothing if they're already applied.
local function apply_caps(daemonette_cap, exalted_cap, seekers_cap, prince_cap)
	local faction = cm:get_faction(FACTION_KEY)
	if not faction or faction:is_null_interface() or faction:is_dead() then
		return false
	end
	local current = daemonette_cap .. "/" .. exalted_cap .. "/" .. seekers_cap .. "/" .. prince_cap
	if cm:get_saved_value("druchii_cult_den_caps_applied") == current and faction:has_effect_bundle(DEN_BUNDLE) then
		return false
	end
	local values = {
		[CAP_DAEMONETTES] = daemonette_cap,
		[CAP_EXALTED] = exalted_cap,
		[CAP_SEEKERS] = seekers_cap,
		[CAP_PRINCE] = prince_cap,
		-- The Executioner's Hall's +2 Assassins is now on the Cult's own building (DB), so 0 here.
		[ASSASSIN_CAP] = 0,
	}
	cm:remove_effect_bundle(DEN_BUNDLE, FACTION_KEY)
	local bundle = cm:create_new_custom_effect_bundle(DEN_BUNDLE)
	local effects = bundle:effects()
	for i = 0, effects:num_items() - 1 do
		local effect = effects:item_at(i)
		bundle:set_effect_value(effect, values[effect:key()] or 0)
	end
	bundle:set_duration(0)
	cm:apply_custom_effect_bundle_to_faction(bundle, faction)
	cm:set_saved_value("druchii_cult_den_caps_applied", current)
	return true
end

-- 5c. Fixed caps (author 2026-12-08): 6 each of the Cult's copies of Chaos Warriors and Chaos Knights of Slaanesh,
-- Cold One Knights, Preytons, Pleasureseekers and (2026-12-10) Anointed Blade Maidens (Witch Elves copy). The values are in the DB bundle (build_cult.py section 41); it is
-- put on the Cult whenever the Den caps are checked (load, Cult turn start) if missing. Faction work only.
local FIXED_CAPS_BUNDLE = "druchii_cult_regiment_caps"

local function apply_fixed_caps(faction)
	if not faction:has_effect_bundle(FIXED_CAPS_BUNDLE) then
		cm:apply_effect_bundle(FIXED_CAPS_BUNDLE, FACTION_KEY, 0)
		log("fixed caps bundle applied (6 Chaos Warriors, Chaos Knights, Cold One Knights, Anointed Blade Maidens, Sisters of Slaughter, Bloodwrack Medusas; 3 Pleasureseekers, Bloodwrack Shrines, War Hydras)")
	end
end

-- 5d. The Cult's techs (Druchii_Tech-Tree_MOD, 2026-12-16, author):
--   Endless Debauchery doubles the Daemonette and Exalted caps (the temples' values x2);
--   Night of a Thousand Pleasures: each Sacrifice to Slaanesh performed after the research adds 1 to the Chaos Warriors
--   of Slaanesh and Summoned Daemon Prince caps, for good (count saved by druchii_cult_events.lua). The count goes on
--   the custom bundle druchii_cult_night_caps (both caps, game-enforced) and into the script's own Prince limit.
local ENDLESS_TECH = "druchii_tech_def_3_3_2_slaanesh"
local NIGHT_BUNDLE = "druchii_cult_night_caps"
local NIGHT_COUNT = "druchii_cult_night_rites"

local function faction_has_tech(faction, tech)
	local ok, result = pcall(function() return faction:has_technology(tech) end)
	return ok and result
end

local function apply_night_caps(faction, count)
	if cm:get_saved_value("druchii_cult_night_caps_applied") == count and (count == 0 or faction:has_effect_bundle(NIGHT_BUNDLE)) then
		return
	end
	cm:remove_effect_bundle(NIGHT_BUNDLE, FACTION_KEY)
	if count > 0 then
		local bundle = cm:create_new_custom_effect_bundle(NIGHT_BUNDLE)
		local effects = bundle:effects()
		for i = 0, effects:num_items() - 1 do
			bundle:set_effect_value(effects:item_at(i), count)
		end
		bundle:set_duration(0)
		cm:apply_custom_effect_bundle_to_faction(bundle, faction)
	end
	cm:set_saved_value("druchii_cult_night_caps_applied", count)
	log("Night of a Thousand Pleasures: Chaos Warriors of Slaanesh and Daemon Prince caps +" .. count)
end

function update_den_caps()
	local faction = cm:get_faction(FACTION_KEY)
	if not faction or faction:is_null_interface() or faction:is_dead() then
		return
	end
	apply_fixed_caps(faction)
	local dens, houses, halls, palaces, executioners = count_dens(faction)
	local d, e = BASE_DAEMONETTES + dens, BASE_EXALTED + halls
	local s, p = BASE_SEEKERS, BASE_PRINCE   -- fixed since 2026-12-10
	if faction_has_tech(faction, ENDLESS_TECH) then
		d, e = d * 2, e * 2
	end
	local night = cm:get_saved_value(NIGHT_COUNT) or 0
	apply_night_caps(faction, night)
	local old = cm:get_saved_value("druchii_cult_den_caps_base")
	if not (type(old) == "table" and old.d == d and old.e == e and old.s == s and old.p == p) then
		cm:set_saved_value("druchii_cult_den_caps_base", { d = d, e = e, s = s, p = p })
		log("Dens of Indulgence: " .. dens .. ", Houses of Pleasure: " .. houses .. ", Halls of Hedonism: " .. halls
			.. ", tier 5 temples: " .. palaces .. ", Executioner's Halls: " .. executioners
			.. " -> caps: Daemonettes " .. d .. ", Exalted " .. e .. ", Seekers " .. s .. ", Daemon Prince " .. p
			.. " (Executioner's Hall gives its +2 Assassins itself)")
	end
	apply_caps(d, e, s, p)
	refresh_locks()
end

core:add_listener("druchii_cult_den_caps_turn", "FactionTurnStart",
	function(context) return context:faction():name() == FACTION_KEY end,
	function() update_den_caps() end, true)
-- 2026-11-29: also recount when a Pleasure Cult building completes (from turn 2, the turn-1 load lesson;
-- building reads in pcall) and when a settlement changes hands, so a new tier 5 temple's Daemon Prince
-- counts at once (the tier 5 test: the Prince was cancelled at cap 0 until the next recount).
core:add_listener("druchii_cult_den_caps_building", "BuildingCompleted",
	function(context)
		if cm:model():turn_number() < 2 then
			return false
		end
		local ok, result = pcall(function()
			local building = context:building()
			return building:faction():name() == FACTION_KEY and string.find(building:name(), "pleasure_cult") ~= nil
		end)
		return ok and result
	end,
	function() cm:callback(function() pcall(update_den_caps) end, 0.2) end, true)
core:add_listener("druchii_cult_den_caps_research", "ResearchCompleted",
	function(context)
		return context:faction():name() == FACTION_KEY and context:technology() == ENDLESS_TECH
	end,
	function() cm:callback(function() pcall(update_den_caps) end, 0.2) end, true)
core:add_listener("druchii_cult_den_caps_region", "RegionFactionChangeEvent",
	function(context)
		local new_owner = context:region():owning_faction()
		local previous = context:previous_faction()
		return (not new_owner:is_null_interface() and new_owner:name() == FACTION_KEY)
			or (not previous:is_null_interface() and previous:name() == FACTION_KEY)
	end,
	function() cm:callback(function() pcall(update_den_caps) end, 0.3) end, true)

-- Saves from the Sorceress version: drop its bundle (it would otherwise stay applied).
OLD_SORC_BUNDLE = "druchii_cult_sorceress_daemonette_caps"

---------------------------------------------------------------------------
-- 5. Unit limits: Den/Hall caps, 6 per army for daemon units, levy caps (card locks at the limit)
---------------------------------------------------------------------------
-- These units are "never capped" in vanilla (main_units campaign_cap -1), and the game ignores
-- unit_cap bonuses on such units, so the cap bundles only show the numbers. The limits are
-- enforced here (human player only).
-- v42 (author, 2026-11-29): a unit card is locked (event restriction, tooltip "Current maximum
-- reached") as soon as its limit is reached, counting recruited + queued units; it unlocks when the
-- limit rises (new temple / settlement / tier) or units are lost. The lock is re-applied right on
-- each recruit click (with the clicked unit counted even if the panel hasn't shown it yet), on
-- cancel, army selection, panel opening, turn start and cap recounts. The army cap lock follows the
-- selected army. The auto-cancel below (5b) stays as a silent backstop only. (v40 had the same
-- change but never loaded: the single script file was over Lua's 200-local limit.)
-- v43 (author, 2026-11-29): v42's locks drew the greyed "infinity" card, not the game's chains and
-- padlock: that lock only exists for units capped in their data. The Cult now recruits its own copies
-- of these units (DB: cult_unit_copies.py) with the game's own cap (main_units campaign_cap 0, plus
-- the unit_cap values of the Temples of Excess and levy bundles this script sets): "x/y" on the card
-- and the game's lock. The script keeps only the 6-per-army daemon limit (an event-restriction lock,
-- the greyed card, while the selected army has 6) and locks the vanilla originals (also excluded in
-- the DB, in case that exclusion doesn't cover units). The faction-cap and levy parts of the backstop
-- below can't trigger any more; the Dreadspears card hiding is off (the copy is only offered at the
-- Halls of Ravaging; the hiding never found the panel anyway).
-- History (kept for reference):
--   Daemonettes / Exalted: never locked (v11's locks greyed out every Daemonette card, queued
--     ones too). Instead, a moment after one is queued, if the faction now has more than the
--     Dens / Halls allow, or the army more than 6 of the two together, the newest queued one is
--     cancelled by clicking its queued card (the game refunds it) and a short message is shown.
--     Only units queued past a limit are cancelled, never ones the army/faction already had when
--     the army was selected.
--   Bleakswords, Darkshards, Dreadspears (v21): handled like Daemonettes. One queued past its levy
--     cap (section 6) is cancelled and refunded; so is a Dreadspears queued in a province without
--     Halls of Ravaging. The Dreadspears card is also hidden there (it would otherwise show, as the
--     vanilla settlement building offers them). No card locks (v11-v20 locked them; cleared on load).
-- Counts include the recruitment queues, read from each army's UI context
-- (PendingRecruitmentUnitList, what the army panel shows), so cancels can't drift them.
-- AI armies aren't limited per army.
local DAEMONETTE = "druchii_cult_sla_inf_daemonette_0"
local EXALTED = "druchii_cult_sla_inf_daemonette_1"
local SEEKERS = "druchii_cult_sla_cav_seekers_of_slaanesh_0"
local PRINCE = "druchii_cult_mon_daemon_prince_slaanesh_summoned"
-- Daemon units with a faction cap from the temples (auto-cancel past it). Seekers and the
-- Summoned Daemon Prince joined 2026-11-26 (author).
local DAEMONETTE_UNITS = {
	[DAEMONETTE] = true,
	[EXALTED] = true,
	[SEEKERS] = true,
	[PRINCE] = true,
}
-- The ones that count towards the 6 per army (the Prince doesn't: his cap is 1 per tier 5 temple):
-- the Cult's copies, and the vanilla ones an army may still have (older saves).
local ARMY_UNITS = {
	[DAEMONETTE] = true,
	[EXALTED] = true,
	[SEEKERS] = true,
	wh3_main_sla_inf_daemonette_0 = true,
	wh3_main_sla_inf_daemonette_1 = true,
	wh3_main_sla_cav_seekers_of_slaanesh_0 = true,
}
-- v43: the vanilla units the Cult recruits its own copies of; locked for the Cult on every check.
local VANILLA_ORIGINALS = {
	"wh3_main_sla_inf_daemonette_0", "wh3_main_sla_inf_daemonette_1", "wh3_main_sla_cav_seekers_of_slaanesh_0",
	"wh2_main_def_inf_bleakswords_0", "wh2_main_def_inf_darkshards_0", "wh2_main_def_inf_dreadspears_0",
	-- 2026-12-08 (author): copies with a fixed cap of 6 (section 5c)
	"wh3_dlc20_chs_inf_chaos_warriors_msla", "wh3_dlc20_chs_cav_chaos_knights_msla", "wh2_main_def_cav_cold_one_knights_0",
	"wh3_dlc27_sla_cav_pleasureseekers",   -- 2026-12-14: Preyton gone (locked in druchii_cult_core.lua instead)
	"wh2_main_def_inf_witch_elves_0",   -- 2026-12-10: the Cult's copy is the Anointed Blade Maidens (cap 6)
	-- 2026-12-10 (author): Sisters of Slaughter 6, Bloodwrack Medusa 6, Bloodwrack Shrine 3, War Hydra 3
	"wh2_dlc10_def_inf_sisters_of_slaughter", "wh2_dlc14_def_mon_bloodwrack_medusa_0",
	"wh2_dlc14_def_veh_bloodwrack_shrine_0", "wh2_main_def_mon_war_hydra",
}
local TOOLTIP_OWN_REGIMENT = "druchii_cult_own_regiment"
local ARMY_CAP = 6
-- v47 (author, 2026-11-29): no per-army daemon limit any more. Its script lock greyed the army's queued daemons
-- and held them until the turn ended (v46 lifted it at turn end), which players can't read; daemons are only
-- limited by the game's own faction caps (Temples of Excess). Off: no army lock, no army cancel; the counts
-- are still logged.
local ARMY_LIMIT = false

local function army_daemons(counts)
	local n = 0
	for key in pairs(ARMY_UNITS) do
		n = n + (counts[key] or 0)
	end
	return n
end

-- Faction caps per daemon unit key.
local function daemon_caps()
	local d, e, s, p = base_caps()
	-- + Night of a Thousand Pleasures (its own bundle carries the same count, section 5d)
	p = p + (cm:get_saved_value("druchii_cult_night_rites") or 0)
	return { [DAEMONETTE] = d, [EXALTED] = e, [SEEKERS] = s, [PRINCE] = p }
end
-- Levy units (section 6; the values are now fixed faction caps, 2026-12-09: only the keys are used).
local PROVINCE_UNITS = {
	druchii_cult_def_inf_bleakswords_0 = 1,
	druchii_cult_def_inf_darkshards_0 = 2,
	druchii_cult_def_inf_dreadspears_0 = 3,
}
local COUNTED_UNITS = {}
for key in pairs(DAEMONETTE_UNITS) do COUNTED_UNITS[key] = true end
for key in pairs(PROVINCE_UNITS) do COUNTED_UNITS[key] = true end
for key in pairs(ARMY_UNITS) do COUNTED_UNITS[key] = true end

local TOOLTIP_NO_PROVINCE = "druchii_cult_no_whole_province"
local TOOLTIP_LEVIES = "druchii_cult_province_cap_full"
local TOOLTIP_NO_HALLS = "druchii_cult_requires_halls_of_ravaging"
-- v42 lock tooltips ("Current maximum reached" + why).
local TOOLTIP_MAX_TEMPLES = "druchii_cult_max_temples"
local TOOLTIP_MAX_ARMY = "druchii_cult_max_army"
local TOOLTIP_MAX_LEVIES = "druchii_cult_max_levies"
-- Units that need a building in the selected army's province, on top of the province caps.
-- Dreadspears: the Dark Elf settlement building offers them too (vanilla, every tier), so without
-- this they could be raised with only tier-1 Conscription Halls.
-- v43: none (the Dreadspears copy is only offered at the Halls of Ravaging, DB).
local HALLS_REQUIRED = {}

-- Does the selected army's province (the Cult's own regions in it) have one of these buildings?
local function army_province_has(force, buildings)
	if not force or force:is_null_interface() or not force:has_general() then
		return false
	end
	local general = force:general_character()
	if not general:has_region() then
		return false
	end
	local province = general:region():province_name()
	local regions = force:faction():region_list()
	for i = 0, regions:num_items() - 1 do
		local region = regions:item_at(i)
		if region:province_name() == province then
			local slots = region:slot_list()
			for j = 0, slots:num_items() - 1 do
				local slot = slots:item_at(j)
				if slot:has_building() and buildings[slot:building():name()] then
					return true
				end
			end
		end
	end
	return false
end

-- Event feed message (campaign_localised_strings in the loc file).
local MSG_PREFIX = "campaign_localised_strings_string_"
local MSG_TITLE = MSG_PREFIX .. "druchii_cult_cancel_title"
local MSG_ARMY = MSG_PREFIX .. "druchii_cult_cancel_army"
local MSG_TEMPLES = MSG_PREFIX .. "druchii_cult_cancel_temples"
local MSG_REFUNDED = MSG_PREFIX .. "druchii_cult_cancel_refunded"
local MSG_LEVIES = MSG_PREFIX .. "druchii_cult_cancel_levies"
local MSG_HALLS = MSG_PREFIX .. "druchii_cult_cancel_halls"
local MSG_PICTURE = 703   -- event picture index (a vanilla scripted event's)

local selected_force_cqi = nil
local last_army = nil      -- counts of the selected army at the last check
local lock_state = {}      -- unit key -> tooltip it's locked with, false if unlocked (nil: unknown)

local queue_source_logged = nil   -- which path last worked (0 = none)

local function new_counts()
	local counts = {}
	for key in pairs(COUNTED_UNITS) do counts[key] = 0 end
	return counts
end

-- The army's recruitment queue read from the UI context: counted units per key, and the unit
-- key of every queued unit in queue order (nil, nil if it can't be read).
local function read_queue(force)
	if not force:has_general() then
		return {}, {}
	end
	local cqi = force:command_queue_index()
	local general_cqi = force:general_character():command_queue_index()
	-- Ways to reach the army's queue in the UI context system; the first is the one that works
	-- (v10/v11 logs), the others are kept in case a patch changes that. The first that works is logged.
	local paths = {
		{ "CcoCampaignCharacter", general_cqi, "MilitaryForceContext.PendingRecruitmentUnitList" },
		{ "CcoCampaignCharacter", tostring(general_cqi), "MilitaryForceContext.PendingRecruitmentUnitList" },
		{ "CcoCampaignMilitaryForce", cqi, "PendingRecruitmentUnitList" },
		{ "CcoCampaignMilitaryForce", tostring(cqi), "PendingRecruitmentUnitList" },
	}
	for n, path in ipairs(paths) do
		local context_type, id, list = path[1], path[2], path[3]
		local ok, queued, order = pcall(function()
			local size = common.get_context_value(context_type, id, list .. ".Size")
			if type(size) ~= "number" then
				return nil
			end
			local queued, order = {}, {}
			for i = 0, size - 1 do
				local key = common.get_context_value(context_type, id, list .. ".At(" .. i .. ").First.UnitRecordContext.Key")
				order[#order + 1] = key or ""
				if COUNTED_UNITS[key] then
					queued[key] = (queued[key] or 0) + 1
				end
			end
			return queued, order
		end)
		if ok and type(queued) == "table" then
			if queue_source_logged ~= n then
				queue_source_logged = n
				log("recruitment queue read from the army panel (path " .. n .. ")")
			end
			return queued, order
		end
	end
	if queue_source_logged ~= 0 then
		queue_source_logged = 0
		log("WARNING: recruitment queue not readable from the UI, counting only recruited units")
	end
	return nil, nil
end

-- Counted units in the army, recruited + queued.
local function count_in_force(force)
	local counts = new_counts()
	local units = force:unit_list()
	for i = 0, units:num_items() - 1 do
		local key = units:item_at(i):unit_key()
		if COUNTED_UNITS[key] then
			counts[key] = counts[key] + 1
		end
	end
	for key, n in pairs((read_queue(force)) or {}) do
		counts[key] = counts[key] + n
	end
	return counts
end

-- Counted units across all the Cult's armies, recruited + queued; also returns the selected
-- army's own counts.
local function count_in_faction(faction)
	local totals, army = new_counts(), nil
	local forces = faction:military_force_list()
	for i = 0, forces:num_items() - 1 do
		local force = forces:item_at(i)
		if not force:is_armed_citizenry() then
			local counts = count_in_force(force)
			for key, n in pairs(counts) do
				totals[key] = totals[key] + n
			end
			if force:command_queue_index() == selected_force_cqi then
				army = counts
			end
		end
	end
	return totals, army
end

local function set_lock(unit_key, tooltip)
	if lock_state[unit_key] == tooltip then
		return
	end
	if lock_state[unit_key] then
		-- Switching tooltip: drop the old restriction first.
		cm:remove_event_restricted_unit_record_for_faction(unit_key, FACTION_KEY)
	end
	if tooltip then
		cm:add_event_restricted_unit_record_for_faction(unit_key, FACTION_KEY, tooltip)
	elseif lock_state[unit_key] == nil then
		-- First check since load: clear any restriction an older version saved.
		cm:remove_event_restricted_unit_record_for_faction(unit_key, FACTION_KEY)
	end
	lock_state[unit_key] = tooltip
	log(unit_key .. (tooltip and (" locked (" .. tooltip .. ")") or " unlocked"))
end

-- Levy limit for a unit: owned settlements of its minimum tier or higher (saved by section 6).
local function levy_cap(unit_key)
	return cm:get_saved_value("druchii_cult_levy_cap_" .. unit_key) or 0
end

---------------------------------------------------------------------------
-- 5a. Counts, card locks at the limits, Dreadspears card visibility
---------------------------------------------------------------------------
-- hint_key/hint_delta: the unit just queued (+1) or cancelled (-1). The UI queue can lag a
-- moment behind the event, so the count is taken as at least / at most the last count +/- 1
-- (and checked again 0.2s later), so a quick second click can't slip past the limit.
refresh_locks = function(hint_key, hint_delta)
	local faction = cm:get_faction(FACTION_KEY)
	if not faction or faction:is_null_interface() or faction:is_dead() then
		return
	end
	local totals, army = count_in_faction(faction)
	if hint_key and COUNTED_UNITS[hint_key] and army and last_army then
		local expected = last_army[hint_key] + hint_delta
		local adjusted
		if hint_delta > 0 then
			adjusted = math.max(army[hint_key], expected)
		else
			adjusted = math.max(0, math.min(army[hint_key], expected))
		end
		totals[hint_key] = totals[hint_key] + adjusted - army[hint_key]
		army[hint_key] = adjusted
	end
	last_army = army

	-- v43: the faction caps (temples, levies) are the game's own; only the selected army's daemon limit
	-- is locked here, and the vanilla originals always are.
	local caps = daemon_caps()
	local army_full = ARMY_LIMIT and army ~= nil and army_daemons(army) >= ARMY_CAP
	for key in pairs(DAEMONETTE_UNITS) do
		set_lock(key, (ARMY_UNITS[key] and army_full) and TOOLTIP_MAX_ARMY or false)
	end
	local force = selected_force_cqi and cm:model():military_force_for_command_queue_index(selected_force_cqi)
	for key in pairs(PROVINCE_UNITS) do
		set_lock(key, false)
	end
	for _, key in ipairs(VANILLA_ORIGINALS) do
		set_lock(key, TOOLTIP_OWN_REGIMENT)
	end
	-- Dreadspears card: hidden where they can't be raised.
	if army then
		local hide = {}
		for key, buildings in pairs(HALLS_REQUIRED) do
			hide[key] = levy_cap(key) == 0 or not army_province_has(force, buildings)
		end
		cm:callback(function() set_recruit_cards_hidden(hide) end, 0.1)
	end

	local line = "faction " .. totals[DAEMONETTE] .. "/" .. caps[DAEMONETTE] .. " Daemonettes, " .. totals[EXALTED] .. "/"
		.. caps[EXALTED] .. " Exalted, " .. totals[SEEKERS] .. "/" .. caps[SEEKERS] .. " Seekers, " .. totals[PRINCE] .. "/"
		.. caps[PRINCE] .. " Daemon Prince"
	if army then
		line = "army " .. selected_force_cqi .. ": " .. army_daemons(army) .. (ARMY_LIMIT and ("/" .. ARMY_CAP) or "")
			.. " daemon units; " .. line
	end
	log(line .. "; levies "
		.. totals.druchii_cult_def_inf_bleakswords_0 .. "/" .. levy_cap("druchii_cult_def_inf_bleakswords_0") .. " Bleakswords, "
		.. totals.druchii_cult_def_inf_darkshards_0 .. "/" .. levy_cap("druchii_cult_def_inf_darkshards_0") .. " Darkshards, "
		.. totals.druchii_cult_def_inf_dreadspears_0 .. "/" .. levy_cap("druchii_cult_def_inf_dreadspears_0") .. " Dreadspears (incl. queued)")
end

---------------------------------------------------------------------------
-- 5b. Backstop (v42): cancel and refund a unit that still got queued past a limit
---------------------------------------------------------------------------
-- The queued unit cards on the army panel, in panel order (CA's lib_campaign_ui finds them the
-- same way: children of units_panel > main_units_panel > units named "QueuedLandUnit ...").
local function queued_cards()
	local cards = {}
	local uic_units = find_uicomponent(core:get_ui_root(), "units_panel", "main_units_panel", "units")
	if not uic_units then
		return cards
	end
	for i = 0, uic_units:ChildCount() - 1 do
		local uic_child = UIComponent(uic_units:Find(i))
		if string.sub(uic_child:Id(), 1, 14) == "QueuedLandUnit" then
			cards[#cards + 1] = uic_child
		end
	end
	return cards
end

-- The unit key behind a queued card, if the card's UI context gives it (nil if not).
local function card_unit_key(uic)
	local tries = {
		{ "CcoUnitDetails", "UnitRecordContext.Key" },
		{ "CcoCampaignUnit", "UnitRecordContext.Key" },
		{ "CcoMainUnitRecord", "Key" },
	}
	for _, try in ipairs(tries) do
		local ok, key = pcall(function()
			local id = uic:GetContextObjectId(try[1])
			if id and id ~= "" then
				return common.get_context_value(try[1], id, try[2])
			end
		end)
		if ok and type(key) == "string" and key ~= "" then
			return key
		end
	end
	return nil
end

-- Clicks the newest queued card of unit_key in the selected army (the game cancels and refunds
-- it). The card is found by the card's own unit key, or else by its position in the queue.
local function cancel_newest_queued(force, unit_key)
	local _, order = read_queue(force)
	local cards = queued_cards()
	-- 1. By the card's own unit key (newest = last).
	for i = #cards, 1, -1 do
		if card_unit_key(cards[i]) == unit_key then
			log("cancelling queued " .. unit_key .. " (card " .. cards[i]:Id() .. ", matched by unit)")
			cards[i]:SimulateLClick()
			return true
		end
	end
	-- 2. By queue position: the n-th queued unit is the n-th queued card.
	if order and #order == #cards then
		for i = #order, 1, -1 do
			if order[i] == unit_key then
				log("cancelling queued " .. unit_key .. " (card " .. cards[i]:Id() .. ", matched by queue position "
					.. i .. " of " .. #order .. ")")
				cards[i]:SimulateLClick()
				return true
			end
		end
	end
	log("WARNING: couldn't find the queued " .. unit_key .. " card to cancel (" .. #cards .. " queued cards, queue "
		.. (order and #order or "unreadable") .. ")")
	return false
end

local function show_cancel_message(detail_key)
	local ok, err = pcall(function()
		cm:show_message_event(FACTION_KEY, MSG_TITLE, detail_key, MSG_REFUNDED, false, MSG_PICTURE)
	end)
	if not ok then
		log("WARNING: cancel message not shown: " .. tostring(err))
	end
end

-- Recruitment option cards (not queued ones) whose id contains a unit key: hidden or shown.
-- hide = { unit_key = true/false }. The recruitment list is rebuilt when the panel refreshes, so
-- this runs again after each recruit/cancel and when the panel opens.
local hidden_logged = {}
set_recruit_cards_hidden = function(hide)
	local ok, err = pcall(function()
		local panel = find_uicomponent(core:get_ui_root(), "units_recruitment")
		if not panel or not panel:Visible() then
			return
		end
		local found = {}
		local function walk(uic, depth)
			local id = uic:Id()
			if string.sub(id, 1, 14) ~= "QueuedLandUnit" then
				for key, want_hidden in pairs(hide) do
					if string.find(id, key, 1, true) then
						found[key] = (found[key] or 0) + 1
						if want_hidden == uic:Visible() then
							uic:SetVisible(not want_hidden)
						end
					end
				end
			end
			if depth < 30 then
				for i = 0, uic:ChildCount() - 1 do
					walk(UIComponent(uic:Find(i)), depth + 1)
				end
			end
		end
		walk(panel, 0)
		for key, want_hidden in pairs(hide) do
			local state = tostring(want_hidden) .. "/" .. tostring(found[key] or 0)
			if hidden_logged[key] ~= state then
				hidden_logged[key] = state
				log(key .. " card " .. (want_hidden and "hidden" or "shown") .. " (" .. (found[key] or 0) .. " card(s) found)")
			end
		end
	end)
	if not ok then
		log("WARNING: recruitment card visibility: " .. tostring(err))
	end
end

local enforce_attempts = 0
-- What the selected army / faction already had before you started queuing (taken when the army
-- is selected, and lowered whenever a check finds less). Units are only cancelled down to
-- max(limit, this), so units queued or recruited earlier are never touched (e.g. if the army got
-- past 6 by a transfer, or the faction is over its cap after losing a Den).
-- v12 tracked each click instead; a click the panel hadn't shown yet could be forgotten and stay
-- queued past the limit.
local before = nil   -- { army = n, [DAEMONETTE] = n, [EXALTED] = n }
-- True between a cancel click and its follow-up check: checks from other clicks wait for it
-- (they retry a moment later), so a cancel the panel hasn't shown yet isn't counted twice.
local cancel_pending = false

local function take_baseline()
	before = nil
	local faction = cm:get_faction(FACTION_KEY)
	if not faction or faction:is_null_interface() or faction:is_dead() or not selected_force_cqi then
		return
	end
	local totals, army = count_in_faction(faction)
	if army then
		before = { army = army_daemons(army) }
		for key in pairs(DAEMONETTE_UNITS) do
			before[key] = totals[key]
		end
		for key in pairs(PROVINCE_UNITS) do
			before[key] = totals[key]
		end
	end
end

-- Checks the selected army after a Daemonette was queued; cancels one unit per pass and checks
-- again until it's within the limits (several can be queued by fast clicking).
local function enforce_daemonette_caps(issued_key, is_follow_up)
	if is_follow_up then
		cancel_pending = false
	elseif cancel_pending then
		cm:callback(function() enforce_daemonette_caps(issued_key) end, 0.3)
		return
	end
	local faction = cm:get_faction(FACTION_KEY)
	local force = selected_force_cqi and cm:model():military_force_for_command_queue_index(selected_force_cqi)
	if not faction or faction:is_null_interface() or not force or force:is_null_interface()
		or force:faction():name() ~= FACTION_KEY then
		return
	end
	local totals, army = count_in_faction(faction)
	if not army then
		return
	end
	local queued = read_queue(force) or {}
	local army_total = army_daemons(army)
	local caps = daemon_caps()
	local b = before or { army = 0 }
	local limit = { army = math.max(ARMY_CAP, b.army) }
	for key in pairs(DAEMONETTE_UNITS) do
		limit[key] = math.max(caps[key], b[key] or 0)
	end
	local function has_queued(key)
		return key and DAEMONETTE_UNITS[key] and (queued[key] or 0) > 0
	end

	-- What to cancel: a unit over its temple cap first, else (army over 6) the one just queued.
	local cancel_key, reason = nil, nil
	for _, key in ipairs({ issued_key, PRINCE, EXALTED, SEEKERS, DAEMONETTE }) do
		if has_queued(key) and totals[key] > limit[key] then
			cancel_key, reason = key, MSG_TEMPLES
			break
		end
	end
	if ARMY_LIMIT and not cancel_key and army_total > limit.army then
		for _, key in ipairs({ issued_key, EXALTED, SEEKERS, DAEMONETTE }) do
			if has_queued(key) and ARMY_UNITS[key] then
				cancel_key, reason = key, MSG_ARMY
				break
			end
		end
	end
	-- Levies (v21): past the levy cap (or what the faction already had), or a Dreadspears queued
	-- where there are no Halls of Ravaging in the army's province.
	if not cancel_key then
		local order = { issued_key }
		for key in pairs(PROVINCE_UNITS) do order[#order + 1] = key end
		for _, key in ipairs(order) do
			if key and PROVINCE_UNITS[key] and (queued[key] or 0) > 0 then
				if HALLS_REQUIRED[key] and not army_province_has(force, HALLS_REQUIRED[key]) then
					cancel_key, reason = key, MSG_HALLS
					break
				elseif totals[key] > math.max(levy_cap(key), b[key] or 0) then
					cancel_key, reason = key, MSG_LEVIES
					break
				end
			end
		end
		if cancel_key then
			log("Levy check, army " .. selected_force_cqi .. ": " .. totals[cancel_key] .. "/" .. levy_cap(cancel_key)
				.. " " .. cancel_key .. " (incl. queued) -> cancelling one (" .. reason .. ")")
		end
	end
	log("Daemonette check, army " .. selected_force_cqi .. ": " .. army_total .. "/" .. limit.army
		.. "; faction " .. totals[DAEMONETTE] .. "/" .. limit[DAEMONETTE] .. " Daemonettes, " .. totals[EXALTED] .. "/"
		.. limit[EXALTED] .. " Exalted, " .. totals[SEEKERS] .. "/" .. limit[SEEKERS] .. " Seekers, " .. totals[PRINCE] .. "/"
		.. limit[PRINCE] .. " Daemon Prince (incl. queued)" .. (cancel_key and (" -> over the limit, cancelling a " .. cancel_key) or ""))
	if not cancel_key then
		enforce_attempts = 0
		-- Within the limits: if the army/faction has fewer than before (cancelled or lost units),
		-- that's the new "before", so the old excess can't be refilled.
		if before then
			before.army = math.min(before.army, army_total)
			for key in pairs(DAEMONETTE_UNITS) do
				before[key] = math.min(before[key] or 0, totals[key])
			end
			for key in pairs(PROVINCE_UNITS) do
				before[key] = math.min(before[key] or 0, totals[key])
			end
		end
		return
	end
	enforce_attempts = enforce_attempts + 1
	if enforce_attempts > 8 then
		log("WARNING: gave up cancelling after 8 tries")
		enforce_attempts = 0
		return
	end
	if cancel_newest_queued(force, cancel_key) then
		show_cancel_message(reason)
	end
	-- Check again once the panel has caught up (more may have been queued, or the click failed).
	cancel_pending = true
	cm:callback(function() enforce_daemonette_caps(nil, true) end, 0.3)
end

---------------------------------------------------------------------------
-- 5c. Listeners
---------------------------------------------------------------------------
-- The unit key of a recruit/cancel event (pcall: in case the context doesn't offer it).
local function event_unit_key(context)
	local ok, key = pcall(function() return context:main_unit_record() end)
	if ok and type(key) == "string" then
		return key
	end
	if ok and key and type(key) ~= "string" then
		local ok2, k2 = pcall(function() return key:key() end)
		if ok2 then
			return k2
		end
	end
	log("WARNING: recruitment event without a readable unit key")
	return nil
end

local function is_local_cult(faction)
	return faction:name() == FACTION_KEY and faction:is_human() and cm:get_local_faction_name(true) == FACTION_KEY
end

local function refresh_locks_later()
	cm:callback(function() refresh_locks() end, 0.2)
end

core:add_listener("druchii_cult_locks_selected", "CharacterSelected",
	function(context) return is_local_cult(context:character():faction()) end,
	function(context)
		local character = context:character()
		last_army = nil
		if character:has_military_force() and not character:military_force():is_armed_citizenry() then
			selected_force_cqi = character:military_force():command_queue_index()
		else
			-- A hero or a lord without an army: nothing can be recruited, so no check. v12 checked
			-- here too (reading every army's queue from the UI while a hero's panel opened), and
			-- the game crashed when the Anointed's panel popped up.
			selected_force_cqi = nil
			before = nil
			return
		end
		-- A moment later, outside the game's own selection/UI event.
		local cqi = selected_force_cqi
		cm:callback(function()
			if selected_force_cqi ~= cqi then
				return
			end
			local ok, err = pcall(function()
				refresh_locks()
				take_baseline()
			end)
			if not ok then
				log("ERROR in the army-selected check: " .. tostring(err))
			end
		end, 0.1)
	end, true)

core:add_listener("druchii_cult_locks_settlement", "SettlementSelected",
	function() return cm:get_local_faction_name(true) == FACTION_KEY end,
	function()
		-- Nothing can be recruited with a settlement selected, so no check (see above).
		selected_force_cqi = nil
		last_army = nil
		before = nil
	end, true)

core:add_listener("druchii_cult_locks_issued", "RecruitmentItemIssuedByPlayer",
	function(context) return is_local_cult(context:faction()) end,
	function(context)
		local key = event_unit_key(context)
		if key and COUNTED_UNITS[key] then
			-- v42: lock the card at once if this click reached the limit (counted even if the
			-- panel doesn't show the queued unit yet).
			local ok, err = pcall(function() refresh_locks(key, 1) end)
			if not ok then
				log("ERROR in the recruit lock check: " .. tostring(err))
			end
			-- Backstop: wait until the queued card is on the army panel; cancel only if a unit
			-- still got past a limit.
			cm:callback(function() enforce_daemonette_caps(key) end, 0.2)
		end
		-- The recruitment list is rebuilt after a click: re-apply the Dreadspears card visibility.
		refresh_locks_later()
	end, true)

core:add_listener("druchii_cult_locks_cancelled", "RecruitmentItemCancelledByPlayer",
	function(context) return is_local_cult(context:faction()) end,
	function(context)
		local key = event_unit_key(context)
		if key and COUNTED_UNITS[key] then
			refresh_locks(key, -1)
		end
		refresh_locks_later()
	end, true)

-- v46 (author's test, 2026-11-29): a unit under an event restriction doesn't finish recruiting. Five
-- Daemonettes queued on turn 1 while the army lock was on were still queued on turn 2 (the game works the
-- queues before the Cult's turn-start script runs). So the army lock is lifted when the Cult ends its turn;
-- it comes back when an army at 6 is selected again.
core:add_listener("druchii_cult_locks_turn_end", "FactionTurnEnd",
	function(context) return context:faction():name() == FACTION_KEY and context:faction():is_human() end,
	function()
		selected_force_cqi = nil
		last_army = nil
		before = nil
		for key in pairs(DAEMONETTE_UNITS) do
			set_lock(key, false)
		end
		log("turn end: army daemon locks lifted, so queued units can finish recruiting")
	end, true)

-- Moving units between armies, disbanding or losing units changes the counts: recheck the
-- province locks at turn start and whenever the recruitment panel opens.
core:add_listener("druchii_cult_locks_turn", "FactionTurnStart",
	function(context) return context:faction():name() == FACTION_KEY end,
	function()
		selected_force_cqi = nil
		last_army = nil
		refresh_locks()
	end, true)
core:add_listener("druchii_cult_locks_panel", "PanelOpenedCampaign",
	function(context)
		return context.string == "units_recruitment" and cm:get_local_faction_name(true) == FACTION_KEY
			and selected_force_cqi ~= nil
	end,
	function()
		cm:callback(function()
			local ok, err = pcall(refresh_locks)
			if not ok then
				log("ERROR in the recruitment-panel check: " .. tostring(err))
			end
		end, 0.1)
	end, true)

---------------------------------------------------------------------------
-- 6. Levy caps: 6 Bleakswords, 6 Darkshards, 3 Coven Guard for the whole faction
---------------------------------------------------------------------------
-- 2026-12-09 (author): fixed faction caps (until then: 1 Bleaksword per settlement, 1 Darkshards per tier 2+, 1 Coven
-- Guard (Dreadspears copy) per tier 3+; v16 and earlier 2/1/1 per whole province). The values still go on a custom
-- copy of the DB bundle druchii_cult_province_unit_caps (shown in the faction effects, "x/y" on the cards), so saves
-- from before get the new values at the next load or Cult turn start. The locks in section 5 read the saved caps.
local PROV_BUNDLE = "druchii_cult_province_unit_caps"
local LEVY_EFFECTS = {
	druchii_cult_effect_unit_cap_bleakswords = "druchii_cult_def_inf_bleakswords_0",
	druchii_cult_effect_unit_cap_darkshards = "druchii_cult_def_inf_darkshards_0",
	druchii_cult_effect_unit_cap_dreadspears = "druchii_cult_def_inf_dreadspears_0",
}
local LEVY_CAPS = {
	druchii_cult_def_inf_bleakswords_0 = 6,
	druchii_cult_def_inf_darkshards_0 = 6,
	druchii_cult_def_inf_dreadspears_0 = 3,   -- Coven Guard
}
-- 2026-12-11 (author): while the Cult owns Ghrond, Morathi's own city, with its Convent of Sorcery standing:
-- +9 Coven Guard, +6 Bleakswords, +6 Darkshards (the Cult's shieldless copy). Tooltip line on the Convent
-- (build_cult.py GHROND_LEVY_TEXT). (First put on the Rapture Pits in Har Ganeth the same day; moved by the author.)
local GHROND_REGION = "wh3_main_combi_region_ghrond"
local GHROND_CONVENT = { "wh2_main_special_ghrond_convent_of_sorcery_1", "wh2_main_special_ghrond_convent_of_sorcery_2" }
local GHROND_LEVY_BONUS = {
	druchii_cult_def_inf_dreadspears_0 = 9,   -- Coven Guard
	druchii_cult_def_inf_bleakswords_0 = 6,
	druchii_cult_def_inf_darkshards_0 = 6,
}

local function holds_ghrond_convent()
	local region = cm:get_region(GHROND_REGION)
	if not region or region:is_null_interface() or region:owning_faction():is_null_interface()
		or region:owning_faction():name() ~= FACTION_KEY then
		return false
	end
	for _, key in ipairs(GHROND_CONVENT) do
		if region:building_exists(key) then
			return true
		end
	end
	return false
end

function update_province_caps()
	local faction = cm:get_faction(FACTION_KEY)
	if not faction or faction:is_null_interface() or faction:is_dead() then
		return
	end
	local caps = {}
	for key, cap in pairs(LEVY_CAPS) do
		caps[key] = cap
	end
	if holds_ghrond_convent() then
		for key, bonus in pairs(GHROND_LEVY_BONUS) do
			caps[key] = caps[key] + bonus
		end
	end
	local changed = false
	for key, cap in pairs(caps) do
		if cm:get_saved_value("druchii_cult_levy_cap_" .. key) ~= cap then
			changed = true
		end
	end
	if not changed and faction:has_effect_bundle(PROV_BUNDLE) then
		refresh_locks()
		return
	end
	log("step: levy caps, creating bundle")
	cm:remove_effect_bundle(PROV_BUNDLE, FACTION_KEY)
	local bundle = cm:create_new_custom_effect_bundle(PROV_BUNDLE)
	local effects = bundle:effects()
	for i = 0, effects:num_items() - 1 do
		local effect = effects:item_at(i)
		local unit_key = LEVY_EFFECTS[effect:key()]
		bundle:set_effect_value(effect, unit_key and caps[unit_key] or 0)
	end
	bundle:set_duration(0)
	log("step: levy caps, applying bundle")
	cm:apply_custom_effect_bundle_to_faction(bundle, faction)
	for key, cap in pairs(caps) do
		cm:set_saved_value("druchii_cult_levy_cap_" .. key, cap)
	end
	log("levy caps: Bleakswords " .. caps.druchii_cult_def_inf_bleakswords_0 .. ", Darkshards "
		.. caps.druchii_cult_def_inf_darkshards_0 .. ", Coven Guard " .. caps.druchii_cult_def_inf_dreadspears_0)
	refresh_locks()
end

core:add_listener("druchii_cult_province_caps_turn", "FactionTurnStart",
	function(context) return context:faction():name() == FACTION_KEY end,
	function() update_province_caps() end, true)
-- The Convent of Sorcery finished, or a settlement changed hands (Ghrond won or lost): recount at once
-- (from turn 2, the turn-1 load lesson; building reads in pcall).
core:add_listener("druchii_cult_ghrond_convent_built", "BuildingCompleted",
	function(context)
		if cm:model():turn_number() < 2 then
			return false
		end
		local ok, result = pcall(function()
			local building = context:building()
			return building:faction():name() == FACTION_KEY
				and string.find(building:name(), "ghrond_convent_of_sorcery", 1, true) ~= nil
		end)
		return ok and result
	end,
	function() cm:callback(function() pcall(update_province_caps) end, 0.2) end, true)
core:add_listener("druchii_cult_ghrond_region", "RegionFactionChangeEvent",
	function(context)
		if cm:model():turn_number() < 2 then
			return false
		end
		local ok, result = pcall(function()
			local owner, previous = context:region():owning_faction(), context:previous_faction()
			return (not owner:is_null_interface() and owner:name() == FACTION_KEY)
				or (not previous:is_null_interface() and previous:name() == FACTION_KEY)
		end)
		return ok and result
	end,
	function() cm:callback(function() pcall(update_province_caps) end, 0.4) end, true)

---------------------------------------------------------------------------
-- 7. Vanilla Conscription Halls / House of Assassins / Slave Gate / Beastmasters / Dread Manse -> the Cult's own (same tier)
---------------------------------------------------------------------------
-- The vanilla chains are disabled for the Cult in the DB; any vanilla one it owns (at the start,
-- or in a captured settlement) is swapped for the Cult version of the same tier.
-- Cult settlement chains (2026-12-11, build_cult.py section 43): the Cult's own major / minor settlement and
-- walls chains (cultist garrisons). {vanilla pattern, Cult prefix, primary}: a primary slot building is swapped in
-- place (CA's Vermintide endgame does the same; a primary slot is never dismantled), walls are dismantled first
-- like the other chains here. Another Dark Elf faction that takes a Cult settlement gets the vanilla ones back
-- (the copies are disabled for everyone but the Cult). Reverse: delete this block, its two uses below and the
-- listener "druchii_cult_settlement_returned"; log: docs/COP_GARRISON_LOG.md.
local SETTLEMENT_SWAPS = {
	{ "wh2_main_def_settlement_major_", "druchii_cult_settlement_major_", true },
	{ "wh2_main_def_settlement_minor_", "druchii_cult_settlement_minor_", true },
	{ "wh2_main_def_defence_minor_", "druchii_cult_defence_minor_", false },
	{ "wh2_main_def_defence_norsca_", "druchii_cult_defence_norsca_", false },
}

-- Cult landmarks (build_cult.py CULT_LANDMARKS; swap added 2026-12-16): the vanilla Dark Elf landmark is disabled for
-- the Cult and the Cult one for everyone else, so one already standing when the settlement changes hands is swapped:
-- vanilla -> Cult when the Cult owns it (convert_barracks), Cult -> vanilla for any other owner (listener
-- "druchii_cult_landmark_returned"). The Dark Elf-only landmarks go back for Dark Elf owners only (other cultures have
-- their own versions); CA's shared "other cultures" ones (Itza, Black Pyramid, Nagashizzar) for any owner.
-- Reverse: delete these tables, their use in convert_barracks and that listener.
local LANDMARK_SWAPS = {
	["wh2_main_special_har_ganeth_hellebron_palace"] = "druchii_cult_special_har_ganeth_rapture_pits",
	["wh2_main_special_yvresse_amphitheatre_def"] = "druchii_cult_special_tor_yvresse_veiled_pavilion",
	["wh2_main_special_har_ganeth_temple_of_khaine_1"] = "druchii_cult_special_har_ganeth_pits_of_agony",
	["wh2_main_special_shrine_of_asuryan_1_def"] = "druchii_cult_special_shrine_of_asuryan_flame_of_excess",
	["wh2_main_special_itza_emerald_pools"] = "druchii_cult_special_itza_desecrated_altar",
	["wh2_main_special_pyramid_of_nagash_other"] = "druchii_cult_special_pyramid_of_bound_souls",
	["wh2_dlc14_special_nagashizzar_other"] = "druchii_cult_special_nagashizzar_cursed_pit_rites",
}
local LANDMARK_SHARED = {
	["wh2_main_special_itza_emerald_pools"] = true,
	["wh2_main_special_pyramid_of_nagash_other"] = true,
	["wh2_dlc14_special_nagashizzar_other"] = true,
}
local LANDMARK_BACK, LANDMARK_BACK_DEF = {}, {}
for vanilla, cult in pairs(LANDMARK_SWAPS) do
	LANDMARK_BACK_DEF[cult] = vanilla
	if LANDMARK_SHARED[vanilla] then
		LANDMARK_BACK[cult] = vanilla
	end
end

local function swap_landmark(region, slot, name, map)
	local to = map[name]
	if not to then
		return false
	end
	log("step: swapping landmark " .. name .. " at " .. region:name())
	cm:region_slot_instantly_dismantle_building(slot)
	cm:region_slot_instantly_upgrade_building(slot, to)
	log(region:name() .. ": landmark " .. name .. " -> " .. to)
	return true
end

-- Coven garrisons (author 2026-12-12, build_cult.py section 43b): once the owner has researched The Verdant Covens (was The Coven Spreads)
-- (the Cult's Era 2 head), a Cult settlement building becomes its Coven twin with k extra Depraved Cultists
-- (druchii_cult_coven<k>_settlement_major_<tier>, k = 1..tier). The cultists never push other units out: k is the
-- largest that keeps the whole garrison (every building's, GARRISON_SIZES from druchii_cult_garrison_sizes.lua) at
-- or below GARRISON_MAX; no room, the plain Cult building. Checked by coven_adjust after the swaps in
-- convert_barracks (turn start, capture, research) and when a Cult building completes.
-- Reverse: delete this block up to swap_list's Coven lines, coven_adjust and its uses, the listeners
-- "druchii_cult_coven_research" / "druchii_cult_coven_building", and druchii_cult_garrison_sizes.lua.
local COVEN_TECH = "druchii_tech_cult_def_1_0_0"
local GARRISON_MAX = 20
-- {vanilla prefix, plain Cult prefix, Coven family ("druchii_cult_coven<k>_" .. family), top tier}
local COVEN_FAMILIES = {
	{ "wh2_main_def_settlement_major_", "druchii_cult_settlement_major_", "settlement_major_", 5 },
	{ "wh2_main_def_settlement_minor_", "druchii_cult_settlement_minor_", "settlement_minor_", 3 },
}

local function has_coven_garrisons(region)
	local ok, result = pcall(function()
		return region:owning_faction():has_technology(COVEN_TECH)
	end)
	return ok and result == true
end

-- {from prefix, to prefix, primary slot} in the order they're tried.
local function swap_list(to_cult)
	local list = {}
	if to_cult then
		for _, swap in ipairs(SETTLEMENT_SWAPS) do
			table.insert(list, swap)
		end
	else
		for _, f in ipairs(COVEN_FAMILIES) do
			for k = 1, f[4] do
				table.insert(list, { "druchii_cult_coven" .. k .. "_" .. f[3], f[1], true })
			end
		end
		for _, swap in ipairs(SETTLEMENT_SWAPS) do
			table.insert(list, { swap[2], swap[1], swap[3] })
		end
	end
	return list
end

-- to_cult: vanilla -> Cult (true) or Cult -> vanilla (false). Returns true if the slot was swapped.
local function swap_settlement_building(region, slot, name, to_cult)
	for _, swap in ipairs(swap_list(to_cult)) do
		local from, to = swap[1], swap[2]
		local tier = string.match(name, "^" .. from .. "(%d)$")
		if tier then
			log("step: swapping " .. name .. " at " .. region:name())
			if not swap[3] then
				cm:region_slot_instantly_dismantle_building(slot)
			end
			cm:region_slot_instantly_upgrade_building(slot, to .. tier)
			log(region:name() .. ": " .. name .. " -> " .. to .. tier)
			return true
		end
	end
	return false
end

-- The settlement's Cult (or Coven) primary building: family, tier and current k (0 = plain Cult).
local function coven_parse(name)
	for _, f in ipairs(COVEN_FAMILIES) do
		local tier = string.match(name, "^" .. f[2] .. "(%d)$")
		if tier then
			return f, tonumber(tier), 0
		end
		local k, tier2 = string.match(name, "^druchii_cult_coven(%d)_" .. f[3] .. "(%d)$")
		if k then
			return f, tonumber(tier2), tonumber(k)
		end
	end
	return nil
end

local function coven_adjust(region)
	if not GARRISON_SIZES then
		log("Coven garrisons: no garrison sizes loaded, skipped")
		return
	end
	local coven = has_coven_garrisons(region)
	local slots = region:slot_list()
	local primary, family, tier, current = nil, nil, 0, 0
	local others = 0
	for i = 0, slots:num_items() - 1 do
		local slot = slots:item_at(i)
		if slot:has_building() then
			local name = slot:building():name()
			local f, t, k = coven_parse(name)
			if f and not primary then
				primary, family, tier, current = slot, f, t, k
			else
				others = others + (GARRISON_SIZES[name] or 0)
			end
		end
	end
	if not primary then
		return
	end
	local wanted = 0
	if coven then
		local base = GARRISON_SIZES[family[2] .. tier] or 0
		wanted = math.max(0, math.min(tier, GARRISON_MAX - base - others))
	end
	if wanted == current then
		return
	end
	local target = wanted == 0 and (family[2] .. tier) or ("druchii_cult_coven" .. wanted .. "_" .. family[3] .. tier)
	cm:region_slot_instantly_upgrade_building(primary, target)
	log("Coven garrisons: " .. region:name() .. " tier " .. tier .. ", other buildings' garrison " .. others
		.. ", extra Depraved Cultists " .. current .. " -> " .. wanted .. " (" .. target .. ")")
end

local function convert_barracks(region)
	local slots = region:slot_list()
	for i = 0, slots:num_items() - 1 do
		local slot = slots:item_at(i)
		if slot:has_building() then
			local name = slot:building():name()
			-- (Cult landmarks, see LANDMARK_SWAPS; Cult settlement chains, see SETTLEMENT_SWAPS)
			if not swap_landmark(region, slot, name, LANDMARK_SWAPS) and not swap_settlement_building(region, slot, name, true) then
				local tier = string.match(name, "^wh2_main_def_barracks_(%d)$")
				local murder_tier = string.match(name, "^wh2_main_def_murder_(%d)$")
				local gate_tier = string.match(name, "^wh2_main_def_defence_major_(%d)$")
				local beasts_tier = string.match(name, "^wh2_main_def_beasts_(%d)$")
				local manse_tier = string.match(name, "^wh2_main_def_coldones_(%d)$")
				if manse_tier then
					log("step: converting Dread Manse tier " .. manse_tier .. " at " .. region:name())
					cm:region_slot_instantly_dismantle_building(slot)
					cm:region_slot_instantly_upgrade_building(slot, "druchii_cult_coldones_" .. manse_tier)
					log(region:name() .. ": Dread Manse tier " .. manse_tier .. " converted to the Cult version")
				elseif beasts_tier then
					log("step: converting Beastmasters tier " .. beasts_tier .. " at " .. region:name())
					cm:region_slot_instantly_dismantle_building(slot)
					cm:region_slot_instantly_upgrade_building(slot, "druchii_cult_beasts_" .. beasts_tier)
					log(region:name() .. ": Beastmasters tier " .. beasts_tier .. " converted to the Cult version")
				elseif gate_tier then
					log("step: converting Slave Gate tier " .. gate_tier .. " at " .. region:name())
					cm:region_slot_instantly_dismantle_building(slot)
					cm:region_slot_instantly_upgrade_building(slot, "druchii_cult_defence_major_" .. gate_tier)
					log(region:name() .. ": Slave Gate tier " .. gate_tier .. " converted to the Cult version")
				elseif murder_tier then
					log("step: converting House of Assassins tier " .. murder_tier .. " at " .. region:name())
					cm:region_slot_instantly_dismantle_building(slot)
					-- 2026-12-06: the Cult chain has one level (the Veiled Sanctum); an Executioner's Hall becomes one too.
					cm:region_slot_instantly_upgrade_building(slot, "druchii_cult_murder_1")
					log(region:name() .. ": House of Assassins tier " .. murder_tier .. " converted to the Cult version")
				elseif tier then
					log("step: converting Halls tier " .. tier .. " at " .. region:name())
					cm:region_slot_instantly_dismantle_building(slot)
					cm:region_slot_instantly_upgrade_building(slot, "druchii_cult_barracks_" .. tier)
					log(region:name() .. ": Conscription Halls tier " .. tier .. " converted to the Cult version")
				end
			end
		end
	end
end

-- Jungle acclimatisation (author 2026-12-12, build_cult.py 43c): with The Verdant Covens, the region bundle
-- druchii_cult_jungle_acclimatised (CA's unsuitable-jungle penalties at the opposite value) on every Cult region with
-- the jungle climate; off when the region isn't the Cult's or isn't jungle. CA's way for a tech-gated climate change
-- (Cathay's wh3_main_tech_cth_39 and its script). Reverse: delete JUNGLE_BUNDLE, jungle_refresh, its uses and the
-- listener "druchii_cult_jungle_lost".
local JUNGLE_BUNDLE = "druchii_cult_jungle_acclimatised"
-- 2026-12-16 (author, build_cult.py 43d): the same for the savanna climate with Empire of Pleasure (Era 4).
local CLIMATE_ACCLIMATISED = {
	{ climate = "climate_jungle", bundle = JUNGLE_BUNDLE, tech = COVEN_TECH, label = "Verdant Covens: jungle" },
	{ climate = "climate_savannah", bundle = "druchii_cult_savanna_acclimatised", tech = "druchii_tech_cult_def_3_0_0",
	  label = "Empire of Pleasure: savanna" },
}

-- Region landmarks (author 2026-12-16, build_cult.py REGION_LANDMARKS): Zlatlan and Sorcerers' Islands have no
-- landmark slot, so their Cult landmarks are region bundles, on while the Cult owns the city with its settlement at
-- tier REGION_LANDMARK_TIER or more, off otherwise. Checked with the jungle bundle (turn start, capture, research,
-- region lost). Reverse: delete these lines and the call at the end of jungle_refresh.
local REGION_LANDMARKS = {
	["wh3_main_combi_region_zlatlan"] = "druchii_cult_landmark_zlatlan",
	["wh3_main_combi_region_sorcerers_islands"] = "druchii_cult_landmark_sorcerers_islands",
}
local REGION_LANDMARK_TIER = 3

local function region_landmark_refresh(region)
	local bundle = REGION_LANDMARKS[region:name()]
	if not bundle then
		return
	end
	local owner = region:owning_faction()
	local tier = 0
	if not owner:is_null_interface() and owner:name() == FACTION_KEY then
		local slots = region:slot_list()
		for i = 0, slots:num_items() - 1 do
			local slot = slots:item_at(i)
			if slot:has_building() then
				local _, t = coven_parse(slot:building():name())
				if t then
					tier = t
					break
				end
			end
		end
	end
	local wanted = tier >= REGION_LANDMARK_TIER
	local has = region:has_effect_bundle(bundle)
	if wanted and not has then
		cm:apply_effect_bundle_to_region(bundle, region:name(), 0)
		log("Region landmark " .. bundle .. " on " .. region:name() .. " (tier " .. tier .. ")")
	elseif has and not wanted then
		cm:remove_effect_bundle_from_region(bundle, region:name())
		log("Region landmark " .. bundle .. " off " .. region:name() .. " (tier " .. tier .. ")")
	end
end

local function jungle_refresh(region)
	local ok, climate = pcall(function() return region:settlement():get_climate() end)
	local owner = region:owning_faction()
	local ours = not owner:is_null_interface() and owner:name() == FACTION_KEY
	for _, entry in ipairs(CLIMATE_ACCLIMATISED) do
		local wanted = ok and climate == entry.climate and ours and owner:has_technology(entry.tech)
		local has = region:has_effect_bundle(entry.bundle)
		if wanted and not has then
			cm:apply_effect_bundle_to_region(entry.bundle, region:name(), 0)
			log(entry.label .. " acclimatisation on " .. region:name())
		elseif has and not wanted then
			cm:remove_effect_bundle_from_region(entry.bundle, region:name())
			log(entry.label .. " acclimatisation off " .. region:name())
		end
	end
	region_landmark_refresh(region)
end

-- Coven garrisons and the jungle last, once every other building is the Cult's own (their garrison sizes count).
local convert_barracks_buildings = convert_barracks
convert_barracks = function(region)
	convert_barracks_buildings(region)
	local ok, err = pcall(coven_adjust, region)
	if not ok then
		log("ERROR in Coven garrisons at " .. region:name() .. ": " .. tostring(err))
	end
	local ok2, err2 = pcall(jungle_refresh, region)
	if not ok2 then
		log("ERROR in jungle acclimatisation at " .. region:name() .. ": " .. tostring(err2))
	end
end

-- A Cult region taken by anyone: the jungle bundle comes off (it would help the new owner otherwise).
core:add_listener("druchii_cult_jungle_lost", "RegionFactionChangeEvent",
	function(context)
		local previous = context:previous_faction()
		return not previous:is_null_interface() and previous:name() == FACTION_KEY
	end,
	function(context)
		local region_key = context:region():name()
		cm:callback(function()
			local region = cm:get_region(region_key)
			if region and not region:is_null_interface() then
				local ok, err = pcall(jungle_refresh, region)
				if not ok then
					log("ERROR in jungle acclimatisation (region lost) at " .. region_key .. ": " .. tostring(err))
				end
			end
		end, 0.3)
	end, true)

-- CA's Beastmaster follower (wh3_campaign_followers.lua) checks for the vanilla chain key, which the
-- Cult no longer has; the same trigger for the Cult's copy: a lord or hero who has spent a turn in
-- a Cult region with a Beastmasters building, every 5th turn, 25% chance.
core:add_listener("druchii_cult_beastmaster_follower", "CharacterTurnStart",
	function(context)
		-- Turn check first, before touching the character: turn-1 CharacterTurnStart fires during
		-- loading, after the first tick has killed the starting Assassin, and reading characters
		-- then crashed natively before (see CRASH LESSON). v15 read character:faction() here first
		-- and the game crashed on turn 1 (2026-11-25), so turn 1 never gets past this line now.
		local turn = cm:model():turn_number()
		if turn < 2 or turn % 5 ~= 0 then
			return false
		end
		local ok, result = pcall(function()
			local character = context:character()
			return not character:character_type("colonel") and character:faction():name() == FACTION_KEY
				and character:has_region() and character:turns_in_own_regions() >= 1
				and cm:region_has_chain_or_superchain(character:region(), "druchii_cult_beasts")
				and not character:has_ancillary("wh2_main_anc_follower_def_beastmaster")
		end)
		return ok and result
	end,
	function(context)
		if cm:model():random_percent(25) then
			cm:force_add_ancillary(context:character(), "wh2_main_anc_follower_def_beastmaster", false, false)
			log("Beastmaster follower for " .. context:character():character_subtype_key())
		end
	end, true)

function convert_all_barracks()
	local faction = cm:get_faction(FACTION_KEY)
	if not faction or faction:is_null_interface() or faction:is_dead() then
		return
	end
	local regions = faction:region_list()
	for i = 0, regions:num_items() - 1 do
		convert_barracks(regions:item_at(i))
	end
end

core:add_listener("druchii_cult_barracks_captured", "RegionFactionChangeEvent",
	function(context)
		local owner = context:region():owning_faction()
		return not owner:is_null_interface() and owner:name() == FACTION_KEY
	end,
	function(context)
		local region_key = context:region():name()
		cm:callback(function()
			local region = cm:get_region(region_key)
			if region and not region:is_null_interface() and region:owning_faction():name() == FACTION_KEY then
				convert_barracks(region)
			end
		end, 0.3)
	end, true)
-- A Cult settlement taken by another Dark Elf faction: its settlement / walls copies back to the vanilla chains.
core:add_listener("druchii_cult_settlement_returned", "RegionFactionChangeEvent",
	function(context)
		local owner = context:region():owning_faction()
		return not owner:is_null_interface() and owner:name() ~= FACTION_KEY
			and owner:culture() == "wh2_main_def_dark_elves"
	end,
	function(context)
		local region_key = context:region():name()
		cm:callback(function()
			local region = cm:get_region(region_key)
			if not region or region:is_null_interface() or region:owning_faction():is_null_interface()
				or region:owning_faction():name() == FACTION_KEY then
				return
			end
			local slots = region:slot_list()
			for i = 0, slots:num_items() - 1 do
				local slot = slots:item_at(i)
				if slot:has_building() then
					swap_settlement_building(region, slot, slot:building():name(), false)
				end
			end
		end, 0.3)
	end, true)
-- A Cult landmark taken by anyone else: back to the vanilla Dark Elf one (see LANDMARK_SWAPS).
core:add_listener("druchii_cult_landmark_returned", "RegionFactionChangeEvent",
	function(context)
		local owner = context:region():owning_faction()
		return not owner:is_null_interface() and owner:name() ~= FACTION_KEY
	end,
	function(context)
		local region_key = context:region():name()
		cm:callback(function()
			local region = cm:get_region(region_key)
			if not region or region:is_null_interface() or region:owning_faction():is_null_interface()
				or region:owning_faction():name() == FACTION_KEY then
				return
			end
			local back = region:owning_faction():culture() == "wh2_main_def_dark_elves" and LANDMARK_BACK_DEF or LANDMARK_BACK
			local slots = region:slot_list()
			for i = 0, slots:num_items() - 1 do
				local slot = slots:item_at(i)
				if slot:has_building() then
					local ok, err = pcall(swap_landmark, region, slot, slot:building():name(), back)
					if not ok then
						log("ERROR swapping a Cult landmark back at " .. region_key .. ": " .. tostring(err))
					end
				end
			end
		end, 0.3)
	end, true)
core:add_listener("druchii_cult_barracks_turn", "FactionTurnStart",
	function(context) return context:faction():name() == FACTION_KEY end,
	function() convert_all_barracks() end, true)
-- Coven garrisons right after the research, not only at the next turn start.
core:add_listener("druchii_cult_coven_research", "ResearchCompleted",
	function(context)
		return context:technology() == COVEN_TECH and context:faction():name() == FACTION_KEY
	end,
	function()
		log("The Verdant Covens researched: Coven garrisons and jungle acclimatisation")
		convert_all_barracks()
	end, true)
-- Savanna acclimatisation right after Empire of Pleasure (2026-12-16), not only at the next turn start.
core:add_listener("druchii_cult_empire_research", "ResearchCompleted",
	function(context)
		return context:technology() == "druchii_tech_cult_def_3_0_0" and context:faction():name() == FACTION_KEY
	end,
	function()
		log("Empire of Pleasure researched: savanna acclimatisation")
		convert_all_barracks()
	end, true)
-- A building completed in a Cult settlement changes the room left in its garrison.
core:add_listener("druchii_cult_coven_building", "BuildingCompleted",
	function(context)
		if cm:model():turn_number() < 2 then
			return false
		end
		local ok, result = pcall(function()
			return context:building():faction():name() == FACTION_KEY
		end)
		return ok and result
	end,
	function(context)
		local ok, region_key = pcall(function() return context:building():region():name() end)
		if not ok then
			return
		end
		cm:callback(function()
			local region = cm:get_region(region_key)
			if region and not region:is_null_interface() and region:owning_faction():name() == FACTION_KEY then
				local ok2, err = pcall(coven_adjust, region)
				if not ok2 then
					log("ERROR in Coven garrisons (building completed) at " .. region_key .. ": " .. tostring(err))
				end
			end
		end, 0.3)
	end, true)

---------------------------------------------------------------------------
-- 16. Regiments of Renown for the Cult (2026-11-26)
---------------------------------------------------------------------------
-- The Cult's RoR pool comes from the campaign's starting state, not from the DB pool tables
-- (Cult v20 "allowed=False" rows and v23's moved pool rows changed nothing in a new campaign). So:
--   - once per campaign: add Scourge of Arden + Bringers of Beguilement to the Cult's pool, and set
--     the six unwanted ones to 0 units / cap 0 (CA's cm:add_unit_to_faction_mercenary_pool, the
--     Imrik dragon script's call; there is no remove function);
--   - every load: lock the six unwanted ones for the Cult (event restriction, tooltip), as a
--     backstop if the pool still lists them.
-- 2026-11-26: v24 also read the faction's pool for the log (faction:mercenary_pool()); the game
-- crashed there on the first tick, before the continue button (pcall doesn't catch an engine
-- crash). CA only reads pools through a province (region:province():mercenary_pool()). The pool
-- is no longer read; a line is logged before each call so a crash shows where it happened.
local ROR_SOURCE = "wh3_main_regiments_of_renown_pool"
local ROR_REMOVED = {
	"wh2_dlc10_def_inf_the_hellebronai_ror_0",
	"wh2_dlc10_def_inf_sisters_of_the_singing_doom_ror_0",
	"wh2_dlc10_def_inf_the_bolt_fiends_ror_0",
	"wh2_dlc14_def_inf_harpies_ror_0",
	"wh2_dlc10_def_cav_knights_of_the_ebon_claw_ror_0",
	"wh2_dlc10_def_inf_blades_of_the_blood_queen_ror_0",
}
local ROR_ADDED = {
	"wh3_twa06_sla_inf_daemonette_ror_0",   -- Bringers of Beguilement
}
-- Second batch (2026-11-26, author), with its own saved flag so campaigns that already ran the
-- first batch get these on their next load too.
local ROR_ADDED_2 = {
	"wh3_dlc27_sla_mon_champions_of_slaanesh_ror",        -- Pleasure Guard
	"wh3_twa10_sla_inf_marauders_spears_ror",             -- The Princes of Perfection
	"wh3_dlc27_nor_cav_marauder_horsemen_ror",            -- Riders of the Mighty Serpent
	"wh3_twa07_sla_cav_heartseekers_of_slaanesh_ror_0",   -- Eternal Entourage
}
local ROR_TOOLTIP = "druchii_cult_ror_not_for_cult"
local ROR_SAVE = "druchii_cult_ror_pool_v1"
local ROR_SAVE_2 = "druchii_cult_ror_pool_v2"

function setup_cult_ror()
	local faction = cm:get_faction(FACTION_KEY)
	if not faction or faction:is_null_interface() or faction:is_dead() then
		return
	end
	if not cm:get_saved_value(ROR_SAVE) then
		-- Saved first: if a call below ever crashes the game, the next load skips it.
		cm:set_saved_value(ROR_SAVE, true)
		for _, unit_key in ipairs(ROR_ADDED) do
			log("RoR adding " .. unit_key)
			local ok, err = pcall(function()
				cm:add_unit_to_faction_mercenary_pool(faction, unit_key, ROR_SOURCE, 1, 100, 1, 0.1, "", "", "", true, unit_key)
			end)
			log("RoR added " .. unit_key .. (ok and "" or (" FAILED: " .. tostring(err))))
		end
		for _, unit_key in ipairs(ROR_REMOVED) do
			log("RoR zeroing " .. unit_key)
			local ok, err = pcall(function()
				cm:add_unit_to_faction_mercenary_pool(faction, unit_key, ROR_SOURCE, 0, 0, 0, 0, "", "", "", false, unit_key)
			end)
			log("RoR zeroed " .. unit_key .. (ok and "" or (" FAILED: " .. tostring(err))))
		end
	end
	if not cm:get_saved_value(ROR_SAVE_2) then
		cm:set_saved_value(ROR_SAVE_2, true)
		for _, unit_key in ipairs(ROR_ADDED_2) do
			log("RoR adding " .. unit_key)
			local ok, err = pcall(function()
				cm:add_unit_to_faction_mercenary_pool(faction, unit_key, ROR_SOURCE, 1, 100, 1, 0.1, "", "", "", true, unit_key)
			end)
			log("RoR added " .. unit_key .. (ok and "" or (" FAILED: " .. tostring(err))))
		end
	end
	log("RoR locking the " .. #ROR_REMOVED .. " removed regiments")
	for _, unit_key in ipairs(ROR_REMOVED) do
		pcall(function()
			cm:remove_event_restricted_unit_record_for_faction(unit_key, FACTION_KEY)
			cm:add_event_restricted_unit_record_for_faction(unit_key, FACTION_KEY, ROR_TOOLTIP)
		end)
	end
	log("RoR setup done")
end

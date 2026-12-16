-- Druchii_Cult-of-Pleasure_MOD (campaign): Morathi's faction, the Cult of Pleasure.
--
-- 1. Starting army: on the first tick of a new Immortal Empires campaign Morathi's army is
--    reshaped (vanilla: 2 Dreadspears, 2 Witch Elves, 1 Daemonettes, 2 Shades) into
--    2 Devotees of Slaanesh, 1 Devotees of Slaanesh (Crossbows), 1 Daemonettes of Slaanesh,
--    1 Dark Riders (Shields) and 1 Dark Riders (Repeater Crossbows). Morathi also starts with the
--    Banner of Ghrond (the Cult's own enchanted item, v42).
-- 2. Starting hero: the Khainite Assassin she starts with is replaced by a Druchii Anointed
--    on the same spot.
-- 3. Starting building: the Conscription Halls at the Ancient City of Quintex is replaced by a
--    Den of Indulgence.
-- 4. Daemon caps: 5 Daemonettes +1 per Den of Indulgence (tier 2+), 3 Seekers of Slaanesh +1 per
--    House of Pleasure (tier 3+), 2 Exalted +1 per Halls of Hedonism (tier 4+), 1 Summoned Daemon
--    Prince of Slaanesh per Pleasure Cult tier 5; +1 Khainite Assassin per Executioner's Hall.
--    Mark of Slaanesh bundle.
-- 5. Unit limits (the units are uncapped in vanilla, so the game's own caps don't apply to them):
--    v43 (author, 2026-11-29): the Cult recruits its own copies of Daemonettes, Exalted, Seekers,
--    Bleakswords, Darkshards and Dreadspears, capped by the game itself (temple and levy caps: "x/y"
--    on the card and the game's lock); the Summoned Daemon Prince too. The script sets the cap values and
--    locks the vanilla originals. No per-army daemon limit since v47 (author: its lock greyed and held the
--    queue). The Cult has its own roster group without the originals (v44, DB).
-- 6. Levy caps: 1 Bleaksword per settlement, 1 Darkshards per tier 2+ and 1 Dreadspears per tier 3+ settlement.
-- 7. The Cult's own Conscription Halls, House of Assassins, Slave Gate and Beastmasters chains
--    replace any vanilla ones it owns (same tier). (Dread Manses: own Slaanesh version, builder section 25c.)
-- 8. Har Ganeth Executioners are locked for the Cult on every load.
-- 9. New campaign: the Cult starts in a military alliance with N'Kari (Seducers of Slaanesh) and
--    with the Cult of Excess as its vassal, each with +75 relations both ways (permanent bundles)
--    and +66 Allegiance both ways (incident payloads). Extra starting heroes: a Sorceress (Lore
--    of Dark Magic) near the White Tower of Hoeth in Saphery, a Khainite Assassin near Ghrond.
--    Trade agreements with both, and the Cult of Excess leader (Arathar) gets +3 Darkshards
--    (Shields) and +2 Reaper Bolt Throwers; the Cult of Excess gets +600 gold at each of its turn
--    starts, its starting units a random rank 1-4 each and its lords and heroes level 6.
--    N'Kari's army and income are vanilla (left for a later N'Kari mod). Ghrond's relations
--    towards the Cult start at about 60.
-- 10. Units from allies (outside the Cult roster) are Expendable (bundle applied on load).
-- 11. Witch Elves have Pleasure Through Pain instead of Frenzy (bundle applied on load).
-- 12. Sacrifice to Slaanesh (the Cult's rite, locked until a House of Pleasure is built):
--     a Black Staff for the Cult's items (while the Cult owns fewer than 6) and followers; and the Sacrifice
--     Slaves choice when an army enters Channelling.
-- 13. Dreadspears have Guardian (bundle applied on load).
-- 14. The Cult's Flesh Markets diktat: +600 gold when performed and at each of the next 5 turn starts.
-- 15. Hero panel: the Dark Elf hero group "Death Hag" relabel (OFF: caused the turn-1 black screen).
-- 16. Regiments of Renown: Cult pool set by script (Slaanesh RoR added, six Dark Elf ones zeroed + locked).
-- 17. Morathi: spell range, intensity and barrier +(half the region's Slaanesh corruption)%, checked
--     before every battle she's in.
-- 18. Morathi's Will (red-line skill): +6% campaign line of sight per Morathi's Will unit in the
--     general's army, up to +100%.
-- 19. Offer to the Dark Prince (the Cult's Raze).
-- 20. Ghrond: +200% campaign line of sight for the settlement while the Cult holds it (region bundle).
--
-- Starting armies and heroes live in the campaign startpos, which can't be safely edited for
-- Immortal Empires, so this is done by script, as Druchii_Naggarond_MOD does for Malekith.
-- add_first_tick_callback_new only fires on a brand-new campaign, so loading a save never
-- touches the army again.
--
-- The script is split into four files (2026-11-29, v40; until v39 one file,
-- druchii_cult_of_pleasure.lua). Lua allows at most 200 local variables per file, and v39 had
-- exactly 200, so nothing more could be added. The game loads the files alphabetically:
--   druchii_cult_core.lua         this header, the shared names, the log, the load steps (first tick)
--   druchii_cult_events.lua       12 rite and Sacrifice Slaves, 14 Flesh Markets, 15 hero panel (off),
--                                 17 Morathi's sorcery, 18 Morathi's Will, 19 Offer to the Dark Prince,
--                                 20 Ghrond's sight
--   druchii_cult_recruitment.lua  4 daemon caps, 5 unit limits, 6 levy caps, 7 building conversions
--                                 (and the Beastmaster follower), 16 Regiments of Renown; 8 and 13 are
--                                 load steps in core
--   druchii_cult_start.lua        1 starting army, 2 Anointed, 3 Quintex building, 9 pacts, extra heroes,
--                                 Cult of Excess, Ghrond relations; the new-campaign first tick
-- They share one environment table, druchii_cult_env (made here, falls back to the game's globals;
-- each file switches to it with setfenv on its first line). A top-level name another file uses has
-- no `local` and lives in that table; the other names stay local to their file.
-- Shared names:
--   ANOINTED_SUBTYPE, ANOINTED_TYPE, ASSASSIN_SUBTYPE, FACTION_KEY, MORATHI_SUBTYPE,
--   NKARI_FACTION_KEY, OLD_SORC_BUNDLE, RITE_ALLIED_CAP_BUNDLE, convert_all_barracks, court_ghrond,
--   find_morathi, log, setup_cult_rite_lock, setup_cult_ror, update_all_will_sight, update_den_caps,
--   update_ghrond_sight, update_morathi_sorcery, update_province_caps
--
druchii_cult_env = setmetatable({}, { __index = getfenv(1) })
setfenv(1, druchii_cult_env)

FACTION_KEY = "wh2_main_def_cult_of_pleasure"
NKARI_FACTION_KEY = "wh3_main_sla_seducers_of_slaanesh"   -- N'Kari, Seducers of Slaanesh
MORATHI_SUBTYPE = "wh2_main_def_morathi"
ASSASSIN_SUBTYPE = "wh2_main_def_khainite_assassin"
ANOINTED_TYPE = "runesmith"                       -- the Druchii Anointed's agent type in the DB
ANOINTED_SUBTYPE = "wh3_dlc27_sla_druchii_anointed"

-- While true, what happens is written to druchii_cult_of_pleasure_log.txt in the game folder.
local DEBUG_LOG = true
local LOG_FILE = "druchii_cult_of_pleasure_log.txt"

function log(msg)
	out("Druchii_Cult-of-Pleasure_MOD: " .. msg)
	if not DEBUG_LOG then
		return
	end
	local ok, file = pcall(io.open, LOG_FILE, "a")
	if ok and file then
		file:write("[turn " .. tostring(cm:model():turn_number()) .. "] " .. msg .. "\n")
		file:close()
	end
end

-- CRASH 14 (2026-12-16/17): a Cult building finishing crashed the game in a native context read of the same
-- BuildingCompleted event (context:building() / context:garrison_residence() returning a null object,
-- Warhammer3.exe+0x244a7df / +0x244b607): always the FIRST native read of the event after the Cult's own listener
-- conditions had run (ours, or CA's next condition or handler), whether ours read the building (even once, in a
-- pcall, keeping the objects referenced) or made no game call at all. Seen in the pre-turn phase (construction) and
-- for an instant (slave) build in the Cult's turn. With no Cult code in the event, it never crashed.
-- So the Cult does NO work inside BuildingCompleted:
--   * one listener, condition the literal true (no Lua call while the game evaluates conditions), registered only
--     while the Cult's turn runs (added at its FactionTurnStart, after CA's listeners; removed at its FactionTurnEnd);
--   * its handler never touches the context: it only schedules the Cult's building reactions 0.3 s later, outside
--     the event, where they read the Cult's own regions (each reaction is a full recount, like at turn start).
-- Buildings finished before the Cult's turn starts are picked up by the turn-start recounts every reaction has.
-- Add reactions with on_cult_building_completed(); never core:add_listener(..., "BuildingCompleted", ...).
local building_reactions = {}
local reactions_pending = false
local building_listener_live = false

-- A reaction to a Cult building finishing in the Cult's own turn (run outside the event, from turn 2).
function on_cult_building_completed(label, fn)
	table.insert(building_reactions, { label, fn })
end

local function run_building_reactions()
	reactions_pending = false
	if cm:model():turn_number() < 2 then   -- the turn-1 load lesson
		return
	end
	for _, entry in ipairs(building_reactions) do
		local ok, err = pcall(entry[2])
		if not ok then
			log("ERROR in the building reaction " .. entry[1] .. ": " .. tostring(err))
		end
	end
end

local function enable_building_listener()
	if building_listener_live then
		return
	end
	building_listener_live = true
	core:add_listener("druchii_cult_building_completed", "BuildingCompleted", true,
		function()
			if not reactions_pending then
				reactions_pending = true
				cm:callback(run_building_reactions, 0.3)
			end
		end, true)
end

local function disable_building_listener()
	if building_listener_live then
		building_listener_live = false
		core:remove_listener("druchii_cult_building_completed")
	end
end

core:add_listener("druchii_cult_building_listener_on", "FactionTurnStart",
	function(context) return context:faction():name() == FACTION_KEY end,
	function() enable_building_listener() end, true)
core:add_listener("druchii_cult_building_listener_off", "FactionTurnEnd",
	function(context) return context:faction():name() == FACTION_KEY end,
	function() disable_building_listener() end, true)
-- A load (new game or save) lands inside a turn: live at once if it is the Cult's.
cm:add_first_tick_callback(function()
	local ok, cult_turn = pcall(function() return cm:is_factions_turn_by_key(FACTION_KEY) end)
	if ok and cult_turn then
		enable_building_listener()
	end
end)

-- Every load (new or saved game): the province caps, the building conversions (so
-- existing saves pick them up) and the Den caps.
-- Crash notes: reading the character list in the turn-1 load (after the starting Assassin is
-- killed) crashed the game, so nothing here touches characters.
local function run_step(name, fn)
	log("load step: " .. name)
	local ok, err = pcall(fn)
	if not ok then
		log("ERROR on load (" .. name .. "): " .. tostring(err))
	end
end

cm:add_first_tick_callback(function()
	run_step("faction_effects", function()
		-- 2026-12-06: log which faction bundle the Cult has (CA's wh2_main_lord_trait_def_morathi or the Cult's
		-- druchii_cult_faction_effects, set by the faction_starting_general_effects override); CA's is swapped out.
		local faction = cm:get_faction(FACTION_KEY)
		local has_vanilla = faction:has_effect_bundle("wh2_main_lord_trait_def_morathi")
		local has_mod = faction:has_effect_bundle("druchii_cult_faction_effects")
		log("faction effects: vanilla " .. tostring(has_vanilla) .. ", Cult " .. tostring(has_mod))
		if has_vanilla then
			cm:remove_effect_bundle("wh2_main_lord_trait_def_morathi", FACTION_KEY)
			if not has_mod then
				cm:apply_effect_bundle("druchii_cult_faction_effects", FACTION_KEY, 0)
			end
			log("faction effects: vanilla bundle swapped for the Cult's")
		end
	end)
	run_step("province_caps", update_province_caps)
	run_step("ghrond_sight", update_ghrond_sight)
	run_step("barracks", convert_all_barracks)
	run_step("no_executioners", function()
		-- Har Ganeth Executioners are never recruitable by the Cult (also excluded in the DB).
		cm:add_event_restricted_unit_record_for_faction("wh2_main_def_inf_har_ganeth_executioners_0", FACTION_KEY,
			"druchii_cult_no_executioners")
		-- No Kharibdyss either (2026-11-26, author; also out of the Cult's Beastmasters chain).
		cm:add_event_restricted_unit_record_for_faction("wh2_dlc10_def_mon_kharibdyss_0", FACTION_KEY,
			"druchii_cult_no_kharibdyss")
		-- No Preytons either (2026-12-14, author): every Preyton (Slaanesh, Beastmen through allies, Monstrous Arcanum),
		-- and the Regiments of Renown (Scourge of Arden). Same list as build_cult.py CULT_NO_PREYTONS.
		for _, preyton in ipairs({"wh3_dlc27_bst_mon_preyton", "wh3_dlc27_bst_mon_preyton_ror", "wh3_dlc27_sla_mon_preyton",
				"wh3_dlc27_sla_mon_preyton_monst_arcanum", "wh3_dlc27_sla_mon_preyton_monst_arcanum_reward",
				"wh3_dlc27_sla_mon_preyton_ror"}) do
			cm:add_event_restricted_unit_record_for_faction(preyton, FACTION_KEY, "druchii_cult_no_preyton")
		end
		-- No Feral Manticore either (2026-11-27, author).
		cm:add_event_restricted_unit_record_for_faction("wh2_dlc10_def_mon_feral_manticore_0", FACTION_KEY,
			"druchii_cult_no_feral_manticore")
		-- No Khaine Regiments of Renown (2026-12-11, author; also excluded in the DB).
		for _, ror in ipairs({"wh2_dlc10_def_inf_sisters_of_the_singing_doom_ror_0", "wh2_dlc10_def_inf_blades_of_the_blood_queen_ror_0",
				"wh2_dlc14_def_inf_harpies_ror_0", "wh2_dlc10_def_inf_the_hellebronai_ror_0"}) do
			cm:add_event_restricted_unit_record_for_faction(ror, FACTION_KEY, "druchii_cult_no_khaine_ror")
		end
	end)
	run_step("sorceress_coven", function()
		-- +6 Sorceress hero capacity (2026-11-28, author: +2 per lore the Cult keeps; DB bundle, permanent).
		if not cm:get_faction(FACTION_KEY):has_effect_bundle("druchii_cult_sorceress_coven") then
			cm:apply_effect_bundle("druchii_cult_sorceress_coven", FACTION_KEY, 0)
			log("Coven bundle applied (+6 Sorceress capacity)")
		end
	end)
	run_step("mark_of_slaanesh", function()
		-- The Mark's attributes/stats, applied to the faction (kept out of the faction bundle so the
		-- faction-select screen shows one Mark line). Permanent; only added if missing.
		if not cm:get_faction(FACTION_KEY):has_effect_bundle("druchii_cult_mark_of_slaanesh") then
			cm:apply_effect_bundle("druchii_cult_mark_of_slaanesh", FACTION_KEY, 0)
			log("Mark of Slaanesh bundle applied")
		end
	end)
	run_step("allied_expendable", function()
		-- Expendable for units from allies (units outside the Cult roster; DB bundle, permanent).
		if not cm:get_faction(FACTION_KEY):has_effect_bundle("druchii_cult_allied_expendable") then
			cm:apply_effect_bundle("druchii_cult_allied_expendable", FACTION_KEY, 0)
			log("allied Expendable bundle applied")
		end
	end)
	run_step("pleasure_through_pain", function()
		-- Witch Elves: Frenzy -> Pleasure Through Pain (DB bundle, permanent; the Death Hags were
		-- dropped from it in the DB, 2026-11-25, so the same bundle key just covers less).
		if not cm:get_faction(FACTION_KEY):has_effect_bundle("druchii_cult_pleasure_through_pain") then
			cm:apply_effect_bundle("druchii_cult_pleasure_through_pain", FACTION_KEY, 0)
			log("Pleasure Through Pain bundle applied")
		end
	end)
	run_step("regiments_of_renown", setup_cult_ror)
	-- Not on turn 1 (CRASH LESSON 2: no bundle on Morathi in the turn-1 load after the Assassin swap);
	-- a turn-1 battle still gets it from the PendingBattle check.
	run_step("morathi_sorcery", function()
		if cm:model():turn_number() >= 2 then
			update_morathi_sorcery("load")
		end
	end)
	-- Not on turn 1 (reading every general during the turn-1 load, after the starting Assassin was
	-- killed, is the CRASH LESSON pattern; nobody can have the rank-7 skill on turn 1 anyway).
	run_step("morathis_will_sight", function()
		if cm:model():turn_number() >= 2 then
			update_all_will_sight()
		end
	end)
	run_step("allied_host", function()
		-- Base allied units per army 4 -> 6 (DB bundle, permanent).
		if not cm:get_faction(FACTION_KEY):has_effect_bundle("druchii_cult_allied_host") then
			cm:apply_effect_bundle("druchii_cult_allied_host", FACTION_KEY, 0)
			log("Sworn Allies bundle applied (+2 allied units per army)")
		end
	end)
	run_step("rite_allied_cap", function()
		-- v19: the rite no longer adds allied units (flat 6 per army from Sworn Allies); remove the old
		-- +3-per-rite bundle from saves made with v5-v18.
		if cm:get_faction(FACTION_KEY):has_effect_bundle(RITE_ALLIED_CAP_BUNDLE) then
			cm:remove_effect_bundle(RITE_ALLIED_CAP_BUNDLE, FACTION_KEY)
			log("old rite allied cap bundle removed")
		end
	end)
	run_step("guardian", function()
		-- Dreadspears: Guardian (DB bundle, permanent).
		if not cm:get_faction(FACTION_KEY):has_effect_bundle("druchii_cult_guardian") then
			cm:apply_effect_bundle("druchii_cult_guardian", FACTION_KEY, 0)
			log("Guardian bundle applied")
		end
	end)
	run_step("sacrifice_cleanup", function()
		-- The Sacrifice of Slaves bundle was the rite's Channelling bonus in older versions (on armies
		-- for the whole rite): remove it from any army the sacrifice didn't put it on.
		local saved = cm:get_saved_value("druchii_cult_sacrifice_armies") or {}
		local forces = cm:get_faction(FACTION_KEY):military_force_list()
		for i = 0, forces:num_items() - 1 do
			local force = forces:item_at(i)
			local cqi = force:command_queue_index()
			if force:has_effect_bundle("druchii_cult_rite_slaanesh_channelling") and not saved[tostring(cqi)] then
				cm:remove_effect_bundle_from_force("druchii_cult_rite_slaanesh_channelling", cqi)
				log("old rite Channelling bonus removed from army " .. cqi)
			end
		end
	end)
	run_step("rite_lock", setup_cult_rite_lock)
	run_step("ghrond_relations", court_ghrond)
	run_step("den_caps", function()
		if cm:get_faction(FACTION_KEY):has_effect_bundle(OLD_SORC_BUNDLE) then
			cm:remove_effect_bundle(OLD_SORC_BUNDLE, FACTION_KEY)
		end
		update_den_caps()
	end)
	-- Again a moment later, for buildings other scripts place on the first tick (e.g. the TEST pack).
	cm:callback(function() pcall(update_den_caps) end, 1.5)
end)

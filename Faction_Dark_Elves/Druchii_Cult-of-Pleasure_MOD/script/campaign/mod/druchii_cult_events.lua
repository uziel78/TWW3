-- Druchii_Cult-of-Pleasure_MOD (campaign), events: the rite and the Sacrifice Slaves choice (12),
-- Flesh Markets (14), the hero panel relabel (15, off), Morathi's sorcery (17), Morathi's Will (18),
-- Offer to the Dark Prince (19) and Ghrond's sight (20).
-- Section numbers and the full overview: druchii_cult_core.lua. Shares its top-level names with
-- the other three files through druchii_cult_env (made in druchii_cult_core.lua, which loads first).
setfenv(1, druchii_cult_env)

---------------------------------------------------------------------------
-- 12. Sacrifice to Slaanesh (the rite) and the Sacrifice Slaves choice (Channelling)
---------------------------------------------------------------------------
-- The rite's payload applies druchii_cult_rite_slaanesh_bundle (DB) for 6 turns: upkeep, character
-- corruption and relations (+10 Slaanesh, +5 Elves/Chaos/Norsca) are all data. This script adds:
--   - each rite performed (no allied cap since v19):
--     a Black Staff for the Cult's items, while the Cult owns fewer
--     than 6 (equipped or not; v42, author 2026-11-29: was a random high-quality item); at 6 this
--     gift is skipped until the Cult has fewer again;
--   - each Cult turn start while the rite lasts: every lord has a small chance to attract a
--     pleasure-themed Dark Elf follower.
-- Sacrifice Slaves: when one of the player's Cult armies enters the Channelling stance (and the
-- Cult has at least 36 slaves), a dilemma offers to sacrifice 36 slaves (the dilemma's payload takes
-- them) for +15 more Winds of Magic for that army for a turn (force bundle, removed at the next Cult
-- turn start once that turn's Winds are in, or when the army leaves the stance).
-- Lessons kept: cm:apply_dilemma_diplomatic_bonus from a turn-start callback crashed the game, so
-- relations are data; nothing here reads characters during the turn-1 load.
local RITE_KEY = "druchii_cult_ritual_slaanesh"
local RITE_BUNDLE = "druchii_cult_rite_slaanesh_bundle"
RITE_ALLIED_CAP_BUNDLE = "druchii_cult_rite_slaanesh_allied_cap"
local RITE_ALLIED_CAP_PER_RITE = 3
local RITE_FOLLOWER_CHANCE = 10   -- % per lord per turn while the rite lasts (about one in two lords over 6 turns)
local RITE_FOLLOWERS = {
	"wh2_main_anc_follower_def_cultist",               -- Pleasure Cultist
	"wh2_main_anc_follower_def_daemon_whisperer",      -- Daemon Whisperer
	"wh2_main_anc_follower_def_diplomat_slaanesh",     -- Dark Prince's Envoy
	"wh2_main_anc_follower_def_harem_keeper",          -- Harem Keeper
	"wh2_main_anc_follower_def_musician_choirmaster",  -- Evil Choirmaster
	"wh2_main_anc_follower_def_musician_drum",         -- Degenerate Kettle Drummer
	"wh2_main_anc_follower_def_musician_flute",        -- Deviant Flautist
}
-- The rite's gift (v42, author 2026-11-29): a Black Staff, up to 6 owned by the Cult. Until v41: a random legendary /
-- rare item. v50-v57: the Cult's own "Convent Black Staff" copy. v58 (author 2026-12-02): CA's Black Staff again, which
-- Druchii_Magic-Items_MOD upgrades (spell intensity +25%, range +25%, barrier +200; Sorceresses only, not Morathi).
local BLACK_STAFF = "wh2_main_anc_arcane_item_black_staff"
local BLACK_STAFF_MAX = 6
local CHANNELLING_STANCE = "MILITARY_FORCE_ACTIVE_STANCE_TYPE_CHANNELING"
local SACRIFICE_DILEMMA = "druchii_cult_dilemma_channelling_sacrifice"
local SACRIFICE_BUNDLE = "druchii_cult_rite_slaanesh_channelling"   -- +15 Winds (key from v1)
local SACRIFICE_SLAVES = 36
local SACRIFICE_SAVED = "druchii_cult_sacrifice_armies"             -- { [cqi] = turn applied }
local sacrifice_pending_cqi = nil

-- 2026-12-18 (CRASH 16, also CRASH 12): the game's Lua breaks on string.find's fourth (plain) argument: it damages the
-- Lua state and the game crashes soon after (CA's own scripts never use it; their two such lines are commented out,
-- "uncomment if we move to a later version of lua"). Plain-text search with two arguments only, magic characters escaped.
local function contains(text, part)
	return string.find(text, (string.gsub(part, "[%^%$%(%)%%%.%[%]%*%+%-%?]", "%%%0"))) ~= nil
end

local function rite_active(faction)
	return faction and not faction:is_null_interface() and faction:has_effect_bundle(RITE_BUNDLE)
end

local function rite_step(name, fn)
	log("rite step: " .. name)
	local ok, result = pcall(fn)
	if not ok then
		log("ERROR in rite step " .. name .. ": " .. tostring(result))
		return nil
	end
	return result
end

-- (Unused since v19: the rite no longer raises the allied unit cap. Kept for reference.)
-- The permanent allied unit cap: 3 per rite performed (saved count), on a custom bundle.
local function apply_rite_allied_cap()
	local rites = cm:get_saved_value("druchii_cult_rites_performed") or 0
	if rites <= 0 then
		return
	end
	local faction = cm:get_faction(FACTION_KEY)
	cm:remove_effect_bundle(RITE_ALLIED_CAP_BUNDLE, FACTION_KEY)
	local bundle = cm:create_new_custom_effect_bundle(RITE_ALLIED_CAP_BUNDLE)
	local effects = bundle:effects()
	for i = 0, effects:num_items() - 1 do
		bundle:set_effect_value(effects:item_at(i), RITE_ALLIED_CAP_PER_RITE * rites)
	end
	bundle:set_duration(0)
	cm:apply_custom_effect_bundle_to_faction(bundle, faction)
	log("rite: allied unit capacity +" .. RITE_ALLIED_CAP_PER_RITE * rites .. " (" .. rites .. " rites)")
end

-- Black Staffs the Cult owns, equipped or in its items: CA's faction:num_ancillaries_owned (its
-- magic-item script uses it as the total). If that call fails, the equipped ones are counted.
local function black_staffs_owned(faction)
	local ok, n = pcall(function() return faction:num_ancillaries_owned(BLACK_STAFF) end)
	if ok and type(n) == "number" then
		return n
	end
	log("WARNING: num_ancillaries_owned failed (" .. tostring(n) .. "), counting equipped Black Staffs only")
	local count = 0
	local characters = faction:character_list()
	for i = 0, characters:num_items() - 1 do
		if characters:item_at(i):has_ancillary(BLACK_STAFF) then
			count = count + 1
		end
	end
	return count
end

-- The rite's gift: a Black Staff into the Cult's items (unequipped), while the Cult owns fewer than
-- BLACK_STAFF_MAX. v57 (author 2026-12-01): Morathi may not carry it (DB whitelist of Sorceress / Supreme Sorceress
-- types), so it no longer goes to her; the player hands it to a Sorceress. Same call as the Hanil-Khar pack.
local function give_rite_gift(faction)
	local owned = black_staffs_owned(faction)
	if owned >= BLACK_STAFF_MAX then
		log("rite: the Cult owns " .. owned .. "/" .. BLACK_STAFF_MAX .. " Black Staffs, no gift this time")
		return
	end
	cm:add_ancillary_to_faction(faction, BLACK_STAFF, false)
	log("rite: Black Staff added to the Cult's items (the Cult owned " .. owned .. "/" .. BLACK_STAFF_MAX .. " before)")
end

-- A small chance per lord to attract one pleasure-themed follower they don't have yet.
local function rite_followers(faction)
	local characters = faction:character_list()
	local gained = 0
	for i = 0, characters:num_items() - 1 do
		local character = characters:item_at(i)
		if not character:is_null_interface() and character:has_military_force()
			and not character:military_force():is_armed_citizenry()
			and cm:random_number(100) <= RITE_FOLLOWER_CHANCE then
			local options = {}
			for _, key in ipairs(RITE_FOLLOWERS) do
				if not character:has_ancillary(key) then
					options[#options + 1] = key
				end
			end
			if #options > 0 then
				local key = options[cm:random_number(#options)]
				cm:force_add_ancillary(character, key, false, false)
				gained = gained + 1
				log("rite: " .. character:character_subtype_key() .. " (cqi " .. character:command_queue_index()
					.. ") attracted follower " .. key)
			end
		end
	end
	return gained
end

local function remove_sacrifice(cqi, reason)
	local saved = cm:get_saved_value(SACRIFICE_SAVED) or {}
	saved[tostring(cqi)] = nil
	cm:set_saved_value(SACRIFICE_SAVED, saved)
	local force = cm:model():military_force_for_command_queue_index(cqi)
	if force and not force:is_null_interface() and force:has_effect_bundle(SACRIFICE_BUNDLE) then
		local winds = "?"
		pcall(function() winds = force:pooled_resource_manager():resource("wh3_main_winds_of_magic"):value() end)
		cm:remove_effect_bundle_from_force(SACRIFICE_BUNDLE, cqi)
		log("sacrifice: bonus removed from army " .. cqi .. " (" .. reason .. "), Winds of Magic now " .. tostring(winds))
	end
end

-- Cult turn start: sacrifices from an earlier turn have paid out (the Winds came in with the turn).
local function expire_sacrifices()
	local turn = cm:model():turn_number()
	local saved = cm:get_saved_value(SACRIFICE_SAVED) or {}
	for cqi, applied in pairs(saved) do
		if applied < turn then
			remove_sacrifice(tonumber(cqi), "turn passed")
		end
	end
end

local function rite_turn_start()
	local faction = cm:get_faction(FACTION_KEY)
	if not faction or faction:is_null_interface() or faction:is_dead() then
		return
	end
	rite_step("sacrifices", expire_sacrifices)
	if not rite_active(faction) then
		return
	end
	-- Followers: characters are only read from turn 2 (nothing reads characters in the turn-1 load).
	local followers = 0
	if cm:model():turn_number() >= 2 then
		followers = rite_step("followers", function() return rite_followers(faction) end) or 0
	end
	log("rite active: " .. followers .. " followers attracted")
end

core:add_listener("druchii_cult_rite_turn", "FactionTurnStart",
	function(context) return context:faction():name() == FACTION_KEY end,
	function()
		-- A moment after the turn starts (so that turn's Winds are in), outside the turn-start event.
		cm:callback(function()
			local ok, err = pcall(rite_turn_start)
			if not ok then
				log("ERROR in the Sacrifice to Slaanesh turn update: " .. tostring(err))
			end
		end, 0.5)
	end, true)

-- Entering Channelling: offer the sacrifice (player only, enough slaves, not already boosted).
-- Leaving it: the boost goes.
core:add_listener("druchii_cult_sacrifice_stance", "ForceAdoptsStance",
	function(context) return context:military_force():faction():name() == FACTION_KEY end,
	function(context)
		local ok, err = pcall(function()
			local force = context:military_force()
			local cqi = force:command_queue_index()
			if force:active_stance() ~= CHANNELLING_STANCE then
				if force:has_effect_bundle(SACRIFICE_BUNDLE) then
					remove_sacrifice(cqi, "left the Channelling stance")
				end
				return
			end
			local faction = force:faction()
			if not faction:is_human() or cm:get_local_faction_name(true) ~= FACTION_KEY
				or force:is_armed_citizenry() or force:has_effect_bundle(SACRIFICE_BUNDLE) then
				return
			end
			local slaves = 0
			pcall(function() slaves = faction:pooled_resource_manager():resource("def_slaves"):value() end)
			if slaves < SACRIFICE_SLAVES then
				log("sacrifice: army " .. cqi .. " entered Channelling, only " .. slaves .. " slaves, no offer")
				return
			end
			sacrifice_pending_cqi = cqi
			-- A moment later, outside the stance event.
			cm:callback(function()
				local ok2, err2 = pcall(function() cm:trigger_dilemma(FACTION_KEY, SACRIFICE_DILEMMA) end)
				if ok2 then
					log("sacrifice: offered for army " .. cqi)
				else
					log("ERROR offering the sacrifice: " .. tostring(err2))
				end
			end, 0.3)
		end)
		if not ok then
			log("ERROR in the Channelling stance check: " .. tostring(err))
		end
	end, true)

core:add_listener("druchii_cult_sacrifice_choice", "DilemmaChoiceMadeEvent",
	function(context) return context:dilemma() == SACRIFICE_DILEMMA end,
	function(context)
		local choice = context:choice()
		local cqi = sacrifice_pending_cqi
		sacrifice_pending_cqi = nil
		if choice ~= 0 or not cqi then
			log("sacrifice: declined")
			return
		end
		-- The payload has taken the slaves; give that army the boost a moment later.
		cm:callback(function()
			local ok, err = pcall(function()
				local force = cm:model():military_force_for_command_queue_index(cqi)
				if not force or force:is_null_interface() then
					log("sacrifice: army " .. cqi .. " is gone, no boost")
					return
				end
				cm:apply_effect_bundle_to_force(SACRIFICE_BUNDLE, cqi, 0)
				local saved = cm:get_saved_value(SACRIFICE_SAVED) or {}
				saved[tostring(cqi)] = cm:model():turn_number()
				cm:set_saved_value(SACRIFICE_SAVED, saved)
				local winds = "?"
				pcall(function() winds = force:pooled_resource_manager():resource("wh3_main_winds_of_magic"):value() end)
				log("sacrifice: +15 Winds for army " .. cqi .. " this turn (Winds of Magic now " .. tostring(winds) .. ")")
			end)
			if not ok then
				log("ERROR applying the sacrifice: " .. tostring(err))
			end
		end, 0.3)
	end, true)

-- The rite is locked until the Cult has a House of Pleasure (Pleasure Cult tier 3) or better, the
-- way CA's wh2_campaign_rites.lua handles the Dark Elf rites: locked for the human player on load,
-- unlocked (and saved as unlocked, with CA's "Rite unlocked" message) when one is completed or a
-- settlement with one is captured. A check of the Cult's own settlements on load and at each turn
-- start covers saves where one already stands.
local RITE_UNLOCKED_KEY = "druchii_cult_ritual_slaanesh_unlocked"
-- (Its own list: section 4's PLEASURE_CULT_TIER is defined further down the file.)
local RITE_BUILDINGS = {
	wh2_main_def_pleasure_cult_3 = true,   -- House of Pleasure
	wh2_main_def_pleasure_cult_4 = true,   -- Halls of Hedonism
	wh2_main_def_pleasure_cult_5 = true,
}

local function is_rite_building(name)
	return RITE_BUILDINGS[name] == true
end

local function cult_has_rite_building(faction)
	local regions = faction:region_list()
	for i = 0, regions:num_items() - 1 do
		local slots = regions:item_at(i):slot_list()
		for j = 0, slots:num_items() - 1 do
			local slot = slots:item_at(j)
			if slot:has_building() and is_rite_building(slot:building():name()) then
				return true
			end
		end
	end
	return false
end

local function unlock_cult_rite(show_message)
	local faction = cm:get_faction(FACTION_KEY)
	cm:unlock_ritual(faction, RITE_KEY)
	if not cm:get_saved_value(RITE_UNLOCKED_KEY) then
		cm:set_saved_value(RITE_UNLOCKED_KEY, true)
		log("Sacrifice to Slaanesh unlocked")
		if show_message and type(show_rite_unlocked_event) == "function" then
			pcall(show_rite_unlocked_event, FACTION_KEY, RITE_KEY)
		end
	end
end

-- On load: unlocked already, or a House of Pleasure already stands -> unlocked; else locked.
function setup_cult_rite_lock()
	local faction = cm:get_faction(FACTION_KEY)
	if not faction or faction:is_null_interface() or faction:is_dead() or not faction:is_human() then
		return
	end
	if cm:get_saved_value(RITE_UNLOCKED_KEY) then
		cm:unlock_ritual(faction, RITE_KEY)
	elseif cult_has_rite_building(faction) then
		unlock_cult_rite(true)
	else
		cm:lock_ritual(faction, RITE_KEY)
		log("Sacrifice to Slaanesh locked until a House of Pleasure is built")
	end
end

-- A House of Pleasure finished in the Cult's turn (CRASH 14: run outside the event, see druchii_cult_core.lua).
on_cult_building_completed("rite unlock", function()
	if cm:get_saved_value(RITE_UNLOCKED_KEY) then
		return
	end
	local faction = cm:get_faction(FACTION_KEY)
	if faction and not faction:is_null_interface() and faction:is_human() and cult_has_rite_building(faction) then
		unlock_cult_rite(true)
	end
end)

core:add_listener("druchii_cult_rite_unlock_capture", "GarrisonOccupiedEvent",
	function(context)
		if cm:get_saved_value(RITE_UNLOCKED_KEY) or context:character():faction():name() ~= FACTION_KEY then
			return false
		end
		local region = context:garrison_residence():region()
		for name in pairs(RITE_BUILDINGS) do
			if region:building_exists(name) then
				return true
			end
		end
		return false
	end,
	function()
		local ok, err = pcall(unlock_cult_rite, true)
		if not ok then
			log("ERROR unlocking the rite: " .. tostring(err))
		end
	end, true)

core:add_listener("druchii_cult_rite_unlock_turn", "FactionTurnStart",
	function(context) return context:faction():name() == FACTION_KEY and not cm:get_saved_value(RITE_UNLOCKED_KEY) end,
	function(context)
		local ok, err = pcall(function()
			if context:faction():is_human() and cult_has_rite_building(context:faction()) then
				unlock_cult_rite(true)
			end
		end)
		if not ok then
			log("ERROR checking the rite unlock: " .. tostring(err))
		end
	end, true)

-- Right after the rite is performed: the gift at once (followers start at
-- the next turn start).
core:add_listener("druchii_cult_rite_performed", "RitualCompletedEvent",
	function(context)
		local ok, yes = pcall(function()
			return context:performing_faction():name() == FACTION_KEY and context:ritual():ritual_key() == RITE_KEY
		end)
		return ok and yes
	end,
	function()
		cm:callback(function()
			local faction = cm:get_faction(FACTION_KEY)
			if not rite_active(faction) then
				return
			end
			log("Sacrifice to Slaanesh performed")
			cm:set_saved_value("druchii_cult_rites_performed", (cm:get_saved_value("druchii_cult_rites_performed") or 0) + 1)
			rite_step("gift", function() give_rite_gift(faction) end)
			-- Night of a Thousand Pleasures (the Cult's tech, 2026-12-16): +1 to the Chaos Warriors and Daemon Prince
			-- caps for each rite performed after the research (druchii_cult_recruitment.lua section 5d)
			rite_step("night caps", function()
				if faction:has_technology("druchii_tech_cult_def_3_3_3") then
					local count = (cm:get_saved_value("druchii_cult_night_rites") or 0) + 1
					cm:set_saved_value("druchii_cult_night_rites", count)
					log("Night of a Thousand Pleasures: rite " .. count)
					update_den_caps()
				end
			end)
		end, 0.5)
	end, true)

---------------------------------------------------------------------------
-- 14. Flesh Markets (the Cult's copy of the slave diktat): +600 gold per turn for 5 turns (6 with Thralls of Desire)
---------------------------------------------------------------------------
-- The DB bundle lasts 5 turns (2026-12-14, author; +1 from the Cult's tech Thralls of Desire) and shows the line;
-- there's no flat income effect for a region bundle, so the gold is paid here with cm:treasury_mod (as for the Cult
-- of Excess): once when the diktat is performed, then at each of the Cult's next turn starts while it lasts. Pending payments per region are kept
-- in a saved string ("region=n;region=n"), so the count survives saving and loading.
local OPEN_MARKETS_RITUAL = "druchii_cult_ritual_slave_c"
local OPEN_MARKETS_GOLD = 600
local OPEN_MARKETS_PAYMENTS = 5
local OPEN_MARKETS_TECH = "druchii_tech_cult_def_1_2_3"   -- Thralls of Desire (Tech-Tree pack): one payment more
local OPEN_MARKETS_SAVE = "druchii_cult_open_markets_pending"

local function read_open_markets()
	local pending = {}
	for region_key, n in string.gmatch(cm:get_saved_value(OPEN_MARKETS_SAVE) or "", "([^=;]+)=(%d+)") do
		pending[region_key] = tonumber(n)
	end
	return pending
end

local function write_open_markets(pending)
	local parts = {}
	for region_key, n in pairs(pending) do
		if n > 0 then
			table.insert(parts, region_key .. "=" .. n)
		end
	end
	cm:set_saved_value(OPEN_MARKETS_SAVE, table.concat(parts, ";"))
end

local function pay_open_markets(region_key, pending)
	cm:treasury_mod(FACTION_KEY, OPEN_MARKETS_GOLD)
	pending[region_key] = (pending[region_key] or 0) - 1
	log("Flesh Markets (" .. region_key .. "): +" .. OPEN_MARKETS_GOLD .. " gold, " .. pending[region_key] .. " payments left")
end

core:add_listener("druchii_cult_open_markets_performed", "RitualCompletedEvent",
	function(context)
		return context:succeeded() and context:ritual():ritual_key() == OPEN_MARKETS_RITUAL
			and context:performing_faction():name() == FACTION_KEY
	end,
	function(context)
		local ok, err = pcall(function()
			local region_key = context:ritual():ritual_target():get_target_region():name()
			local pending = read_open_markets()
			local payments = OPEN_MARKETS_PAYMENTS
			local faction = context:performing_faction()
			local has_tech = false
			pcall(function() has_tech = faction:has_technology(OPEN_MARKETS_TECH) end)
			if has_tech then
				payments = payments + 1
			end
			pending[region_key] = payments
			pay_open_markets(region_key, pending)
			write_open_markets(pending)
		end)
		if not ok then
			log("ERROR paying Flesh Markets: " .. tostring(err))
		end
	end, true)

core:add_listener("druchii_cult_open_markets_turn", "FactionTurnStart",
	function(context) return context:faction():name() == FACTION_KEY end,
	function()
		local ok, err = pcall(function()
			local pending = read_open_markets()
			local any = false
			for region_key, n in pairs(pending) do
				if n > 0 then
					pay_open_markets(region_key, pending)
					any = true
				end
			end
			if any then
				write_open_markets(pending)
			end
		end)
		if not ok then
			log("ERROR paying Flesh Markets: " .. tostring(err))
		end
	end, true)

---------------------------------------------------------------------------
-- 15. Hero panel: "Death Hag" -> "Cultist of Slaanesh" (Cult only)
---------------------------------------------------------------------------
-- The hero group's name comes from the Dark Elf culture's "dignitary" row (agent_culture_details
-- 610), shared by every Dark Elf faction, so it can't be changed in the data for the Cult alone.
-- Instead, while the Cult is the local player, texts reading "Death Hag" in open panels are
-- rewritten a moment after a panel opens or something is clicked. The Cult has no Death Hags.
local HAG_NAME, CULTIST_NAME = nil, nil
local open_panels = {}
local relabel_logged = {}

local function relabel_panel(panel_name)
	local ok, err = pcall(function()
		HAG_NAME = HAG_NAME or common.get_localised_string("agent_culture_details_onscreen_name_610")
		CULTIST_NAME = CULTIST_NAME or common.get_localised_string("agent_subtypes_onscreen_name_override_wh3_main_sla_cultist")
		if not HAG_NAME or HAG_NAME == "" or not CULTIST_NAME or CULTIST_NAME == "" then
			return
		end
		local panel = find_uicomponent(core:get_ui_root(), panel_name)
		if not panel then
			return
		end
		local count = 0
		local function walk(uic, depth)
			local ok_text, text = pcall(function() return uic:GetStateText() end)
			if ok_text and type(text) == "string" and contains(text, HAG_NAME) then
				local new_text = string.gsub(text, HAG_NAME, CULTIST_NAME)
				uic:SetStateText(new_text)
				count = count + 1
			end
			if depth < 30 then
				for i = 0, uic:ChildCount() - 1 do
					walk(UIComponent(uic:Find(i)), depth + 1)
				end
			end
		end
		walk(panel, 0)
		if count > 0 and not relabel_logged[panel_name] then
			relabel_logged[panel_name] = true
			log("hero label: " .. count .. " '" .. HAG_NAME .. "' text(s) relabelled in panel " .. panel_name)
		end
	end)
	if not ok then
		log("WARNING: hero label: " .. tostring(err))
	end
end

-- After a click (a tab or list refresh), only the open panels that had the label before.
local function relabel_open_panels()
	for panel_name in pairs(open_panels) do
		if relabel_logged[panel_name] then
			relabel_panel(panel_name)
		end
	end
end

-- v21d (2026-11-25): listeners OFF while testing the turn-1 intro black screen (v21, v21b and
-- v21c went black; v20, without this section, didn't). The functions above are kept.
local RELABEL_ENABLED = false
if RELABEL_ENABLED then
core:add_listener("druchii_cult_relabel_opened", "PanelOpenedCampaign",
	function() return cm:get_local_faction_name(true) == FACTION_KEY end,
	function(context)
		local panel_name = context.string
		if not panel_name or panel_name == "" then
			return
		end
		if open_panels[panel_name] == nil and not relabel_logged["seen_" .. panel_name] then
			relabel_logged["seen_" .. panel_name] = false   -- diagnostic: which panels open
			log("panel opened: " .. panel_name)
		end
		-- v21b: only the hero recruitment panel (CA's "character_panel"; any "agent" panel too).
		-- v21 rewrote texts in every panel, and the game went black during the turn-1 intro right
		-- after it walked the "events" panel.
		if not (contains(panel_name, "character") or contains(panel_name, "agent")) then
			return
		end
		open_panels[panel_name] = true
		cm:callback(function() relabel_panel(panel_name) end, 0.1)
		cm:callback(function() relabel_panel(panel_name) end, 0.4)
	end, true)
core:add_listener("druchii_cult_relabel_closed", "PanelClosedCampaign",
	function() return cm:get_local_faction_name(true) == FACTION_KEY end,
	function(context)
		if context.string then
			open_panels[context.string] = nil
		end
	end, true)
core:add_listener("druchii_cult_relabel_click", "ComponentLClickUp",
	function() return next(relabel_logged) ~= nil and cm:get_local_faction_name(true) == FACTION_KEY end,
	function()
		cm:callback(relabel_open_panels, 0.1)
	end, true)
end

---------------------------------------------------------------------------
-- 17. Morathi's sorcery grows with Slaanesh corruption (2026-11-26, author)
---------------------------------------------------------------------------
-- Morathi carries a custom bundle (builder section 30): spell targeting range, spell intensity and
-- barrier hit points, each +(half the Slaanesh corruption of the region she's in)%, so 100
-- corruption = +50%. Set on load, at the Cult's turn start, after she moves, and at every
-- PendingBattle (fires before any battle: attacks, ambushes, sieges, reinforcing). If she's in that
-- battle and the value changed, cm:update_pending_battle() makes the battle use the new value (as
-- CA's chaos invasion script does after changing effects at PendingBattle). No region (at sea):
-- 0 corruption. The value isn't saved; it's recomputed on load.
local MORATHI_SORCERY_BUNDLE = "druchii_cult_morathi_corruption_sorcery"
local SLAANESH_CORRUPTION = "wh3_main_corruption_slaanesh"
local morathi_sorcery_value = nil

local function slaanesh_corruption_at(character)
	if not character:has_region() then
		return 0
	end
	local ok, value = pcall(function()
		return cm:get_corruption_value_in_region(character:region(), SLAANESH_CORRUPTION)
	end)
	if ok and type(value) == "number" then
		return value
	end
	return 0
end

-- Returns Morathi (or nil) and whether the bundle's value changed.
function update_morathi_sorcery(reason)
	local faction = cm:get_faction(FACTION_KEY)
	if not faction or faction:is_null_interface() or faction:is_dead() then
		return nil, false
	end
	local morathi = find_morathi(faction)
	if not morathi then
		return nil, false
	end
	local corruption = slaanesh_corruption_at(morathi)
	local value = math.floor(corruption / 2)
	if value == morathi_sorcery_value and morathi:has_effect_bundle(MORATHI_SORCERY_BUNDLE) then
		return morathi, false
	end
	cm:remove_effect_bundle_from_character(MORATHI_SORCERY_BUNDLE, morathi)
	local bundle = cm:create_new_custom_effect_bundle(MORATHI_SORCERY_BUNDLE)
	local effects = bundle:effects()
	for i = 0, effects:num_items() - 1 do
		bundle:set_effect_value(effects:item_at(i), value)
	end
	bundle:set_duration(0)
	cm:apply_custom_effect_bundle_to_character(bundle, morathi)
	morathi_sorcery_value = value
	log("Morathi's sorcery (" .. reason .. "): Slaanesh corruption " .. tostring(corruption) .. " -> spell range, intensity, barrier +"
		.. value .. "%")
	return morathi, true
end

-- Is this character in the pending battle (main or secondary attacker / defender)?
local function in_pending_battle(character)
	local cqi = character:command_queue_index()
	local found = false
	local function is_her(char)
		if char and not char:is_null_interface() and char:command_queue_index() == cqi then
			found = true
		end
	end
	pcall(function()
		local pb = cm:model():pending_battle()
		if pb:has_attacker() then is_her(pb:attacker()) end
		if pb:has_defender() then is_her(pb:defender()) end
		for _, list in ipairs({ pb:secondary_attackers(), pb:secondary_defenders() }) do
			for i = 0, list:num_items() - 1 do
				is_her(list:item_at(i))
			end
		end
	end)
	return found
end

core:add_listener("druchii_cult_morathi_sorcery_battle", "PendingBattle", true,
	function()
		local ok, err = pcall(function()
			local morathi, changed = update_morathi_sorcery("before a battle")
			if morathi and in_pending_battle(morathi) then
				log("Morathi is in the pending battle (+" .. tostring(morathi_sorcery_value) .. "%)")
				if changed then
					cm:update_pending_battle()
				end
			end
		end)
		if not ok then
			log("ERROR in Morathi's sorcery battle check: " .. tostring(err))
		end
	end, true)

-- From turn 2 only: turn-1 FactionTurnStart fires during the load, after the starting Assassin was
-- killed (CRASH LESSON: no character work there). On turn 1 the PendingBattle check applies it.
core:add_listener("druchii_cult_morathi_sorcery_turn", "FactionTurnStart",
	function(context) return cm:model():turn_number() >= 2 and context:faction():name() == FACTION_KEY end,
	function()
		pcall(update_morathi_sorcery, "turn start")
		log("step: Morathi's sorcery turn check done")
	end, true)

-- Turn check first, before touching the character (CRASH 8 lesson: a Character* listener reading the
-- character on turn 1, after the first tick has killed the starting Assassin, crashes the game; the
-- 2026-11-27 turn-1 crash had the same address). Turn 1 is covered by the load step and turn start.
local function character_from(context)
	if cm:model():turn_number() < 2 then
		return nil
	end
	local ok, character = pcall(function() return context:character() end)
	if ok and character and not character:is_null_interface() then
		return character
	end
	return nil
end

core:add_listener("druchii_cult_morathi_sorcery_moved", "CharacterFinishedMoving",
	function(context)
		local character = character_from(context)
		if not character then
			return false
		end
		local ok, is_morathi = pcall(function() return character:character_subtype_key() == MORATHI_SUBTYPE end)
		return ok and is_morathi
	end,
	function()
		pcall(update_morathi_sorcery, "moved")
	end, true)

---------------------------------------------------------------------------
-- 17b. Convent Black Staff: REMOVED (v56, 2026-11-30, author)
---------------------------------------------------------------------------
-- The corruption-scaled bonus for Cult Supreme Sorceresses was dropped after CRASH 10: its turn-start check
-- crashed the game natively (Warhammer3.exe+0x245b5af) on a recruited Supreme Sorceress, inside the subtype checks.
-- The staff now has flat effects on the item itself (builder section 36b), so no script is involved.
-- The bundle druchii_cult_black_staff_sorcery stays in the DB (legacy) but nothing applies it.

-- Crash hunt (test 38, 2026-11-30): step lines for the turn-start Morathi's Will check.
-- Set to false once the turn-3 crash is confirmed gone.
local STEP_LOG = true
local function step(text)
	if STEP_LOG then
		log("step: " .. text)
	end
end

---------------------------------------------------------------------------
-- 18. Morathi's Will: campaign line of sight per unit (2026-11-26, author)
---------------------------------------------------------------------------
-- A Cult general with the red-line skill Morathi's Will gets +6% campaign line of sight for each
-- Morathi's Will unit in the army, up to +100% (custom character bundle, builder section 31). Recounted
-- on load, at the Cult's turn start and when a Cult general finishes moving (merges, recruits and
-- losses show up there). The unit list matches cult_army_skills.py (SET_WILL).
local WILL_SKILL = "druchii_cult_skill_def_army_buff_morathis_will"
local WILL_SIGHT_BUNDLE = "druchii_cult_morathis_will_sight"
local WILL_PER_UNIT, WILL_MAX = 6, 100
local WILL_UNITS = {
	wh2_main_def_cav_dark_riders_0 = true, wh2_main_def_cav_dark_riders_1 = true, wh2_main_def_cav_dark_riders_2 = true,
	wh2_main_def_inf_shades_0 = true, wh2_main_def_inf_shades_1 = true, wh2_main_def_inf_shades_2 = true,
	wh2_dlc10_def_cav_doomfire_warlocks_0 = true, wh2_dlc14_def_cav_scourgerunner_chariot_0 = true,
	wh2_dlc10_def_cav_raven_heralds_ror_0 = true, wh2_dlc10_def_cav_slaanesh_harvesters_ror_0 = true,
	wh2_dlc14_def_cav_scourgerunner_chariot_ror_0 = true, wh3_dlc27_nor_cav_marauder_horsemen_ror = true,
}
local will_values = {}   -- general cqi -> value last applied (not saved; recomputed on load)

local function update_will_sight(general)
	step("will: reading cqi")
	local cqi = general:command_queue_index()
	step("will: cqi " .. tostring(cqi) .. " subtype " .. tostring(general:character_subtype_key()) .. ", reading skill")
	local value = 0
	local has_will = general:has_skill(WILL_SKILL)
	step("will: cqi " .. tostring(cqi) .. " has skill " .. tostring(has_will))
	if has_will and general:has_military_force() and not general:military_force():is_armed_citizenry() then
		local units = general:military_force():unit_list()
		step("will: cqi " .. tostring(cqi) .. " " .. tostring(units:num_items()) .. " units")
		local count = 0
		for i = 0, units:num_items() - 1 do
			if WILL_UNITS[units:item_at(i):unit_key()] then
				count = count + 1
			end
		end
		value = math.min(count * WILL_PER_UNIT, WILL_MAX)
	end
	step("will: cqi " .. tostring(cqi) .. " value " .. value .. ", reading bundle")
	local has_bundle = general:has_effect_bundle(WILL_SIGHT_BUNDLE)
	if value == (will_values[cqi] or 0) and (has_bundle == (value > 0)) then
		step("will: cqi " .. tostring(cqi) .. " unchanged")
		return
	end
	step("will: cqi " .. tostring(cqi) .. " applying bundle")
	if has_bundle then
		cm:remove_effect_bundle_from_character(WILL_SIGHT_BUNDLE, general)
	end
	if value > 0 then
		local bundle = cm:create_new_custom_effect_bundle(WILL_SIGHT_BUNDLE)
		local effects = bundle:effects()
		for i = 0, effects:num_items() - 1 do
			bundle:set_effect_value(effects:item_at(i), value)
		end
		bundle:set_duration(0)
		cm:apply_custom_effect_bundle_to_character(bundle, general)
	end
	will_values[cqi] = value
	log("Morathi's Will: " .. general:character_subtype_key() .. " (cqi " .. cqi .. ") line of sight +" .. value .. "%")
end

function update_all_will_sight()
	local faction = cm:get_faction(FACTION_KEY)
	if not faction or faction:is_null_interface() or faction:is_dead() then
		return
	end
	step("will turn check: reading force list")
	local forces = faction:military_force_list()
	step("will turn check: " .. tostring(forces:num_items()) .. " forces")
	for i = 0, forces:num_items() - 1 do
		step("will turn check: force " .. i)
		local force = forces:item_at(i)
		if force:has_general() and not force:is_armed_citizenry() then
			step("will turn check: force " .. i .. " has a general")
			pcall(update_will_sight, force:general_character())
		end
	end
	step("will turn check: done")
end

-- Morathi's starting skills (2026-11-27, author; Druchii_Morathi_MOD gives both nodes a point on
-- creation): if the start position didn't apply them, grant Hekarti's Blessing and The First Sorceress
-- once, at the Cult's turn 2 start (no character work on turn 1), ignoring requirements and points.
local MORATHI_START_SKILLS = { "wh2_main_skill_def_generic_hekartis_blessing_morathi", "wh2_main_skill_def_morathi_first_sorceress",
	"wh2_twa03_skill_supreme_sorceress_unique_1" }   -- + Student of the Dark Tower (2026-11-28, author)
core:add_listener("druchii_cult_morathi_start_skills", "FactionTurnStart",
	function(context)
		return cm:model():turn_number() >= 2 and context:faction():name() == FACTION_KEY
			and not cm:get_saved_value("druchii_cult_morathi_start_skills_v2")
	end,
	function(context)
		cm:set_saved_value("druchii_cult_morathi_start_skills_v2", true)
		local ok, err = pcall(function()
			local morathi = find_morathi(context:faction())
			if not morathi then
				return
			end
			for _, skill in ipairs(MORATHI_START_SKILLS) do
				if morathi:has_skill(skill) then
					log("Morathi already has " .. skill)
				else
					cm:add_skill(morathi, skill, true, true)
					log("Morathi given " .. skill)
				end
			end
		end)
		if not ok then
			log("ERROR giving Morathi her starting skills: " .. tostring(err))
		end
	end, true)

core:add_listener("druchii_cult_will_sight_turn", "FactionTurnStart",
	function(context) return cm:model():turn_number() >= 2 and context:faction():name() == FACTION_KEY end,
	function() pcall(update_all_will_sight) end, true)

---------------------------------------------------------------------------
-- 19. Offer to the Dark Prince: the Cult's Raze (2026-11-27, author)
---------------------------------------------------------------------------
-- The Cult's own raze option (builder section 32, captives enslaved, no gold) is recognised by its
-- option id. When the Cult picks it: +30 slaves per settlement level (+45 for a major settlement /
-- province capital) and +10 +5 per level Slaanesh corruption in the province. The level is read at the
-- decision, from the settlement's main building (1 if it can't be read; logged). Turn 1 is skipped
-- (no character-event work on turn 1); the option itself still works then.
local OFFER_OPTION_ID = "1918302745"
local OFFER_SLAVES_MINOR, OFFER_SLAVES_MAJOR = 30, 45
local OFFER_CORRUPTION_BASE, OFFER_CORRUPTION_PER_LEVEL = 10, 5
local OFFER_INCIDENT = "druchii_cult_incident_offer_to_the_dark_prince"   -- builder section 32

-- The settlement's main building is already gone when the decision fires (2026-11-27 test: "level not
-- readable"), so its level is noted before every settlement battle (the contested garrison of the
-- pending battle, as CA's scripts read it) and saved per region; the offering uses that.
core:add_listener("druchii_cult_offer_note_level", "PendingBattle", true,
	function()
		pcall(function()
			local pb = cm:model():pending_battle()
			if not pb:has_contested_garrison() then
				return
			end
			local garrison = pb:contested_garrison()
			local region = garrison:region()
			local level = garrison:settlement_interface():primary_slot():building():building_level()
			if type(level) == "number" and level > 0 then
				cm:set_saved_value("druchii_cult_offer_level_" .. region:name(), level)
				cm:set_saved_value("druchii_cult_offer_major_" .. region:name(), region:is_province_capital())
			end
		end)
	end, true)

core:add_listener("druchii_cult_offer_to_the_dark_prince", "CharacterPerformsSettlementOccupationDecision",
	function(context)
		if cm:model():turn_number() < 2 then
			return false
		end
		local ok, decision = pcall(function() return context:occupation_decision() end)
		return ok and tostring(decision) == OFFER_OPTION_ID
	end,
	function(context)
		local ok, err = pcall(function()
			local region = context:garrison_residence():region()
			local level = cm:get_saved_value("druchii_cult_offer_level_" .. region:name())
			local major = cm:get_saved_value("druchii_cult_offer_major_" .. region:name())
			local source = "noted before the battle"
			if type(level) ~= "number" or level < 1 then
				source = "read now"
				local read_ok, building_level = pcall(function()
					return region:settlement():primary_slot():building():building_level()
				end)
				if read_ok and type(building_level) == "number" and building_level > 0 then
					level = building_level
				else
					level = 1
					source = "not readable, using 1"
				end
			end
			if major == nil then
				major = false
				pcall(function() major = region:is_province_capital() end)
			end
			log("Offer to the Dark Prince: settlement level " .. level .. " (" .. source .. ")")
			local slaves = level * (major and OFFER_SLAVES_MAJOR or OFFER_SLAVES_MINOR)
			local corruption = OFFER_CORRUPTION_BASE + OFFER_CORRUPTION_PER_LEVEL * level
			-- The slaves come as the payload of a message (incident), so the player sees the exact number;
			-- if the incident can't be sent, they're added directly.
			local sent = pcall(function()
				local incident_builder = cm:create_incident_builder(OFFER_INCIDENT)
				local payload_builder = cm:create_payload()
				payload_builder:faction_pooled_resource_transaction("def_slaves", "raiding", slaves, false)
				incident_builder:set_payload(payload_builder)
				cm:launch_custom_incident_from_builder(incident_builder, cm:get_faction(FACTION_KEY))
			end)
			if not sent then
				log("Offer to the Dark Prince: message not sent, slaves added directly")
				cm:faction_add_pooled_resource(FACTION_KEY, "def_slaves", "raiding", slaves)
			end
			cm:change_corruption_in_province_by(region:province_name(), "wh3_main_corruption_slaanesh", corruption, "events")
			log("Offer to the Dark Prince at " .. region:name() .. " (level " .. level .. (major and ", major" or ", minor")
				.. "): +" .. slaves .. " slaves, +" .. corruption .. " Slaanesh corruption in " .. region:province_name())
		end)
		if not ok then
			log("ERROR in Offer to the Dark Prince: " .. tostring(err))
		end
	end, true)

core:add_listener("druchii_cult_will_sight_moved", "CharacterFinishedMoving",
	function(context)
		local character = character_from(context)   -- nil on turn 1 (see section 17)
		if not character then
			return false
		end
		local ok, ours = pcall(function()
			return character:faction():name() == FACTION_KEY and character:has_military_force()
		end)
		return ok and ours
	end,
	function(context)
		local character = character_from(context)
		if character then
			pcall(update_will_sight, character)
		end
	end, true)

---------------------------------------------------------------------------
-- 20. Ghrond's sight (2026-11-29, author)
---------------------------------------------------------------------------
-- While the Cult holds Ghrond, the settlement sees +200% further: a region bundle (DB:
-- druchii_cult_ghrond_sight, CA's "Campaign line of sight: +n% for settlements" effect). The
-- landmark itself (Tower of Prophecy / Dark Convent of Sorcery) stays vanilla; the Cult only gets
-- Dark, Shadow and Slaanesh Sorceresses from it because the other lores aren't permitted for the
-- Cult (DB section 16). Removed again when anyone else takes Ghrond. Region reads only.
local GHROND = "wh3_main_combi_region_ghrond"
local GHROND_SIGHT_BUNDLE = "druchii_cult_ghrond_sight"

function update_ghrond_sight()
	local region = cm:get_region(GHROND)
	if not region or region:is_null_interface() then
		return
	end
	local owner = region:owning_faction()
	local ours = not owner:is_null_interface() and owner:name() == FACTION_KEY
	local has = region:has_effect_bundle(GHROND_SIGHT_BUNDLE)
	if ours and not has then
		cm:apply_effect_bundle_to_region(GHROND_SIGHT_BUNDLE, GHROND, 0)
		log("Ghrond held by the Cult: sight bundle applied")
	elseif has and not ours then
		cm:remove_effect_bundle_from_region(GHROND_SIGHT_BUNDLE, GHROND)
		log("Ghrond no longer the Cult's: sight bundle removed")
	end
end

core:add_listener("druchii_cult_ghrond_sight_region", "RegionFactionChangeEvent",
	function(context) return context:region():name() == GHROND end,
	function()
		cm:callback(function()
			local ok, err = pcall(update_ghrond_sight)
			if not ok then
				log("ERROR (Ghrond sight): " .. tostring(err))
			end
		end, 0.2)
	end, true)
core:add_listener("druchii_cult_ghrond_sight_turn", "FactionTurnStart",
	function(context) return context:faction():name() == FACTION_KEY end,
	function()
		step("Ghrond sight turn check")
		pcall(update_ghrond_sight)
		step("Ghrond sight turn check: done")
	end, true)

---------------------------------------------------------------------------
-- The Cult's short-victory follower (2026-12-11, build_cult.py section 44): CA's victory reward, the Black Ark
-- Privateer, is swapped for the Cult's copy (same effects, Cult name and quote: Purveyor of Excess) when a Cult
-- (or Cult rebel) character gains it. Reverse: delete this listener and section 44.
---------------------------------------------------------------------------
local PRIVATEER = "wh3_dlc29_anc_follower_def_ruthless_captor"
local PURVEYOR = "druchii_cult_anc_follower_purveyor_of_excess"
core:add_listener("druchii_cult_purveyor_swap", "CharacterAncillaryGained",
	function(context)
		if context:ancillary() ~= PRIVATEER then
			return false
		end
		local ok, result = pcall(function()
			local name = context:character():faction():name()
			return name == FACTION_KEY or name == FACTION_KEY .. "_separatists"
		end)
		return ok and result
	end,
	function(context)
		local cqi = context:character():command_queue_index()
		cm:callback(function()
			local character = cm:get_character_by_cqi(cqi)
			if not character or character:is_null_interface() or not character:has_ancillary(PRIVATEER) then
				return
			end
			cm:force_remove_ancillary(character, PRIVATEER, false, true)
			cm:force_add_ancillary(character, PURVEYOR, true, true)
			log("Black Ark Privateer -> Purveyor of Excess for " .. character:character_subtype_key())
		end, 0.2)
	end, true)

-- 2026-12-11 (author: the short-victory rewards screen still said Black Ark Privateer): CA builds the victory config
-- (_victory_objectives_ie.config, victory_objectives_config.lua) on WorldCreated, issues the victory missions in a
-- first-tick callback (new game: that sets the rewards screen) and reads the same table again for the reward itself
-- at victory (the Victory Achieved incident). So the Cult's short-victory ancillary is pointed at the Purveyor before
-- the first tick, on every load: new campaigns show it on the rewards screen, any campaign gets it at victory; the
-- swap listener above stays as the backstop (campaigns started before this keep the old text on the screen).
cm:add_pre_first_tick_callback(function()
	local ok, err = pcall(function()
		local config = _victory_objectives_ie and _victory_objectives_ie.config
		local short = config and config.factions and config.factions[FACTION_KEY] and config.factions[FACTION_KEY].short
		local payloads = short and short.payloads
		if payloads and payloads.ancillary == PRIVATEER then
			payloads.ancillary = PURVEYOR
			log("victory config: Cult short-victory follower -> Purveyor of Excess")
		else
			log("victory config: Cult short-victory follower not changed (" .. tostring(payloads and payloads.ancillary) .. ")")
		end
	end)
	if not ok then
		log("ERROR in the victory config change: " .. tostring(err))
	end
end)

---------------------------------------------------------------------------
-- 17. The Cult's victory conditions (author 2026-12-16)
---------------------------------------------------------------------------
-- Short victory, every campaign: CA's objectives ask for CA's Daemonettes (rank 6) and CA's Sorceresses (rank 10;
-- long: rank 20). The Cult recruits its own Daemonette copy and its own Slaanesh Sorceresses, so extra listeners count
-- those on the same objectives (CA's helper keeps one counted-agents list per objective: nobody counts twice).
-- Long victory, new campaigns only (missions are issued on a new game's first tick): the Shrine of Widowmaker
-- landmark -> the Dark Library of Hoeth (the Dark Elf tier 4 landmark at the White Tower of Hoeth; its tier 5 upgrade
-- counts too), the Sword of Khaine -> own Itza with 100 Slaanesh corruption there, and (author 2026-12-16) control of
-- Nagarythe -> control of Gaean Vale (CA's own region objective, checked by the game). CA's two Khaine listeners are
-- removed in those campaigns; older campaigns keep CA's long objectives as they were issued.
local VICTORY = {
	long_v2 = "druchii_cult_victory_long_v2",            -- saved: this campaign was issued the Cult's long objectives
	short_mission = "wh_main_short_victory",
	long_mission = "wh_main_long_victory",
	daemonettes = { "druchii_cult_sla_inf_daemonette_0" },
	sorceresses = { "druchii_cult_sorceress_slaanesh" },
	hoeth_key = "druchii_cult_victory_hoeth_long",
	hoeth_region = "wh3_main_combi_region_white_tower_of_hoeth",
	hoeth_buildings = { wh2_main_special_tower_of_hoeth_1_def = true, wh2_main_special_tower_of_hoeth_2_def = true },
	itza_key = "druchii_cult_victory_itza_long",
	itza_region = "wh3_main_combi_region_itza",
	corruption = "wh3_main_corruption_slaanesh",
	corruption_needed = 100,
	ca_landmark_key = "wh3_dlc29_def_morathi_construct_landmark_long",
	ca_province = "wh3_main_combi_province_nagarythe",
	gaean_vale_region = "wh3_main_combi_region_gaean_vale",
	gaean_vale_key = "druchii_cult_victory_gaean_vale_long",
	ca_sword_key = "wh3_dlc29_def_morathi_acquire_sword_of_khaine_long",
	ca_listeners = { "IEVictoryConditionDefMorathiBuildLandmarkLong", "IEVictoryConditionDefMorathiGainSwordOfKhaineLong" },
}

-- 2026-12-16: the first version (table.concat + string.find over the conditions, a new objectives table) crashed the
-- game natively in this function twice (Warhammer3.exe+0x2453d7f). This one only compares strings and edits CA's
-- objective tables in place, with a log line per step.
local function victory_long_objectives(long)
	local swapped = 0
	local wanted = {
		["script_key " .. VICTORY.ca_landmark_key] = VICTORY.hoeth_key,
		["script_key " .. VICTORY.ca_sword_key] = VICTORY.itza_key,
	}
	local objectives = long.objectives
	for i = 1, #objectives do
		local objective = objectives[i]
		local conditions = type(objective) == "table" and objective.conditions
		local first = type(conditions) == "table" and conditions[1]
		log("victory step: objective " .. i .. ": " .. tostring(objective and objective.type) .. " / " .. tostring(first))
		local new_key = type(first) == "string" and wanted[first]
		if first == "province " .. VICTORY.ca_province then
			-- 2026-12-16 (author): Nagarythe (the whole province) -> the settlement of Gaean Vale
			objective.type = "CONTROL_N_REGIONS_FROM"
			objective.conditions = { "region " .. VICTORY.gaean_vale_region, "total 1",
				"override_text mission_text_text_" .. VICTORY.gaean_vale_key }
			swapped = swapped + 1
			log("victory step: objective " .. i .. " -> " .. VICTORY.gaean_vale_region)
		elseif new_key then
			objective.conditions = { "script_key " .. new_key, "override_text mission_text_text_" .. new_key }
			swapped = swapped + 1
			log("victory step: objective " .. i .. " -> " .. new_key)
		end
	end
	return swapped
end

-- Done objectives stay done (as CA's landmark objectives).
local function victory_complete(script_key, region)
	if cm:get_saved_value("druchii_cult_victory_done_" .. script_key) then
		return
	end
	cm:set_saved_value("druchii_cult_victory_done_" .. script_key, true)
	cm:set_scripted_mission_entity_completion_states(VICTORY.long_mission, script_key, { { region, true } })
	cm:complete_scripted_mission_objective(FACTION_KEY, VICTORY.long_mission, script_key, true)
	log("victory: long objective " .. script_key .. " completed")
end

local function victory_check_long()
	if not cm:get_saved_value(VICTORY.long_v2) then
		return
	end
	local hoeth = cm:get_region(VICTORY.hoeth_region)
	if hoeth and not hoeth:is_null_interface() and not hoeth:is_abandoned() and hoeth:owning_faction():name() == FACTION_KEY then
		for building in pairs(VICTORY.hoeth_buildings) do
			if cm:region_has_building(hoeth, building) then
				victory_complete(VICTORY.hoeth_key, hoeth)
				break
			end
		end
	end
	local itza = cm:get_region(VICTORY.itza_region)
	if itza and not itza:is_null_interface() and not itza:is_abandoned() and itza:owning_faction():name() == FACTION_KEY
		and (cm:get_corruption_value_in_region(itza, VICTORY.corruption) or 0) >= VICTORY.corruption_needed then
		victory_complete(VICTORY.itza_key, itza)
	end
end

local function victory_add_listeners(faction_key)
	local helpers = victory_objectives_scripted_listeners
	helpers.add_listener_SCRIPTED_RANKUP_N_UNITS("DruchiiCultVictoryRankupUnitsShort", VICTORY.short_mission,
		"wh3_dlc29_def_morathi_rankup_units_short", faction_key, VICTORY.daemonettes, 6)
	helpers.add_listener_SCRIPTED_RANK_UP_AGENTS("DruchiiCultVictoryRankupAgentsShort", VICTORY.short_mission,
		"wh3_dlc29_def_morathi_rankup_heroes_short", faction_key, VICTORY.sorceresses, 10, 2)
	helpers.add_listener_SCRIPTED_RANK_UP_AGENTS("DruchiiCultVictoryRankupAgentsLong", VICTORY.long_mission,
		"wh3_dlc29_def_morathi_rankup_heroes_long", faction_key, VICTORY.sorceresses, 20, 4)
	if not cm:get_saved_value(VICTORY.long_v2) then
		return
	end
	for _, name in ipairs(VICTORY.ca_listeners) do
		core:remove_listener(name)
	end
	cm:set_scripted_mission_entity_completion_states(VICTORY.long_mission, VICTORY.hoeth_key,
		{ { cm:get_region(VICTORY.hoeth_region), cm:get_saved_value("druchii_cult_victory_done_" .. VICTORY.hoeth_key) == true } })
	cm:set_scripted_mission_entity_completion_states(VICTORY.long_mission, VICTORY.itza_key,
		{ { cm:get_region(VICTORY.itza_region), cm:get_saved_value("druchii_cult_victory_done_" .. VICTORY.itza_key) == true } })
	core:add_listener("DruchiiCultVictoryLongTurn", "FactionTurnStart",
		function(context) return context:faction():name() == faction_key end,
		function() pcall(victory_check_long) end, true)
	on_cult_building_completed("long victory", victory_check_long)   -- CRASH 14: outside the event (druchii_cult_core.lua)
	core:add_listener("DruchiiCultVictoryLongRegion", "RegionFactionChangeEvent",
		function(context)
			local name = context:region():name()
			return name == VICTORY.hoeth_region or name == VICTORY.itza_region
		end,
		function() cm:callback(function() pcall(victory_check_long) end, 0.2) end, true)
	log("victory: Cult long objectives (Dark Library of Hoeth, Itza) active")
end

cm:add_pre_first_tick_callback(function()
	log("victory step: long objectives callback entered")   -- step logs (2026-12-16 crash right after the Purveyor line)
	local ok, err = pcall(function()
		local config = _victory_objectives_ie and _victory_objectives_ie.config
		local own = config and config.factions and config.factions[FACTION_KEY]
		local new_game = cm:is_new_game()
		log("victory step: new game " .. tostring(new_game) .. ", long config " .. tostring(own and own.long ~= nil))
		if new_game and own and own.long and is_table(own.long.objectives) then
			local swapped = victory_long_objectives(own.long)
			if swapped >= 2 then
				cm:set_saved_value(VICTORY.long_v2, true)
			end
			log("victory config: Cult long objectives swapped: " .. swapped .. " of 3")
		end
		local listeners = _victory_objectives_ie and _victory_objectives_ie.listeners
		local original = listeners and listeners[FACTION_KEY]
		if original then
			log("victory step: CA's Cult victory listeners wrapped")
			listeners[FACTION_KEY] = function(faction_key)
				log("victory step: CA's Cult victory listeners called")
				original(faction_key)
				log("victory step: CA's listeners added, adding the Cult's")
				local ok2, err2 = pcall(victory_add_listeners, faction_key)
				if not ok2 then
					log("ERROR in the Cult's victory listeners: " .. tostring(err2))
				end
			end
		else
			log("victory: CA's Cult victory listeners not found, nothing added")
		end
	end)
	if not ok then
		log("ERROR in the Cult's victory change: " .. tostring(err))
	end
end)

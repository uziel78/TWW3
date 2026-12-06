-- Druchii_Magic-Items_MOD (campaign): the Banner of Nagarythe (author 2026-12-06).
-- The legendary Dark Elf magic standard goes into Naggarond's items (human or AI) the first time Naggarond holds
-- Tor Anlec, however it got there: captured, settled from ruins, or brought in by a confederation. A human player
-- gets a lore popup (incident). Once only (saved value).
--   - RegionFactionChangeEvent: Tor Anlec changed hands (capture, settling, confederation transfers).
--   - Start of each Naggarond turn: a backstop in case an ownership change came without that event.

local FACTION_KEY = "wh2_main_def_naggarond"
local ANLEC_REGION = "wh3_main_combi_region_tor_anlec"
local BANNER = "druchii_items_anc_magic_standard_banner_of_nagarythe"
local INCIDENT = "druchii_items_incident_banner_of_nagarythe"
local GIVEN_KEY = "druchii_items_banner_of_nagarythe_given"
local LOG_FILE = "druchii_items_log.txt"

local function log(msg)
	out("DRUCHII_ITEMS: " .. msg)
	local ok, file = pcall(io.open, LOG_FILE, "a")
	if ok and file then
		file:write("[turn " .. tostring(cm:model():turn_number()) .. "] " .. msg .. "\n")
		file:close()
	end
end

local function naggarond_holds_anlec()
	local region = cm:get_region(ANLEC_REGION)
	return region and not region:is_null_interface() and not region:is_abandoned()
		and region:owning_faction():name() == FACTION_KEY
end

local function give_banner(reason)
	if cm:get_saved_value(GIVEN_KEY) or not naggarond_holds_anlec() then
		return
	end
	local faction = cm:get_faction(FACTION_KEY)
	if not faction or faction:is_null_interface() or faction:is_dead() then
		return
	end
	cm:set_saved_value(GIVEN_KEY, true)
	-- Event suppressed: a human player gets the lore popup instead of CA's item message.
	cm:add_ancillary_to_faction(faction, BANNER, true)
	log("Banner of Nagarythe added to Naggarond's items (" .. reason .. ")")
	if faction:is_human() then
		local ok, err = pcall(cm.trigger_incident, cm, FACTION_KEY, INCIDENT, true)
		log(ok and ("popup " .. INCIDENT) or ("ERROR showing " .. INCIDENT .. ": " .. tostring(err)))
	end
end

core:add_listener("druchii_items_banner_anlec_changed", "RegionFactionChangeEvent",
	function(context)
		return not cm:get_saved_value(GIVEN_KEY) and context:region():name() == ANLEC_REGION
	end,
	function(context)
		-- A moment later, once the new owner is in place.
		cm:callback(function()
			local ok, err = pcall(give_banner, "Tor Anlec changed hands")
			if not ok then
				log("ERROR giving the Banner of Nagarythe: " .. tostring(err))
			end
		end, 0.5)
	end, true)

core:add_listener("druchii_items_banner_turn_start", "FactionTurnStart",
	function(context)
		return context:faction():name() == FACTION_KEY and not cm:get_saved_value(GIVEN_KEY)
	end,
	function()
		local ok, err = pcall(give_banner, "held at turn start")
		if not ok then
			log("ERROR giving the Banner of Nagarythe: " .. tostring(err))
		end
	end, true)

cm:add_first_tick_callback_new(function()
	local ok, err = pcall(function()
		local region = cm:get_region(ANLEC_REGION)
		if region and not region:is_null_interface() then
			log("campaign start: " .. ANLEC_REGION .. " held by "
				.. (region:is_abandoned() and "nobody (ruin)" or region:owning_faction():name()))
		else
			log("campaign start: no region " .. ANLEC_REGION .. " in this campaign")
		end
	end)
	if not ok then
		log("ERROR at campaign start: " .. tostring(err))
	end
end)

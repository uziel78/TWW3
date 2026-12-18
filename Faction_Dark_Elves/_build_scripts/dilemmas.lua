-- Druchii_Dilemmas_MOD (campaign): CA's old Dark Elf court dilemmas, brought back (author 2026-12-16).
-- Source: _build_scripts/dilemmas.lua; build_dilemmas.py fills in the pool and writes it to the pack.
--
-- WH3 still has the data for the 24 WH2 Dark Elf "loyalty" dilemmas, but nothing triggers them. This mod adds copies
-- (keys druchii_dilemma_*, CA's choices and payloads as they were, loyalty included) and triggers them by script:
--   - HUMAN Dark Elf factions only (AI factions are left alone);
--   - the first on turn 10, then every 12 turns (10, 22, 34, ...: never on a Hanil-Khar turn (every 4th) or a
--     Decrees of the Witch King turn (7, 19, 31, ...)); the Cult of Pleasure (no Hanil-Khar, no Decrees): turn 12,
--     then every 6 turns (18, 24, 30, ...; author 2026-12-17);
--   - one dilemma at a time, picked at random from the faction's own pool, no repeats until the pool has run out;
--   - aimed at a random Lord leading an army who is not the faction leader (the Lord the text speaks of: he gets the
--     XP, traits, wounds and loyalty). With no such Lord, it waits for the next turn start.
-- Pools (build_dilemmas.py): some dilemmas are kept to, or kept from, some factions. The Cult of Pleasure (2026-12-17,
-- author) gets its own variant of every CA dilemma in its pool (keys ending _cult: no loyalty, aimed at a Supreme
-- Sorceress when it has one leading an army) and six Cult-only dilemmas, two of which grant units (GRANTS: to the
-- Sorceress's army, or another army with room).
-- Log: druchii_dilemmas_log.txt in the game folder.

local DEF_CULTURE = "wh2_main_def_dark_elves"
local CULT = "wh2_main_def_cult_of_pleasure"
local FIRST_TURN = 10
local INTERVAL = 12
local SCHEDULE = { [CULT] = { first = 12, interval = 6 } }   -- per faction: first turn and interval
local NEXT_SAVED = "druchii_dilemmas_next_"          -- .. faction key: the turn of the faction's next dilemma
local USED_SAVED = "druchii_dilemmas_used_"          -- .. faction key: comma list of pool keys already used
local INTERVAL_SAVED = "druchii_dilemmas_interval"   -- set only by the TEST script (shorter interval)
local LORD_SAVED = "druchii_dilemmas_lord_"          -- .. faction key: cqi of the Lord the last dilemma was aimed at
local ARMY_MAX = 20
--@POOL@
--@GRANTS@

-- 2026-12-18 (CRASH 16, also CRASH 12): the game's Lua breaks on string.find's fourth (plain) argument: it damages the
-- Lua state and the game crashes soon after (CA's own scripts never use it; their two such lines are commented out,
-- "uncomment if we move to a later version of lua"). Plain-text search with two arguments only, magic characters escaped.
local function contains(text, part)
	return string.find(text, (string.gsub(part, "[%^%$%(%)%%%.%[%]%*%+%-%?]", "%%%0"))) ~= nil
end

-- The file is written first and out() is called last, protected (2026-12-18, CRASH 16: the turn-2 handler stopped
-- before any line reached the file).
local function log(msg)
	local ok, file = pcall(io.open, "druchii_dilemmas_log.txt", "a")
	if ok and file then
		local turn_ok, turn = pcall(function() return cm:model():turn_number() end)
		file:write("[turn " .. tostring(turn_ok and turn or "?") .. "] " .. tostring(msg) .. "\n")
		file:close()
	end
	pcall(out, "Druchii_Dilemmas_MOD: " .. tostring(msg))
end

-- A dilemma aimed at another faction (targets, or cult_targets for a Cult variant: the first one alive) waits while
-- none of them is alive.
local function target_faction(entry, faction_key)
	local list = entry.targets
	if faction_key == CULT and entry.cult then
		list = entry.cult_targets
	end
	if not list then
		return nil
	end
	for _, key in ipairs(list) do
		local target = cm:get_faction(key)
		if target and not target:is_null_interface() and not target:is_dead() then
			return target
		end
	end
	return false
end

local function eligible(entry, faction_key)
	if target_faction(entry, faction_key) == false then
		return false
	end
	if entry.only then
		return entry.only[faction_key] == true
	end
	return not (entry.exclude and entry.exclude[faction_key])
end

-- A random Lord leading an army, not the faction leader and not wounded. For the Cult a Supreme Sorceress when it has
-- one (the Cult's texts speak of "one of your Sorceresses"), otherwise any such Lord.
local function pick_lord(faction)
	local lords, sorceresses = {}, {}
	local characters = faction:character_list()
	for i = 0, characters:num_items() - 1 do
		local character = characters:item_at(i)
		if cm:char_is_general_with_army(character) and not character:is_faction_leader() and not character:is_wounded() then
			lords[#lords + 1] = character
			if contains(character:character_subtype_key(), "supreme_sorceress") then
				sorceresses[#sorceresses + 1] = character
			end
		end
	end
	if faction:name() == CULT and #sorceresses > 0 then
		lords = sorceresses
	end
	if #lords == 0 then
		return nil
	end
	return lords[cm:random_number(#lords)]
end

-- Returns true when the faction is done for this interval (a dilemma was triggered, or it has none to get).
local function run(faction)
	local faction_key = faction:name()
	log(faction_key .. ": step run start")
	local used_list = cm:get_saved_value(USED_SAVED .. faction_key) or ""
	local used = {}
	for key in string.gmatch(used_list, "[^,]+") do
		used[key] = true
	end
	local options = {}
	for _, entry in ipairs(POOL) do
		if eligible(entry, faction_key) and not used[entry.key] then
			options[#options + 1] = entry
		end
	end
	if #options == 0 then
		used_list = ""
		for _, entry in ipairs(POOL) do
			if eligible(entry, faction_key) then
				options[#options + 1] = entry
			end
		end
		log(faction_key .. ": pool used up, starting over")
	end
	if #options == 0 then
		log(faction_key .. ": no dilemmas in its pool")
		return true
	end
	log(faction_key .. ": step " .. #options .. " options, picking a Lord")
	local lord = pick_lord(faction)
	log(faction_key .. ": step Lord " .. tostring(lord and lord:command_queue_index()))
	if not lord then
		log(faction_key .. ": no Lord with an army other than the faction leader, trying again next turn")
		return false
	end
	local entry = options[cm:random_number(#options)]
	local key = (faction_key == CULT and entry.cult) or entry.key
	local target = target_faction(entry, faction_key)
	local target_cqi = target and target:command_queue_index() or 0
	log(faction_key .. ": step picked " .. tostring(key) .. ", target cqi " .. tostring(target_cqi))
	-- Logged before the call (2026-12-18): a crash inside it must still name the dilemma (Cult turn-2 crash with TEST).
	log(faction_key .. ": triggering " .. key .. " (Lord cqi " .. tostring(lord:command_queue_index()) .. ", "
		.. lord:character_subtype_key() .. ", target faction cqi " .. tostring(target_cqi) .. ")")
	cm:trigger_dilemma_with_targets(faction:command_queue_index(), key, target_cqi, 0, lord:command_queue_index(), 0, 0, 0)
	cm:set_saved_value(USED_SAVED .. faction_key, used_list == "" and entry.key or (used_list .. "," .. entry.key))
	cm:set_saved_value(LORD_SAVED .. faction_key, lord:command_queue_index())
	log(faction_key .. ": " .. key .. " (Lord cqi " .. tostring(lord:command_queue_index()) .. ")")
	return true
end

core:add_listener("druchii_dilemmas_turn", "FactionTurnStart",
	function(context)
		local faction = context:faction()
		if not faction:is_human() or faction:culture() ~= DEF_CULTURE then
			return false
		end
		local schedule = SCHEDULE[faction:name()]
		local next_turn = cm:get_saved_value(NEXT_SAVED .. faction:name()) or (schedule and schedule.first) or FIRST_TURN
		return cm:model():turn_number() >= next_turn
	end,
	function(context)
		local faction = context:faction()
		local turn = cm:model():turn_number()
		log(faction:name() .. ": step handler start")
		local ok, done = xpcall(function() return run(faction) end, function(err)
			return tostring(err) .. "\n" .. debug.traceback("", 2)
		end)
		if not ok then
			log("ERROR for " .. faction:name() .. ": " .. tostring(done))
			done = true
		end
		if done then
			local schedule = SCHEDULE[faction:name()]
			local interval = cm:get_saved_value(INTERVAL_SAVED) or (schedule and schedule.interval) or INTERVAL
			cm:set_saved_value(NEXT_SAVED .. faction:name(), turn + interval)
		end
	end, true)

-- Units granted by a choice (GRANTS): to the army of the Lord the dilemma was aimed at, or, when that army is gone or
-- full, to the faction leader's army, then to any other army with room. Units nobody has room for are lost (logged).
local function army_with_room(faction, lord_cqi)
	local function room(character)
		return character and not character:is_null_interface() and cm:char_is_general_with_army(character)
			and character:military_force():unit_list():num_items() < ARMY_MAX
	end
	if lord_cqi then
		local lord = cm:get_character_by_cqi(lord_cqi)
		if lord and lord:faction():name() == faction:name() and room(lord) then
			return lord
		end
	end
	if faction:has_faction_leader() and room(faction:faction_leader()) then
		return faction:faction_leader()
	end
	local characters = faction:character_list()
	for i = 0, characters:num_items() - 1 do
		if room(characters:item_at(i)) then
			return characters:item_at(i)
		end
	end
	return nil
end

core:add_listener("druchii_dilemmas_grants", "DilemmaChoiceMadeEvent",
	function(context)
		return GRANTS[context:dilemma()] ~= nil
	end,
	function(context)
		local ok, err = pcall(function()
			local units = GRANTS[context:dilemma()][context:choice()]
			if not units then
				return
			end
			local faction = context:faction()
			local lord_cqi = cm:get_saved_value(LORD_SAVED .. faction:name())
			for _, unit in ipairs(units) do
				local character = army_with_room(faction, lord_cqi)
				if character then
					cm:grant_unit_to_character(cm:char_lookup_str(character), unit)
					log(faction:name() .. ": " .. context:dilemma() .. " granted " .. unit .. " to cqi "
						.. tostring(character:command_queue_index()))
				else
					log(faction:name() .. ": " .. context:dilemma() .. ": no army with room for " .. unit)
				end
			end
		end)
		if not ok then
			log("ERROR granting units for " .. tostring(context:dilemma()) .. ": " .. tostring(err))
		end
	end, true)

-- Druchii_Dilemmas_MOD (campaign): CA's old Dark Elf court dilemmas, brought back (author 2026-12-16).
-- Source: _build_scripts/dilemmas.lua; build_dilemmas.py fills in the pool and writes it to the pack.
--
-- WH3 still has the data for the 24 WH2 Dark Elf "loyalty" dilemmas, but nothing triggers them. This mod adds copies
-- (keys druchii_dilemma_*, CA's choices and payloads as they were, loyalty included) and triggers them by script:
--   - HUMAN Dark Elf factions only (AI factions are left alone);
--   - the first on turn 10, then every 12 turns (10, 22, 34, ...: never on a Hanil-Khar turn (every 4th) or a
--     Decrees of the Witch King turn (7, 19, 31, ...));
--   - one dilemma at a time, picked at random from the faction's own pool, no repeats until the pool has run out;
--   - aimed at a random Lord leading an army who is not the faction leader (the Lord the text speaks of: he gets the
--     XP, traits, wounds and loyalty). With no such Lord, it waits for the next turn start.
-- Pools (build_dilemmas.py): some dilemmas are kept to, or kept from, some factions; the Cult of Pleasure gets its own
-- text for a few (keys ending _cult).
-- Log: druchii_dilemmas_log.txt in the game folder.

local DEF_CULTURE = "wh2_main_def_dark_elves"
local CULT = "wh2_main_def_cult_of_pleasure"
local FIRST_TURN = 10
local INTERVAL = 12
local NEXT_SAVED = "druchii_dilemmas_next_"          -- .. faction key: the turn of the faction's next dilemma
local USED_SAVED = "druchii_dilemmas_used_"          -- .. faction key: comma list of pool keys already used
local INTERVAL_SAVED = "druchii_dilemmas_interval"   -- set only by the TEST script (shorter interval)
--@POOL@

local function log(msg)
	out("Druchii_Dilemmas_MOD: " .. msg)
	local ok, file = pcall(io.open, "druchii_dilemmas_log.txt", "a")
	if ok and file then
		file:write("[turn " .. tostring(cm:model():turn_number()) .. "] " .. msg .. "\n")
		file:close()
	end
end

local function eligible(entry, faction_key)
	if entry.only then
		return entry.only[faction_key] == true
	end
	return not (entry.exclude and entry.exclude[faction_key])
end

-- A random Lord leading an army, not the faction leader and not wounded.
local function pick_lord(faction)
	local lords = {}
	local characters = faction:character_list()
	for i = 0, characters:num_items() - 1 do
		local character = characters:item_at(i)
		if cm:char_is_general_with_army(character) and not character:is_faction_leader() and not character:is_wounded() then
			lords[#lords + 1] = character
		end
	end
	if #lords == 0 then
		return nil
	end
	return lords[cm:random_number(#lords)]
end

-- Returns true when the faction is done for this interval (a dilemma was triggered, or it has none to get).
local function run(faction)
	local faction_key = faction:name()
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
	local lord = pick_lord(faction)
	if not lord then
		log(faction_key .. ": no Lord with an army other than the faction leader, trying again next turn")
		return false
	end
	local entry = options[cm:random_number(#options)]
	local key = (faction_key == CULT and entry.cult) or entry.key
	cm:trigger_dilemma_with_targets(faction:command_queue_index(), key, 0, 0, lord:command_queue_index(), 0, 0, 0)
	cm:set_saved_value(USED_SAVED .. faction_key, used_list == "" and entry.key or (used_list .. "," .. entry.key))
	log(faction_key .. ": " .. key .. " (Lord cqi " .. tostring(lord:command_queue_index()) .. ")")
	return true
end

core:add_listener("druchii_dilemmas_turn", "FactionTurnStart",
	function(context)
		local faction = context:faction()
		if not faction:is_human() or faction:culture() ~= DEF_CULTURE then
			return false
		end
		local next_turn = cm:get_saved_value(NEXT_SAVED .. faction:name()) or FIRST_TURN
		return cm:model():turn_number() >= next_turn
	end,
	function(context)
		local faction = context:faction()
		local turn = cm:model():turn_number()
		local ok, done = pcall(run, faction)
		if not ok then
			log("ERROR for " .. faction:name() .. ": " .. tostring(done))
			done = true
		end
		if done then
			local interval = cm:get_saved_value(INTERVAL_SAVED) or INTERVAL
			cm:set_saved_value(NEXT_SAVED .. faction:name(), turn + interval)
		end
	end, true)

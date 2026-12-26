-- Chaos_Sigvald_MOD (2026-12-26): Sigvald the Magnificent himself. Data: _build_scripts/build_chaos_sigvald.py.
--
-- The lord effects are data only (his own innate skill). On the first tick of every load this script logs which innate
-- skill Sigvald carries, so they can be checked in chaos_sigvald_log.txt in the game folder. It changes nothing.
-- Faction changes (starting army, faction effects) belong in Chaos_Decadent-Host_MOD.

local FACTION_KEY = "wh3_dlc20_chs_sigvald"
local SIGVALD_SUBTYPE = "wh_dlc01_chs_prince_sigvald"
local INNATE_SKILL = "chaos_sigvald_skill_innate_supreme_vanity"                          -- the mod's copy
local VANILLA_INNATE = "wh_main_skill_innate_chs_prince_sigvald_the_magnificent"            -- a save from before the mod
local LORD_BUNDLE = "wh_main_lord_trait_chs_prince_sigvald_the_magnificent"

-- Set to false for a Workshop release.
local DEBUG_LOG = true
local LOG_FILE = "chaos_sigvald_log.txt"

local function log(msg)
	if DEBUG_LOG then
		local ok, file = pcall(io.open, LOG_FILE, "a")
		if ok and file then
			local turn_ok, turn = pcall(function() return cm:model():turn_number() end)
			file:write("[turn " .. tostring(turn_ok and turn or "?") .. "] " .. tostring(msg) .. "\n")
			file:close()
		end
	end
	pcall(out, "CHAOS-SIGVALD_MOD: " .. tostring(msg))
end

local function report()
	local faction = cm:get_faction(FACTION_KEY)
	if not faction or faction:is_null_interface() or faction:is_dead() then
		log("faction " .. FACTION_KEY .. " not in this campaign")
		return
	end
	log("faction bundle " .. LORD_BUNDLE .. ": " .. tostring(faction:has_effect_bundle(LORD_BUNDLE)))

	-- By subtype, not faction leader, so it stays right if he is wounded or serves another faction leader.
	local characters = faction:character_list()
	for i = 0, characters:num_items() - 1 do
		local character = characters:item_at(i)
		if character:character_subtype(SIGVALD_SUBTYPE) then
			log("Sigvald: rank " .. tostring(character:rank()) .. ", mod's innate skill "
				.. tostring(character:has_skill(INNATE_SKILL)) .. ", CA's innate skill "
				.. tostring(character:has_skill(VANILLA_INNATE)))
			return
		end
	end
	log("Sigvald not found in " .. FACTION_KEY)
end

cm:add_first_tick_callback(function()
	local ok, err = pcall(report)
	if not ok then
		log("ERROR in the start report: " .. tostring(err))
	end
end)

-- Druchii_Hanil-Khar_MOD (campaign): the Hanil-Khar, the Dark Elves' oath-taking and tribute (author 2026-11-29).
-- Source: _build_scripts/hanil_khar.lua; build_hanil_khar.py fills in the follower list and writes it to the pack.
--
-- Every 4th turn from turn 4, at the start of a HUMAN Dark Elf faction's turn (AI factions are left alone; never the Cult
-- of Pleasure, author 2026-12-16: no tribute for it, and its Black Arks pay Malekith nothing):
--   - if it has vassals (any race): each vassal renews its oaths and brings tribute: slaves and one magic item or
--     follower, both growing on a logarithmic scale with the vassal's settlements (1 / 2-3 / 4-7 / 8+):
--       slaves 10 / 20 / 30 / 40 (5 with no settlement), item common (or a Dark Elf follower) / uncommon / rare /
--       rare + a common one. Items come from CA's own random-item picker (get_random_ancillary_key_for_faction:
--       only items this faction can have). A "Hanil-Khar" event tells of it; items show as gained items, slaves as
--       their own "Hanil-Khar tribute" line.
--   - lethal consequences: one vassal per Hanil-Khar may (15%) bring a paltry tribute instead: a dilemma to make an
--     example of its envoy (slaves from his retinue and a few turns of fearful obedience at home) or to accept the
--     offering (a common item).
--   - Malekith only (Naggarond): every Black Ark Fleetmaster of a Dark Elf faction he is not at war with (his own
--     included) brings 5-10 slaves (into his Tribute to the Witch King when Druchii_Naggarond_MOD is on), 50-100
--     gold and a 10% chance of a minor item or follower, with its own event.
--     Plus (author 2026-12-14) 10% of the gold those Black Arks plundered since the last Hanil-Khar: gold from sacking
--     settlements (CA's sack event reports it) and from battles they won (no event reports battle gold, so the
--     faction's treasury is read before and after the battle). Raiding-stance gold can't be read by a script and isn't
--     counted. Collected at the moment of plunder (only while the faction is not at war with Naggarond), paid with the
--     next Black Ark tribute.
-- Nothing is taken from anyone: all of it is created. Log: druchii_hanil_khar_log.txt in the game folder.

local DEF_SUBCULTURE = "wh2_main_sc_def_dark_elves"
local NAGGAROND = "wh2_main_def_naggarond"
local CULT = "wh2_main_def_cult_of_pleasure"   -- (author 2026-12-16) the Cult has no Hanil-Khar: no tribute, no Black Ark share
local INCIDENT = "druchii_hanil_khar"
local FLEET_INCIDENT = "druchii_hanil_khar_fleets"
local DILEMMA = "druchii_hanil_khar_paltry_tribute"
local FACTOR = "druchii_hanil_khar_tribute"
local WITCH_KING_FACTOR = "naggarond_slave_tribute"      -- Druchii_Naggarond_MOD's tribute line
local PALTRY_CHANCE = 15
local FLEET_ITEM_CHANCE = 10
local FLEETMASTERS = { wh2_main_def_black_ark = true, wh2_main_def_black_ark_blessed_dread = true }
local PALTRY_SAVED = "druchii_hanil_khar_paltry_pending"
local PLUNDER_SHARE = 0.10
local PLUNDER_SAVED = "druchii_hanil_khar_fleet_plunder"   -- Malekith's share collected so far (gold)
local FOLLOWERS = {   -- the Dark Elf followers (CA's Dark Elf item set), generated
	"wh2_main_anc_follower_def_apprentice_assassin",
	"wh2_main_anc_follower_def_beastmaster",
	"wh2_main_anc_follower_def_bodyguard",
	"wh2_main_anc_follower_def_cultist",
	"wh2_main_anc_follower_def_daemon_whisperer",
	"wh2_main_anc_follower_def_diplomat",
	"wh2_main_anc_follower_def_diplomat_slaanesh",
	"wh2_main_anc_follower_def_fanatic",
	"wh2_main_anc_follower_def_fimir_balefiend",
	"wh2_main_anc_follower_def_gravedigger",
	"wh2_main_anc_follower_def_harem_attendant",
	"wh2_main_anc_follower_def_harem_keeper",
	"wh2_main_anc_follower_def_merchant",
	"wh2_main_anc_follower_def_musician_choirmaster",
	"wh2_main_anc_follower_def_musician_drum",
	"wh2_main_anc_follower_def_musician_flute",
	"wh2_main_anc_follower_def_organ_merchant",
	"wh2_main_anc_follower_def_overseer",
	"wh2_main_anc_follower_def_propagandist",
	"wh2_main_anc_follower_def_servant",
	"wh2_main_anc_follower_def_slave",
	"wh2_main_anc_follower_def_slave_trader",
	"wh3_dlc29_anc_follower_def_ruthless_captor",
}

local function log(msg)
	out("Druchii_Hanil-Khar_MOD: " .. msg)
	local ok, file = pcall(io.open, "druchii_hanil_khar_log.txt", "a")
	if ok and file then
		file:write("[turn " .. tostring(cm:model():turn_number()) .. "] " .. msg .. "\n")
		file:close()
	end
end

-- 0 for 0-1 settlements, 1 for 2-3, 2 for 4-7, 3 for 8+.
local function tier_of(settlements)
	local tier = 0
	while settlements >= 2 and tier < 3 do
		settlements = math.floor(settlements / 2)
		tier = tier + 1
	end
	return tier
end

-- One ancillary into the faction's items: a random item of this rarity (CA's picker), or a Dark Elf follower.
local function give_ancillary(faction, rarity, follower)
	local key = nil
	if follower then
		key = FOLLOWERS[cm:random_number(#FOLLOWERS)]
	else
		local ok, picked = pcall(get_random_ancillary_key_for_faction, faction:name(), nil, rarity)
		if ok and type(picked) == "string" then
			key = picked
		end
	end
	if not key then
		log("no " .. rarity .. (follower and " follower" or " item") .. " found for " .. faction:name())
		return nil
	end
	cm:add_ancillary_to_faction(faction, key, false)
	return key
end

local function add_slaves(faction_key, amount, factor)
	local ok, err = pcall(function() cm:faction_add_pooled_resource(faction_key, "def_slaves", factor, amount) end)
	if not ok and factor ~= FACTOR then
		log("factor " .. factor .. " not usable (" .. tostring(err) .. "), using " .. FACTOR)
		ok, err = pcall(function() cm:faction_add_pooled_resource(faction_key, "def_slaves", FACTOR, amount) end)
	end
	if not ok then
		log("ERROR adding slaves: " .. tostring(err))
	end
end

local function vassal_tribute(faction)
	local vassals = faction:vassals()
	if vassals:num_items() == 0 then
		return
	end
	local slaves, items, paltry = 0, {}, nil
	for i = 0, vassals:num_items() - 1 do
		local vassal = vassals:item_at(i)
		if not vassal:is_null_interface() and not vassal:is_dead() then
			local settlements = vassal:region_list():num_items()
			local tier = tier_of(settlements)
			if not paltry and cm:random_number(100) <= PALTRY_CHANCE then
				paltry = vassal
				log(vassal:name() .. " (" .. settlements .. " settlements) brings a paltry tribute")
			else
				local gift = settlements == 0 and 5 or 10 * (tier + 1)
				slaves = slaves + gift
				local got = {}
				if tier == 0 then
					got[#got + 1] = give_ancillary(faction, "common", cm:random_number(100) <= 30)
				elseif tier == 1 then
					got[#got + 1] = give_ancillary(faction, "uncommon")
				else
					got[#got + 1] = give_ancillary(faction, "rare")
					if tier == 3 then
						got[#got + 1] = give_ancillary(faction, "common")
					end
				end
				log(vassal:name() .. " (" .. settlements .. " settlements, tier " .. tier .. "): " .. gift .. " slaves, "
					.. table.concat(got, ", "))
				for _, k in ipairs(got) do items[#items + 1] = k end
			end
		end
	end
	if slaves > 0 then
		add_slaves(faction:name(), slaves, FACTOR)
	end
	if slaves > 0 or #items > 0 then
		cm:trigger_incident(faction:name(), INCIDENT, true)
	end
	if paltry then
		cm:set_saved_value(PALTRY_SAVED, faction:name())
		cm:trigger_dilemma(faction:name(), DILEMMA)
	end
	log("Hanil-Khar for " .. faction:name() .. ": " .. vassals:num_items() .. " vassals, " .. slaves .. " slaves, "
		.. #items .. " items / followers")
end

-- Malekith's share of the Black Arks' plunder (author 2026-12-14): Fleetmasters of Dark Elf factions he is not at war
-- with (his own included), as the Black Ark tribute below.
local function paying_fleetmaster(character)
	if not character or character:is_null_interface() or not FLEETMASTERS[character:character_subtype_key()] then
		return false
	end
	local faction = character:faction()
	if faction:subculture() ~= DEF_SUBCULTURE or faction:name() == CULT then
		return false
	end
	local naggarond = cm:get_faction(NAGGAROND)
	if not naggarond or naggarond:is_null_interface() or naggarond:is_dead() then
		return false
	end
	return faction:name() == NAGGAROND or not naggarond:at_war_with(faction)
end

local function add_plunder(gold, source, label)
	local share = math.floor(gold * PLUNDER_SHARE + 0.5)
	if share < 1 then
		return
	end
	local total = (cm:get_saved_value(PLUNDER_SAVED) or 0) + share
	cm:set_saved_value(PLUNDER_SAVED, total)
	log("Black Ark plunder (" .. label .. "): " .. source .. " took " .. gold .. " gold -> +" .. share
		.. " for Malekith, " .. total .. " waiting")
end

core:add_listener("druchii_hanil_khar_plunder_sack", "CharacterSackedSettlement",
	function(context)
		return paying_fleetmaster(context:character())
	end,
	function(context)
		local ok, err = pcall(function()
			add_plunder(context:loot(), context:character():faction():name(), "sack")
		end)
		if not ok then
			log("ERROR in the plunder (sack): " .. tostring(err))
		end
	end, true)

-- Battle gold: each paying Fleetmaster's faction treasury before the battle, compared after it.
local plunder_battle = {}
local function plunder_note(character)
	if paying_fleetmaster(character) then
		local faction = character:faction()
		plunder_battle[faction:name()] = faction:treasury()
	end
end

core:add_listener("druchii_hanil_khar_plunder_battle_start", "PendingBattle", true,
	function(context)
		local ok, err = pcall(function()
			plunder_battle = {}
			local battle = context:pending_battle()
			if battle:has_attacker() then
				plunder_note(battle:attacker())
			end
			if battle:has_defender() then
				plunder_note(battle:defender())
			end
		end)
		if not ok then
			log("ERROR in the plunder (battle start): " .. tostring(err))
		end
	end, true)

core:add_listener("druchii_hanil_khar_plunder_battle_end", "BattleCompleted", true,
	function(context)
		local ok, err = pcall(function()
			for name, before in pairs(plunder_battle) do
				local faction = cm:get_faction(name)
				if faction and not faction:is_null_interface() then
					local gained = faction:treasury() - before
					log("Black Ark battle: " .. name .. " treasury " .. before .. " -> " .. faction:treasury())
					if gained > 0 then
						add_plunder(gained, name, "battle")
					end
				end
			end
			plunder_battle = {}
		end)
		if not ok then
			log("ERROR in the plunder (battle end): " .. tostring(err))
		end
	end, true)

-- Malekith: the Black Ark Fleetmasters of every Dark Elf faction he is not at war with (his own included).
local function fleet_tribute(naggarond)
	local count = 0
	local factions = cm:model():world():faction_list()
	for i = 0, factions:num_items() - 1 do
		local f = factions:item_at(i)
		if not f:is_dead() and f:subculture() == DEF_SUBCULTURE and f:name() ~= CULT
			and (f:name() == NAGGAROND or not naggarond:at_war_with(f)) then
			local characters = f:character_list()
			for j = 0, characters:num_items() - 1 do
				local c = characters:item_at(j)
				if FLEETMASTERS[c:character_subtype_key()] then
					count = count + 1
				end
			end
		end
	end
	local plunder = cm:get_saved_value(PLUNDER_SAVED) or 0
	if count == 0 and plunder < 1 then
		return
	end
	local slaves, gold, extra = 0, 0, 0
	for _ = 1, count do
		slaves = slaves + 4 + cm:random_number(6)          -- 5-10
		gold = gold + 40 + 10 * cm:random_number(6)        -- 50-100
		if cm:random_number(100) <= FLEET_ITEM_CHANCE then
			if give_ancillary(naggarond, "common", cm:random_number(100) <= 50) then
				extra = extra + 1
			end
		end
	end
	cm:set_saved_value(PLUNDER_SAVED, 0)          -- cleared first, so it can't be paid twice
	if slaves > 0 then
		add_slaves(NAGGAROND, slaves, WITCH_KING_FACTOR)
	end
	-- The gold rides in the event as its own "+N" payload (author 2026-12-14; CA pays the Changeling's sacks and the
	-- treasure maps this way): a one-off gold gift can't have a named line in the treasury tooltip, which only lists
	-- per-turn income, so the event is where the Witch King's tribute is shown. Old way if the builder fails.
	local paid = pcall(function()
		local incident_builder = cm:create_incident_builder(FLEET_INCIDENT)
		local payload_builder = cm:create_payload()
		payload_builder:text_display("dummy_druchii_hanil_khar_fleets")
		payload_builder:treasury_adjustment(gold + plunder)
		incident_builder:set_payload(payload_builder)
		cm:launch_custom_incident_from_builder(incident_builder, naggarond)
	end)
	if not paid then
		log("custom Black Ark event failed, gold paid directly")
		cm:treasury_mod(NAGGAROND, gold + plunder)
		cm:trigger_incident(NAGGAROND, FLEET_INCIDENT, true)
	end
	log("Black Ark Fleetmasters: " .. count .. " -> " .. slaves .. " slaves, " .. gold .. " gold + " .. plunder
		.. " gold share of plunder, " .. extra .. " items / followers")
end

core:add_listener("druchii_hanil_khar_turn", "FactionTurnStart",
	function(context)
		local turn = cm:model():turn_number()
		if turn < 4 or turn % 4 ~= 0 then
			return false
		end
		local faction = context:faction()
		return faction:is_human() and faction:subculture() == DEF_SUBCULTURE and faction:name() ~= CULT
	end,
	function(context)
		local faction = context:faction()
		local ok, err = pcall(vassal_tribute, faction)
		if not ok then
			log("ERROR in the vassal tribute: " .. tostring(err))
		end
		if faction:name() == NAGGAROND then
			ok, err = pcall(fleet_tribute, faction)
			if not ok then
				log("ERROR in the Black Ark tribute: " .. tostring(err))
			end
		end
	end, true)

-- Paltry tribute: choice 0 (FIRST) = make an example (the dilemma's payloads: slaves, fear bundle); 1 = accept the
-- offering: a common item.
core:add_listener("druchii_hanil_khar_paltry", "DilemmaChoiceMadeEvent",
	function(context) return context:dilemma() == DILEMMA end,
	function(context)
		local faction_key = cm:get_saved_value(PALTRY_SAVED)
		cm:set_saved_value(PALTRY_SAVED, false)
		if context:choice() == 1 and faction_key then
			local faction = cm:get_faction(faction_key)
			if faction and not faction:is_null_interface() then
				local ok, key = pcall(give_ancillary, faction, "common")
				log("paltry tribute accepted: " .. tostring(ok and key))
			end
		else
			log("paltry tribute: the envoy was made an example of")
		end
	end, true)

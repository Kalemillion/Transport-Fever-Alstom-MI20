-- MI20, Transport Fever 2 : script de jeu des girouettes (copié par export_tf2.py dans res/config/game_script/kalemillion_mi20_girouette.lua).
-- Écrit dans le nom de chaque rame MI20 : "<nom> | <ligne> | <terminus> | <prochain arrêt>" (même principe que la version TF3).
-- Les labels NAME des modèles (res/scripts/kalemillion_mi20/girouette.lua) en extraient les parties : un label par longueur de
-- l'indice de ligne, pour que la destination et le prochain arrêt se centrent dans l'espace réellement laissé par la ligne.
local MARK = "vehicle/train/mi20/"
local SEP = " | "
local MAXLEN = 4                -- indice de ligne : 4 caractères au plus (face avant ; les écrans latéraux en gardent 2)
local EVERY = 5                 -- un passage tous les EVERY appels de update()
local tick, errors = 0, 3
local trains = {}               -- rames MI20 renommées : id -> dernier nom envoyé
local known = {}                -- modelId -> est un modèle MI20

local function comp(e, t)
	local ok, c = pcall(api.engine.getComponent, e, t)
	return ok and c or nil
end
local function name(e)
	local n = e and e >= 0 and comp(e, api.type.ComponentType.NAME)
	return n and n.name or nil
end

-- caractères UTF-8 (un octet de tête et ses octets de suite)
local function chars(s, n)
	local out, k = {}, 0
	for c in s:gmatch("[^\128-\191][\128-\191]*") do
		k = k + 1
		if k > n then break end
		out[k] = c
	end
	return table.concat(out)
end

-- indice : texte entre parenthèses du nom de ligne (convention d'Enhanced Line Designators), sinon le premier mot
-- après RER, Ligne... (« RER B » -> « B »), sinon le premier mot ; coupé à MAXLEN caractères
local LEAD = { RER = true, LIGNE = true, LINE = true, TRAIN = true, TRANSILIEN = true, METRO = true, TRAM = true, TER = true }
local function badge(lineName)
	local p = lineName:match("%(([^()]+)%)")
	if p then p = p:gsub("[%s|]", "") if p ~= "" then return chars(p, MAXLEN) end end
	for w in lineName:gmatch("[^%s%-:,/()|]+") do
		if not LEAD[w:upper()] then return chars(w, MAXLEN) end
	end
	return ""
end

local function clean(s) return ((s or ""):gsub("|", "/")) end      -- le séparateur ne doit pas apparaître dans les parties

-- arrêts de la ligne (groupes de gares) ; at : indice (base 0) de l'arrêt où la rame se trouve ou vers lequel elle roule
local function stops(tv)
	local line = tv.line and tv.line >= 0 and comp(tv.line, api.type.ComponentType.LINE)
	local g = {}
	for i, s in ipairs(line and line.stops or {}) do g[i] = s.stationGroup end
	return g
end
local function atStation(tv) return tv.state == api.type.enum.TransportVehicleState.AT_TERMINAL end

-- terminus : premier arrêt de retournement (gare précédente = gare suivante) à partir de la rame ; ligne circulaire : prochain arrêt
local function terminus(tv, g)
	local n = #g
	local at = (tonumber(tv.stopIndex) or 0) % n
	local function turns(i) return g[(i - 1) % n + 1] == g[(i + 1) % n + 1] end
	local first = atStation(tv) and turns(at) and 1 or 0
	for k = first, first + n - 1 do
		if turns((at + k) % n) then return name(g[(at + k) % n + 1]) or "" end
	end
	return name(g[(at + (atStation(tv) and 1 or 0)) % n + 1]) or ""
end

-- prochain arrêt : en route, l'arrêt visé ; à quai, le suivant
local function nextStop(tv, g)
	local n = #g
	local at = (tonumber(tv.stopIndex) or 0) + (atStation(tv) and 1 or 0)
	return name(g[at % n + 1]) or ""
end

local function isMi20(tv)
	for _, v in ipairs(tv.transportVehicleConfig and tv.transportVehicleConfig.vehicles or {}) do
		local id = v.part and v.part.modelId
		if id and known[id] == nil then
			local ok, p = pcall(api.res.modelRep.getName, id)
			known[id] = ok and type(p) == "string" and p:find(MARK, 1, true) ~= nil
		end
		if id and known[id] then return true end
	end
	return false
end

local function setName(e, want)
	if trains[e] ~= want then
		trains[e] = want
		api.cmd.sendCommand(api.cmd.make.setName(e, want))
	end
end

local function step()
	local seen = {}
	local lines = api.engine.system.lineSystem.getLinesForPlayer(game.interface.getPlayer())
	for _, lineId in ipairs(lines or {}) do
		local lineName = name(lineId) or ""
		for _, e in ipairs(api.engine.system.transportVehicleSystem.getLineVehicles(lineId) or {}) do
			local tv = comp(e, api.type.ComponentType.TRANSPORT_VEHICLE)
			local now = name(e)
			if tv and now and (trains[e] or isMi20(tv)) then
				seen[e] = true
				local i = now:find(SEP, 1, true)
				local base = i and now:sub(1, i - 1) or now
				local g = stops(tv)
				local want = base
				if #g > 0 then
					want = base .. SEP .. clean(badge(lineName)) .. SEP .. clean(terminus(tv, g)) .. SEP .. clean(nextStop(tv, g))
				end
				if want ~= now then setName(e, want) else trains[e] = want end
			end
		end
	end
	-- rame retirée de sa ligne : on rend son nom d'origine
	for e in pairs(trains) do
		if not seen[e] then
			local now = name(e)
			local i = now and now:find(SEP, 1, true)
			if i then api.cmd.sendCommand(api.cmd.make.setName(e, now:sub(1, i - 1))) end
			trains[e] = nil
		end
	end
end

function data()
	return {
		update = function()
			tick = tick + 1
			if tick < EVERY then return end
			tick = 0
			local ok, err = pcall(step)
			if not ok and errors > 0 then errors = errors - 1; print("[MI20] girouettes : " .. tostring(err)) end
		end,
	}
end

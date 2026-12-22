-- MI20, Transport Fever 2 : script de jeu des girouettes (copié par export_tf2.py dans res/config/game_script/kalemillion_mi20_girouette.lua).
-- Le QUOI des girouettes : écrit dans le nom de chaque rame MI20 "<nom> | <ligne> | <terminus> | <prochain arrêt>" ; les labels
-- NAME des modèles (le OÙ, res/scripts/kalemillion_mi20/girouette.lua) en extraient les parties.
-- Si un mod tiers fournit le QUOI (girouette.RIVALS, ex. Enhanced Line Designators), le script rend leur nom d'origine aux rames
-- qu'il avait renommées puis se met en veille : les écrans gardent leur géométrie et affichent ce que ce mod fournit.
--
-- Coût et sûreté :
--  * le travail est découpé : LINES lignes par appel de update(), en tourniquet ; une rame qui n'est pas un MI20 n'est lue qu'une
--    fois (classement mis en cache), ensuite sa ligne ne coûte qu'un getLineVehicles par tour ;
--  * toute liste rendue par le moteur est copiée dans une table Lua avant le moindre autre appel au moteur : ne jamais parcourir
--    une liste du moteur en le rappelant entre deux éléments (la liste peut être libérée ou réallouée sous le parcours, et c'est
--    une erreur native qu'aucun pcall ne rattrape) ;
--  * une ligne dont la flotte change (achat, vente, remplacement, recoloration en série) n'est ni lue ni touchée tant qu'elle n'est
--    pas stable depuis QUIET appels ; les autres lignes continuent ;
--  * chaque entité est vérifiée (entityExists) juste avant d'être lue ou renommée ; au plus MAXCMD renommages par appel, et un
--    même renommage n'est pas renvoyé avant RESEND appels.
local G = require "kalemillion_mi20/girouette"

local SEP = G.SEP               -- le même séparateur que les labels
local MAXLEN = G.MAXN           -- indice de ligne : 4 caractères au plus (face avant ; les écrans latéraux en gardent 2)
local MARK = "vehicle/train/mi20/"
local LINES = 3                 -- lignes visitées par appel de update()
local SWEEP = 4                 -- rames suivies revérifiées par appel (rame sortie de sa ligne, supprimée)
local MAXCMD = 4                -- renommages au plus par appel
local RESEND = 50               -- appels avant de renvoyer un renommage resté sans effet
local QUIET = 60                -- appels sans changement de la flotte d'une ligne avant de la lire
local MINCYCLE = 20             -- appels au moins entre deux débuts de tour (peu de lignes : pas de relecture à chaque appel)
local NAMES_TTL = 600           -- les noms de gares sont relus au plus tard tous les NAMES_TTL appels
local RECLASS = 6000            -- le classement MI20 / autre est oublié tous les RECLASS appels (identifiants réutilisés)

-- lus au premier update() : le fichier est aussi chargé dans des états Lua où api n'existe pas
local CT, AT_TERMINAL
local rival                     -- nom du mod tiers actif, ou nil
local ready = false

local tick, errors = 0, 3
local asleep = false

local lineState = {}            -- lineId -> { sig, since, members = { [e] = true } }
local cls = {}                  -- vehicleId -> true (MI20) / false (autre)
local trains = {}               -- rames MI20 dont le nom porte nos parties : id -> lineId de la dernière visite
local leaving = {}              -- rame vue hors de sa ligne au balayage précédent (on attend un second constat)
local sent = {}                 -- id -> { nom envoyé, tick }
local names, namesAt = {}, 0    -- groupe de gares -> nom
local known = {}                -- modelId -> est un modèle MI20

local queue, qpos = {}, 1       -- lignes du joueur, copiées au début de chaque tour
local sweepList, spos = {}, 1
local budget = 0
local busy = false              -- un tour où quelque chose restait à faire (veille : on ne s'endort qu'après un tour calme)
local cycles, cycleAt = 0, -MINCYCLE

-- accès au moteur ------------------------------------------------------------------------------------------------------------

local function exists(e)
	if type(e) ~= "number" or e < 0 then return false end
	local ok, r = pcall(api.engine.entityExists, e)
	return ok and r == true
end
local function comp(e, t)
	if not exists(e) then return nil end
	local ok, c = pcall(api.engine.getComponent, e, t)
	return ok and c or nil
end
local function name(e)
	local n = comp(e, CT.NAME)
	return n and n.name or nil
end
-- copie d'une liste d'identifiants du moteur : aucun autre appel au moteur pendant le parcours
local function ids(v)
	local t = {}
	if v then for i, x in ipairs(v) do t[i] = x end end
	return t
end
local function rename(e, want)
	local s = sent[e]
	if s and s[1] == want and tick - s[2] < RESEND then return true end      -- déjà envoyé, pas encore appliqué
	if budget <= 0 then busy = true; return false end
	if not exists(e) then return false end
	budget = budget - 1
	sent[e] = { want, tick }
	api.cmd.sendCommand(api.cmd.make.setName(e, want))
	return true
end
local function stationName(g)
	local n = names[g]
	if n == nil then n = name(g) or ""; names[g] = n end
	return n
end

-- texte ------------------------------------------------------------------------------------------------------------------------

-- l'indice s'il tient en MAXLEN caractères UTF-8 (un octet de tête et ses octets de suite), sinon rien : jamais coupé
local function fit(s)
	local k = 0
	for _ in s:gmatch("[^\128-\191][\128-\191]*") do
		k = k + 1
		if k > MAXLEN then return "" end
	end
	return s
end

-- indice : texte entre parenthèses du nom de ligne (convention d'Enhanced Line Designators), sinon le premier mot
-- après RER, Ligne... (« RER B » -> « B »), sinon le premier mot ; vide s'il dépasse MAXLEN caractères (les écrans de porte,
-- 2 cases, ignorent de même un indice de 3 ou 4 caractères)
local LEAD = { RER = true, LIGNE = true, LINE = true, TRAIN = true, TRANSILIEN = true, METRO = true, TRAM = true, TER = true }
local function badge(lineName)
	local p = lineName:match("%(([^()]+)%)")
	if p then p = p:gsub("[%s|]", "") if p ~= "" then return fit(p) end end
	for w in lineName:gmatch("[^%s%-:,/()|]+") do
		if not LEAD[w:upper()] then return fit(w) end
	end
	return ""
end

local function clean(s) return ((s or ""):gsub("|", "/")) end      -- le séparateur ne doit pas apparaître dans les parties
local function baseName(now)
	local i = now:find(SEP, 1, true)
	return i and now:sub(1, i - 1) or now
end

-- terminus : premier arrêt de retournement (gare précédente = gare suivante) à partir de la rame ; ligne circulaire : prochain arrêt
local function terminus(at, stopped, g)
	local n = #g
	local function turns(i) return g[(i - 1) % n + 1] == g[(i + 1) % n + 1] end
	local first = stopped and turns(at) and 1 or 0
	for k = first, first + n - 1 do
		if turns((at + k) % n) then return stationName(g[(at + k) % n + 1]) end
	end
	return stationName(g[(at + (stopped and 1 or 0)) % n + 1])
end
-- prochain arrêt : en route, l'arrêt visé ; à quai, le suivant
local function nextStop(at, stopped, g)
	return stationName(g[(at + (stopped and 1 or 0)) % #g + 1])
end

-- rames -----------------------------------------------------------------------------------------------------------------------

-- MI20 ou non, d'après les modèles de la rame (copiés avant d'interroger le dépôt de modèles)
local function classify(tv)
	local models, n = {}, 0
	local cfg = tv.transportVehicleConfig
	if cfg and cfg.vehicles then
		for _, v in ipairs(cfg.vehicles) do
			local id = v.part and v.part.modelId
			if id then n = n + 1; models[n] = id end
		end
	end
	for i = 1, n do
		local id = models[i]
		if known[id] == nil then
			local ok, p = pcall(api.res.modelRep.getName, id)
			known[id] = ok and type(p) == "string" and p:find(MARK, 1, true) ~= nil
		end
		if known[id] then return true end
	end
	return false
end

local function visitLine(lineId)
	if not exists(lineId) then lineState[lineId] = nil; return end
	local vs = ids(api.engine.system.transportVehicleSystem.getLineVehicles(lineId))
	-- empreinte de la flotte de la ligne (nombre, somme, somme des carrés modulo un premier)
	local n, s1, s2 = #vs, 0, 0
	for i = 1, n do local e = vs[i]; s1 = s1 + e; s2 = (s2 + e * e) % 2147483647 end
	local sig = n .. ":" .. s1 .. ":" .. s2
	local st = lineState[lineId]
	if not st then st = { members = {} }; lineState[lineId] = st end
	if sig ~= st.sig then
		local members = {}
		for i = 1, n do
			local e = vs[i]
			members[e] = true
			if not st.members[e] then cls[e] = nil end      -- rame nouvelle sur la ligne : on la reclasse
		end
		st.sig, st.since, st.members = sig, tick, members
		busy = true
		return
	end
	if tick - st.since < QUIET then busy = true; return end

	local g, lineBadge          -- lus seulement si la ligne a un MI20
	for i = 1, n do
		local e = vs[i]
		local k, tv = cls[e], nil
		if k ~= false then
			tv = comp(e, CT.TRANSPORT_VEHICLE)
			if tv and k == nil then k = classify(tv); cls[e] = k end
		end
		local now = tv and k and name(e)
		if now then
			local want = baseName(now)
			if not rival then
				if g == nil then
					g = {}
					local line = comp(lineId, CT.LINE)
					if line and line.stops then
						for j, s in ipairs(line.stops) do g[j] = s.stationGroup end
					end
					lineBadge = clean(badge(name(lineId) or ""))
				end
				if #g > 0 then
					local at = (tonumber(tv.stopIndex) or 0) % #g
					local stopped = tv.state == AT_TERMINAL
					want = want .. SEP .. lineBadge .. SEP .. clean(terminus(at, stopped, g)) .. SEP .. clean(nextStop(at, stopped, g))
				end
			end
			if want ~= now then rename(e, want) else sent[e] = nil end
			if want:find(SEP, 1, true) then trains[e] = lineId else trains[e] = nil end
		end
	end
end

-- rame suivie qui n'est plus sur la ligne où on l'a vue : supprimée -> on l'oublie ; sur une autre ligne -> elle y sera traitée ;
-- sans ligne (constaté deux fois de suite) -> on lui rend son nom
local function forget(e) trains[e], leaving[e], sent[e] = nil, nil, nil end
local function sweepTrain(e)
	local lineId = trains[e]
	if lineId == nil then return end
	if not exists(e) then forget(e); cls[e] = nil; return end
	local st = lineState[lineId]
	if st and st.members[e] then leaving[e] = nil; return end
	local tv = comp(e, CT.TRANSPORT_VEHICLE)
	if not tv then return end
	if tv.line and tv.line >= 0 and tv.line ~= lineId then trains[e], leaving[e] = tv.line, nil; return end
	busy = true
	if not leaving[e] then leaving[e] = true; return end
	local now = name(e)
	if not now or not now:find(SEP, 1, true) then forget(e); return end
	if rename(e, baseName(now)) then forget(e) end
end

local function newCycle()
	if tick - cycleAt < MINCYCLE then return false end
	cycleAt, cycles = tick, cycles + 1
	if rival and cycles > 2 and not busy and next(trains) == nil then
		asleep = true
		lineState, cls, sent, names, known, queue, sweepList = {}, {}, {}, {}, {}, {}, {}
		print("[MI20] girouettes : " .. rival .. " est actif et fournit le texte des écrans ; script en veille")
		return false
	end
	busy = false
	local lines = ids(api.engine.system.lineSystem.getLinesForPlayer(game.interface.getPlayer()))
	local live = {}
	for _, l in ipairs(lines) do live[l] = true end
	for l in pairs(lineState) do if not live[l] then lineState[l] = nil end end
	for e in pairs(sent) do if not trains[e] and tick - sent[e][2] >= RESEND then sent[e] = nil end end
	queue, qpos = lines, 1
	sweepList, spos = {}, 1
	for e in pairs(trains) do sweepList[#sweepList + 1] = e end
	return true
end

local function step()
	if not ready then
		CT, AT_TERMINAL = api.type.ComponentType, api.type.enum.TransportVehicleState.AT_TERMINAL
		rival = G.rival()
		ready = true
	end
	budget = MAXCMD
	if tick - namesAt >= NAMES_TTL then names, namesAt = {}, tick end
	if tick % RECLASS == 0 then cls = {} end
	if qpos > #queue and spos > #sweepList then
		if not newCycle() then return end
	end
	for _ = 1, LINES do
		if qpos > #queue then break end
		local l = queue[qpos]; qpos = qpos + 1
		visitLine(l)
	end
	for _ = 1, SWEEP do
		if spos > #sweepList then break end
		local e = sweepList[spos]; spos = spos + 1
		sweepTrain(e)
	end
end

function data()
	return {
		update = function()
			if asleep then return end
			tick = tick + 1
			local ok, err = pcall(step)
			if not ok and errors > 0 then errors = errors - 1; print("[MI20] girouettes : " .. tostring(err)) end
		end,
	}
end

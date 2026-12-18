-- Banc d'essai hors jeu : appelle le vrai script (mi20_afficheur.script.lua) comme le jeu, pour des trames lues dans un fichier.
-- lua harnais.lua <script> <trames> <sortie> [etats]
-- trames : "C 0 0 1 ..." (carriagesReversed), "R 0 1 ..." (landVehicle.reversed par vehicule),
--          "V t pos dx dy vx vy [k1 v1 k2 v2 ...]" (appel d'un vehicule ; k=v : courbure de l'API simulee, voir plus bas), "F" fin de trame
-- sortie : une ligne par appel qui emet des etats d'animation : "t pos nom=temps nom=temps ..."
-- etats : nombre d'etats Lua independants (defaut 1) ; un appel va a l'etat (pos % etats) + 1, ou au hasard si "hasard"
ug_require = function() return {} end
print = function() end
local NS = tonumber(arg[4] or 1) or 1
local HASARD = arg[5] == "hasard"
math.randomseed(11)
local S = {}
for i = 1, NS do S[i] = dofile(arg[1]) end
local res = io.open(arg[3], "w")
local crev, rev = {}, {}
local function api(tab)      -- simulation de landVehicleApi:getAverageCurvature(f, b) : tab = { {f, b, valeur}, ... } tabule par le banc
	return { getAverageCurvature = function(_, f, b)
		for _, r in ipairs(tab) do if math.abs(r[1] - f) < 1e-6 and math.abs(r[2] - b) < 1e-6 then return r[3] end end
		error("courbure non tabulee " .. f .. " " .. b)
	end }
end
for l in io.lines(arg[2]) do
	local tag = l:sub(1, 1)
	if tag == "K" then      -- la voie pour l'API simulee : "K s0 ds th0 th1 ..." (cap cumule vers +s, gauche > 0, tous les ds m)
		local f = {}
		for x in l:sub(3):gmatch("%S+") do f[#f + 1] = tonumber(x) end
		VOIE = { s0 = f[1], ds = f[2], th = { table.unpack(f, 3) } }
	elseif tag == "C" or tag == "R" then
		local t = {}
		for x in l:sub(3):gmatch("%S+") do t[#t + 1] = (x == "1") end
		if tag == "C" then crev = t else rev = t end
	elseif tag == "V" then
		local f = {}
		for x in l:sub(3):gmatch("%S+") do f[#f + 1] = tonumber(x) end
		local t, pos = f[1], math.floor(f[2])
		local tab = {}
		local API
		if #f == 8 and VOIE then      -- "V t pos dx dy vx vy s g" : abscisse du milieu du vehicule, sens de marche (+1 vers +s)
			local s, g = f[7], f[8]
			local function TH(x)
				local q = (x - VOIE.s0) / VOIE.ds; local i = math.floor(q); local th = VOIE.th
				if i < 0 or i + 1 >= #th then error("hors voie " .. x) end
				return th[i + 1] + (th[i + 2] - th[i + 1]) * (q - i)
			end
			-- convention mesuree en jeu (log du 17/12/2026) : courbure moyenne de b m derriere a f m devant, devant = sens de marche,
			-- > 0 a droite dans ce sens ; f = b = 0 : la courbure sous le milieu
			API = { getAverageCurvature = function(_, fr, bk)
				local a, b_ = s - g * bk, s + g * fr
				if math.abs(b_ - a) < 1e-6 then a, b_ = s - .05, s + .05 end
				return -g * (TH(b_) - TH(a)) / (b_ - a)
			end }
		else
			for j = 7, #f, 3 do tab[#tab + 1] = { f[j], f[j + 1], f[j + 2] } end
		end
		local o, got = {}, {}
		local O = { addAnimationState = function(_, n, a, tm) got[#got + 1] = n .. "=" .. tm end,
			setUserTransf = function() end, getUserTransfs = function() return {} end }
		local p = { entityId = 1, landVehicleApi = API or ((#tab > 0) and api(tab) or nil),
			currentInfo = { world = { gameTime = t },
				vehicle = { positionInCarriageList = pos, carriageListLength = #crev, direction = { x = f[3], y = f[4] }, velocity = { x = f[5], y = f[6] }, speed = math.sqrt(f[5] ^ 2 + f[6] ^ 2) },
				landVehicle = { carriagesReversed = crev, reversed = rev[pos + 1] } } }
		local s = HASARD and S[math.random(NS)] or S[pos % NS + 1]
		s.mi20.updateFn(nil, p, O)
		if #got > 0 then res:write(string.format("%d %d %s\n", t, pos, table.concat(got, " "))) end
	end
end
res:close()

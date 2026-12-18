-- Girouettes du MI20, version Transport Fever 2 (copié par export_tf2.py dans res/scripts/kalemillion_mi20/girouette.lua).
-- Les .mdl appellent labels(spec) au chargement du modèle ; export_tf2.py y met la géométrie des écrans (unités de label) :
--   face avant     : { kind = "front", screen = box }   -> ligne ancrée à gauche (≤ 4 caractères), destination centrée dans le reste
--   écran de porte : { kind = "door", screen = box, top = {y, h}, bottom = {y, h} }
--                    -> ligne à gauche sur les deux rangées (≤ 2 caractères), destination (haut) et prochain arrêt (bas)
--                       centrés dans le reste
-- box = { childId, transf (origine : coin bas gauche), size = {largeur, hauteur}, color }.
--
-- Données : le script de jeu (res/config/game_script/kalemillion_mi20_girouette.lua) écrit dans le nom de la rame
-- "<nom> | <ligne> | <terminus> | <prochain arrêt>" ; ces labels NAME en extraient les parties. TF2 n'a pas de largeur de
-- texte dynamique : pour chaque longueur n de l'indice il y a une paire de labels (ligne n cases, reste centré à sa droite),
-- dont l'expression ne donne un texte que si l'indice a exactement n caractères. Tous ont dontModify (Enhanced Line
-- Designators n'y touche pas ; sa convention, l'indice entre parenthèses dans le nom de ligne, est suivie par le script).
-- Police : params.capifont = "DotMatrix" si CommonAPI2 est actif (FontMapRep ; sans fontMap active, Lato).
local M = {}

M.CELL = 0.6        -- largeur d'un caractère de l'indice, en part de la hauteur de l'indice
M.MARGIN = 0.12     -- marge à gauche de l'indice, en part de sa hauteur
M.GAP = 0.2         -- espace entre l'indice et le texte centré, en part de la hauteur de l'indice

function M.capi()
	return commonapi ~= nil and commonapi.supports ~= nil and commonapi.supports("LINE_DESTINATION") and true or false
end

-- un caractère UTF-8 de l'indice (ni espace ni « | ») : un octet ASCII, ou un octet de tête et 1 à 3 octets de suite
local CH = "(?:[^ |\\x80-\\xFF]|[\\xC0-\\xFF][\\x80-\\xBF]{1,3})"
local PART = "[^|]*"
-- nom de la rame "<nom> | <ligne> | <terminus> | <prochain>" ; le .* glouton du début fait lire les séparateurs depuis la fin
local function expr(line, a, b, c)
	return "^.* \\| " .. line .. " \\| " .. a .. " \\| " .. b .. "$|^.*$"
end
local function rep(n) return n > 0 and CH .. "{" .. n .. "}" or "" end

-- n (0 à keep) : longueur de l'indice dans le nom ; n = keep vaut aussi pour les indices plus longs (jusqu'à maxn), dont seuls
-- les keep premiers caractères sont affichés -> expressions de la ligne, du terminus et du prochain arrêt
function M.exprs(n, keep, maxn)
	local core, rest = rep(n), ""
	if n == keep and maxn > keep then rest = CH .. "{0," .. (maxn - keep) .. "}" end
	return expr("(" .. core .. ")" .. rest, PART, PART), expr(core .. rest, "(" .. PART .. ")", PART), expr(core .. rest, PART, "(" .. PART .. ")")
end

local function shift(t, dx, dy)
	local r = {}
	for i = 1, 16 do r[i] = t[i] end
	for i = 0, 2 do r[13 + i] = t[13 + i] + dx * t[1 + i] + dy * t[5 + i] end
	return r
end

local function label(b, transf, w, h, align, ex, capi)
	local params = { expr = ex, replace = "\\1" }
	if capi then params.capifont = "DotMatrix" end
	return {
		alignment = align,
		alpha = 1,
		alphaMode = "CUTOUT",
		childId = b.childId,
		color = b.color,
		filter = "CUSTOM",
		fitting = "SCALE",
		nLines = 1,
		params = params,
		renderMode = "EMISSIVE",
		size = { w, h },
		transf = transf,
		type = "NAME",
		verticalAlignment = "CENTER",
		dontModify = true,
	}
end

-- rows : liste de { y, h, k } (k = 2 : terminus, 3 : prochain arrêt) ; keep : longueur affichée de l'indice ; maxn : longueur
-- maximale de l'indice écrit par le script
local function screen(out, s, rows, keep, maxn, capi)
	local W, H = s.size[1], s.size[2]
	for n = 0, keep do
		local ex = { M.exprs(n, keep, maxn) }
		local x = 0
		if n > 0 then
			local lw = n * M.CELL * H
			out[#out + 1] = label(s, shift(s.transf, M.MARGIN * H, 0), lw, H, "LEFT", ex[1], capi)
			x = (M.MARGIN + M.GAP) * H + lw
		end
		for _, r in ipairs(rows) do
			out[#out + 1] = label(s, shift(s.transf, x, r.y), W - x, r.h, "CENTER", ex[r.k], capi)
		end
	end
end

M.FRONT, M.DOOR, M.MAXN = 4, 2, 4

function M.labels(spec, capi)
	if capi == nil then capi = M.capi() end
	local out = {}
	for _, s in ipairs(spec) do
		if s.kind == "front" then
			screen(out, s.screen, { { y = 0, h = s.screen.size[2], k = 2 } }, M.FRONT, M.MAXN, capi)
		else
			screen(out, s.screen, { { y = s.top.y, h = s.top.h, k = 2 }, { y = s.bottom.y, h = s.bottom.h, k = 3 } }, M.DOOR, M.MAXN, capi)
		end
	end
	return out
end

return M

-- Girouettes du MI20, version Transport Fever 2 (copié par export_tf2.py dans res/scripts/kalemillion_mi20/girouette.lua).
-- Les .mdl appellent labels(spec) au chargement du modèle ; export_tf2.py y met la géométrie des écrans (unités de label) :
--   face avant     : { kind = "front", screen = box }   -> ligne ancrée à gauche (≤ 4 caractères), destination centrée dans le reste
--   écran de porte : { kind = "door", screen = box, top = {y, h}, bottom = {y, h} }
--                    -> ligne à gauche sur les deux rangées (≤ 2 caractères), destination (haut) et prochain arrêt (bas)
--                       centrés dans le reste
-- box = { childId, transf (origine : coin bas gauche), size = {largeur, hauteur}, color }.
--
-- Deux rôles, séparés :
--   le OÙ   : la géométrie des écrans (ce module, toujours) ;
--   le QUOI : le texte affiché. Par défaut, c'est le script de jeu (res/config/game_script/kalemillion_mi20_girouette.lua) qui
--             l'écrit dans le nom de la rame "<nom> | <ligne> | <terminus> | <prochain arrêt>", et des labels NAME en extraient
--             les parties. TF2 n'a pas de largeur de texte dynamique : pour chaque longueur n de l'indice il y a une paire de
--             labels (ligne n cases, reste centré à sa droite), dont l'expression ne donne un texte que si l'indice a exactement
--             n caractères.
-- Si un mod tiers qui fournit lui-même le QUOI est actif (M.RIVALS, ex. Enhanced Line Designators), le MI20 lui cède le QUOI :
-- le script de jeu se met en veille et les écrans gardent leur géométrie mais prennent les types natifs que ce mod alimente
-- (LINE_NAME avec l'indice entre parenthèses, LINE_DESTINATION par CommonAPI2, sinon NEXT_STOP). Tous les labels ont
-- dontModify : le mod tiers ne déplace pas les écrans.
-- Police : params.capifont = "DotMatrix" si CommonAPI2 est actif (FontMapRep ; sans fontMap active, Lato).
local M = {}

M.CELL = 0.6        -- largeur d'un caractère de l'indice, en part de la hauteur de l'indice
M.MARGIN = 0.12     -- marge à gauche de l'indice, en part de sa hauteur
M.GAP = 0.2         -- espace entre l'indice et le texte centré, en part de la hauteur de l'indice
M.SEP = " | "       -- séparateur des parties dans le nom de la rame (le script de jeu l'écrit, les labels NAME le lisent)

-- mods tiers qui fournissent le QUOI : un module de res/scripts qu'ils sont seuls à livrer. TF2 ne met dans package.path que les
-- res/scripts des mods actifs de la partie : trouver le module = le mod est actif. On cherche le fichier sans l'exécuter.
M.RIVALS = {
	{ name = "Enhanced Line Designators", module = "lennardo97_linedesignators/linedesignatorutil" },
}

local function found(module)
	local path = package and package.path
	if type(path) == "string" then
		if package.searchpath then
			local ok, file = pcall(package.searchpath, module, path)
			if ok then return file ~= nil end
		end
		if io and io.open then
			local rel = module:gsub("%.", "/")
			for tpl in path:gmatch("[^;]+") do
				local f = io.open((tpl:gsub("%?", rel)), "r")
				if f then f:close(); return true end
			end
			return false
		end
	end
	local ok = pcall(require, module)      -- dernier recours : sans package.path ni io, le chargement seul répond
	return ok
end

local rival = nil   -- false : aucun ; sinon le nom du mod (la liste des mods actifs ne change pas en cours de partie)
function M.rival()
	if rival == nil then
		rival = false
		for _, r in ipairs(M.RIVALS) do
			if found(r.module) then rival = r.name; break end
		end
	end
	return rival or nil
end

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

-- n (0 à keep) : longueur de l'indice dans le nom. Un indice qui ne tient pas dans l'écran (plus de keep caractères, jusqu'à
-- maxn) n'est pas coupé : l'écran l'ignore et se met en page comme sans indice (n = 0) -> expressions de la ligne, du terminus
-- et du prochain arrêt
function M.exprs(n, keep, maxn)
	local core = rep(n)
	if n == 0 and maxn > keep then core = "(?:" .. CH .. "{" .. (keep + 1) .. "," .. maxn .. "})?" end
	return expr("(" .. core .. ")", PART, PART), expr(core, "(" .. PART .. ")", PART), expr(core, PART, "(" .. PART .. ")")
end

local function shift(t, dx, dy)
	local r = {}
	for i = 1, 16 do r[i] = t[i] end
	for i = 0, 2 do r[13 + i] = t[13 + i] + dx * t[1 + i] + dy * t[5 + i] end
	return r
end

local function base(b, transf, w, h, align)
	return {
		alignment = align,
		alpha = 1,
		alphaMode = "CUTOUT",
		childId = b.childId,
		color = b.color,
		fitting = "SCALE",
		nLines = 1,
		renderMode = "EMISSIVE",
		size = { w, h },
		transf = transf,
		verticalAlignment = "CENTER",
		dontModify = true,
	}
end

-- QUOI du MI20 : une partie du nom de la rame
local function nameLabel(b, transf, w, h, align, ex, capi)
	local l = base(b, transf, w, h, align)
	l.type, l.filter, l.params = "NAME", "CUSTOM", { expr = ex, replace = "\\1" }
	if capi then l.params.capifont = "DotMatrix" end
	return l
end

-- QUOI d'un mod tiers : les types natifs, avec les réglages d'Enhanced Line Designators (mod.lua de ELD)
-- indice : texte du premier couple de parenthèses du nom de ligne, s'il tient dans les keep cases de l'écran ; sinon rien
-- (l'expression couvre tout le nom, la seconde branche le remplace par une chaîne vide)
local DCH = "(?:[^()\\x80-\\xFF]|[\\xC0-\\xFF][\\x80-\\xBF]{1,3})"
local function designator(keep) return "^[^(]*\\((" .. DCH .. "{1," .. keep .. "})\\).*$|^.*$" end
local function nativeLabel(b, transf, w, h, align, what, capi, keep)
	local l = base(b, transf, w, h, align)
	if what == "line" then
		l.type, l.filter, l.params = "LINE_NAME", "CUSTOM", { expr = designator(keep), replace = "\\1", offset = 0, relative = false }
	elseif what == "dest" and capi then
		l.type, l.filter, l.params = "LINE_DESTINATION", "NONE", { expr = ".*", replace = "\\0", offset = 0, relative = false }
	elseif what == "dest" then
		l.type, l.filter, l.params = "NEXT_STOP", "CUSTOM", { expr = ".*", replace = "\\0", offset = 0, relative = false }
	else
		l.type, l.filter, l.params = "NEXT_STOP", "NONE", {}
	end
	if capi then l.params.capifont = "DotMatrix" end
	return l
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
			out[#out + 1] = nameLabel(s, shift(s.transf, M.MARGIN * H, 0), lw, H, "LEFT", ex[1], capi)
			x = (M.MARGIN + M.GAP) * H + lw
		end
		for _, r in ipairs(rows) do
			out[#out + 1] = nameLabel(s, shift(s.transf, x, r.y), W - x, r.h, "CENTER", ex[r.k], capi)
		end
	end
end

-- même écran, QUOI natif : la largeur de l'indice n'est pas connue au chargement -> une case de keep caractères (l'indice y est
-- centré ; plus long, il n'est pas affiché), le reste à sa droite
local WHAT = { [2] = "dest", [3] = "next" }
local function nativeScreen(out, s, rows, keep, capi)
	local W, H = s.size[1], s.size[2]
	local lw = keep * M.CELL * H
	out[#out + 1] = nativeLabel(s, shift(s.transf, M.MARGIN * H, 0), lw, H, "CENTER", "line", capi, keep)
	local x = (M.MARGIN + M.GAP) * H + lw
	for _, r in ipairs(rows) do
		out[#out + 1] = nativeLabel(s, shift(s.transf, x, r.y), W - x, r.h, "CENTER", WHAT[r.k], capi)
	end
end

M.FRONT, M.DOOR, M.MAXN = 4, 2, 4

function M.labels(spec, capi)
	if capi == nil then capi = M.capi() end
	local native = M.rival() ~= nil
	local out = {}
	for _, s in ipairs(spec) do
		local rows, keep
		if s.kind == "front" then
			rows, keep = { { y = 0, h = s.screen.size[2], k = 2 } }, M.FRONT
		else
			rows, keep = { { y = s.top.y, h = s.top.h, k = 2 }, { y = s.bottom.y, h = s.bottom.h, k = 3 } }, M.DOOR
		end
		if native then nativeScreen(out, s.screen, rows, keep, capi) else screen(out, s.screen, rows, keep, M.MAXN, capi) end
	end
	return out
end

return M

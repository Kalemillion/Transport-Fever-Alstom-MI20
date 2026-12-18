-- MI20: displays at load time.
-- The models carry the game's own labels: front display = LINE_NAME (badge) + NEXT_STOP (destination), displays above
-- the doors = LINE_NAME (top) + NEXT_STOP (next stop, kept), saloon screens = NEXT_STOP (kept).
-- When Smart Destinations or Improved Destination Displays is active, they convert these labels for their own vehicle
-- names: nothing is changed here. Otherwise the game script (mi20_girouette.script.lua) names the trains
-- "<name> | <badge> | <terminus>" and the labels below become NAME labels that pick out the parts.
local OTHERS = { "paddysworld_smart_destinations", "gameburrow_destinationdisplays" }
local MARK = "/vehicle/train/mi20/"
local DEST = { expr = "^.* \\| (.*)$", replace = "\\1" }

-- The badge has 1 to 4 characters (mi20_girouette.script.lua). For each length n, one badge label n cells wide and
-- one terminus label filling the rest of the display, centred; their pattern yields an empty text unless the badge
-- has exactly n characters, so only the pair that fits is seen.
local function onlyLen(n, out)
	return { expr = "^.* \\| (" .. string.rep("[^ ]", n) .. ") \\| (.*)$|^.*$", replace = out }
end

local function copy(l)
	local c = {}
	for k, v in pairs(l) do c[k] = type(v) == "table" and copy(v) or v end
	return c
end

-- label geometry: transf columns ex (1-3), ey (5-7), origin (13-15), all in label units
local function shift(l, u, v, w)
	local t = l.transf
	for i = 0, 2 do t[13 + i] = t[13 + i] + u * t[1 + i] + v * t[5 + i] + (w or 0) * t[9 + i] end
end
local PLATE = "fonts/mi20plaque"     -- mi20plaque<n>.ttf: every character drawn as one rounded plate n Doto cells wide
local MARGIN = 0.12                 -- space left of the badge plate, as a share of its height
local GAP = 0.12                    -- space between the plate and the text to its right, as a share of the plate height
local PAD, WIDER = 150 / 1200, 200 / 1200  -- mi20plaque: letters shifted right on the plate, plate wider than the letters (shares of the height)
local HOLE = { 0.03, 0.03, 0.035 }   -- colour of the screen behind the text
local function upFrom(a, b)    -- height of the origin of a above the origin of b, in label units
	local t, d, n = a.transf, 0, 0
	for i = 0, 2 do d = d + (t[13 + i] - b.transf[13 + i]) * t[5 + i]; n = n + t[5 + i] ^ 2 end
	return d / n
end
local function use(l, f)
	l.type, l.filter, l.params = "NAME", "CUSTOM", { expr = f.expr, replace = f.replace }
end

-- badge of n characters in box b (n cells wide): the plate in the text colour, the letters in the colour of the
-- screen just in front of it; both empty unless the badge has n characters
local function badge(add, b, n)
	local q = copy(b); q.font = PLATE .. n .. ".ttf"; q.size[1] = b.size[1] + WIDER * b.size[2]
	use(q, { expr = "^.* \\| ([^ ])" .. string.rep("[^ ]", n - 1) .. " \\| .*$|^.*$", replace = "\\1" })
	add[#add + 1] = q
	b.color = HOLE; shift(b, PAD * b.size[2], 0, 0.4); add[#add + 1] = b
end

-- B: badge box (its height, its left edge), D: destination row (to the right of the badge), maxN: longest badge
-- cell: width of one badge character as a share of the badge height
local function layout(out, B, D, maxN, cell, gap)
	local H = B.size[2]
	local right = D.size[1]    -- width of the display from the left edge of the badge
	for n = 1, maxN do
		local b = copy(B); b.size[1] = n * cell * H; b.alignment = "LEFT"; use(b, onlyLen(n, "\\1")); shift(b, MARGIN * H, 0)
		local d = copy(D); local w = b.size[1] + (MARGIN + WIDER + GAP) * H
		shift(d, w, 0); d.size[1] = right - w; d.alignment = "CENTER"; use(d, onlyLen(n, "\\2"))
		badge(out, b, n); out[#out + 1] = d
	end
end

-- front (normal along the car) or side (normal across it)
local function facesFront(l)
	local t = l.transf
	return type(t) == "table" and math.abs(tonumber(t[9]) or 0) > math.abs(tonumber(t[10]) or 0)
end

local function convert(fileName, data)
	if type(fileName) ~= "string" or not fileName:find(MARK, 1, true) then return end
	local md = type(data) == "table" and data.metadata
	local labels = type(md) == "table" and type(md.labelList) == "table" and md.labelList.labels
	if type(labels) ~= "table" then return end
	local keep, add, used = {}, {}, {}
	for i, l in ipairs(labels) do
		local outside = type(l.childId) == "string" and l.childId:sub(-5) == "_body"
		if outside and l.type == "LINE_NAME" and facesFront(l) then
			-- front display: badge box on the left, destination box to its right, same height
			for j, d in ipairs(labels) do
				if d.type == "NEXT_STOP" and d.childId == l.childId and facesFront(d) and not used[j] then
					used[i], used[j] = true, true
					-- the destination row spans from the left edge of the badge to the right edge of the old destination box
					local t, dx, nn = l.transf, 0, 0
					for k = 0, 2 do dx = dx + (d.transf[13 + k] - t[13 + k]) * t[1 + k]; nn = nn + t[1 + k] ^ 2 end
					local D = copy(l); D.type = d.type; D.size[1] = dx / nn + d.size[1]; D.font = d.font
					layout(add, l, D, 4, 0.5, 4)
					break
				end
			end
		elseif outside and l.type == "LINE_NAME" then
			-- door display: badge over the full height on the left (up to 2 characters), terminus on the top row,
			-- next stop on the bottom row after the widest badge
			for j, s in ipairs(labels) do
				local t = s.transf
				if s.type == "NEXT_STOP" and s.childId == l.childId and not facesFront(s) and not used[j]
					and math.abs(t[13] - l.transf[13]) < 1e-3 and math.abs(t[14] - l.transf[14]) < 1e-3 then
					used[i], used[j] = true, true
					local B = copy(s); B.size[2] = upFrom(l, s) + l.size[2]
					local D = copy(l); D.size[1] = l.size[1]
					local cell, gap, H = 0.5, 4, B.size[2]
					for n = 1, 2 do
						local b = copy(B); b.size[1] = n * cell * H; b.alignment = "LEFT"; use(b, onlyLen(n, "\\1")); shift(b, MARGIN * H, 0)
						badge(add, b, n)
						local d = copy(D); local w = b.size[1] + (MARGIN + WIDER + GAP) * H
						shift(d, w, 0); d.size[1] = D.size[1] - w; d.alignment = "CENTER"; use(d, onlyLen(n, "\\2"))
						add[#add + 1] = d
					end
					-- badge of 3 characters or more: not shown here, the terminus alone across the top row
					local d3 = copy(D); d3.alignment = "CENTER"
					use(d3, { expr = "^.* \\| [^ ][^ ][^ ]+ \\| (.*)$|^.*$", replace = "\\1" }); add[#add + 1] = d3
					local ns = copy(s); local w = 2 * cell * H + (MARGIN + WIDER + GAP) * H
					shift(ns, w, 0); ns.size[1] = s.size[1] - w; ns.alignment = "CENTER"
					add[#add + 1] = ns
					break
				end
			end
		end
	end
	for i, l in ipairs(labels) do if not used[i] then keep[#keep + 1] = l end end
	for _, l in ipairs(add) do keep[#keep + 1] = l end
	md.labelList.labels = keep
end

local mod = {}
function mod.runFn(_captureParams, _settings, allModParams)
	if type(allModParams) == "table" then
		for _, id in ipairs(OTHERS) do
			if allModParams[id] ~= nil then print("[MI20] " .. id .. " active: displays left to it"); return end
		end
	end
	addModifier("loadModel", function(fileName, data)
		local ok, err = pcall(convert, fileName, data)
		if not ok then print("[MI20] labels of " .. tostring(fileName) .. ": " .. tostring(err)) end
		return data
	end)
end

function data()
	return mod
end

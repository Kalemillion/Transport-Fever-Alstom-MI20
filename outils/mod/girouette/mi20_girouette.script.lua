-- MI20: destination of each train, written into its name: "<name> | <badge> | <terminus>" (same layout as the
-- Smart Destinations mod). The displays of the MI20 are the game's own labels; content/mod.script.lua turns them into
-- NAME labels that pick the badge and the terminus out of the name.
-- When Smart Destinations or Improved Destination Displays is active, they name the trains and convert the labels
-- themselves: this script then does nothing, and mod.script.lua leaves the labels as they are.
local MARK = "/vehicle/train/mi20/"
local SEP = " | "
local OTHERS = { "paddysworld_smart_destinations", "gameburrow_destinationdisplays" }
local trains, scan, look, errors = {}, 99, 99, 3

-- true if one of the other destination mods is active (its params are listed among the active mods')
local others
local function othersActive()
	if others == nil then
		local ok, all = pcall(function() return api.engine.config.getModParams() end)
		if not ok or type(all) ~= "table" then return true end      -- not readable yet: wait, rename nothing
		others = false
		for _, id in ipairs(OTHERS) do if all[id] ~= nil then others = true end end
	end
	return others
end

local function name(e)
	local ok, n = pcall(api.engine.getComponent, e, api.type.ComponentType.NAME)
	return ok and n and n.name or nil
end

local function destination(tv)
	if not tv.line or tv.line < 0 then return "" end
	local line = api.engine.getComponent(tv.line, api.type.ComponentType.LINE)
	local n = line and line.stops and #line.stops or 0
	if n == 0 then return "" end
	local g = {}
	for i = 1, n do g[i] = line.stops[i].stationGroup end
	local at = (tonumber(tv.stopIndex) or 0) % n           -- 0-based
	local function turns(i) return g[(i - 1) % n + 1] == g[(i + 1) % n + 1] end
	local first = tv.state == api.type.enum.TransportVehicleState.AT_TERMINAL and turns(at) and 1 or 0
	for k = first, first + n - 1 do
		if turns((at + k) % n) then return name(g[(at + k) % n + 1]) or "" end
	end
	return name(g[at + 1]) or ""                           -- circular line: next stop
end

-- badge: first word of the line name, or the word after RER, Ligne..., when it has 1 to 4 letters or digits (no space)
local LEAD = { RER = true, LIGNE = true, LINE = true, TRAIN = true, TRANSILIEN = true, METRO = true, TRAM = true, TER = true }
local function badge(tv)
	local n = tv.line and tv.line >= 0 and name(tv.line) or ""
	local prev, first = nil, true
	for w in n:gmatch("[^%s%-:,/()|]+") do
		if (first or LEAD[prev]) and not LEAD[w:upper()] and #w <= 4 and w:match("^%w+$") then return w end      -- "RER B": B, not RER
		prev, first = w:upper(), false
		if not LEAD[prev] then break end
	end
	return ""
end

local known = {}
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

local function get(e)
	local ok, tv = pcall(api.engine.getComponent, e, api.type.ComponentType.TRANSPORT_VEHICLE)
	return ok and tv or nil
end

local function get(e)
	local ok, tv = pcall(api.engine.getComponent, e, api.type.ComponentType.TRANSPORT_VEHICLE)
	return ok and tv or nil
end

local function clean(s) return (s or ""):gsub("|", "/") end      -- the separator must not appear in the parts

local function step(dt)
	if othersActive() then return end
	scan, look = scan + dt, look + dt
	if scan >= 2 then                                      -- bought and sold trains
		scan = 0
		local seen = {}
		for _, s in ipairs({ "IN_DEPOT", "EN_ROUTE", "AT_TERMINAL", "GOING_TO_DEPOT" }) do
			local ok, list = pcall(api.engine.system.transportVehicleSystem.getVehiclesWithState, api.type.enum.TransportVehicleState[s])
			for _, e in ipairs(ok and list or {}) do
				local tv = not seen[e] and get(e)
				if tv and (trains[e] or isMi20(tv)) then seen[e] = true; trains[e] = trains[e] or {} end
			end
		end
		for e in pairs(trains) do if not seen[e] then trains[e] = nil end end
	end
	if look >= 0.5 then
		look = 0
		for e, t in pairs(trains) do
			local tv, now = get(e), name(e)
			if tv and now then
				local i = now:find(SEP, 1, true)
				local base = i and now:sub(1, i - 1) or now
				local dest = clean(destination(tv))
				local want = dest ~= "" and base .. SEP .. clean(badge(tv)) .. SEP .. dest or base
				if want ~= now and want ~= t.sent then
					t.sent = want
					api.cmd.sendCommand(api.cmd.makeEntitySetNameCmd(e, want))
				elseif want == now then
					t.sent = nil
				end
			end
		end
	end
end

local function update(_params, _state, dt)
	local ok, err = pcall(step, tonumber(dt) or 0)
	if not ok and errors > 0 then errors = errors - 1; print("[MI20] " .. tostring(err)) end
end

function data()
	return { update = update }
end

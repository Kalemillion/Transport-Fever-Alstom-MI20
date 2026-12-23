-- MI20: script of the cars (transformator): the game's own train script, plus the gangway bellows that follow the
-- curves and the lit pyramid of the front lights. The displays are the game's own labels (see content/mod.script.lua).
local function req(p)
	local ok, m = pcall(ug_require, p)
	return ok and type(m) == "table" and m or {}
end
local train = req("::/vehicle/train/shared/transformator_train.script.tl").train or {}
local errors = 3

local function fail(err)
	if errors > 0 then errors = errors - 1; print("[MI20 afficheur] " .. tostring(err)) end
end

local KM = 1 / 40

-- gangway bellows (vehicles of their own, mi20_souf*): c_ar (the end at -x of the bellows) and c_av (the end at +x), each the curvature that
-- gives the neighbour on that side its angle to the bellows, sent as four animation states (pli_av, pli_ar, their mean and half difference;
-- see pli in build.py).
-- The bends come from the track under the very vehicle called (landVehicleApi, see plis), turned into the curvature that gives each
-- neighbour its angle (K: angle per unit of curvature, from build.py). Only without that API, never seen in the game, every vehicle of
-- the train leaves its heading in DIRS (per Lua state: see below) and a bellows reads the angles of its two neighbours to it.
-- Signs: angles counterclockwise seen from above, curvature > 0 = the track turns to the left of the bellows' +x. The model of a vehicle is
-- turned to the world by a rotation (no mirror), so the bend is the angle as given; the former SENS = -1 put every bend the wrong way
-- (sim/banc.py: .56 m between the end folds and the end walls in any curve, against .015 m as given).
local DIRS = {}
local atan2 = math.atan2 or math.atan
-- [K]
local KM, UNIT = 1 / 40, 13
local K = { [1] = { 9.3925, -7.8650 }, [3] = { 7.6250, -5.5875 }, [5] = { 7.0850, -5.5875 }, [7] = { 7.0850, -5.5875 }, [9] = { 7.6250, -5.5875 }, [11] = { 9.3925, -7.8650 } }
-- [/K]
local function wrap(a)
	while a > math.pi do a = a - 2 * math.pi end
	while a < -math.pi do a = a + 2 * math.pi end
	return a
end
local HELD = {}
-- The game runs the scripts of one train in several Lua states (measured: ~10), a call lands in any of them, and only the vehicles
-- on screen run at all: a state sees a given car about one frame in ten, so a heading it kept for a neighbour is often stale.
-- But every state sees some vehicle of the train nearly every frame, and all vehicles run on the same track. So each state keeps
-- the heading of the TRACK along its own odometer (D, metres run, from the speed): every call leaves the heading of its vehicle at
-- the place of its middle, x = D - (distance of that middle from the head of the train). The heading of a neighbour now is the
-- track's heading where its middle is now, read there whichever vehicle passed it last. The track does not move, so it never goes stale.
local MID, CLS = {}, {}      -- distance of each vehicle's middle from the head of the train (half extents of build.py, the vehicles touch end to end); its length class
do
	local H = { 9.4425, .49, 6.835, .25, 5.3375, .25, 6.835, .25, 5.3375, .25, 6.835, .49, 9.4425 }
	local x = 0
	for i = 0, 2 * UNIT - 1 do
		local h = H[i % UNIT + 1]; MID[i] = x + h; CLS[i] = h; x = x + 2 * h
	end
end
-- A vehicle stands on the track by its two ends: its heading is that of the chord under it, which in a curve entry differs with the length
-- (up to .04 rad between the lead car and a bellows). So the track is kept per length: a neighbour is read from the vehicles of its own length.
local MINGAP, MAXAGE, STALE = 40, 3000, 1000
local function seen(T, pos, now, yaw)
	local e = T[pos]
	if not e then T[pos] = { t1 = now, y1 = yaw }; return end
	if now - e.t1 > MAXAGE then e.t0, e.y0 = nil, nil; e.t1, e.y1 = now, yaw
	elseif now - e.t1 >= MINGAP then e.t0, e.y0 = e.t1, e.y1; e.t1, e.y1 = now, yaw
	elseif now >= e.t1 then e.t1, e.y1 = now, yaw end
end
local function rate(T, pos, now)      -- how fast the heading of pos turns (rad/ms): its own, else that of the nearest vehicle that has one
	-- (same track, a few metres away). Seen on the bench (sim/banc.py, 10 states): a state that had seen a neighbour once took its heading
	-- of up to 300 ms before as if it were now (rate 0): .08 rad late in a curve at 54 km/h; with the borrowed rate, gaps over 5 cm halve.
	for i = 0, 4 do
		for _, q in ipairs(i == 0 and { pos } or { pos - i, pos + i }) do
			local e = T[q]
			if e and e.t0 and now - e.t1 <= 1000 then return wrap(e.y1 - e.y0) / (e.t1 - e.t0) end
		end
	end
	return 0
end
local function heading(T, pos, now, age)
	local e = T[pos]
	if not e or now - e.t1 > (age or MAXAGE) then return nil end
	return e.y1 + rate(T, pos, now) * math.max(0, now - e.t1)
end
local BIN, SPAN, TRUST, KEEP = .25, 3, .01, 260      -- track points 25 cm apart; read between two at most 3 m apart; the track is trusted where it gives this vehicle's own heading within .01 rad; kept 260 m behind the head (a two-unit train is 208 m)
local function note(P, c, x, th, keep)      -- keep: never overwrite a point (train standing, game paused: nothing may change)
	local B = P.bins[c]
	if not B then B = {}; P.bins[c] = B end
	local b = math.floor(x / BIN)
	if keep and B[b] then return end
	B[b] = { x = x, th = th }
end
local function track(P, c, x)      -- heading of the track at x: between the nearest points on both sides, else along the last two on one side
	local B = P.bins[c]
	if not B then return nil end
	local b = math.floor(x / BIN)
	local lo, hi
	for i = 0, math.ceil(SPAN / BIN) do
		if not lo then lo = B[b - i] end
		if not hi then hi = B[b + i] end
		if lo and hi then break end
	end
	if not (lo and hi) or hi.x - lo.x > SPAN then return nil end      -- not known well enough here
	if hi.x - lo.x < 1e-6 then return lo.th end
	return lo.th + wrap(hi.th - lo.th) * (x - lo.x) / (hi.x - lo.x)
end
local function plis(p, out)
	local w, v, lv = p.currentInfo.world, p.currentInfo.vehicle, p.currentInfo.landVehicle
	if not w or not v or not lv or not v.direction then return end
	local d, pos, now = v.direction, v.positionInCarriageList, w.gameTime
	local rv = lv.carriagesReversed or {}
	local me = rv[pos + 1] and true or false
	local th = atan2(d.y or d[2], d.x or d[1]) + (me and math.pi or 0)      -- heading of the track under this vehicle, towards the head of the train
	local id = tostring(p.entityId)
	local P = DIRS[id]
	if not P then P = { D = 0, t = now, bins = {}, lo = math.floor(-KEEP / BIN), last = {}, H = {} }; DIRS[id] = P end
	local back = (lv.reversed and true or false) ~= me      -- landVehicle.reversed is per vehicle: turned against the way it goes; with carriagesReversed, the way the train goes
	if back ~= P.back then P.back, P.bins, P.last, P.lo = back, {}, {}, math.floor((P.D - KEEP) / BIN) end      -- the train has turned back: start the track again (the odometer of a state drifts a little)
	-- A state that has not seen the train for a while (train off screen, or this state not called) knows nothing true any more: its
	-- odometer has run on a guessed speed and its last bends are those of another place (seen in the game, 16/12/2026: one state of ten
	-- still bent the bellows of a straight unit like the curve it had left, and those of the other unit the wrong way). Start it afresh.
	if now - P.t > STALE then P.bins, P.last, P.H, P.lo = {}, {}, {}, math.floor((P.D - KEEP) / BIN) end
	if now > P.t then
		local s = v.velocity; s = math.sqrt((s.x or s[1]) ^ 2 + (s.y or s[2]) ^ 2)
		P.D = P.D + (back and -1 or 1) * (s + (P.s or s)) / 2 * (now - P.t) / 1000; P.t, P.s = now, s
		local lo = math.floor((P.D - KEEP) / BIN)      -- forget the track left behind the whole train
		if lo - P.lo > 4000 then P.bins, P.lo = {}, lo end
		while P.lo < lo do for _, B in pairs(P.bins) do B[P.lo] = nil end; P.lo = P.lo + 1 end
	end
	local ok = false
	if MID[pos] then
		local e = track(P, CLS[pos], P.D - MID[pos]) or track(P, 0, P.D - MID[pos])      -- before noting itself: does the track as the others left it agree with this vehicle?
		ok = e ~= nil and math.abs(wrap(e - th)) < TRUST
		local moved = P.last[pos] ~= P.D; P.last[pos] = P.D      -- where it has moved to, note; standing (or the game paused), only fill what this state does not know yet
		note(P, CLS[pos], P.D - MID[pos], th, not moved); note(P, 0, P.D - MID[pos], th, not moved)
	end
	seen(P.H, pos, now, th)
	local k = K[pos % UNIT]
	if not k then return end
	local function guess(q)      -- q unseen by this state: the heading where q stands, from the vehicles it has seen (less than 1 s ago).
		-- On a curve of constant radius the heading runs linearly along the train: between the nearest seen vehicles on both sides of q,
		-- else along the two nearest on one side (no further than 15 m past them). Seen in the game (16/12/2026, loaded and paused): a fresh
		-- state is often called for a bellows before its neighbours; it knew nothing and sent nothing, and the game then showed the folds
		-- bunched in the middle of the gangway, off both cars.
		local m, lo, hi, l2, h2 = MID[q], nil, nil, nil, nil
		if not m then return nil end
		for i = 0, 2 * UNIT - 1 do
			if i ~= q and MID[i] then
				local a = heading(P.H, i, now, 1000)
				if a then
					local d = MID[i] - m
					if d < 0 then
						if not lo or d > lo.d then l2 = lo; lo = { d = d, a = a } elseif not l2 or d > l2.d then l2 = { d = d, a = a } end
					else
						if not hi or d < hi.d then h2 = hi; hi = { d = d, a = a } elseif not h2 or d < h2.d then h2 = { d = d, a = a } end
					end
				end
			end
		end
		local A, B
		if lo and hi and hi.d - lo.d < 60 then A, B = lo, hi
		elseif lo and l2 and -lo.d < 15 then A, B = l2, lo
		elseif hi and h2 and hi.d < 15 then A, B = hi, h2 end
		if not A then return nil end
		return A.a + wrap(B.a - A.a) * (0 - A.d) / (B.d - A.d)
	end
	local function bend(q, kk)      -- curvature that gives neighbour q its angle to this bellows (left > 0)
		-- q's own heading of less than 300 ms ago (taken forward) first, else the track where q is, else the curve through the vehicles seen.
		-- Replay of the game's log with landVehicle.reversed given as in the game (it was missing from the replays: the track was then wiped
		-- at every turned car, so only this fallback had been tested): the track first was 4x less exact, and worse at high game speed
		-- (frames 4 and 8 times apart: p95 .0014/.0028 against .0010/.0023 so).
		local a = heading(P.H, q, now, 300) or ok and MID[q] and (track(P, CLS[q], P.D - MID[q]) or track(P, 0, P.D - MID[q])) or guess(q)
		if not a then return nil end
		return math.max(-KM, math.min(KM, wrap(a - th) / kk))
	end
	local fq, rq = pos - 1, pos + 1      -- the front of a bellows (its +x) is towards the head of the list, unless it is turned round
	if me then fq, rq = pos + 1, pos - 1 end
	-- First the track under this very call, from the game: landVehicleApi:getAverageCurvature(f, b) is the mean curvature of the track
	-- from b m behind this vehicle to f m ahead of it, ahead = the way the train goes, > 0 = to the right that way. Measured in the game
	-- (log of 17/12/2026, 199 207 calls, sim/api_bilan.py): against the track rebuilt from the headings of the 26 vehicles, r = .999 for
	-- (30, 0) and (0, 30), in curve entries too; it is this vehicle's own place, not the train's. It needs nothing from the other calls:
	-- the headings that the other vehicles leave in this Lua state are old at x4 (a state is called again only a second of game time later,
	-- or forgets all: in the game at x2-x4, 4 % of the bends of a bellows in a steady curve were off by more than .05 rad, against .7 % at x1).
	local api = p.landVehicleApi
	local g = back and -1 or 1      -- the way the train goes, towards the head (1) or the tail (-1) of the list
	local function T(x)      -- how much the track turns (towards the head, left > 0) from the middle of this vehicle to x m towards the head
		if x == 0 then return 0 end
		local u = g * x
		return -g * x * api:getAverageCurvature(math.max(u, 0), math.max(-u, 0))
	end
	local function ownBend(q, kk)      -- the heading of q (chord of its extent: the mean turn over it) against this bellows' own, as a bend
		local D, e, o = MID[pos] - MID[q], CLS[q], CLS[pos]
		local a = (T(D - e) + 4 * T(D) + T(D + e)) / 6 - (T(-o) + T(o)) / 6
		return math.max(-KM, math.min(KM, a / kk))
	end
	local front, rear
	if api and MID[fq] and MID[rq] then
		local good, f_, r_ = pcall(function() return ownBend(fq, k[1]), ownBend(rq, k[2]) end)
		if good then front, rear = f_, r_ end
	end
	-- Without the track API only (never seen in the game): the headings of the neighbours as this state has them.
	local key = id .. "_" .. pos
	local h = HELD[key]
	if h and now - h.t > STALE then h = nil end      -- the bend of another place: never shown again
	if not front then
		front, rear = bend(fq, k[1]), bend(rq, k[2])
		front, rear = front or rear or (h and h.front), rear or front or (h and h.rear)
	end
	-- Never leave a bellows without a state: the game then shows its folds bunched in the middle (seen 16/12/2026), and in motion they flicker.
	-- Knowing nothing at all (a fresh state, called for this bellows first), it is shown straight.
	if not front then front, rear = 0, 0      -- a guess: never kept (HELD) as if it were known
	else HELD[key] = { front = front, rear = rear, t = now } end
	-- the end folds follow their own end (pli_av, pli_ar); the middle folds and the arch the mean and half difference of both (see pli in build.py)
	for nm, c in pairs({ pli_av = front, pli_ar = rear, pli_m = (front + rear) / 2, pli_d = (front - rear) / 2 }) do
		out:addAnimationState(nm, -1, math.floor(1000 * (c / KM + 1) + .5), false, false)
	end
end

local function updateFn(cap, p, out)
	if train.updateFn then train.updateFn(cap, p, out) end
	for _, f in ipairs({ plis }) do
		local good, why = pcall(f, p, out)
		if not good then fail(why) end
	end
end

local function updateParticleSystemFn(cap, p, ps)
	if train.updateParticleSystemFn then train.updateParticleSystemFn(cap, p, ps) end
end

local scripts = { mi20 = { updateFn = updateFn, updateParticleSystemFn = updateParticleSystemFn } }

function data()
	return scripts
end

return scripts

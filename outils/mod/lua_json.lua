-- usage: lua lua_json.lua <game file: .mdl .mtl .mu.lua .msh>  ->  the table returned by its data(), as JSON
local env = setmetatable({_ = function(s) return s end}, {__index = _G})
local d = assert(loadfile(arg[1], 't', env))() or env.data
d = (type(d) == 'function' and d or env.data)()
local function enc(v)
  local t = type(v)
  if t == 'table' then
    local n = #v
    if n > 0 or next(v) == nil then
      local o = {}
      for i = 1, n do o[i] = enc(v[i]) end
      return '[' .. table.concat(o, ',') .. ']'
    end
    local o, ks = {}, {}
    for k in pairs(v) do ks[#ks + 1] = tostring(k) end
    table.sort(ks)
    for _, k in ipairs(ks) do
      local x = v[k]; if x == nil then x = v[tonumber(k)] end
      o[#o + 1] = string.format('%q', k) .. ':' .. enc(x)
    end
    return '{' .. table.concat(o, ',') .. '}'
  elseif t == 'string' then return string.format('%q', v):gsub('\\\n', '\\n')
  elseif t == 'number' then return (v ~= v or v == math.huge or v == -math.huge) and 'null' or string.format('%.9g', v)
  elseif t == 'boolean' then return tostring(v)
  else return 'null' end
end
io.write(enc(d))

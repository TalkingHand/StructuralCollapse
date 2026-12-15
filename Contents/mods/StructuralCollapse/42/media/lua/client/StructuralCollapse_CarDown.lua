-- Structural Collapse, multiplayer client: the server moved a car down because no client brought it down with physics
-- (StructuralCollapse.lua moveCarDown). The server does not send an undriven car's new place to a client that already
-- has the car, so this client moves its own copy the same way (setWorldTransform also moves it in the client's physics).
if not isClient() then return end

local LEVEL_HEIGHT = 2.44949   -- one level in vehicle physics units (BaseVehicle: z = jniTransform.origin.y / 2.44949)

local function onServerCommand(module, command, args)
    if module ~= "StructuralCollapse" or command ~= "carDown" or type(args) ~= "table" then return end
    local x, y, z, drop = tonumber(args.x), tonumber(args.y), tonumber(args.z), tonumber(args.drop)
    if not (x and y and z and drop) or drop <= 0 then return end
    local list = ArrayList.new(getCell():getVehicles())
    for i = 0, list:size() - 1 do
        local v = list:get(i)
        if v and math.floor(v:getZ()) == z and math.abs(v:getX() - x) < 1.5 and math.abs(v:getY() - y) < 1.5
            and not v:getDriver() then
            local t = v:getWorldTransform(Transform.new())
            t:getOrigin():add(0, -LEVEL_HEIGHT * drop, 0)
            v:setWorldTransform(t)
            print("[StructuralCollapse] car " .. tostring(v:getScriptName()) .. " moved down " .. drop .. " level(s) (server command)")
            return
        end
    end
end

Events.OnServerCommand.Add(onServerCommand)

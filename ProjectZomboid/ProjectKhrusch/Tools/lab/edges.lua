-- Run in an isolated full-map world. Only the approach uses LAB.go.
LAB.safe(true)
local a,b=ProjectKhruschOrigin,ProjectKhruschBounds.last
local m=a+ProjectKhruschBounds.step*3+7
local route={
    {"west",a+1,m,2,a,m,b-1,m},
    {"east",b-1,m,2,b,m,a+1,m},
    {"north",m,a+1,4,m,a,m,b-1},
    {"south",m,b-1,4,m,b,m,a+1},
    {"ground",a+1,m,0,a,m,a,m}
}
local function at(x,y,z)
    local p=getPlayer()
    local s=p:getCurrentSquare()
    return s and s:getX()==x and s:getY()==y and s:getZ()==z and s:getFloor()~=nil
end
local function run(i)
    local v=route[i]
    if not v then LAB.say("edge checks complete") return end
    local function step()
        if not at(v[2],v[3],v[4]) then LAB.say(v[1].." approach failed") LAB.where() return end
        LAB.put(v[5],v[6],v[4])
        local start=getTimestampMs()
        local function verify()
            if at(v[7],v[8],v[4]) then
                LAB.say(v[1].." landed after "..(getTimestampMs()-start).." ms")
                LAB.after(3500,function()
                    LAB.where()
                    if not at(v[7],v[8],v[4]) then LAB.say(v[1].." unstable") return end
                    LAB.say(v[1].." stable")
                    LAB.shot("edge_"..v[1])
                    LAB.after(1200,function() run(i+1) end)
                end)
            elseif getTimestampMs()-start<30000 then LAB.after(100,verify)
            else LAB.say(v[1].." failed") LAB.where() end
        end
        LAB.after(100,verify)
    end
    if at(v[2],v[3],v[4]) then LAB.after(500,step)
    else LAB.go(v[2],v[3],v[4]) LAB.after(12000,step) end
end
run(1)

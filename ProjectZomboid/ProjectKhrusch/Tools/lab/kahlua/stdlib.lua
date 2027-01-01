-- What our scripts need of the library that the game adds to Kahlua

function ipairs(t)
    local i = 0
    return function()
        i = i + 1
        if t[i] ~= nil then return i, t[i] end
    end
end

function math.max(a, ...)
    for _, v in ipairs({ ... }) do if v > a then a = v end end
    return a
end

function math.min(a, ...)
    for _, v in ipairs({ ... }) do if v < a then a = v end end
    return a
end

function table.sort(t, less)
    less = less or function(a, b) return a < b end
    for i = 2, #t do
        local v, k = t[i], i - 1
        while k >= 1 and less(v, t[k]) do
            t[k + 1] = t[k]
            k = k - 1
        end
        t[k + 1] = v
    end
end

-- What a script asks the game for
SandboxVars = {}
DAY = 0
function getGameTime() return { getWorldAgeHours = function() return DAY * 24 end } end

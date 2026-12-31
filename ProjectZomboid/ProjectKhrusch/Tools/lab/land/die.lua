LAB.safe(false)
LAB.healing, LAB.guard = false, false
LAB.after(500, function() getPlayer():Kill(nil) LAB.say("dead: " .. tostring(getPlayer():isDead())) LAB.after(1500, function() LAB.say("over") end) end)

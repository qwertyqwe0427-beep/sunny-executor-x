-- Script / ServerScriptService. 보라색 발판에서 E키로 변신/해제
local pad = Instance.new("Part")
pad.Size, pad.Position, pad.Anchored = Vector3.new(6, 1, 6), Vector3.new(0, 1, 10), true
pad.Color, pad.Parent = Color3.fromRGB(90, 40, 160), workspace
local prompt = Instance.new("ProximityPrompt")
prompt.ActionText, prompt.Parent = "변신", pad

prompt.Triggered:Connect(function(player)
    local character = player.Character
    if not character then return end
    local old = character:FindFirstChild("MonsterFx")
    if old then
        old:Destroy()
        character:ScaleTo(1)
        return
    end
    local fx = Instance.new("Highlight")
    fx.Name, fx.FillColor, fx.Parent = "MonsterFx", Color3.fromRGB(40, 120, 40), character
    character:ScaleTo(1.6)
end)

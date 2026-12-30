-- Script / 원하는 Part 안에 넣기
local fx = Instance.new("ParticleEmitter")
fx.Color = ColorSequence.new(Color3.fromRGB(255, 80, 220), Color3.fromRGB(80, 40, 255))
fx.Rate, fx.Lifetime, fx.Speed = 0, NumberRange.new(0.5, 1.5), NumberRange.new(8)
fx.SpreadAngle = Vector2.new(180, 180)
fx.Parent = script.Parent
while true do
    fx:Emit(60)
    task.wait(2)
end

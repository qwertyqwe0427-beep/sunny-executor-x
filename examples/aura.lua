-- Script / StarterPlayer > StarterCharacterScripts
local root = script.Parent:WaitForChild("HumanoidRootPart")
local light = Instance.new("PointLight")
light.Color, light.Range, light.Parent = Color3.fromRGB(150, 60, 255), 14, root
local fx = Instance.new("ParticleEmitter")
fx.Color = ColorSequence.new(light.Color)
fx.Rate, fx.Lifetime, fx.Speed = 40, NumberRange.new(1), NumberRange.new(2)
fx.Parent = root

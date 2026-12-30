-- Script / ServerScriptService. SOUND_ID에 사용 권한이 있는 오디오 ID 입력
local SOUND_ID = "rbxassetid://0"
game.Players.PlayerAdded:Connect(function(player)
    player.CharacterAdded:Connect(function(character)
        local sound = Instance.new("Sound")
        sound.Name, sound.SoundId = "TransformSound", SOUND_ID
        sound.Parent = character:WaitForChild("HumanoidRootPart")
        character.ChildAdded:Connect(function(child)
            if child.Name == "MonsterFx" then sound:Play() end
        end)
    end)
end)

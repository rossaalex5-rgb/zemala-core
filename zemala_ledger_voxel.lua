-- ZEMALA Ledger to Voxel Game Engine Bridge (Lua)
-- Transforms cryptographic ledger entries into navigable 3D voxel blocks in-game.

local json = require("json") -- Assumes standard JSON module in Lua environment
local ledger_path = "clean_ledger.jsonl"

local function read_ledger()
    local entries = {}
    local file = io.open(ledger_path, "r")
    if not file then
        print("❌ Error: Could not open ledger file " .. ledger_path)
        return entries
    end

    for line in file:lines() do
        if line ~= "" then
            local success, data = pcall(json.decode, line)
            if success and data then
                table.insert(entries, data)
            end
        end
    end
    file:close()
    return entries
end

local function spawn_voxel_chain()
    local entries = read_ledger()
    print("💎 Spawning " .. #entries .. " voxel blocks from ZEMALA ledger...")

    for i, block in ipairs(entries) do
        local x = (i - 1) * 3
        local y = 1
        local z = 0
        
        local block_type = "default:stone"
        if block.index == 0 then
            block_type = "default:obsidian" -- Genesis block
        elseif block.status == "PASS" then
            block_type = "default:mese"     -- Validated block
        else
            block_type = "default:dirt"
        end

        -- In-game voxel placement command / API call simulation
        print(string.format("✔ Placing Voxel #[%d] at (%d, %d, %d) -> Material: %s (Hash: %s...)", 
              block.index, x, y, z, block_type, string.sub(block.hash, 1, 8)))
    end
    print("🎉 Voxel chain successfully rendered in game space.")
end

-- Execute bridge
spawn_voxel_chain()

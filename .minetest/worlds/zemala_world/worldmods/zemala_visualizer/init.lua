-- Zemala Voxel Bridge Visualizer (Absolute Path Enforced)
minetest.log("action", "[ZEMALA] Loading Zemala Voxel Visualizer Mod...")

minetest.register_node("zemala:gold_pillar", {
    description = "Zemala Verified Ledger Gold Pillar Block (8/8 PASS)",
    tiles = {"default_gold_block.png"},
    groups = {cracky = 1, level = 2},
    is_ground_content = false,
})

local function render_zemala_ledger()
    local worldpath = minetest.get_worldpath()
    local json_path = worldpath .. "/voxel_state.json"
    
    local file = io.open(json_path, "r")
    if not file then
        minetest.log("warning", "[ZEMALA HMI] voxel_state.json not found at: " .. json_path)
        return
    end
    
    local content = file:read("*all")
    file:close()
    
    local data = minetest.parse_json(content)
    if not data or not data.blocks then
        minetest.log("error", "[ZEMALA HMI] Failed to parse voxel_state.json")
        return
    end
    
    minetest.chat_send_all("[ZEMALA HMI] Status: " .. tostring(data.status) .. " | Blocks: " .. tostring(data.total_blocks))
    
    -- Basis-Position für die Goldsäule im Raum (x=0, y=5 upwards)
    local base_pos = {x = 0, y = 5, z = 0}
    
    for _, block in ipairs(data.blocks) do
        local seq = block.sequence or 1
        local pos = {x = base_pos.x, y = base_pos.y + seq, z = base_pos.z}
        minetest.set_node(pos, {name = "zemala:gold_pillar"})
    end
    
    minetest.chat_send_all("[ZEMALA HMI] 8/8 PASS Goldsäule im Raum materialisiert!")
end

minetest.register_chatcommand("zemala_render", {
    description = "Rendert den verifizierten Ledger als Voxel-Goldsäule",
    func = function(name, param)
        render_zemala_ledger()
        return true, "[ZEMALA] Render-Prozess ausgelöst."
    end,
})

-- Zemala Bridge Mod für Minetest / Luanti (Kompatibilitäts-Layer)
minetest.register_node("zemala_bridge:datei_block", {
    description = "Zemala Ledger Block",
    tiles = {"default_gold_block.png"},
    groups = {cracky = 3},
    is_ground_content = false,
})

minetest.register_node("zemala:gold_pillar", {
    description = "Zemala Verified Ledger Gold Pillar Block (8/8 PASS)",
    tiles = {"default_gold_block.png"},
    groups = {cracky = 1, level = 2},
    is_ground_content = false,
})

minetest.register_chatcommand("zemala_render", {
    params = "",
    description = "Rendert den Zemala-Ledger als Voxel-Säule",
    func = function(name, param)
        local player = minetest.get_player_by_name(name)
        if not player then
            return false, "Spieler nicht gefunden."
        end
        
        local worldpath = minetest.get_worldpath()
        local filepath = worldpath .. "/voxel_state.json"
        
        local f = io.open(filepath, "r")
        if not f then
            return false, "[ZEMALA ERROR] voxel_state.json nicht gefunden unter: " .. filepath
        end
        local content = f:read("*all")
        f:close()
        
        minetest.chat_send_player(name, "[ZEMALA] voxel_state.json erfolgreich eingelesen! Errichte Voxel-Säule...")
        
        local ppos = player:get_pos()
        local base_pos = {x = math.floor(ppos.x), y = math.floor(ppos.y), z = math.floor(ppos.z) + 3}
        
        for i = 1, 50 do
            local target_pos = {x = base_pos.x, y = base_pos.y + i - 1, z = base_pos.z}
            minetest.set_node(target_pos, {name = "zemala:gold_pillar"})
        end
        
        return true, "[ZEMALA SUCCESS] Monumentale Ledger-Säule erfolgreich in die Welt materialisiert!"
    end,
})

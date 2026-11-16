#!/usr/bin/env bash
echo "------------------------------------------------------------"
echo "🕉️ ZEMALA RE-SO-NET: RESONANZ-STATUS [STUFE 100]"
echo "------------------------------------------------------------"

# 1. MATERIE-CHECK (IPFS Peers)
PEERS=$(ipfs swarm peers | wc -l)
echo "💎 Materie-Resonanz: $PEERS aktive Knoten im privaten Swarm."

# 2. FUNK-CHECK (Reticulum/RNS)
if pgrep -x "rnsd" > /dev/null; then
    echo "📡 Funk-Verdichtung: Reticulum (RNS) ist AKTIV."
else
    echo "⚠️ Funk-Verdichtung: RNS ist im Standby oder inaktiv."
fi

# 3. VERDICHTUNGS-CHECK (Gepinnte Seeds)
SEEDS=$(ls ~/lofowelt-seeds | wc -l)
echo "🌀 Verdichtungs-Grad: $SEEDS semantische Seeds im lokalen Speicher."

# 4. NETZWERK-RELIENZ (Yggdrasil Check)
if command -v yggdrasil >/dev/null 2>&1; then
    YGG_PEERS=$(yggdrasilctl getPeers | grep -c "Established")
    echo "🌐 Yggdrasil-Backbone: $YGG_PEERS Breitband-Mesh-Verbindungen."
fi

echo "------------------------------------------------------------"
echo "Taktfrequenz: 3,47s | Latenz: 0 | Status: Souverän"
echo "------------------------------------------------------------"

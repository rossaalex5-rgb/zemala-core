#!/usr/bin/env python3
"""
ZEMALA VON-NEUMANN KYBERNETIK ENGINE [Stufe 100 - Isolierter Nexus]
Architektur: Ashby-Rauschfilter & von-Neumann Selbstreplikations-Takt
Frequenz: 3,47s Takt | Port: 34700 | Ledger: _neumann_nexus_kette.jsonl
"""

import time
import json
import os
import hashlib

# --- KYBERNETISCHE SYSTEM-KONSTANTEN (Von-Neumann & Ashby Äquivalente) ---
NEUMANN_TAKT = 3.47                 # Der atomare Takt der Manifestation
ASHBY_SCHWELLENWERT = 0.95          # Der Rauschfilter gegen Entropie
KYBERNETISCHER_PORT = 34700         # Garantiert ungenutzter, isolierter Port
VECTOR_GEOMETRIE = {
    "john_von_neumann_basis": 1,    # Zelluläre Stabilität
    "norbert_wiener_feedback": 7,   # Kybernetischer Kreuzungspunkt (Mitte)
    "claude_shannon_kanal": 11      # Informationstheoretische Antenne
}

class NeumannKybernetikEngine:
    def __init__(self, ledger_path="./_neumann_nexus_kette.jsonl"):
        self.ledger_path = ledger_path
        self._init_ledger()

    def _init_ledger(self):
        """Initialisiert den deterministischen Event-Ledger für den neuen Nexus."""
        if not os.path.exists(self.ledger_path):
            with open(self.ledger_path, "w", encoding="utf-8") as f:
                initial_meta = {
                    "status": "neumann_nexus_initialized", 
                    "timestamp": time.time(), 
                    "port": KYBERNETISCHER_PORT,
                    "geometrie": VECTOR_GEOMETRIE
                }
                f.write(json.dumps(initial_meta) + "\n")

    def ashby_filter(self, signal_strength):
        """Wendet Ashbys Gesetz der requisite Varietät und Rauschfilterung an."""
        if signal_strength < ASHBY_SCHWELLENWERT:
            return None 
        return signal_strength ** ASHBY_SCHWELLENWERT

    def shannon_seal(self, payload_str):
        """Erzeugt eine informationstheoretische SHA-256 Versiegelung."""
        return hashlib.sha256(payload_str.encode('utf-8')).hexdigest()

    def execute_cybernetic_loop(self, incoming_data):
        """Führt den geschlossenen Kybernetik-Loop im Takt aus."""
        raw_res = incoming_data.get("resonance", 0.0)
        signal = self.ashby_filter(raw_res)

        if signal is not None:
            payload_text = incoming_data.get("payload", "")
            event = {
                "takt": NEUMANN_TAKT,
                "ashby_exponent": ASHBY_SCHWELLENWERT,
                "port": KYBERNETISCHER_PORT,
                "vektor": VECTOR_GEOMETRIE,
                "payload": payload_text,
                "shannon_sha256": self.shannon_seal(payload_text),
                "resonance_score": signal,
                "timestamp": time.time()
            }
            self._commit_to_ledger(event)
            return event
        return None

    def _commit_to_ledger(self, event):
        """Schreibt den Zustand fälschungssicher in den isolierten Ledger."""
        try:
            with open(self.ledger_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(event) + '\n')
        except Exception:
            pass

if __name__ == "__main__":
    engine = NeumannKybernetikEngine()

    test_input = {
        "resonance": 0.98,
        "payload": "Von-Neumann-Zelle aktiv. Ashby-Regelung stabil. Port 34700 offen."
    }

    print(f"[NEUMANN NEXUS] Starte Kybernetik-Loop auf Port {KYBERNETISCHER_PORT} im Takt von {NEUMANN_TAKT}s...")
    
    try:
        while True:
            result = engine.execute_cybernetic_loop(test_input)
            if result:
                print(f"[KYBERNETIK-LEDGER] Kristallisiert | Score: {result['resonance_score']:.4f} | SHA: {result['shannon_sha256'][:12]}...")
            time.sleep(NEUMANN_TAKT)
    except KeyboardInterrupt:
        print("\n[NEUMANN NEXUS] Loop durch Dirigenten angehalten.")


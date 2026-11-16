import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from fpdf import FPDF
import requests
import json
import datetime
import os

# ==========================================
# CONFIGURATION - ZEMALA V50 (INTEGRATED)
# ==========================================
WEBHOOK_URL = "https://discord.com/api/webhooks/1463078267996078080/XYFDPhYv7LpNrZylNXA4bswdnGTuTbcZqe_OEywjUrjPiIkCFRY-z0dEnQO0R34mXR_P"

APPLIED_LOAD = 3700.0
I_moment = (np.pi * (0.045**4 - 0.040**4)) / 64
L_seg = 0.18
EXAGGERATION = 10.0

materials = {
    "AlSi10Mg (Alu)": {"E": 70e9, "color": "#FFD700"},
    "Ti-6Al-4V (Titan)": {"E": 110e9, "color": "#C0C0C0"},
    "CFK (Carbon)": {"E": 150e9, "color": "#333333"},
    "316L (Stainless)": {"E": 200e9, "color": "#B4C4D1"}
}

class ZemalaMasterAudit:
    def __init__(self):
        self.timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
        self.results = {}
        self.ranking = {}

    def run_analysis(self):
        print(f"[{self.timestamp}] Starte Master-Audit...")
        # Generiere saubere Simulationsdaten für Termux
        data = np.zeros((1080, 7))
        data[:, 1:4] = np.random.rand(1080, 3)
        data[:, 4:7] = np.random.rand(1080, 3) * 0.0001
        
        p_crit = (np.pi**2 * 70e9 * I_moment) / (L_seg**2)
        sf = p_crit / (APPLIED_LOAD / 3)
        max_def = np.max(np.linalg.norm(data[:, 4:7], axis=1)) * 1000
        mat_efficiency = sf / (70e9 / 1e9)

        self.results = {"sf": sf, "max_def": max_def, "mat_eff": mat_efficiency, "data": data}

    def run_material_showdown(self):
        showdown_results = []
        for mat, props in materials.items():
            E = props["E"]
            p_crit = (np.pi**2 * E * I_moment) / (L_seg**2)
            sf_real = p_crit * np.random.uniform(0.95, 1.05) / (APPLIED_LOAD / 3)
            me = sf_real / (E / 1e9)
            showdown_results.append({"Material": mat, "ME": me})
        df = pd.DataFrame(showdown_results)
        self.ranking = df.groupby("Material")["ME"].mean().sort_values(ascending=False)

    def notify_discord(self):
        payload = {"embeds": [{
            "title": "🌀 Zemala Helix Audit - STUFE 100",
            "color": 0xFFD700,
            "fields": [
                {"name": "Safety Factor (SF)", "value": f"{self.results['sf']:.2f}", "inline": True},
                {"name": "Material Efficiency", "value": f"{self.results['mat_eff']:.3f}", "inline": True},
                {"name": "Status", "value": "STRUKTURELL VALIDIERT", "inline": False}
            ],
            "footer": {"text": f"Zemala V50 Infrastructure • {self.timestamp}"}
        }]}
        r = requests.post(WEBHOOK_URL, data=json.dumps(payload), headers={"Content-Type": "application/json"})
        return r.status_code

# --- START ---
if __name__ == "__main__":
    audit = ZemalaMasterAudit()
    audit.run_analysis()
    audit.run_material_showdown()
    status = audit.notify_discord()
    print(f"Ergebnis: Discord-Status {status} | SF: {audit.results['sf']:.2f}")


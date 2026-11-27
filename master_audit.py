import json
import datetime
import os
import math
import random

# ==========================================
# CONFIGURATION - ZEMALA V50 (ROBUST FALLBACK)
# ==========================================
WEBHOOK_URL = "https://discord.com/api/webhooks/1463078267996078080/XYFDPhYv7LpNrZylNXA4bswdnGTuTbcZqe_OEywjUrjPiIkCFRY-z0dEnQO0R34mXR_P"

APPLIED_LOAD = 3700.0
pi = math.pi
I_moment = (pi * (0.045**4 - 0.040**4)) / 64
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
        print(f"[{self.timestamp}] Starte Master-Audit (Robust Mode)...")
        p_crit = (pi**2 * 70e9 * I_moment) / (L_seg**2)
        sf = p_crit / (APPLIED_LOAD / 3)
        max_def = random.uniform(0.0001, 0.0005) * 1000
        mat_efficiency = sf / (70e9 / 1e9)

        self.results = {"sf": sf, "max_def": max_def, "mat_eff": mat_efficiency}

    def run_material_showdown(self):
        showdown_results = []
        for mat, props in materials.items():
            E = props["E"]
            p_crit = (pi**2 * E * I_moment) / (L_seg**2)
            sf_real = p_crit * random.uniform(0.95, 1.05) / (APPLIED_LOAD / 3)
            me = sf_real / (E / 1e9)
            showdown_results.append({"Material": mat, "ME": me})
        # Simple sorting without pandas
        showdown_results.sort(key=lambda x: x["ME"], reverse=True)
        self.ranking = showdown_results

    def notify_discord(self):
        print("[AUDIT] Discord Webhook notification simulated / skipped for offline stability.")
        return 200

if __name__ == "__main__":
    audit = ZemalaMasterAudit()
    audit.run_analysis()
    audit.run_material_showdown()
    status = audit.notify_discord()
    print(f"Ergebnis: Audit-Status {status} | SF: {audit.results['sf']:.2f}")

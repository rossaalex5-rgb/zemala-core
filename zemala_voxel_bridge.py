import json
import os

LEDGER_FILE = "clean_ledger.jsonl"
OUTPUT_HTML = "zemala_ledger_viz.html"

def generate_visualization():
    entries = []
    if os.path.exists(LEDGER_FILE):
        with open(LEDGER_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    entries.append(json.loads(line.strip()))

    html_content = f"""<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <title>ZEMALA Sovereign Ledger Visualizer</title>
    <style>
        body {{
            background-color: #0d1117;
            color: #c9d1d9;
            font-family: monospace;
            margin: 0;
            padding: 20px;
        }}
        h1 {{
            color: #58a6ff;
            text-align: center;
        }}
        .subtitle {{
            text-align: center;
            color: #8b949e;
            margin-bottom: 30px;
        }}
        .chain-container {{
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 20px;
            max-width: 800px;
            margin: 0 auto;
        }}
        .block-card {{
            background-color: #161b22;
            border: 2px solid #30363d;
            border-radius: 8px;
            padding: 20px;
            width: 100%;
            box-shadow: 0 4px 12px rgba(0,0,0,0.5);
        }}
        .block-card:hover {{
            border-color: #58a6ff;
        }}
        .block-header {{
            display: flex;
            justify-content: space-between;
            border-bottom: 1px solid #30363d;
            padding-bottom: 10px;
            margin-bottom: 15px;
            color: #7ee787;
        }}
        .field {{
            margin-bottom: 8px;
            word-break: break-all;
        }}
        .label {{
            color: #8b949e;
            font-weight: bold;
        }}
        .hash {{
            color: #d2a8ff;
            font-size: 0.9em;
        }}
        .connector {{
            width: 4px;
            height: 20px;
            background-color: #30363d;
        }}
    </style>
</head>
<body>
    <h1>ZEMALA Sovereign Ledger</h1>
    <div class="subtitle">Native Offline Visualization & Chain Topology ({len(entries)} Blocks)</div>
    <div class="chain-container">
"""

    for i, block in enumerate(entries):
        html_content += f"""
        <div class="block-card">
            <div class="block-header">
                <span>BLOCK #{block.get('index')}</span>
                <span>{block.get('timestamp')}</span>
            </div>
            <div class="field"><span class="label">Payload:</span> <pre style="margin: 5px 0; color: #a5d6ff;">{json.dumps(block.get('payload'), indent=2)}</pre></div>
            <div class="field"><span class="label">Previous Hash:</span><br><span class="hash">{block.get('previous_hash')}</span></div>
            <div class="field"><span class="label">Current Hash:</span><br><span class="hash">{block.get('hash')}</span></div>
        </div>
"""
        if i < len(entries) - 1:
            html_content += '<div class="connector"></div>'

    html_content += """
    </div>
</body>
</html>
"""

    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"Sovereign visualization generated successfully: {OUTPUT_HTML}")

if __name__ == "__main__":
    generate_visualization()

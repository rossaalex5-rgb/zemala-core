from flask import Flask, request, render_template_string, jsonify
import hashlib, json, os, subprocess, uuid, urllib.request
from datetime import datetime, timezone

app = Flask(__name__)
BASE = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.path.join(BASE, "storage", "ledger.jsonl")
OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL_NAME = "marie-v1"

if not os.path.exists(os.path.join(BASE, "storage")):
    os.makedirs(os.path.join(BASE, "storage"))

def create_hash(data):
    raw = json.dumps(data, sort_keys=True, ensure_ascii=False).encode('utf-8')
    return hashlib.sha256(raw).hexdigest()

def trigger_voice(text):
    try:
        subprocess.run(["termux-tts-speak", text], check=True)
    except Exception:
        pass

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<title>ZEMALA GOLD - AUDIT-ZELLE V2.3</title>
<style>
body { background:#0d0d0d; color:#e6e6e6; font-family:sans-serif; margin:0; padding:20px; }
.box { width:100%; max-width:900px; height:420px; background:#1a1a1a; border:1px solid #333; border-radius:8px; overflow-y:auto; padding:20px; }
.msg { margin-bottom:20px; padding:15px; border-radius:8px; }
.user { background:#262626; border-left:6px solid #00ffff; }
.bot { background:#1fffff; border-left:6px solid #d4af37; color:#0d0d0d; }
.controls { margin-top:20px; display:flex; gap:10px; max-width:900px; }
input { flex-grow:1; padding:15px; border:1px solid #333; background:#1a1a1a; color:#e6e6e6; border-radius:6px; }
button { background:#d4af37; color:white; padding:15px 30px; border:none; border-radius:6px; cursor:pointer; }
</style>
</head>
<body>
<h1>ZEMALA // AUDIT-ZELLE V2.3</h1>
<div class="box" id="chatbox"></div>
<form class="controls" onsubmit="send(event)">
<input id="msgn" placeholder="Ereignis-Impuls..." autocomplete="off">
<button type="submit">VERSIEGELN</button>
</form>
<script>
function escapeHtml(text){ var map={'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#039;'}; return text.replace(/[&<>"']/g,function(m){return map[m];}); }
function send(e){
    e.preventDefault();
    let input=document.getElementById('msgn');
    let box=document.getElementById('chatbox');
    if(!input.value.trim()) return;
    let val = input.value;
    box.innerHTML += '<div class="msg user"><b>DIRIGENT:</b><br>' + escapeHtml(val) + '</div>';
    input.value="";
    let botDiv=document.createElement('div');
    botDiv.className='msg bot';
    botDiv.innerHTML='<b>MARIE:</b><br><em>Kondensation...</em>';
    box.appendChild(botDiv);
    box.scrollTop=box.scrollHeight;
    let fd=new FormData();
    fd.append("prompt", val);
    fetch('/ask',{method:'POST',body:fd})
    .then(r=>r.json())
    .then(data=>{
        let seal='<br><br><small style="opacity:0.7;">[ZEM-ID: '+data.event.id+' | SHA256: '+data.event.sha256.substring(0,16)+'...]</small>';
        botDiv.innerHTML='<b>MARIE:</b><br>'+escapeHtml(data.response)+seal;
        box.scrollTop=box.scrollHeight;
    })
    .catch(err=>{
        botDiv.innerHTML='<span style="color:red;">Fehler: Verbindung unterbrochen.</span>';
    });
}
</script>
</body>
</html>
"""

@app.route("/")
@app.route("/chat")
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/ask", methods=["POST"])
def ask():
    user_prompt = request.form.get("prompt", "")
    data_payload = json.dumps({
        "model": MODEL_NAME,
        "prompt": user_prompt,
        "stream": False
    }).encode('utf-8')
    try:
        req = urllib.request.Request(OLLAMA_URL, data=data_payload, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=120) as response:
            res_data = json.loads(response.read().decode('utf-8'))
            bot_res = res_data.get("response", "Marie schweigt.")
    except Exception as e:
        bot_res = f"Fehler: {e}"
    
    event_id = "ZEM-" + uuid.uuid4().hex[:6].upper()
    log_entry = {
        "id": event_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "prompt": user_prompt,
        "response": bot_res,
        "sha256": create_hash({"p": user_prompt, "r": bot_res})
    }
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")
    trigger_voice(bot_res)
    return jsonify({"response": bot_res, "event": log_entry})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5005, debug=False)

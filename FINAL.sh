#!/data/data/com.termux/files/usr/bin/bash
set -e
pkg install python termux-tools termux-api curl -y 2>/dev/null; pip install flask requests -q
# termux-setup-storage; termux-wake-lock
rm -rf ~/z-resonanz; mkdir -p ~/z-resonanz/_eingang ~/z-resonanz/_ausgang ~/storage/documents/ZEMALA
touch ~/z-resonanz/_kette.jsonl
OLLAMA_HOST=127.0.0.1:11435 ollama serve > /dev/null 2>&1 & sleep 2
OLLAMA_HOST=127.0.0.1:11435 ollama pull llama3.2:1b
cat > ~/z-resonanz/resonanz.py <<'PY'
import json,time,hashlib,os,socket,pathlib,threading
from datetime import datetime
import requests
from flask import Flask,request,jsonify,render_template_string
BASE=pathlib.Path.home()/"z-resonanz"; EIN=BASE/"_eingang"; AUS=BASE/"_ausgang"; KETTE=BASE/"_kette.jsonl"; DOCS=pathlib.Path.home()/"storage/documents/ZEMALA"
for p in [EIN,AUS,DOCS]: p.mkdir(parents=True,exist_ok=True); KETTE.touch(exist_ok=True)
KEY=pathlib.Path.home()/".gemini_key"; OLLAMA="http://127.0.0.1:11435/api/generate"; MODEL="llama3.2:1b"
def online():
 try: socket.create_connection(("8.8.8.8",53),timeout=1); return True
 except: return False
def call_gemini(pr):
 if not KEY.exists(): return None
 k=KEY.read_text().strip()
 if not k: return None
 try:
  url=f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={k}"
  r=requests.post(url,json={"contents":[{"parts":[{"text":pr}]}]},timeout=25)
  return r.json()['candidates'][0]['content']['parts'][0]['text']
 except: return None
def call_local(pr):
 try:
  r=requests.post(OLLAMA,json={"model":MODEL,"prompt":pr,"options":{"num_ctx":1024,"num_predict":180},"stream":False},timeout=180)
  return r.json().get("response","")
 except Exception as e: return f"Local:{e}"
def sha(s): return hashlib.sha256(s.encode()).hexdigest()
def last():
 try:
  ls=[l for l in open(KETTE) if l.strip()]
  return json.loads(ls[-1])["hash"] if ls else "0"*64
 except: return "0"*64
app=Flask(__name__)
HTML="""<!doctype html><title>Z-Resonanz FINAL</title><meta name=viewport content="width=device-width,initial-scale=1"><style>body{font-family:system-ui;max-width:720px;margin:18px auto;padding:12px}#log{border:3px solid #0A2A5A;min-height:380px;max-height:70vh;overflow:auto;padding:12px;white-space:pre-wrap;font-size:15px;background:#fcfdff}button{background:#0A2A5A;color:#fff;border:0;padding:12px 18px;border-radius:8px;font-weight:bold}input{width:60%;padding:12px;border:1px solid #aaa;border-radius:8px}.small{font-size:11px;color:#666;font-family:monospace}</style><h2>Z-Resonanz FINAL <span class=small>8765 | 1B | Gemini-Auto</span></h2><div id=log>Lade _kette...</div><div style="margin-top:12px;display:flex;gap:6px"><input id=q placeholder="Eingabe = fließt durch alles"><button onclick="send(1)">Durchlauf</button></div><div style="margin-top:8px"><button onclick="speakLast()" style="background:#444">🔊 Letzte laut vorlesen</button><button onclick="load()" style="background:#888">Reload</button></div><p class=small>Du schreibst: Browser ODER Documents/ZEMALA/*.txt (Samsung Notes). Alles landet in _kette.jsonl. Offline=1B 10s, Online=Gemini 2s. Akku-schonend.</p><script>let lastText=""; async function load(){let r=await fetch('/kette');let j=await r.json();let el=document.getElementById('log');if(!j.length){el.innerHTML='<i>bereit – schreib Wendeltreppe 3 Punkte</i>';return}el.innerHTML=j.map(e=>{lastText=e.output;return `<div style="border-bottom:1px solid #ddd;padding:8px 0"><b style="color:#0A2A5A">Du:</b> ${e.input}<br><b>Marie:</b> ${e.output}<br><span class=small>${e.hash.slice(0,16)} | ${e.mode} | ${e.metrics?.ms}ms | ${e.status}</span></div>`}).join('');el.scrollTop=el.scrollHeight} async function send(m){let q=document.getElementById('q');if(!q.value)return;await fetch('/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({prompt:q.value,mode:m})});q.value='';setTimeout(load,900)} function speakLast(){if(!lastText)return;let u=new SpeechSynthesisUtterance(lastText);u.lang='de-DE';speechSynthesis.speak(u); if(window.navigator.vibrate) navigator.vibrate(200);} load(); setInterval(load,3500);</script>"""
@app.route("/")
def idx(): return render_template_string(HTML)
@app.route("/kette")
def kette(): return jsonify([json.loads(l) for l in open(KETTE) if l.strip()][-60:])
@app.route("/ask",methods=["POST"])
def ask():
 d=request.get_json(); p=d.get("prompt","").strip(); ts=datetime.now().isoformat(); prev=last(); jid=datetime.now().strftime("%H%M%S_")+sha(p)[:4]
 (EIN/f"{jid}.json").write_text(json.dumps({"input":p,"ts":ts}),ensure_ascii=False)
 t0=time.time(); mode=""; out=""
 if online() and KEY.exists():
  g=call_gemini(f"Antworte resonant, kurz, fragend wenn Infos fehlen, max 180 Tokens, Wächter-Sprache erlaubt: {p}")
  if g: out=g; mode="online_gemini"
  else: out=call_local(p); mode="offline_1b_fallback"
 else: out=call_local(p); mode="offline_1b"
 ms=int((time.time()-t0)*1000)
 try: os.system(f'termux-tts-speak "{out[:400]}" 2>/dev/null &')
 except: pass
 entry={"id":jid,"ts":ts,"input":p,"output":out,"hash":sha(prev+p+out),"prevHash":prev,"mode":mode,"status":"ok","metrics":{"ms":ms}}
 open(KETTE,"a").write(json.dumps(entry,ensure_ascii=False)+"\n")
 open(AUS/f"{jid}.json","w").write(json.dumps(entry,ensure_ascii=False,indent=2))
 try: (EIN/f"{jid}.json").unlink()
 except: pass
 return jsonify(entry)
def watcher():
 while True:
  for fp in DOCS.glob("*.txt"):
   if "_done" in fp.name: continue
   try:
    txt=fp.read_text()[:3000]
    if not txt.strip(): continue
    print(f"DOCS {fp.name}")
    out=call_gemini(txt) if online() and KEY.exists() else call_local(txt)
    entry={"id":fp.stem,"ts":datetime.now().isoformat(),"input":txt[:200],"output":out,"hash":sha(txt+out),"prevHash":last(),"mode":"doc_auto","status":"ok","metrics":{"ms":0}}
    open(KETTE,"a").write(json.dumps(entry,ensure_ascii=False)+"\n")
    fp.rename(DOCS/f"{fp.stem}_done.txt")
   except Exception as e: print(e)
  time.sleep(6)
threading.Thread(target=watcher,daemon=True).start()
if __name__=="__main__": app.run(host="127.0.0.1",port=8765)
PY
echo "=== FINAL BEREIT ==="
echo "Key ablegen: echo 'AIza...' > ~/.gemini_key (optional, ohne = nur 1B lokal)"
echo "Dann: cd ~/z-resonanz && python resonanz.py"
echo "Browser: http://127.0.0.1:8765"
echo "Samsung Notes: Teilen -> Text -> nach Documents/ZEMALA/ speichern -> wird automatisch eingezogen"

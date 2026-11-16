import json
from pathlib import Path
p=Path.home()/"z-nova/_chronik.jsonl"
if not p.exists():
  print("Keine _chronik.jsonl")
  exit()
lines=p.read_text().splitlines()
print(f"\033[40m\033[33m════════ ZEMALA NOVA – {len(lines)} VERSIEGELUNGEN ════════\033[0m")
for line in lines[-10:]:
  try:
    e=json.loads(line)
    ts=e.get('ts','')[:19]
    h=(e.get('hash','')[:8])
    inn=(e.get('in') or '')[:70]
    out=(e.get('out') or '')[:160].replace('\n',' ')
    print(f"\033[33m[{ts}] {h}\033[0m {inn}\n \033[37m-> {out}\033[0m\n")
  except: pass

#!/usr/bin/env python3
# termux_map.py - scannt ausgewählte Pfade, Prozesse und tmux, erzeugt interaktive HTML-Übersicht
import os, json, subprocess, html, shutil, time
from pathlib import Path

BASE = Path.home()
OUT = BASE / "termux_map.html"
SCAN_PATHS = [BASE, BASE / "cluster", Path("/data/data/com.termux/files/home")]
MAX_DEPTH = 4

def safe_cmd(cmd):
    try:
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=5)
        return p.stdout.strip()
    except Exception:
        return ""

def scan_tree(root, depth=0):
    node = {"name": root.name or str(root), "path": str(root), "type":"dir", "size":0, "children":[]}
    if depth>MAX_DEPTH: return node
    try:
        with os.scandir(root) as it:
            for e in it:
                try:
                    if e.is_dir(follow_symlinks=False):
                        node["children"].append(scan_tree(Path(e.path), depth+1))
                    else:
                        sz = e.stat(follow_symlinks=False).st_size
                        node["children"].append({"name": e.name, "path": e.path, "type":"file", "size": sz})
                        node["size"] += sz
                except Exception:
                    continue
    except Exception:
        pass
    return node

def get_processes():
    out = safe_cmd("ps aux")
    lines = out.splitlines()
    procs = []
    if len(lines)>0:
        for l in lines[1:]:
            parts = l.split(None,10)
            if len(parts)>=11:
                user, pid, cpu, mem, vsz, rss, tty, stat, start, timec, cmd = parts
                procs.append({"pid":pid,"user":user,"cpu":cpu,"mem":mem,"cmd":cmd})
    return procs

def get_tmux():
    out = safe_cmd("tmux ls 2>/dev/null")
    sessions = []
    if out:
        for line in out.splitlines():
            sessions.append(line.strip())
    return sessions

def get_pkg_list():
    out = safe_cmd("pkg list-installed 2>/dev/null")
    if not out:
        out = safe_cmd("dpkg -l 2>/dev/null")
    return out.splitlines()

def disk_info():
    try:
        s = shutil.disk_usage(str(BASE))
        return {"total":s.total,"used":s.used,"free":s.free}
    except Exception:
        return {}

def build_report():
    report = {"generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "paths":[], "processes":[], "tmux":[], "packages":[], "disk":{}}
    for p in SCAN_PATHS:
        p = Path(p)
        if p.exists():
            report["paths"].append(scan_tree(p))
    report["processes"] = get_processes()
    report["tmux"] = get_tmux()
    report["packages"] = get_pkg_list()
    report["disk"] = disk_info()
    return report

def render_html(rep):
    js = "const data = " + json.dumps(rep) + ";"
    tpl = f\"\"\"<!doctype html>
<html><head><meta charset="utf-8"><title>Termux Map</title>
<style>
body{{font-family:system-ui,Segoe UI,Roboto,Arial;margin:12px}}
ul{{list-style:none;padding-left:18px}}
li.dir{{font-weight:600;cursor:pointer}}
li.file{{color:#444}}
pre{{background:#f6f6f6;padding:8px;border-radius:6px;overflow:auto}}
.search{{margin-bottom:8px}}
</style>
</head><body>
<h2>Termux Map</h2>
<div>Generated: {html.escape(rep['generated'])}</div>
<div class="search"><input id="q" placeholder="Filter name..." oninput="filter()" style="width:60%"></div>
<div id="tree"></div>
<h3>Processes</h3><pre id="procs"></pre>
<h3>tmux Sessions</h3><pre id="tmux"></pre>
<h3>Packages (first 200 lines)</h3><pre id="pkgs"></pre>
<script>{js}
function mkList(node){
  if(!node) return '';
  if(node.type==='file') return `<li class="file">${node.name} <small>(${node.size} bytes)</small></li>`;
  let s = `<li class="dir" onclick="this.classList.toggle('open');event.stopPropagation()">${node.name}</li><ul>`;
  if(node.children) for(let c of node.children) s+=mkList(c);
  s += '</ul>';
  return s;
}
document.getElementById('tree').innerHTML = data.paths.map(p=>'<h3>'+p.name+'</h3><ul>'+mkList(p)+'</ul>').join('');
document.getElementById('procs').textContent = data.processes.map(p=>`${p.pid} ${p.user} ${p.cpu}% ${p.mem}% ${p.cmd}`).join('\\n');
document.getElementById('tmux').textContent = data.tmux.join('\\n') || 'none';
document.getElementById('pkgs').textContent = data.packages.slice(0,200).join('\\n');
function filter(){
  let q = document.getElementById('q').value.toLowerCase();
  document.querySelectorAll('#tree li').forEach(li=>{
    if(li.textContent.toLowerCase().includes(q)) li.style.display='list-item'; else li.style.display='none';
  });
}
</script>
</body></html>\"\"\"
    return tpl

rep = build_report()
html_out = render_html(rep)
OUT.write_text(html_out, encoding="utf-8")
print("Wrote", OUT)

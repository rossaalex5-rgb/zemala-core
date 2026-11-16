#!/usr/bin/env python3
import os
import re
import shutil
import datetime

BASE = os.path.expanduser("~/cluster")
INBOX = os.path.join(BASE, "inbox")
LOG = os.path.join(BASE, "logs", "classify.log")
ALLOWED_CLUSTERS = {
    "IFR-Systemkern": "IFR-Systemkern",
    "Systemarchitektur": "Systemarchitektur",
    "Mesh / Gateways / Hoops": "Mesh-Gateways-Hoops",
    "Live-Versionen": "Live-Versionen",
    "U-IFR": "U-IFR",
    "System-Codex": "System-Codex",
    "Echte-Liste-Meta": "Echte-Liste-Meta"
}
META_KEYS = ["cluster", "module", "state", "source", "author", "trace_id"]

def ensure_dirs():
    os.makedirs(INBOX, exist_ok=True)
    os.makedirs(os.path.join(BASE, "logs"), exist_ok=True)
    os.makedirs(os.path.join(BASE, "quarantine"), exist_ok=True)
    for folder in ALLOWED_CLUSTERS.values():
        os.makedirs(os.path.join(BASE, folder), exist_ok=True)

def parse_metadata(path):
    meta = {}
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for _ in range(20):
                line = f.readline()
                if not line:
                    break
                m = re.match(r'^\s*#\s*([a-zA-Z0-9_\-]+)\s*:\s*(.+)$', line)
                if m:
                    key = m.group(1).strip().lower()
                    val = m.group(2).strip()
                    if key in META_KEYS:
                        meta[key] = val
    except Exception:
        pass
    return meta

def log(msg):
    ts = datetime.datetime.utcnow().isoformat() + "Z"
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"{ts} {msg}\n")

def classify_file(path):
    meta = parse_metadata(path)
    filename = os.path.basename(path)
    if "cluster" not in meta:
        dest_folder = os.path.join(BASE, "IFR-Systemkern")
        reason = "no_meta_cluster -> default IFR-Systemkern"
    else:
        cluster_key = meta["cluster"]
        if cluster_key in ALLOWED_CLUSTERS:
            dest_folder = os.path.join(BASE, ALLOWED_CLUSTERS[cluster_key])
            reason = f"cluster matched: {cluster_key}"
        else:
            dest_folder = os.path.join(BASE, "quarantine")
            reason = f"cluster unknown: {cluster_key} -> quarantine"
    dest_path = os.path.join(dest_folder, filename)
    shutil.move(path, dest_path)
    trace = meta.get("trace_id", "no-trace")
    state = meta.get("state", "Blueprint")
    log(f"MOVE file={filename} to={dest_path} cluster={meta.get('cluster','-')} state={state} trace={trace} reason={reason}")

def main():
    ensure_dirs()
    files = [os.path.join(INBOX, f) for f in os.listdir(INBOX) if os.path.isfile(os.path.join(INBOX, f))]
    if not files:
        log("RUN: no files in inbox")
        return
    for f in files:
        try:
            classify_file(f)
        except Exception as e:
            log(f"ERROR processing {f}: {e}")

if __name__ == "__main__":
    main()

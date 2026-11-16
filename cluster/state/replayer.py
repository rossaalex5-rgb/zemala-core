import os, json, sqlite3, datetime, tempfile, shutil, yaml

BASE = os.path.expanduser('~/cluster/state')
JOURNAL = os.path.join(BASE, 'changes.jsonl')
DB = os.path.join(BASE, 'state.db')
REG = os.path.join(BASE, 'registry.yaml')

def ensure_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute('CREATE TABLE IF NOT EXISTS nodes (id TEXT PRIMARY KEY, role TEXT, address TEXT, capabilities TEXT, last_seen TEXT)')
    cur.execute('CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT)')
    conn.commit()
    return conn

def replay():
    conn = ensure_db()
    if not os.path.exists(JOURNAL): return
    with open(JOURNAL,'r',encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line: continue
            try:
                entry = json.loads(line)
                cur = conn.cursor()
                op = entry.get('op')
                payload = entry.get('payload', {})
                if op == 'upsert_node':
                    cur.execute('REPLACE INTO nodes VALUES (?,?,?,?,?)', 
                        (payload.get('id'), payload.get('role'), payload.get('address'), ",".join(payload.get('capabilities',[])), entry.get('ts')))
                conn.commit()
            except: continue
    
    # Export Snapshot
    cur = conn.cursor()
    cur.execute('SELECT * FROM nodes')
    nodes = [{'id':r[0], 'role':r[1], 'address':r[2], 'caps':r[3].split(','), 'last':r[4]} for r in cur.fetchall()]
    snapshot = {'version':'v1', 'nodes':nodes, 'updated': datetime.datetime.utcnow().isoformat()}
    
    with open(REG, 'w') as f:
        yaml.dump(snapshot, f)

if __name__ == '__main__':
    replay()

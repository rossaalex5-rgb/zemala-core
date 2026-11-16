# -> Code einfügen, speichern mit Ctrl+O, Enter, Ctrl+X
#!/data/data/com.termux/files/usr/bin/env python3
import json
import uuid
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
from datetime import datetime

# --- MASTER-Blueprint laden ---
with open("master20.json", "r") as f:
    MASTER = json.load(f)

graph = MASTER["meta_tool_blueprint"]

# --- FastAPI Setup ---
app = FastAPI(title="MASTER-2.0 Orchestrator", version="Termux Runtime")

# --- Pydantic Models für API ---
class NodeUpdate(BaseModel):
    node_uuid: str
    new_status: str

class TriggerActivate(BaseModel):
    trigger_name: str
    node_uuid: Optional[str] = None

class ResourceAllocate(BaseModel):
    from_node: str
    to_node: str
    resources: List[str]

class ScenarioSimulate(BaseModel):
    scenario_name: str

# --- Hilfsfunktionen ---
def now_utc():
    return datetime.utcnow().isoformat() + "Z"

def find_node(node_uuid):
    # Suche in Haupt- und Subknoten
    for node in graph["nodes"]:
        if node["uuid"] == node_uuid:
            return node
        for sub in node.get("subnodes", []):
            if sub["uuid"] == node_uuid:
                return sub
    return None

def log_action(node_id, action_taken, status_before=None, status_after=None, resources_moved=None, reason=None):
    entry = {
        "timestamp": now_utc(),
        "node_id": node_id,
        "action_taken": action_taken,
        "status_before": status_before,
        "status_after": status_after,
        "resources_moved": resources_moved or [],
        "reason": reason
    }
    graph.setdefault("audit_log", []).append(entry)

def get_dependencies_status(node):
    deps = node.get("dependencies", [])
    statuses = {}
    for dep_uuid in deps:
        dep_node = find_node(dep_uuid)
        if dep_node:
            statuses[dep_uuid] = dep_node["status"]
        else:
            statuses[dep_uuid] = None
    return statuses

# --- Node Operationen ---
def update_node_status(node_uuid, new_status, reason="manual update"):
    node = find_node(node_uuid)
    if not node:
        raise HTTPException(status_code=404, detail="Node not found")
    old_status = node["status"]
    node["status"] = new_status
    log_action(node_uuid, "status_update", old_status, new_status, reason=reason)
    return node

# --- Trigger Engine ---
def activate_trigger(trigger_name, node_uuid=None):
    if trigger_name == "integrity_check_warning":
        if node_uuid:
            node = find_node(node_uuid)
            if node:
                deps_status = get_dependencies_status(node)
                if any(status != "03_completed" for status in deps_status.values()):
                    old_status = node["status"]
                    node["status"] = "01_active"
                    log_action(node_uuid, "integrity_check_warning", old_status, "01_active", reason="Dependencies not fulfilled")
                    return node
    elif trigger_name == "prioritize_resources":
        if node_uuid:
            target_node = find_node(node_uuid)
            if not target_node:
                raise HTTPException(status_code=404, detail="Target node not found")
            # Alle Ressourcen abziehen und neu zuweisen
            moved_resources = []
            for n_uuid, res in graph.get("resources", {}).items():
                if n_uuid != node_uuid:
                    moved_resources += res
                    graph["resources"][n_uuid] = []
            graph["resources"][node_uuid] = graph["resources"].get(node_uuid, []) + moved_resources
            log_action(node_uuid, "prioritize_resources", resources_moved=moved_resources, reason="Priority reallocation")
            return target_node
    else:
        raise HTTPException(status_code=400, detail="Trigger not recognized")
    return None

# --- Subnode Generator ---
def generate_subnode(parent_uuid):
    parent = find_node(parent_uuid)
    if not parent:
        raise HTTPException(status_code=404, detail="Parent node not found")
    new_uuid = str(uuid.uuid4())
    subnode = {
        "uuid": new_uuid,
        "status": "01_active",
        "priority": parent["priority"],
        "dependencies": []
    }
    parent.setdefault("subnodes", []).append(subnode)
    log_action(new_uuid, "subnode_generated", reason=f"Generated under {parent_uuid}")
    return subnode

# --- Scenario Simulation ---
def simulate_scenario(scenario_name):
    scenario = next((s for s in graph.get("simulation_scenarios", []) if s["name"] == scenario_name), None)
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found")
    for action in scenario["actions"]:
        for node in graph["nodes"]:
            if action == "integrity_check_warning":
                activate_trigger("integrity_check_warning", node["uuid"])
            elif action == "subnode_generation":
                generate_subnode(node["uuid"])
            elif action == "resource_reallocation":
                activate_trigger("prioritize_resources", node["uuid"])
            elif action == "cascade_release":
                # alle nachfolgenden Nodes aktivieren
                for n in graph["nodes"]:
                    update_node_status(n["uuid"], "01_active", reason="Cascade release")
    return {"scenario": scenario_name, "status": "executed"}

# --- API Endpoints ---
@app.get("/graph/status")
def api_graph_status():
    return graph

@app.get("/audit/log")
def api_audit_log():
    return graph.get("audit_log", [])

@app.get("/system/status")
def api_system_status():
    return {"status": graph.get("system_status", "[RUNNING]")}

@app.post("/node/update")
def api_node_update(update: NodeUpdate):
    return update_node_status(update.node_uuid, update.new_status)

@app.post("/trigger/activate")
def api_trigger(trigger: TriggerActivate):
    return activate_trigger(trigger.trigger_name, trigger.node_uuid)

@app.post("/resources/allocate")
def api_resources_allocate(allocation: ResourceAllocate):
    from_res = graph["resources"].get(allocation.from_node, [])
    if not all(r in from_res for r in allocation.resources):
        raise HTTPException(status_code=400, detail="Resource not available")
    for r in allocation.resources:
        from_res.remove(r)
    graph["resources"].setdefault(allocation.to_node, []).extend(allocation.resources)
    log_action(allocation.to_node, "resources_allocated", resources_moved=allocation.resources, reason=f"Moved from {allocation.from_node}")
    return {"status": "ok", "resources": allocation.resources}

@app.post("/simulate")
def api_simulate(scenario: ScenarioSimulate):
    return simulate_scenario(scenario.scenario_name)

# --- Termux Server Start ---
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

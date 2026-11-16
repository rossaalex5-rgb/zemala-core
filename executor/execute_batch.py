import json, sys, os
from datetime import datetime

SYSTEM_PROMPT_PATH = os.path.expanduser("~/config/system_prompt.txt")
SCHEMA_PATH = os.path.expanduser("~/config/task_schema.json")
LOG_DIR = os.path.expanduser("~/logs")

os.makedirs(LOG_DIR, exist_ok=True)

def validate_json(task_data):
    required_fields = ["task_id", "tasktype", "input", "allowed_actions", "outputformat", "allow_escalation"]
    for field in required_fields:
        if field not in task_data:
            return False, f"Missing field: {field}"
    return True, ""

def call_model(system_prompt, task_data):
    # Simulierter lokaler Modellaufruf
    try:
        result = {
            "task_id": task_data["task_id"],
            "status": "OK",
            "output": {"transformed": task_data["input"]}
        }
        if task_data.get("allow_escalation") and task_data["tasktype"] not in ["loganalysis","jsontransform","scriptgenerate"]:
            result = {
                "task_id": task_data["task_id"],
                "status": "ESCALATE",
                "reason": "Unknown tasktype",
                "suggested_model": "gemini"
            }
        return result
    except Exception as e:
        return {
            "task_id": task_data.get("task_id", "unknown"),
            "status": "ERROR",
            "reason": str(e)
        }

def log_result(task_result):
    timestamp = datetime.now().strftime("%Y%m%dT%H%M%S")
    logfile = os.path.join(LOG_DIR, f"{timestamp}_{task_result['task_id']}.json")
    with open(logfile, "w") as f:
        json.dump(task_result, f, indent=2)
    print(f"Logged: {logfile}")

def main():
    task_folder = os.path.expanduser("~/tasks")
    system_prompt = open(SYSTEM_PROMPT_PATH).read()

    for fname in os.listdir(task_folder):
        if not fname.endswith(".json"):
            continue
        task_path = os.path.join(task_folder, fname)
        with open(task_path) as f:
            task_data = json.load(f)

        valid, msg = validate_json(task_data)
        if not valid:
            result = {"task_id": task_data.get("task_id","unknown"), "status": "ERROR", "reason": msg}
        else:
            result = call_model(system_prompt, task_data)

        print(json.dumps(result, indent=2))
        log_result(result)

if __name__ == "__main__":
    main()

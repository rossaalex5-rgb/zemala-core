import json, sys, os

SYSTEM_PROMPT_PATH = os.path.expanduser("~/config/system_prompt.txt")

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

def main():
    if len(sys.argv) < 2:
        print("ERROR: Task file not specified")
        return

    task_file = sys.argv[1]
    if not os.path.exists(task_file):
        print("ERROR: Task file not found")
        return

    with open(task_file) as f:
        task_data = json.load(f)

    valid, msg = validate_json(task_data)
    if not valid:
        print(json.dumps({"status": "ERROR", "reason": msg}))
        return

    if not os.path.exists(SYSTEM_PROMPT_PATH):
        print(json.dumps({"status": "ERROR", "reason": "System prompt not found"}))
        return

    system_prompt = open(SYSTEM_PROMPT_PATH).read()
    output = call_model(system_prompt, task_data)
    print(json.dumps(output, indent=2))

if __name__ == "__main__":
    main()

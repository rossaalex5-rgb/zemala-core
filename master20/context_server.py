from fastapi import FastAPI
from pydantic import BaseModel
import json
import uvicorn

app = FastAPI()
CONTEXT_FILE = "master_context.json"

class ContextUpdate(BaseModel):
    checkpoint: str

@app.get("/context")
def get_context():
    try:
        with open(CONTEXT_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"checkpoint": None}

@app.post("/context")
def set_context(update: ContextUpdate):
    with open(CONTEXT_FILE, "w") as f:
        json.dump({"checkpoint": update.checkpoint}, f)
    return {"status": "updated", "checkpoint": update.checkpoint}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

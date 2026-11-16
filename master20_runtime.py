import json
from fastapi import FastAPI

app = FastAPI()

@app.get("/graph/status")
def graph_status():
    with open("master20.json", "r") as f:
        master = json.load(f)
    return master

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

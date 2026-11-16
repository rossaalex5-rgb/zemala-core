from flask import Flask, jsonify
import os

app = Flask(__name__)

FILES = {
    "cell":    os.path.expanduser("~/.ifr_cell"),
    "kernel":  os.path.expanduser("~/.ifr_kernel"),
    "loop":    os.path.expanduser("~/.ifr_loop"),
    "meta":    os.path.expanduser("~/.ifr_meta"),
    "presence":os.path.expanduser("~/.ifr_presence"),
    "start":   os.path.expanduser("~/.ifr_start"),
    "state":   os.path.expanduser("~/.ifr_state"),
    "system":  os.path.expanduser("~/.ifr_system"),
}

def read_file(path):
    if not os.path.exists(path):
        return None
    with open(path, "r") as f:
        return f.read().strip()

@app.route("/ifr/all")
def all_states():
    return jsonify({k: read_file(v) for k, v in FILES.items()})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8080)

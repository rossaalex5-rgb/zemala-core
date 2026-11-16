#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import json
import time
import requests

BASISORDNER = "/interner speicher/gpt_projekte/abgabe/jsons"
LOG_FILE = "/interner speicher/gpt_projekte/abgabe/posted_files.log"

WEBHOOKS = {
    "general": "https://discord.com/api/webhooks/xxxx/general",
    "alerts": "https://discord.com/api/webhooks/xxxx/alerts"
}

def get_channel(json_data):
    return json_data.get("channel", "general")

def post_to_discord(json_data):
    channel = get_channel(json_data)
    webhook_url = WEBHOOKS.get(channel)
    if not webhook_url:
        print(f"[WARN] Kein Webhook für Kanal '{channel}' definiert.")
        return False
    payload = json.dumps(json_data)
    headers = {"Content-Type": "application/json"}
    try:
        response = requests.post(webhook_url, data=payload, headers=headers)
        if response.status_code == 204:
            print(f"[OK] Nachricht an {channel} gepostet.")
            return True
        else:
            print(f"[FEHLER] Status {response.status_code}: {response.text}")
            return False
    except Exception as e:
        print(f"[EXCEPTION] {e}")
        return False

def load_posted_files():
    if not os.path.exists(LOG_FILE):
        return set()
    with open(LOG_FILE, "r") as f:
        return set(line.strip() for line in f.readlines())

def save_posted_file(filename):
    with open(LOG_FILE, "a") as f:
        f.write(f"{filename}\n")

def watcher():
    posted_files = load_posted_files()
    print("[INFO] Watcher gestartet...")

    while True:
        for filename in os.listdir(BASISORDNER):
            if not filename.endswith(".json"):
                continue
            filepath = os.path.join(BASISORDNER, filename)
            if filename in posted_files:
                continue
            try:
                with open(filepath, "r") as f:
                    data = json.load(f)
            except json.JSONDecodeError:
                print(f"[WARN] Datei {filename} kein gültiges JSON.")
                continue
            if not data.get("AUTO_OK", False):
                print(f"[INFO] Datei {filename} hat kein AUTO_OK, übersprungen.")
                continue
            if post_to_discord(data):
                save_posted_file(filename)
                posted_files.add(filename)
        time.sleep(2)

if __name__ == "__main__":
    watcher()

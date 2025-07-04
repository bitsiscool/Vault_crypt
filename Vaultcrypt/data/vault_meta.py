# core/vaultmeta.py

import json
import os
from datetime import datetime, timedelta

META_PATH = "data/vaultmeta.json"

# Ensure meta file exists
def init_meta():
    os.makedirs("data", exist_ok=True)
    if not os.path.exists(META_PATH):
        with open(META_PATH, 'w') as f:
            json.dump({}, f)

# Load vault metadata
def load_meta():
    with open(META_PATH, 'r') as f:
        return json.load(f)

# Save updated metadata
def save_meta(meta):
    with open(META_PATH, 'w') as f:
        json.dump(meta, f, indent=4)

# Add a new entry to vaultmeta
def add_file_entry(filename, original_name, auto_delete_days=14):
    init_meta()
    meta = load_meta()

    now = datetime.now().isoformat()
    meta[filename] = {
        "original_name": original_name,
        "encrypted_on": now,
        "last_accessed": now,
        "auto_delete_after_days": auto_delete_days
    }

    save_meta(meta)
    print(f"[META] Added metadata for: {filename}")

# Update last accessed time
def update_access_time(filename):
    init_meta()
    meta = load_meta()
    if filename in meta:
        meta[filename]["last_accessed"] = datetime.now().isoformat()
        save_meta(meta)

# Check if any file should be auto-deleted
def get_expired_files():
    expired = []
    now = datetime.now()
    meta = load_meta()

    for filename, info in meta.items():
        last_access = datetime.fromisoformat(info["last_accessed"])
        expiry = last_access + timedelta(days=info["auto_delete_after_days"])
        if now > expiry:
            expired.append(filename)

    return expired

# Remove an entry when file is deleted
def remove_entry(filename):
    meta = load_meta()
    if filename in meta:
        del meta[filename]
        save_meta(meta)
        print(f"[META] Removed metadata for: {filename}")

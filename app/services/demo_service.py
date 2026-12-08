"""
Demo only: Keeps seeded miners showing as on duty during presentations.

Wearables would normally keeps their readings fresh. In demo mode this module
does that by refreshing the timestamp on each demo miner's latest snapshot.
Vitals, statuses and alerts are not changed.
"""

import threading
import time
from datetime import datetime, timezone

from app.config import DEMO_HEARTBEAT_SECONDS, DEMO_OFF_DUTY_IDS, READINGS_FILE
from app.storage import update

def refreshed_demo_timestamps() -> int:
    now = datetime.now(timezone.utc).isoformat()
    refreshed = 0
    
    def _mutate(snapshot: dict):
        nonlocal refreshed
        snapshots = snapshot or {}
        for emp_id, snap in snapshots.items():
            if emp_id in DEMO_OFF_DUTY_IDS:
                continue
            snap["timestamp"] = now
            refreshed += 1
        return snapshots
    
    update(READINGS_FILE, _mutate)
    return refreshed

def _heartbeat_loop():
    while True:
        try:
            refreshed_demo_timestamps()
        except Exception as e:
            print(f"[demo] heartbeat failed: {e}")
        time.sleep(DEMO_HEARTBEAT_SECONDS)

def start_demo_heartbeat():
    """Refresh once now, then keep refreshing in the background."""
    refreshed_demo_timestamps()
    thread = threading.Thread(target=_heartbeat_loop, name="demo-heartbeat", daemon=True)
    thread.start()
    print(f"[demo] heartbeat running every {DEMO_HEARTBEAT_SECONDS}s")
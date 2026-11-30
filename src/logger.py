import os
import json
from datetime import datetime
from typing import Dict, Any, List

LOG_FILE = "logs/run_history.json"


def log_interaction(entry: Dict[str, Any]) -> None:
    """Append a structured telemetry record to logs/run_history.json."""
    os.makedirs("logs", exist_ok=True)
    history: List[Dict[str, Any]] = []

    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            try:
                history = json.load(f)
            except json.JSONDecodeError:
                history = []

    entry["timestamp"] = datetime.now().isoformat(timespec="seconds")
    history.append(entry)

    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)


def load_logs() -> List[Dict[str, Any]]:
    """Read all logged evaluation runs."""
    if not os.path.exists(LOG_FILE):
        return []
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        return json.load(f)
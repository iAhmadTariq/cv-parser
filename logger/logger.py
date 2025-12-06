import json
import os

def append_log_entry(log_entry, log_file="cleaning_logs/cleaning_log.json"):
    # Ensure folder exists
    os.makedirs(os.path.dirname(log_file), exist_ok=True)

    # Load existing log (if file exists)
    if os.path.exists(log_file):
        with open(log_file, "r", encoding="utf-8") as f:
            try:
                cleaning_log = json.load(f)
            except json.JSONDecodeError:
                cleaning_log = []  # corrupted file fallback
    else:
        cleaning_log = []

    # Append the new entry
    cleaning_log.append(log_entry)

    # Save back to file
    with open(f"logs/{log_file}", "w", encoding="utf-8") as f:
        json.dump(cleaning_log, f, indent=4, ensure_ascii=False)

    return cleaning_log

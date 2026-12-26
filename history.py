import json
from datetime import datetime
from pathlib import Path

# Anchored to this file, not the process working directory, so history
# lands in the same place no matter where the server is launched from.
HISTORY_FILE = Path(__file__).with_name("prompts_history.json")


def save_prompt(user_input, generated_prompt, category):
    history = []

    if HISTORY_FILE.exists():
        try:
            history = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            history = []

    record = {
        "timestamp": datetime.now().isoformat(),
        "user_input": user_input,
        "category": category,
        "generated_prompt": generated_prompt,
    }

    history.append(record)

    HISTORY_FILE.write_text(
        json.dumps(history, indent=4, ensure_ascii=False),
        encoding="utf-8",
    )

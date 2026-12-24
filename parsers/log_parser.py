from pathlib import Path
import re

# Matches VMware ISO-8601 timestamps at the start of a log line
TIMESTAMP_RE = re.compile(r"^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})")

# Matches common fault indicators (case-insensitive)
ALERT_RE = re.compile(
    r"\b(error|warning|failed|panic|corrupt|disconnect(?:ed)?)\b",
    re.IGNORECASE,
)


def parse_vmware_log(vm_dir: Path, max_alerts: int = 25) -> dict:
    """Scan vmware.log inside a VM directory for timestamps and fault lines."""
    log_path = vm_dir / "vmware.log"
    result = {
        "log_found": False,
        "first_timestamp": "unknown",
        "last_timestamp": "unknown",
        "alert_count": 0,
        "alerts": [],
    }

    if not log_path.exists():
        return result

    result["log_found"] = True
    seen_messages = set()

    with log_path.open("r", encoding="utf-8-sig", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            ts_match = TIMESTAMP_RE.match(line)
            if ts_match:
                ts = ts_match.group(1)
                if result["first_timestamp"] == "unknown":
                    result["first_timestamp"] = ts
                result["last_timestamp"] = ts

            if ALERT_RE.search(line):
                result["alert_count"] += 1
                # Deduplicate identical messages after the timestamp
                message_body = line.split("|", 1)[-1].strip()
                if message_body not in seen_messages and len(result["alerts"]) < max_alerts:
                    seen_messages.add(message_body)
                    result["alerts"].append(line)

    return result


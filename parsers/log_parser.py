from pathlib import Path
import re

TIMESTAMP_RE = re.compile(r"^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})")

ALERT_RE = re.compile(
    r"\b(error|warning|failed|panic|corrupt|disconnect(?:ed)?|access is denied)\b",
    re.IGNORECASE,
)

CRITICAL_INFO_RE = re.compile(
    r"\b(access is denied|panic|corrupt|out of memory)\b",
    re.IGNORECASE,
)

NOISE_RE = re.compile(
    r"(PowerOn$|Vulkan Renderer:|lock chains|USBArbLib:|NVRAMMGR: No valid NVRAM)",
    re.IGNORECASE,
)


def _extract_message_body(line: str) -> str:
    """Strip timestamps and thread headers so identical alerts deduplicate cleanly."""
    if "] " in line:
        return line.split("] ", 1)[1].strip()
    if " - " in line:
        return line.split(" - ", 1)[1].strip()
    return line.split("|", 1)[-1].strip()


def parse_vmware_log(vm_dir: Path, max_alerts: int = 25) -> dict:
    """Scan vmware.log inside a VM directory for timestamps and actionable fault lines."""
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

            if not ALERT_RE.search(line):
                continue

            # Skip routine -INFO lines unless they indicate a real host/file fault
            if " -INFO " in line and not CRITICAL_INFO_RE.search(line):
                continue

            # Skip benign VMware startup warnings
            if NOISE_RE.search(line):
                continue

            result["alert_count"] += 1
            message_body = _extract_message_body(line)
            if message_body not in seen_messages and len(result["alerts"]) < max_alerts:
                seen_messages.add(message_body)
                result["alerts"].append(line)

    return result

from datetime import date
from pathlib import Path
import re


def _safe_filename(name: str) -> str:
    """Strip characters that are invalid in Windows/Obsidian filenames."""
    return re.sub(r'[<>:"/\\|?*]', "-", name).strip()


def build_inventory_note(vm_info: dict, log_info: dict) -> str:
    """Render an Obsidian Markdown inventory note for a single VM."""
    today = date.today().isoformat()
    nic_rows = "\n".join(
        f"| `{k}` | `{v}` |" for k, v in sorted(vm_info["nics"].items())
    ) or "| *(none detected)* | - |"

    return f"""---
type: vm-inventory
tags: [homelab, vmware, inventory]
guest_os: "{vm_info['guest_os']}"
ram_mb: {vm_info['ram_mb']}
vcpus: {vm_info['vcpus']}
last_log_activity: "{log_info['last_timestamp']}"
updated: {today}
---

# {vm_info['name']}

## Hardware & Path
| Property | Value |
|---|---|
| **Guest OS** | `{vm_info['guest_os']}` |
| **Memory** | {vm_info['ram_mb']} MB |
| **vCPUs** | {vm_info['vcpus']} |
| **Host Directory** | `{vm_info['path']}` |
| **Last Log Activity** | `{log_info['last_timestamp']}` |
| **Log Alerts Found** | {log_info['alert_count']} |

## Network Adapters
| Adapter Setting | Value |
|---|---|
{nic_rows}

## Notes & Runbooks
- Related runbooks:
"""


def build_inbox_digest(vm_reports: list[tuple[dict, dict]]) -> str:
    """Render a dated troubleshooting digest for Obsidian's 00-Inbox/ folder."""
    today = date.today().isoformat()
    lines = [
        "---",
        "type: log-digest",
        "tags: [homelab, vmware, inbox]",
        f"created: {today}",
        "---",
        "",
        f"# VMware Log Digest - {today}",
        "",
    ]

    flagged = [(vm, log) for vm, log in vm_reports if log["alert_count"] > 0]
    if not flagged:
        lines.append("No errors or warnings detected across scanned VMs.")
        return "\n".join(lines) + "\n"

    for vm, log in flagged:
        safe_name = _safe_filename(vm["name"])
        lines.append(f"## [[{safe_name}]] ({log['alert_count']} total alerts)")
        lines.append(f"- **Last Activity:** `{log['last_timestamp']}`")
        lines.append("- **Sampled Alerts:**")
        for alert in log["alerts"]:
            lines.append(f"  - `{alert}`")
        lines.append("")

    return "\n".join(lines) + "\n"


def write_obsidian_outputs(
    vm_reports: list[tuple[dict, dict]],
    vault_dir: Path,
    dry_run: bool = False,
) -> list[Path]:
    """Write inventory notes to 10-Inventory/ and the digest to 00-Inbox/."""
    inventory_dir = vault_dir / "10-Inventory"
    inbox_dir = vault_dir / "00-Inbox"
    written_files = []

    if not dry_run:
        inventory_dir.mkdir(parents=True, exist_ok=True)
        inbox_dir.mkdir(parents=True, exist_ok=True)

    for vm_info, log_info in vm_reports:
        note_path = inventory_dir / f"{_safe_filename(vm_info['name'])}.md"
        if not dry_run:
            note_path.write_text(build_inventory_note(vm_info, log_info), encoding="utf-8")
        written_files.append(note_path)

    digest_path = inbox_dir / f"VMware-Log-Report-{date.today().isoformat()}.md"
    if not dry_run:
        digest_path.write_text(build_inbox_digest(vm_reports), encoding="utf-8")
    written_files.append(digest_path)

    return written_files

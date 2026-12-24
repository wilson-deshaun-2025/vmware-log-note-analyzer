@"
from pathlib import Path


def parse_vmx(vmx_path: Path) -> dict:
    """Parse key = "value" pairs from a VMware .vmx configuration file."""
    config = {}
    with vmx_path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            config[key.strip()] = value.strip().strip('"')
    return config


def summarize_vm(vmx_path: Path) -> dict:
    """Extract key inventory fields from a parsed .vmx dictionary."""
    raw = parse_vmx(vmx_path)

    nics = {
        k: v
        for k, v in raw.items()
        if k.startswith("ethernet") and k.endswith(("connectionType", "vnet"))
    }

    return {
        "name": raw.get("displayName", vmx_path.stem),
        "guest_os": raw.get("guestOS", "unknown"),
        "ram_mb": raw.get("memsize", "unknown"),
        "vcpus": raw.get("numvcpus", "1"),
        "nics": nics,
        "path": str(vmx_path.parent),
    }
"@ | Set-Content -Path "parsers\vmx_parser.py" -Encoding UTF8

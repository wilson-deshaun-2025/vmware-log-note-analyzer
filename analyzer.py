import argparse
from pathlib import Path
import sys

from generators.obsidian_md import write_obsidian_outputs
from parsers.log_parser import parse_vmware_log
from parsers.vmx_parser import summarize_vm


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Scan VMware Workstation VMs and generate Obsidian inventory and log digest notes."
    )
    parser.add_argument(
        "--vm-dir",
        type=Path,
        required=True,
        help="Root directory containing your VMware Workstation VM folders.",
    )
    parser.add_argument(
        "--vault-dir",
        type=Path,
        required=True,
        help="Path to your Obsidian vault root (writes to 10-Inventory/ and 00-Inbox/).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Scan VMs and preview output paths without creating or modifying files.",
    )
    parser.add_argument(
        "--max-alerts",
        type=int,
        default=25,
        help="Maximum deduplicated alerts to record per VM (default: 25).",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()

    if not args.vm_dir.exists() or not args.vm_dir.is_dir():
        print(f"[ERROR] VM directory not found: {args.vm_dir}", file=sys.stderr)
        return 1

    vmx_files = sorted(args.vm_dir.rglob("*.vmx"))
    if not vmx_files:
        print(f"[WARN] No .vmx files found under: {args.vm_dir}")
        return 0

    vm_reports = []
    print(f"Found {len(vmx_files)} VM(s) in {args.vm_dir}:\n")

    for vmx_file in vmx_files:
        vm_info = summarize_vm(vmx_file)
        log_info = parse_vmware_log(vmx_file.parent, max_alerts=args.max_alerts)
        vm_reports.append((vm_info, log_info))

        print(
            f"  - {vm_info['name']} "
            f"| OS: {vm_info['guest_os']} "
            f"| RAM: {vm_info['ram_mb']} MB "
            f"| Alerts: {log_info['alert_count']}"
        )

    written_files = write_obsidian_outputs(
        vm_reports=vm_reports,
        vault_dir=args.vault_dir,
        dry_run=args.dry_run,
    )

    mode = "DRY RUN - would write" if args.dry_run else "Wrote"
    print(f"\n{mode} {len(written_files)} file(s):")
    for path in written_files:
        print(f"  -> {path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

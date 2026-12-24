# VMware Log & Note Analyzer

A zero-dependency Python CLI tool that audits local VMware Workstation virtual machines and automatically generates structured **Obsidian Markdown** inventory notes and daily troubleshooting digests.

## Why I Built This
Managing multi-VM cybersecurity home labs (Active Directory, pfSense, Kali Linux, and SIEM nodes) creates constant documentation drift—RAM allocations change, NICs switch between NAT and isolated LAN segments, and hypervisor errors get buried in `vmware.log`. This tool automates lab inventory tracking and surfaces VMware runtime faults directly inside an Obsidian vault.

## Features
- **Zero External Dependencies:** Built strictly with the Python standard library (`pathlib`, `re`, `argparse`, `datetime`).
- **Automated `.vmx` Inventory Parsing:** Recursively extracts VM display names, guest OS, RAM, vCPUs, and network adapter configurations (`NAT`, `custom`/`VMnet`).
- **Log Fault Extraction & Deduplication:** Parses `vmware.log` for ISO-8601 activity timestamps and filters for errors, warnings, failures, and adapter disconnects without repeating noisy duplicate lines.
- **Obsidian-Native Output:** Generates YAML frontmatter (ready for Obsidian Dataview/search), Markdown specs tables in `10-Inventory/`, and a dated triage report with `[[Wikilinks]]` in `00-Inbox/`.
- **Safe Preview Mode:** Includes a `--dry-run` flag to verify target paths before writing files.

## Project Structure
```text
vmware-log-note-analyzer/
├── analyzer.py              # CLI entry point (argparse)
├── parsers/
│   ├── vmx_parser.py        # Parses VMware .vmx hardware & NIC configs
│   └── log_parser.py        # Extracts timestamps & deduplicated faults from vmware.log
├── generators/
│   └── obsidian_md.py       # Renders Obsidian YAML frontmatter, tables, and digests
├── sample_data/             # Sanitized .vmx and vmware.log files for immediate testing
└── README.md

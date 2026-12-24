from pathlib import Path
import unittest

from parsers.log_parser import parse_vmware_log
from parsers.vmx_parser import parse_vmx, summarize_vm

SAMPLE_VM_DIR = Path(__file__).resolve().parent.parent / "sample_data" / "LAB-DC01"
SAMPLE_VMX = SAMPLE_VM_DIR / "LAB-DC01.vmx"


class TestVmxParser(unittest.TestCase):
    def test_parse_vmx_extracts_key_values(self):
        config = parse_vmx(SAMPLE_VMX)
        self.assertEqual(config.get("displayName"), "LAB-DC01")
        self.assertEqual(config.get("memsize"), "4096")

    def test_summarize_vm_extracts_specs_and_nics(self):
        summary = summarize_vm(SAMPLE_VMX)
        self.assertEqual(summary["name"], "LAB-DC01")
        self.assertEqual(summary["guest_os"], "windows2022srvNext-64")
        self.assertEqual(summary["ram_mb"], "4096")
        self.assertEqual(summary["vcpus"], "2")
        self.assertEqual(summary["nics"].get("ethernet0.connectionType"), "custom")
        self.assertEqual(summary["nics"].get("ethernet0.vnet"), "VMnet2")
        self.assertEqual(summary["nics"].get("ethernet1.connectionType"), "nat")


class TestLogParser(unittest.TestCase):
    def test_parse_vmware_log_extracts_timestamps_and_alerts(self):
        result = parse_vmware_log(SAMPLE_VM_DIR)
        self.assertTrue(result["log_found"])
        self.assertEqual(result["first_timestamp"], "2026-12-24T14:00:01")
        self.assertEqual(result["last_timestamp"], "2026-12-24T14:30:00")
        self.assertEqual(result["alert_count"], 3)
        self.assertGreaterEqual(len(result["alerts"]), 2)

    def test_parse_vmware_log_missing_file(self):
        missing_dir = SAMPLE_VM_DIR / "does_not_exist"
        result = parse_vmware_log(missing_dir)
        self.assertFalse(result["log_found"])
        self.assertEqual(result["alert_count"], 0)
        self.assertEqual(result["alerts"], [])


if __name__ == "__main__":
    unittest.main()

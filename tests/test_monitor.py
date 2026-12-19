import unittest
from unittest.mock import patch

import monitor


class TestNetworkMonitor(unittest.TestCase):

    def test_parse_targets(self):
        result = monitor.parse_targets(
            "127.0.0.1, google.com\n8.8.8.8"
        )
        self.assertEqual(
            result,
            ["127.0.0.1", "google.com", "8.8.8.8"]
        )

    def test_duplicate_targets_removed(self):
        result = monitor.parse_targets(
            "127.0.0.1, google.com, 127.0.0.1"
        )
        self.assertEqual(
            result,
            ["127.0.0.1", "google.com"]
        )

    def test_empty_targets(self):
        self.assertEqual(monitor.parse_targets(""), [])

    def test_valid_targets(self):
        for target in [
            "127.0.0.1",
            "8.8.8.8",
            "google.com",
            "::1"
        ]:
            with self.subTest(target=target):
                self.assertTrue(monitor.is_valid_target(target))

    def test_invalid_targets(self):
        for target in [
            "999.999.999.999",
            "hello world",
            "",
            "192.168.1.1.1"
        ]:
            with self.subTest(target=target):
                self.assertFalse(monitor.is_valid_target(target))

    def test_packet_loss_calculation(self):
        output = (
            "3 packets transmitted, 2 received, "
            "33.3% packet loss"
        )
        result = monitor.parse_ping_output(output, 0, 3)

        self.assertEqual(result["sent"], 3)
        self.assertEqual(result["received"], 2)
        self.assertEqual(result["packet_loss_pct"], 33.3)

    def test_windows_ping_output(self):
        output = (
            "Packets: Sent = 4, Received = 4, "
            "Lost = 0 (0% loss)"
        )
        result = monitor.parse_ping_output(output, 0, 4)

        self.assertEqual(result["packet_loss_pct"], 0.0)
        self.assertEqual(result["received"], 4)

    @patch("monitor.ping_target")
    def test_unavailable_device_alert(self, mock_ping):
        mock_ping.return_value = {
            "availability": "DOWN",
            "sent": 3,
            "received": 0,
            "packet_loss_pct": 100.0,
            "avg_delay_ms": None,
            "details": "No ping replies received."
        }

        records, alerts = monitor.run_monitoring_cycle(
            ["192.0.2.1"],
            ping_count=3
        )

        self.assertEqual(records[0]["availability"], "DOWN")
        self.assertTrue(
            any(a["alert"] == "DEVICE_UNAVAILABLE" for a in alerts)
        )

    @patch("monitor.ping_target")
    def test_high_latency_alert(self, mock_ping):
        mock_ping.return_value = {
            "availability": "UP",
            "sent": 3,
            "received": 3,
            "packet_loss_pct": 0.0,
            "avg_delay_ms": 250.0,
            "details": "Ping replies received."
        }

        records, alerts = monitor.run_monitoring_cycle(
            ["127.0.0.1"],
            delay_threshold_ms=150
        )

        self.assertTrue(
            any(a["alert"] == "HIGH_DELAY" for a in alerts)
        )


if __name__ == "__main__":
    unittest.main()

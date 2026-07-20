"""Tests for beacon_stats client using a mock HTTP server."""

import json
import threading
import unittest
from http.server import HTTPServer, BaseHTTPRequestHandler

from beacon_stats.client import BeaconClient, BeaconAPIError
from beacon_stats.models import ValidatorInfo, ValidatorPerformance, NetworkStats


MOCK_VALIDATOR = {
    "data": {
        "validatorindex": 123456,
        "pubkey": "0xabcdef1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef12",
        "status": "active_online",
        "activationepoch": 150000,
        "balance": 32500000000,
        "effectivebalance": 32000000000,
    }
}

MOCK_PERFORMANCE = {
    "data": {
        "attestation_head_assignments": 950,
        "attestation_source_assignments": 960,
        "attestation_target_assignments": 955,
        "proposals_assigned": 5,
        "proposals_missed": 1,
        "proposals_proposed": 4,
        "income_1d": 1200000,
        "income_7d": 8500000,
        "income_31d": 35000000,
        "income_total": 500000000,
    }
}

MOCK_NETWORK = {
    "data": {
        "epoch": 300000,
        "slotscount": 9600000,
        "validatorscount": 1000000,
        "totalvalidatorbalance": 32000000000000000,
        "averagevalidatorbalance": 32000000000,
        "globalparticipationrate": 0.9987,
    }
}

MOCK_ATTESTATIONS = {
    "data": [
        {"epoch": 300000, "slot": 100, "status": 1},
        {"epoch": 299999, "slot": 99, "status": 1},
    ]
}

MOCK_PROPOSALS = {
    "data": [
        {"slot": 9500000, "blockroot": "0x" + "aa" * 32, "status": 1, "graffiti": ""},
    ]
}


class MockHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        responses = {
            "/validator/123456": MOCK_VALIDATOR,
            "/validator/123456/performance": MOCK_PERFORMANCE,
            "/validator/123456/attestations": MOCK_ATTESTATIONS,
            "/validator/123456/proposals": MOCK_PROPOSALS,
            "/epoch/latest": MOCK_NETWORK,
        }
        # Strip query params for matching
        path = self.path.split("?")[0]
        if path in responses:
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(responses[path]).encode())
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass  # suppress logs


class TestBeaconClient(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), MockHandler)
        cls.port = cls.server.server_address[1]
        cls.server_thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.server_thread.start()
        cls.client = BeaconClient(base_url=f"http://127.0.0.1:{cls.port}")

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def test_get_validator(self):
        v = self.client.get_validator("123456")
        self.assertIsInstance(v, ValidatorInfo)
        self.assertEqual(v.validator_index, 123456)
        self.assertEqual(v.status, "active_online")
        self.assertEqual(v.balance_gwei, 32500000000)

    def test_get_performance(self):
        p = self.client.get_validator_performance(123456)
        self.assertIsInstance(p, ValidatorPerformance)
        self.assertEqual(p.attestations_head, 950)
        self.assertEqual(p.proposals_success, 4)
        self.assertEqual(p.income_gwei_1d, 1200000)

    def test_get_network_stats(self):
        n = self.client.get_network_stats()
        self.assertIsInstance(n, NetworkStats)
        self.assertEqual(n.active_validators, 1000000)
        self.assertEqual(n.current_epoch, 300000)

    def test_get_attestations(self):
        items = self.client.get_validator_attestations(123456)
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["status"], 1)

    def test_get_proposals(self):
        items = self.client.get_validator_proposals(123456)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["status"], 1)

    def test_404_raises_error(self):
        with self.assertRaises(BeaconAPIError):
            self.client.get_validator("999999")

    def test_api_key_header(self):
        client = BeaconClient(base_url=f"http://127.0.0.1:{self.port}", api_key="test-key")
        self.assertEqual(client._build_headers()["Authorization"], "Bearer test-key")


if __name__ == "__main__":
    unittest.main()

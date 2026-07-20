"""Beaconcha.in API client for Ethereum beacon chain data."""

import json
import urllib.request
import urllib.error
from typing import Optional

from .models import (
    ValidatorInfo,
    ValidatorPerformance,
    NetworkStats,
)


class BeaconAPIError(Exception):
    """Raised when the Beaconcha.in API returns an error."""

    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        super().__init__(f"API error {status_code}: {message}")


class BeaconClient:
    """Client for the Beaconcha.in REST API."""

    DEFAULT_BASE_URL = "https://beaconcha.in/api/v1"

    def __init__(self, base_url: Optional[str] = None, api_key: Optional[str] = None):
        self.base_url = (base_url or self.DEFAULT_BASE_URL).rstrip("/")
        self.api_key = api_key

    def _build_headers(self) -> dict:
        headers = {
            "Accept": "application/json",
            "User-Agent": "beacon-stats/0.1.0",
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def _get(self, path: str) -> dict:
        url = f"{self.base_url}{path}"
        req = urllib.request.Request(url, headers=self._build_headers())
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            body = e.read().decode() if e.fp else ""
            raise BeaconAPIError(e.code, body) from e
        except urllib.error.URLError as e:
            raise ConnectionError(f"Failed to connect to {url}: {e.reason}") from e

        if isinstance(data, dict) and data.get("status") == "ERROR":
            raise BeaconAPIError(0, data.get("message", "Unknown error"))
        return data

    def get_validator(self, index_or_pubkey: str) -> ValidatorInfo:
        """Get validator info by index number or 0x-prefixed pubkey."""
        data = self._get(f"/validator/{index_or_pubkey}")
        d = data["data"] if "data" in data else data
        return ValidatorInfo(
            validator_index=d["validatorindex"],
            pubkey=d["pubkey"],
            status=d.get("status", "unknown"),
            activation_epoch=d.get("activationepoch", 0),
            balance_gwei=d.get("balance", 0),
            effective_balance_gwei=d.get("effectivebalance", 0),
        )

    def get_validator_performance(self, index: int) -> ValidatorPerformance:
        """Get performance stats for a validator index."""
        data = self._get(f"/validator/{index}/performance")
        d = data["data"] if "data" in data else data
        return ValidatorPerformance(
            validator_index=index,
            attestations_head=d.get("attestation_head_assignments", 0),
            attestations_source=d.get("attestation_source_assignments", 0),
            attestations_target=d.get("attestation_target_assignments", 0),
            proposals_assigned=d.get("proposals_assigned", 0),
            proposals_missed=d.get("proposals_missed", 0),
            proposals_success=d.get("proposals_proposed", 0),
            income_gwei_1d=d.get("income_1d", 0),
            income_gwei_7d=d.get("income_7d", 0),
            income_gwei_31d=d.get("income_31d", 0),
            income_gwei_total=d.get("income_total", 0),
        )

    def get_validator_attestations(self, index: int, limit: int = 10) -> list:
        """Get recent attestations for a validator. Returns list of dicts."""
        data = self._get(f"/validator/{index}/attestations?limit={limit}")
        items = data["data"] if "data" in data else data
        if not isinstance(items, list):
            items = [items] if items else []
        return items

    def get_validator_proposals(self, index: int, limit: int = 10) -> list:
        """Get block proposals for a validator. Returns list of dicts."""
        data = self._get(f"/validator/{index}/proposals?limit={limit}")
        items = data["data"] if "data" in data else data
        if not isinstance(items, list):
            items = [items] if items else []
        return items

    def get_network_stats(self) -> NetworkStats:
        """Get current Ethereum beacon chain network statistics."""
        data = self._get("/epoch/latest")
        d = data["data"] if "data" in data else data
        return NetworkStats(
            active_validators=d.get("validatorscount", 0),
            staked_ether_gwei=d.get("totalvalidatorbalance", 0),
            avg_balance_gwei=d.get("averagevalidatorbalance", 0),
            current_epoch=d.get("epoch", 0),
            current_slot=d.get("slotscount", 0),
            participation_rate=d.get("globalparticipationrate", 0.0),
        )

    def get_eth1_deposit(self, address: str) -> list:
        """Get deposit transactions for an eth1 address."""
        data = self._get(f("/eth1deposit/{address}"))
        items = data["data"] if "data" in data else data
        if not isinstance(items, list):
            items = [items] if items else []
        return items

    def get_sync_committee(self, index: int, epoch: Optional[int] = None) -> dict:
        """Get sync committee participation for a validator."""
        path = f"/validator/{index}/sync"
        if epoch is not None:
            path += f"?epoch={epoch}"
        return self._get(path)

"""Data models for beacon chain validator data."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class ValidatorInfo:
    validator_index: int
    pubkey: str
    status: str
    activation_epoch: int
    balance_gwei: int
    effective_balance_gwei: int


@dataclass
class ValidatorPerformance:
    validator_index: int
    attestations_head: int
    attestations_source: int
    attestations_target: int
    proposals_assigned: int
    proposals_missed: int
    proposals_success: int
    income_gwei_1d: int
    income_gwei_7d: int
    income_gwei_31d: int
    income_gwei_total: int


@dataclass
class AttestationSlot:
    epoch: int
    slot: int
    status: str  # 0=missed, 1=attested, 2=orphaned


@dataclass
class BlockProposal:
    slot: int
    block_root: str
    status: int  # 0=missed, 1=proposed, 2=orphaned
    graffiti: Optional[str] = None


@dataclass
class NetworkStats:
    active_validators: int
    staked_ether_gwei: int
    avg_balance_gwei: float
    current_epoch: int
    current_slot: int
    participation_rate: float

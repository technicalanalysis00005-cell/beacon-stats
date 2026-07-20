"""CLI entry point for beacon-stats."""

import argparse
import sys

from .client import BeaconClient, BeaconAPIError
from . import __version__


ETH_TO_GWEI = 1e9


def gwei_to_eth(gwei: int) -> str:
    return f"{gwei / ETH_TO_GWEI:.4f}"


def print_validator_info(client: BeaconClient, index: str) -> None:
    v = client.get_validator(index)
    print(f"Validator {v.validator_index}")
    print(f"  Pubkey:           {v.pubkey[:18]}...{v.pubkey[-8:]}")
    print(f"  Status:           {v.status}")
    print(f"  Activation Epoch: {v.activation_epoch}")
    print(f"  Balance:          {gwei_to_eth(v.balance_gwei)} ETH")
    print(f"  Effective Balance:{gwei_to_eth(v.effective_balance_gwei)} ETH")


def print_performance(client: BeaconClient, index: int) -> None:
    p = client.get_validator_performance(index)
    print(f"Performance for validator {p.validator_index}")
    print(f"  Attestations (head/source/target): {p.attestations_head}/{p.attestations_source}/{p.attestations_target}")
    print(f"  Proposals:  assigned={p.proposals_assigned} proposed={p.proposals_success} missed={p.proposals_missed}")
    print(f"  Income:")
    print(f"    1d:   {gwei_to_eth(p.income_gwei_1d)} ETH")
    print(f"    7d:   {gwei_to_eth(p.income_gwei_7d)} ETH")
    print(f"    31d:  {gwei_to_eth(p.income_gwei_31d)} ETH")
    print(f"    Total:{gwei_to_eth(p.income_gwei_total)} ETH")


def print_attestations(client: BeaconClient, index: int, limit: int) -> None:
    items = client.get_validator_attestations(index, limit)
    if not items:
        print("No attestations found.")
        return
    print(f"Recent attestations for validator {index}:")
    for a in items[:limit]:
        epoch = a.get("epoch", "?")
        slot = a.get("slot", "?")
        status = a.get("status", "?")
        status_label = {0: "missed", 1: "attested"}.get(status, str(status))
        print(f"  epoch={epoch} slot={slot} status={status_label}")


def print_proposals(client: BeaconClient, index: int, limit: int) -> None:
    items = client.get_validator_proposals(index, limit)
    if not items:
        print("No proposals found.")
        return
    print(f"Recent proposals for validator {index}:")
    for p in items[:limit]:
        slot = p.get("slot", "?")
        status = p.get("status", "?")
        status_label = {0: "missed", 1: "proposed"}.get(status, str(status))
        root = p.get("blockroot", "")[:16]
        print(f"  slot={slot} status={status_label} block={root}...")


def print_network_stats(client: BeaconClient) -> None:
    n = client.get_network_stats()
    print("Ethereum Beacon Chain Network Stats")
    print(f"  Current Epoch:       {n.current_epoch}")
    print(f"  Current Slot:        {n.current_slot}")
    print(f"  Active Validators:   {n.active_validators:,}")
    print(f"  Total Staked:        {gwei_to_eth(n.staked_ether_gwei)} ETH")
    print(f"  Avg Validator Balance:{gwei_to_eth(int(n.avg_balance_gwei))} ETH")
    rate = n.participation_rate
    if rate > 1:
        rate = rate / 1e9
    print(f"  Participation Rate:  {rate:.4%}")


def cmd_info(args):
    client = BeaconClient(base_url=args.api_url, api_key=args.api_key)
    print_validator_info(client, args.validator)


def cmd_performance(args):
    client = BeaconClient(base_url=args.api_url, api_key=args.api_key)
    print_performance(client, int(args.validator))


def cmd_attestations(args):
    client = BeaconClient(base_url=args.api_url, api_key=args.api_key)
    print_attestations(client, int(args.validator), args.limit)


def cmd_proposals(args):
    client = BeaconClient(base_url=args.api_url, api_key=args.api_key)
    print_proposals(client, int(args.validator), args.limit)


def cmd_network(args):
    client = BeaconClient(base_url=args.api_url, api_key=args.api_key)
    print_network_stats(client)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="beacon-stats",
        description="Ethereum validator performance tracker via Beaconcha.in API",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--api-url", default=None, help="Custom Beaconcha.in API base URL")
    parser.add_argument("--api-key", default=None, help="API key for higher rate limits")

    sub = parser.add_subparsers(dest="command")

    p_info = sub.add_parser("info", help="Show validator info")
    p_info.add_argument("validator", help="Validator index or 0x pubkey")
    p_info.set_defaults(func=cmd_info)

    p_perf = sub.add_parser("performance", help="Show validator performance")
    p_perf.add_argument("validator", type=int, help="Validator index")
    p_perf.set_defaults(func=cmd_performance)

    p_att = sub.add_parser("attestations", help="Show recent attestations")
    p_att.add_argument("validator", type=int, help="Validator index")
    p_att.add_argument("-n", "--limit", type=int, default=10, help="Number of results")
    p_att.set_defaults(func=cmd_attestations)

    p_prop = sub.add_parser("proposals", help="Show recent block proposals")
    p_prop.add_argument("validator", type=int, help="Validator index")
    p_prop.add_argument("-n", "--limit", type=int, default=10, help="Number of results")
    p_prop.set_defaults(func=cmd_proposals)

    p_net = sub.add_parser("network", help="Show beacon chain network stats")
    p_net.set_defaults(func=cmd_network)

    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 1

    try:
        args.func(args)
    except BeaconAPIError as e:
        print(f"API Error: {e}", file=sys.stderr)
        return 1
    except ConnectionError as e:
        print(f"Connection Error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

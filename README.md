# beacon-stats

CLI tool for tracking Ethereum validator performance using the [Beaconcha.in](https://beaconcha.in) API.

## Features

- View validator info (balance, status, activation epoch)
- Check validator performance (attestation accuracy, proposal success, income)
- List recent attestations and block proposals
- View beacon chain network statistics (active validators, total staked, participation rate)

## Install

```bash
pip install -e .
```

## Usage

### Validator Info
```bash
beacon-stats info 123456
```

### Performance Stats
```bash
beacon-stats performance 123456
```

### Recent Attestations
```bash
beacon-stats attestations 123456 -n 20
```

### Block Proposals
```bash
beacon-stats proposals 123456
```

### Network Stats
```bash
beacon-stats network
```

### API Key (optional)
```bash
beacon-stats --api-key YOUR_KEY info 123456
```

## Example Output

```
$ beacon-stats network
Ethereum Beacon Chain Network Stats
  Current Epoch:       300000
  Current Slot:        9600000
  Active Validators:   1,000,000
  Total Staked:        32000000.0000 ETH
  Avg Validator Balance:32.0000 ETH
  Participation Rate:  99.8700%

$ beacon-stats performance 123456
Performance for validator 123456
  Attestations (head/source/target): 950/960/955
  Proposals:  assigned=5 proposed=4 missed=1
  Income:
    1d:   0.0012 ETH
    7d:   0.0085 ETH
    31d:  0.0350 ETH
    Total:0.5000 ETH
```

## API

Uses the public Beaconcha.in REST API at `https://beaconcha.in/api/v1`. No API key required for basic use (rate-limited). Get a key at [beaconcha.in](https://beaconcha.in) for higher limits.

## Python Library

```python
from beacon_stats.client import BeaconClient

client = BeaconClient()
validator = client.get_validator("123456")
print(validator.balance_gwei)

performance = client.get_validator_performance(123456)
print(performance.income_gwei_7d)

network = client.get_network_stats()
print(network.active_validators)
```

## License

MIT

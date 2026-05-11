"""Device client runner for the Decentralized AI Trust Framework.

This script allows each terminal or laptop to act as a separate edge device,
submitting model updates to a central Trust Aggregator server.
"""

import argparse
import time
from edge_devices.device_simulator import EdgeDevice
from attacks.malicious_device import MaliciousDevice


def run_device(device_id, server_url, cycles, is_malicious=False, attack_type=None):
    if is_malicious:
        device = MaliciousDevice(device_id, attack_type=attack_type, server_url=server_url)
        print(f"[*] Running malicious device client: {device_id} -> {server_url}")
    else:
        device = EdgeDevice(device_id, is_malicious=False, server_url=server_url)
        print(f"[*] Running normal device client: {device_id} -> {server_url}")

    for cycle in range(1, cycles + 1):
        print(f"\n=== Device {device_id} - Cycle {cycle}/{cycles} ===")
        device.execute_training_cycle()
        time.sleep(1)

    stats = device.get_stats()
    print(f"\n[*] Device {device_id} finished. Submissions: {stats['submissions']}, Training cycles: {stats['training_cycles']}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Edge device client for decentralized AI updates')
    parser.add_argument('--device-id', type=str, required=True,
                        help='Unique ID for this edge device')
    parser.add_argument('--server-url', type=str, default='http://127.0.0.1:5000',
                        help='Trust Aggregator server URL')
    parser.add_argument('--cycles', type=int, default=1,
                        help='Number of training/submission cycles to run')
    parser.add_argument('--malicious', action='store_true',
                        help='Run this device as malicious')
    parser.add_argument('--attack-type', type=str, choices=['hash_tampering', 'signature_forgery', 'poison_weights'],
                        default=None, help='Force a specific malicious attack type')

    args = parser.parse_args()

    if args.malicious:
        if args.attack_type:
            device = MaliciousDevice(args.device_id, attack_type=args.attack_type, server_url=args.server_url)
            device_type = args.attack_type
        else:
            device = MaliciousDevice(args.device_id, server_url=args.server_url)
            device_type = 'random'
        print(f"[*] Starting malicious device '{args.device_id}' using attack '{device_type}'")
    else:
        device = EdgeDevice(args.device_id, is_malicious=False, server_url=args.server_url)
        print(f"[*] Starting normal device '{args.device_id}'")

    for cycle in range(1, args.cycles + 1):
        print(f"\n=== Device {args.device_id} - Training Cycle {cycle}/{args.cycles} ===")
        device.execute_training_cycle()
        time.sleep(1)

    print(f"\n[*] Completed {args.cycles} cycles for device {args.device_id}")

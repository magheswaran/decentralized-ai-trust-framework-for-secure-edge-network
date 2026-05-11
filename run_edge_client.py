"""Run an edge client node against the federated learning server."""

import argparse
from edge_devices.client_node import EdgeClientNode

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run a single edge client node.")
    parser.add_argument("--server", default="http://localhost:8000", help="Server base URL")
    parser.add_argument("--attack", default=None, choices=["model_poisoning", "signature_forgery", "hash_tampering", "replay_attack"], help="Attack type for this client")
    parser.add_argument("--run-once", action="store_true", help="Run a single training cycle and then report completion")
    args = parser.parse_args()

    node = EdgeClientNode(server_url=args.server, attack_type=args.attack)
    node.start(run_once=args.run_once)

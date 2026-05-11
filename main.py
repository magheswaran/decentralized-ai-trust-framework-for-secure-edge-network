"""
Main Orchestrator - Decentralized AI Trust Framework
Runs the FastAPI Trust Aggregator server with multiple edge clients and the dashboard.
"""

import argparse
import asyncio
import random
import threading
import time

import uvicorn
from edge_devices.client_node import EdgeClientNode


class DemoOrchestrator:
    """Runs the FastAPI server and simulated edge clients."""

    def __init__(self, host='127.0.0.1', port=8000, num_cycles=3):
        self.host = host
        self.port = port
        self.server_url = f"http://{self.host}:{self.port}"
        self.num_cycles = num_cycles
        self.clients = []

    def _run_server(self):
        uvicorn.run("server.api:app", host=self.host, port=self.port, log_level="info")

    def start_server(self):
        print(f"[*] Starting FastAPI server at http://{self.host}:{self.port}")
        threading.Thread(target=self._run_server, daemon=True).start()
        time.sleep(3)
        print("[✓] Server started")

    def create_clients(self):
        print("[*] Creating edge clients...")
        for i in range(1, 4):
            self.clients.append(EdgeClientNode(server_url=self.server_url, attack_type=None))
        self.clients.append(EdgeClientNode(server_url=self.server_url, attack_type="model_poisoning"))
        self.clients.append(EdgeClientNode(server_url=self.server_url, attack_type="signature_forgery"))
        print(f"[✓] Created {len(self.clients)} edge clients")

    def register_clients(self):
        print("[*] Registering clients with the server...")
        for client in self.clients:
            if not client.register():
                print(f"[!] Failed to register client {client.crypto.device_id}")
            time.sleep(0.3)
        print("[✓] Client registration complete")

    def _start_ws_listener(self, client: EdgeClientNode):
        asyncio.run(client.listen_to_server())

    def start_client_listeners(self):
        print("[*] Starting WebSocket listeners for clients...")
        for client in self.clients:
            threading.Thread(target=self._start_ws_listener, args=(client,), daemon=True).start()
            time.sleep(0.2)
        print("[✓] WebSocket listeners started")

    def run_cycles(self):
        print(f"[*] Running {self.num_cycles} federated learning cycles...")
        for cycle in range(1, self.num_cycles + 1):
            print(f"\n=== Cycle {cycle}/{self.num_cycles} ===")
            order = self.clients.copy()
            random.shuffle(order)
            for client in order:
                threading.Thread(target=client.run_training_cycle, daemon=True).start()
                time.sleep(1)
            time.sleep(5)
        print("\n[✓] Demonstration cycles complete")

    def run(self):
        self.start_server()
        self.create_clients()
        self.register_clients()
        self.start_client_listeners()
        self.run_cycles()

        print("\n" + "=" * 80)
        print("SYSTEM IS RUNNING".center(80))
        print("=" * 80)
        print(f"Open your browser to: http://{self.host}:{self.port}/")
        print("The dashboard will display live device, trust, and ledger activity.")
        print("Press Ctrl+C to stop the demo.")
        print("=" * 80 + "\n")

        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n[*] Stopping demo and server...")


def main():
    parser = argparse.ArgumentParser(description="Decentralized AI Trust Framework Demo")
    parser.add_argument("--port", type=int, default=8000, help="Server port (default: 8000)")
    parser.add_argument("--cycles", type=int, default=3, help="Number of demo cycles (default: 3)")
    args = parser.parse_args()

    orchestrator = DemoOrchestrator(host='127.0.0.1', port=args.port, num_cycles=args.cycles)
    orchestrator.run()


if __name__ == '__main__':
    main()

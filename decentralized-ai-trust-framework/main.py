"""
Main Orchestrator - Decentralized AI Trust Framework
Demonstrates the complete system with edge devices, server, and dashboard
"""

import sys
import os
import threading
import time
from datetime import datetime

# Add project to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from edge_devices.device_simulator import EdgeDevice
from attacks.malicious_device import MaliciousDevice
from server.trust_aggregator import create_server_app
from dashboard.app import create_dashboard_app
from monitoring.analytics import SystemMonitor


class DecentralizedAIFramework:
    """Main orchestrator for the system"""
    
    def __init__(self):
        self.devices = {}
        self.malicious_devices = {}
        self.server_app = None
        self.dashboard_app = None
        self.trust_server = None
        self.running = True
    
    def initialize_system(self, port=5000):
        """Initialize all components"""
        print("\n" + "="*80)
        print("DECENTRALIZED AI TRUST FRAMEWORK - INITIALIZATION".center(80))
        print("="*80)
        print("Research Prototype v1.0")
        print("Secure Edge Networks with Federated Learning")
        print("="*80 + "\n")
        
        # Create Trust Aggregator server
        print("[*] Initializing Trust Aggregator Server...")
        self.server_app = create_server_app()
        self.trust_server = self.server_app.trust_server
        print("[✓] Trust Aggregator initialized")
        
        # Integrate dashboard as blueprint into the server
        print("[*] Initializing Dashboard UI...")
        # create a blueprint that knows about the trust server
        self.dashboard_app = create_dashboard_app(self.trust_server)
        # register it on the main flask application so that '/' and
        # /api/dashboard routes are served by the same server
        self.server_app.register_blueprint(self.dashboard_app)
        print("[✓] Dashboard initialized and registered with server")
        
        # Create normal edge devices
        print("[*] Creating edge devices...")
        normal_devices = 3
        for i in range(1, normal_devices + 1):
            device = EdgeDevice(f"Device-{i}", is_malicious=False, server_url=f"http://127.0.0.1:{port}")
            self.devices[f"Device-{i}"] = device
            print(f"  [+] Device-{i} created (NORMAL) at http://127.0.0.1:{port}")
        
        # Create malicious devices
        print("[*] Creating malicious edge devices...")
        malicious_configs = [
            ("Device-4", "hash_tampering"),
            ("Device-5", "signature_forgery")
        ]
        
        for device_id, attack_type in malicious_configs:
            device = MaliciousDevice(device_id, attack_type=attack_type, server_url=f"http://127.0.0.1:{port}")
            self.malicious_devices[device_id] = device
            print(f"  [+] {device_id} created (MALICIOUS - {attack_type}) at http://127.0.0.1:{port}")
        
        print("\n" + "="*80)
        print(f"System initialized with {len(self.devices)} normal and {len(self.malicious_devices)} malicious devices")
        print("="*80 + "\n")
    
    def run_demo_cycle(self, num_cycles=3):
        """Run demonstration cycles"""
        print("\n" + "="*80)
        print("DEMONSTRATION CYCLES - SECURE FEDERATED LEARNING".center(80))
        print("="*80 + "\n")
        
        for cycle in range(1, num_cycles + 1):
            print(f"\n{'█'*80}")
            print(f"CYCLE {cycle} OF {num_cycles}".center(80))
            print(f"{'█'*80}\n")
            
            all_devices = {**self.devices, **self.malicious_devices}
            
            # Shuffle execution order for more realism
            import random
            device_order = list(all_devices.items())
            random.shuffle(device_order)
            
            for device_id, device in device_order:
                if isinstance(device, MaliciousDevice):
                    device.execute_training_cycle()
                else:
                    device.execute_training_cycle()
                
                # Small delay for readability
                time.sleep(0.5)
            
            print(f"\n[*] Cycle {cycle} complete")
            print(f"[*] Waiting 2 seconds before next cycle...")
            time.sleep(2)
        
        print("\n" + "="*80)
        print("DEMONSTRATION COMPLETE".center(80))
        print("="*80 + "\n")
    
    def print_final_report(self):
        """Print final security report"""
        print("\n" + "="*80)
        print("SECURITY ANALYSIS REPORT".center(80))
        print("="*80 + "\n")
        
        # Print system statistics
        self.trust_server.monitor.print_summary()
        
        # Ledger integrity check
        ledger_ok, ledger_msg = self.trust_server.ledger.verify_ledger_integrity()
        
        print("\nLEDGER INTEGRITY CHECK")
        print("-" * 80)
        print(f"Status: {'✓ VERIFIED' if ledger_ok else '✗ COMPROMISED'}")
        print(f"Message: {ledger_msg}")
        
        # Device classification
        print("\n" + "-" * 80)
        print("DEVICE CLASSIFICATION")
        print("-" * 80)
        
        malicious_list = self.trust_server.monitor.get_malicious_devices()
        
        print("\nNormal Devices:")
        for device_id in sorted(self.devices.keys()):
            print(f"  ✓ {device_id}")
        
        print("\nDetected Malicious Devices:")
        if malicious_list:
            for device_id in sorted(malicious_list):
                stats = self.trust_server.monitor.device_stats[device_id]
                print(f"  ✗ {device_id} (Submissions: {stats['submissions']}, "
                      f"Rejected: {stats['rejected']})")
        else:
            print("  None detected")
        
        print("\n" + "="*80)
        print("END OF REPORT".center(80))
        print("="*80 + "\n")
    
    def start_server(self, host='127.0.0.1', port=5000, debug=False):
        """Start Flask server in the foreground"""
        print(f"\n[*] Starting server on http://{host}:{port}...")
        print(f"[*] Dashboard available at: http://{host}:{port}/")
        print(f"[*] Press Ctrl+C to stop\n")
        
        # Run server
        self.server_app.run(
            host=host,
            port=port,
            debug=debug,
            use_reloader=False
        )
    
    def start_server_background(self, host='127.0.0.1', port=5000, debug=False):
        """Start Flask server in background thread"""
        import time
        print(f"\n[*] Starting server in background on http://{host}:{port}...")
        
        # Start server in background thread
        server_thread = threading.Thread(
            target=lambda: self.server_app.run(
                host=host,
                port=port,
                debug=debug,
                use_reloader=False,
                threaded=True
            ),
            daemon=False
        )
        server_thread.start()
        
        # Wait for server to be ready
        time.sleep(2)
        print(f"[✓] Server is ready at http://{host}:{port}/\n")
        
        return server_thread


def main():
    """Main entry point"""
    
    # Parse command-line arguments
    import argparse
    parser = argparse.ArgumentParser(
        description='Decentralized AI Trust Framework - Research Prototype'
    )
    parser.add_argument('--cycles', type=int, default=3,
                       help='Number of training cycles (default: 3)')
    parser.add_argument('--host', type=str, default='127.0.0.1',
                       help='Host address for the server (default: 127.0.0.1)')
    parser.add_argument('--port', type=int, default=5000,
                       help='Dashboard port (default: 5000)')
    parser.add_argument('--demo-only', action='store_true',
                       help='Run demo without starting server')
    parser.add_argument('--server-first', action='store_true', default=True,
                       help='Start server before running demo (default: True)')
    
    args = parser.parse_args()
    
    # Initialize framework
    framework = DecentralizedAIFramework()
    framework.initialize_system(port=args.port)
    
    # Start server FIRST (before demo) so devices can submit updates
    if not args.demo_only:
        framework.start_server_background(host=args.host, port=args.port)
    
    # Run demonstration (devices will now submit to running server)
    framework.run_demo_cycle(num_cycles=args.cycles)
    
    # Print report
    framework.print_final_report()
    
    # Keep server running for dashboard access
    if not args.demo_only:
        try:
            print("\n" + "="*80)
            print("WEB DASHBOARD - KEEP SERVER RUNNING".center(80))
            print("="*80)
            print(f"\nOpen your browser to: http://localhost:{args.port}")
            print("View live statistics, ledger entries, and security analysis")
            print("\nPress Ctrl+C in the terminal to stop the server\n")
            print("="*80 + "\n")
            
            # Keep main thread alive
            while True:
                time.sleep(1)
        
        except KeyboardInterrupt:
            print("\n\n[*] Server stopped")
    else:
        print("\n[*] Demo mode complete. Server not started.")
        print("[*] Ledger and statistics saved in ledger.db")


if __name__ == '__main__':
    main()

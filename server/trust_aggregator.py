"""
Trust Aggregator Server
Central verification authority for decentralized AI model updates
"""

import json
import os
from datetime import datetime
from flask import Flask, request, jsonify
from server.verification import VerificationModule
from ledger.distributed_ledger import DistributedLedger
from monitoring.analytics import SystemMonitor


class TrustAggregatorServer:
    """Central server that verifies and manages model updates"""
    
    def __init__(self, app=None, db_path="ledger.db"):
        self.verification = VerificationModule()
        self.ledger = DistributedLedger(db_path)
        self.monitor = SystemMonitor()
        self.device_history = {}
        self.app = app
    
    def register_routes(self, app):
        """Register Flask routes"""
        self.app = app
        
        @app.route('/api/submit_update', methods=['POST'])
        def submit_update():
            return self.handle_submit_update()
        
        @app.route('/api/status', methods=['GET'])
        def get_status():
            return self.get_server_status()
        
        @app.route('/api/statistics', methods=['GET'])
        def get_statistics():
            return jsonify(self.monitor.export_statistics_json())
        
        @app.route('/api/ledger', methods=['GET'])
        def get_ledger():
            entries = self.ledger.get_all_entries()
            return jsonify({'entries': entries, 'count': len(entries)})
        
        @app.route('/api/devices', methods=['GET'])
        def get_devices():
            return jsonify(self.monitor.get_device_stats())
    
    def handle_submit_update(self):
        """Handle update submission from edge device"""
        try:
            data = request.json
            device_id = data.get('device_id')
            update_hash = data.get('update_hash')
            signature = data.get('signature')
            public_key = data.get('public_key')
            
            # Initialize device history if needed
            if device_id not in self.device_history:
                self.device_history[device_id] = []
            
            # Log submission
            print(f"[Server] Received update from {device_id}")
            self.monitor.log_activity('submission', device_id)
            
            # Reconstruct update packet (verification needs it)
            update_packet = {
                'device_id': device_id,
                'timestamp': data.get('timestamp')
            }
            
            # Run verification
            history = self.device_history[device_id]
            is_valid, verification_details = self.verification.run_full_verification(
                device_id, update_hash, signature, public_key, update_packet, history
            )
            
            # Store in device history
            self.device_history[device_id].append({
                'hash': update_hash,
                'status': 'accepted' if is_valid else 'rejected',
                'timestamp': datetime.now().isoformat(),
                'details': verification_details
            })
            
            if is_valid:
                # Accept and store in ledger
                self.ledger.add_entry(
                    device_id,
                    update_hash,
                    'accepted',
                    json.dumps(verification_details)
                )
                
                self.monitor.log_activity('accepted', device_id, {
                    'update_hash': update_hash,
                    'reason': 'verification_passed'
                })
                
                print(f"[Server] ✓ Update from {device_id} ACCEPTED")
                return jsonify({
                    'status': 'accepted',
                    'message': 'Model update accepted and stored',
                    'device_id': device_id,
                    'update_hash': update_hash[:16] + '...',
                    'verification': verification_details
                }), 200
            
            else:
                # Reject
                failure_reasons = verification_details.get('failure_reasons', ['Unknown reason'])
                
                # Determine if device is malicious
                rejection_count = sum(1 for item in self.device_history[device_id] 
                                    if item['status'] == 'rejected')
                
                is_malicious = rejection_count > 2
                
                self.ledger.add_entry(
                    device_id,
                    update_hash,
                    'rejected',
                    json.dumps(verification_details)
                )
                
                reason = 'malicious' if is_malicious else 'verification_failed'
                self.monitor.log_activity('rejected', device_id, {
                    'update_hash': update_hash,
                    'reason': reason,
                    'failure_reasons': failure_reasons
                })
                
                if is_malicious:
                    self.monitor.mark_device_malicious(device_id)
                
                print(f"[Server] ✗ Update from {device_id} REJECTED (Malicious: {is_malicious})")
                return jsonify({
                    'status': 'rejected',
                    'message': 'Model update rejected',
                    'device_id': device_id,
                    'reasons': failure_reasons,
                    'is_malicious': is_malicious,
                    'verification': verification_details
                }), 400
        
        except Exception as e:
            device_id = request.json.get('device_id', 'unknown') if request.json else 'unknown'
            self.monitor.log_activity('verification_failure', device_id, {
                'error': str(e)
            })
            
            return jsonify({
                'status': 'error',
                'message': f'Server error: {str(e)}',
                'device_id': device_id
            }), 500
    
    def get_server_status(self):
        """Get server status"""
        stats = self.monitor.get_system_stats()
        ledger_ok, ledger_msg = self.ledger.verify_ledger_integrity()
        
        return jsonify({
            'server_status': 'running',
            'timestamp': datetime.now().isoformat(),
            'system_statistics': stats,
            'ledger_integrity': {
                'verified': ledger_ok,
                'message': ledger_msg
            },
            'malicious_devices': self.monitor.get_malicious_devices()
        }), 200


def create_server_app():
    """Create and configure Flask app for Trust Aggregator"""
    app = Flask(__name__)
    
    trust_server = TrustAggregatorServer(app)
    trust_server.register_routes(app)
    
    # Store reference for access in other modules
    app.trust_server = trust_server
    
    return app

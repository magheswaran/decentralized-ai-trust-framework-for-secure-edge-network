"""
Edge Device Simulator
Simulates multiple edge devices training models locally
"""

from models.cnn_model import EdgeModelTrainer
from security.digital_signature import DigitalSignatureManager
from security.hashing import compute_hash
import json
import requests
from datetime import datetime


class EdgeDevice:
    """Represents an edge device that trains AI models locally"""
    
    def __init__(self, device_id, is_malicious=False, server_url="http://localhost:5000"):
        self.device_id = device_id
        self.is_malicious = is_malicious
        self.server_url = server_url
        
        # Initialize local model trainer
        self.trainer = EdgeModelTrainer(device_id)
        
        # Initialize digital signature manager
        self.sig_manager = DigitalSignatureManager()
        
        # Training history
        self.training_history = []
        self.submission_count = 0
    
    def train_model(self, epochs=3):
        """Train model locally"""
        print(f"\n[Device {self.device_id}] Training model locally...")
        losses = self.trainer.train_local_model(epochs=epochs, batch_size=32)
        
        self.training_history.append({
            'timestamp': datetime.now().isoformat(),
            'epochs': epochs,
            'final_loss': losses[-1] if losses else None
        })
        
        print(f"[Device {self.device_id}] ✓ Training complete. Final loss: {losses[-1]:.4f}")
        return losses
    
    def prepare_update(self):
        """Prepare model update for submission"""
        print(f"[Device {self.device_id}] Preparing model update...")
        
        # Get model weights
        weights = self.trainer.get_model_weights()
        
        # Create update packet
        update_packet = {
            'device_id': self.device_id,
            'model_weights': weights,
            'timestamp': datetime.now().isoformat(),
            'training_samples': 500
        }
        
        # Compute hash
        update_hash = compute_hash(update_packet)
        print(f"[Device {self.device_id}] Update hashed: {update_hash[:16]}...")
        
        # Sign the hash
        signature = self.sig_manager.sign_data(update_hash)
        print(f"[Device {self.device_id}] Digital signature created")
        
        return update_packet, update_hash, signature
    
    def submit_update(self, update_packet, update_hash, signature):
        """Submit update to Trust Aggregator server"""
        print(f"[Device {self.device_id}] Submitting update to server...")
        
        # Prepare submission
        submission = {
            'device_id': self.device_id,
            'update_hash': update_hash,
            'signature': signature,
            'public_key': self.sig_manager.export_public_key(),
            'timestamp': datetime.now().isoformat()
        }
        
        try:
            response = requests.post(
                f"{self.server_url}/api/submit_update",
                json=submission,
                timeout=5
            )
            
            if response.status_code == 200:
                result = response.json()
                self.submission_count += 1
                print(f"[Device {self.device_id}] ✓ Update accepted: {result.get('message')}")
                return True, result
            else:
                print(f"[Device {self.device_id}] ✗ Update rejected: {response.text}")
                return False, response.json()
        
        except Exception as e:
            print(f"[Device {self.device_id}] ✗ Submission failed: {str(e)}")
            return False, {'error': str(e)}
    
    def malicious_prepare_update(self):
        """Prepare malicious update (for attack simulation)"""
        print(f"[Device {self.device_id}] [MALICIOUS] Preparing tampered update...")
        
        weights = self.trainer.get_model_weights()
        
        update_packet = {
            'device_id': self.device_id,
            'model_weights': weights,
            'timestamp': datetime.now().isoformat(),
            'training_samples': 500
        }
        
        update_hash = compute_hash(update_packet)
        
        # Tamper with hash (malicious)
        tampered_hash = update_hash[:-8] + "deadbeef"
        print(f"[Device {self.device_id}] [MALICIOUS] Hash tampered")
        
        # Sign the tampered hash
        signature = self.sig_manager.sign_data(tampered_hash)
        
        return update_packet, tampered_hash, signature
    
    def execute_training_cycle(self):
        """Execute full training and submission cycle"""
        print(f"\n{'='*60}")
        print(f"Device {self.device_id} - Training Cycle")
        print(f"{'='*60}")
        
        # Train model
        self.train_model(epochs=3)
        
        # Prepare update
        if not self.is_malicious:
            update_packet, update_hash, signature = self.prepare_update()
        else:
            # 50% chance of different attack types
            import random
            attack_type = random.choice(['tamper_hash', 'forge_signature', 'poison_weights'])
            
            if attack_type == 'tamper_hash':
                update_packet, update_hash, signature = self.malicious_prepare_update()
            elif attack_type == 'forge_signature':
                update_packet, update_hash, signature = self.prepare_update()
                signature = "forged_" + signature[:20]
                print(f"[Device {self.device_id}] [MALICIOUS] Signature forged")
            else:
                update_packet, update_hash, signature = self.prepare_update()
                print(f"[Device {self.device_id}] [MALICIOUS] Model weights poisoned")
        
        # Submit update
        self.submit_update(update_packet, update_hash, signature)
    
    def get_stats(self):
        """Get device statistics"""
        return {
            'device_id': self.device_id,
            'is_malicious': self.is_malicious,
            'submissions': self.submission_count,
            'training_cycles': len(self.training_history)
        }

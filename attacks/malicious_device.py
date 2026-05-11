"""
Malicious Device Simulator
Implements various attack types for security testing
"""

from edge_devices.device_simulator import EdgeDevice
from security.digital_signature import DigitalSignatureManager
import random
import json


class MaliciousDevice(EdgeDevice):
    """Simulates a malicious edge device with various attack capabilities"""
    
    ATTACK_TYPES = [
        'hash_tampering',
        'signature_forgery',
        'model_poisoning',
        'replay_attack',
        'mixed'
    ]
    
    def __init__(self, device_id, attack_type='hash_tampering', server_url="http://localhost:5000"):
        super().__init__(device_id, is_malicious=True, server_url=server_url)
        self.attack_type = attack_type if attack_type in self.ATTACK_TYPES else 'hash_tampering'
        self.attack_history = []
    
    def attack_hash_tampering(self):
        """Attack: Tamper with model update hash"""
        print(f"\n[Device {self.device_id}] [ATTACK] Executing hash tampering attack...")
        
        weights = self.trainer.get_model_weights()
        update_packet = {
            'device_id': self.device_id,
            'model_weights': weights,
            'timestamp': json.dumps({'malicious': True}),
            'training_samples': 500
        }
        
        from security.hashing import compute_hash
        real_hash = compute_hash(update_packet)
        
        # Tamper with hash
        tampered_hash = 'a' * 64
        print(f"[Device {self.device_id}] [ATTACK] Real hash:    {real_hash[:16]}...")
        print(f"[Device {self.device_id}] [ATTACK] Tampered hash: {tampered_hash[:16]}...")
        
        signature = self.sig_manager.sign_data(tampered_hash)
        
        self.attack_history.append({
            'type': 'hash_tampering',
            'real_hash': real_hash,
            'tampered_hash': tampered_hash
        })
        
        return update_packet, tampered_hash, signature
    
    def attack_signature_forgery(self):
        """Attack: Forge digital signature"""
        print(f"\n[Device {self.device_id}] [ATTACK] Executing signature forgery attack...")
        
        weights = self.trainer.get_model_weights()
        update_packet = {
            'device_id': self.device_id,
            'model_weights': weights,
            'timestamp': json.dumps({'malicious': True}),
            'training_samples': 500
        }
        
        from security.hashing import compute_hash
        update_hash = compute_hash(update_packet)
        
        # Forge signature (just use random bytes)
        import base64
        random_bytes = bytes([random.randint(0, 255) for _ in range(256)])
        forged_signature = base64.b64encode(random_bytes).decode('utf-8')
        
        print(f"[Device {self.device_id}] [ATTACK] Forged signature created")
        
        self.attack_history.append({
            'type': 'signature_forgery',
            'update_hash': update_hash,
            'forged': True
        })
        
        return update_packet, update_hash, forged_signature
    
    def attack_model_poisoning(self):
        """Attack: Poison model weights"""
        print(f"\n[Device {self.device_id}] [ATTACK] Executing model poisoning attack...")
        
        # Train normal model
        self.trainer.train_local_model(epochs=2)
        weights = self.trainer.get_model_weights()
        
        # Poison the weights by replacing with extreme values
        poisoned_weights = {}
        for name, weight_bytes in weights.items():
            import numpy as np
            arr = np.frombuffer(weight_bytes, dtype=np.float32)
            # Inject extreme values
            arr = arr * 100000
            poisoned_weights[name] = arr.astype(np.float32).tobytes()
        
        update_packet = {
            'device_id': self.device_id,
            'model_weights': poisoned_weights,
            'timestamp': json.dumps({'poisoned': True}),
            'training_samples': 500
        }
        
        from security.hashing import compute_hash
        update_hash = compute_hash(update_packet)
        signature = self.sig_manager.sign_data(update_hash)
        
        print(f"[Device {self.device_id}] [ATTACK] Model weights poisoned with extreme values")
        
        self.attack_history.append({
            'type': 'model_poisoning',
            'update_hash': update_hash,
            'poisoned': True
        })
        
        return update_packet, update_hash, signature
    
    def attack_replay(self, previous_update_hash=None, previous_signature=None):
        """Attack: Replay previous update"""
        if not previous_update_hash or not previous_signature:
            print(f"[Device {self.device_id}] [ATTACK] Cannot replay: no previous update")
            return self.attack_hash_tampering()
        
        print(f"[Device {self.device_id}] [ATTACK] Executing replay attack...")
        
        weights = self.trainer.get_model_weights()
        update_packet = {
            'device_id': self.device_id,
            'model_weights': weights,
            'timestamp': json.dumps({'replayed': True}),
            'training_samples': 500
        }
        
        print(f"[Device {self.device_id}] [ATTACK] Replaying previous hash: {previous_update_hash[:16]}...")
        
        self.attack_history.append({
            'type': 'replay_attack',
            'replayed_hash': previous_update_hash
        })
        
        return update_packet, previous_update_hash, previous_signature
    
    def execute_training_cycle(self, previous_submission=None):
        """Execute malicious training cycle with attack"""
        print(f"\n{'='*70}")
        print(f"[MALICIOUS] Device {self.device_id} - Attack Cycle ({self.attack_type})")
        print(f"{'='*70}")
        
        # Train model
        self.train_model(epochs=2)
        
        # Execute attack based on attack type
        if self.attack_type == 'hash_tampering':
            update_packet, update_hash, signature = self.attack_hash_tampering()
        elif self.attack_type == 'signature_forgery':
            update_packet, update_hash, signature = self.attack_signature_forgery()
        elif self.attack_type == 'model_poisoning':
            update_packet, update_hash, signature = self.attack_model_poisoning()
        elif self.attack_type == 'replay_attack':
            prev_hash = previous_submission.get('hash') if previous_submission else None
            prev_sig = previous_submission.get('signature') if previous_submission else None
            update_packet, update_hash, signature = self.attack_replay(prev_hash, prev_sig)
        else:  # mixed
            attack = random.choice(['hash_tampering', 'signature_forgery', 'model_poisoning'])
            if attack == 'hash_tampering':
                update_packet, update_hash, signature = self.attack_hash_tampering()
            elif attack == 'signature_forgery':
                update_packet, update_hash, signature = self.attack_signature_forgery()
            else:
                update_packet, update_hash, signature = self.attack_model_poisoning()
        
        # Submit malicious update
        success, result = self.submit_update(update_packet, update_hash, signature)
        
        if not success:
            print(f"[Device {self.device_id}] [RESULT] Attack detected and blocked! ✓")
        else:
            print(f"[Device {self.device_id}] [RESULT] Attack succeeded - UPDATE ACCEPTED (SECURITY FAILURE!)")
        
        return {
            'device_id': self.device_id,
            'attack_type': self.attack_type,
            'hash': update_hash,
            'signature': signature,
            'success': success
        }

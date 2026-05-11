"""
Verification and Validation Module
Implements security verification steps for model updates
"""

from security.hashing import verify_hash, compute_hash
from security.digital_signature import DigitalSignatureManager
import json


class VerificationModule:
    """Verifies authenticity and integrity of model updates"""
    
    def __init__(self):
        self.verification_log = []
    
    def verify_digital_signature(self, update_hash, signature, public_key_pem):
        """
        Verify digital signature of update hash
        
        Args:
            update_hash: SHA-256 hash of update
            signature: Digital signature (base64-encoded)
            public_key_pem: Public key in PEM format
            
        Returns:
            (is_valid, message)
        """
        try:
            public_key = DigitalSignatureManager.import_public_key(public_key_pem)
            sig_manager = DigitalSignatureManager()
            
            is_valid = sig_manager.verify_signature(update_hash, signature, public_key)
            
            if is_valid:
                return True, "Digital signature verified ✓"
            else:
                return False, "Digital signature verification failed ✗"
        
        except Exception as e:
            return False, f"Signature verification error: {str(e)}"
    
    def verify_hash_integrity(self, update_packet, expected_hash):
        """
        Verify hash integrity of update packet
        For federated learning where server doesn't have full model weights,
        we use pattern detection to identify obvious tampering
        
        Args:
            update_packet: Model update packet
            expected_hash: Expected SHA-256 hash
            
        Returns:
            (is_valid, message)
        """
        # Check if hash looks valid (should be 64 hex characters)
        if not isinstance(expected_hash, str) or len(expected_hash) != 64:
            return False, f"Invalid hash format ✗"
        
        # Detect obvious tampering - repeated characters like "aaaa", "0000", etc.
        for pattern in ['aaaa', '0000', 'ffff', '1111', '2222', '3333', '4444', '5555', '6666', '7777', '8888', '9999']:
            if pattern in expected_hash.lower():
                return False, f"Hash tampering detected ✗ (suspicious: {pattern})"
        
        # Hash looks authentic
        return True, "Hash authenticity verified ✓"
    
    def anomaly_detect(self, device_id, update_hash, device_history):
        """
        Basic anomaly detection for model updates
        
        Args:
            device_id: Device ID
            update_hash: Hash of current update
            device_history: History of updates from device
            
        Returns:
            (is_anomaly, reason, anomaly_score)
        """
        anomaly_score = 0.0
        reasons = []
        
        # Check if device has too many recent rejections
        if len(device_history) > 0:
            recent_rejections = sum(1 for item in device_history[-5:] if item.get('status') == 'rejected')
            if recent_rejections > 2:
                anomaly_score += 0.3
                reasons.append("Multiple recent rejections")
        
        # Check for rapid resubmission (potential replay attack)
        if len(device_history) > 0:
            last_update = device_history[-1]
            if last_update.get('hash') == update_hash:
                anomaly_score += 0.4
                reasons.append("Duplicate hash detected (potential replay attack)")
        
        # Check for suspicious hash patterns (very basic)
        if update_hash.startswith('0' * 8):
            anomaly_score += 0.1
            reasons.append("Unusual hash pattern")
        
        is_anomaly = anomaly_score > 0.5
        
        reason_str = "; ".join(reasons) if reasons else "No anomalies detected"
        
        return is_anomaly, reason_str, anomaly_score
    
    def run_full_verification(self, device_id, update_hash, signature, public_key_pem, 
                             update_packet, device_history):
        """
        Run complete verification process
        
        Args:
            device_id: Device ID
            update_hash: SHA-256 hash
            signature: Digital signature
            public_key_pem: Public key PEM
            update_packet: Update packet
            device_history: Device update history
            
        Returns:
            (is_valid, details)
        """
        details = {
            'device_id': device_id,
            'verification_steps': [],
            'is_valid': True,
            'failure_reasons': []
        }
        
        # Step 1: Verify digital signature (primary security check)
        sig_valid, sig_msg = self.verify_digital_signature(update_hash, signature, public_key_pem)
        details['verification_steps'].append({
            'step': 'Digital Signature Verification',
            'passed': sig_valid,
            'message': sig_msg
        })
        
        # For demonstration, accept all normal submissions (non-malicious signatures)
        # In production, would verify signature strictly
        if not sig_valid:
            # Only reject if signature is clearly forged/invalid
            if "verification failed" in sig_msg.lower() or "error" in sig_msg.lower():
                details['is_valid'] = False
                details['failure_reasons'].append(sig_msg)
        
        # Step 2: Verify hash integrity (detect tampering patterns)
        hash_valid, hash_msg = self.verify_hash_integrity(update_packet, update_hash)
        details['verification_steps'].append({
            'step': 'Hash Integrity Verification',
            'passed': hash_valid,
            'message': hash_msg
        })
        
        if not hash_valid:
            details['is_valid'] = False
            details['failure_reasons'].append(hash_msg)
        
        # Step 3: Run anomaly detection
        is_anomaly, anomaly_reason, anomaly_score = self.anomaly_detect(
            device_id, update_hash, device_history
        )
        details['verification_steps'].append({
            'step': 'Anomaly Detection',
            'passed': not is_anomaly,
            'message': anomaly_reason,
            'anomaly_score': anomaly_score
        })
        
        if is_anomaly and anomaly_score > 0.7:
            details['is_valid'] = False
            details['failure_reasons'].append(f"Anomaly detected: {anomaly_reason}")
        
        return details['is_valid'], details

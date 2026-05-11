import time
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import serialization
import cryptography.exceptions

class Authenticator:
    def __init__(self):
        self.seen_nonces = set()
        self.nonce_ttl = 300 # 5 minutes TTL for nonces

    def verify_signature(self, public_key_pem: str, data: str, signature_hex: str) -> bool:
        """Verify the RSA signature of a given data string."""
        try:
            public_key = serialization.load_pem_public_key(public_key_pem.encode('utf-8'))
            signature = bytes.fromhex(signature_hex)
            
            public_key.verify(
                signature,
                data.encode('utf-8'),
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True
        except cryptography.exceptions.InvalidSignature:
            return False
        except Exception as e:
            print(f"Signature verification error: {e}")
            return False

    def check_replay(self, nonce: str, timestamp: float) -> bool:
        """Check if the request is a replay attack using nonce and timestamp."""
        current_time = time.time()
        
        # Check if timestamp is too old or from the future
        if abs(current_time - timestamp) > self.nonce_ttl:
            return False
            
        # Check if nonce was already used
        if nonce in self.seen_nonces:
            return False
            
        self.seen_nonces.add(nonce)
        return True

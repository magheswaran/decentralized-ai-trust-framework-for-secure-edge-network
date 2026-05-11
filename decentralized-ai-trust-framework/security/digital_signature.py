"""
Digital Signature Module
Implements RSA digital signatures for model update authentication
"""

from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.backends import default_backend
import json


class DigitalSignatureManager:
    """Manages RSA digital signatures for authentication"""
    
    def __init__(self, key_size=2048):
        self.key_size = key_size
        self.private_key = None
        self.public_key = None
        self.generate_key_pair()
    
    def generate_key_pair(self):
        """Generate RSA key pair"""
        self.private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=self.key_size,
            backend=default_backend()
        )
        self.public_key = self.private_key.public_key()
    
    def sign_data(self, data):
        """
        Sign data with private key
        
        Args:
            data: Data to sign (dict or string)
            
        Returns:
            Base64-encoded signature
        """
        if isinstance(data, dict):
            data_str = json.dumps(data, sort_keys=True, default=str)
        else:
            data_str = str(data)
        
        data_bytes = data_str.encode('utf-8')
        
        signature = self.private_key.sign(
            data_bytes,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        
        import base64
        return base64.b64encode(signature).decode('utf-8')
    
    def verify_signature(self, data, signature, public_key):
        """
        Verify signature with public key
        
        Args:
            data: Original data
            signature: Signature to verify (base64-encoded)
            public_key: Public key object
            
        Returns:
            Boolean indicating if signature is valid
        """
        try:
            if isinstance(data, dict):
                data_str = json.dumps(data, sort_keys=True, default=str)
            else:
                data_str = str(data)
            
            data_bytes = data_str.encode('utf-8')
            
            import base64
            signature_bytes = base64.b64decode(signature.encode('utf-8'))
            
            public_key.verify(
                signature_bytes,
                data_bytes,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True
        except Exception as e:
            print(f"Signature verification failed: {e}")
            return False
    
    def export_public_key(self):
        """Export public key as PEM string"""
        pem = self.public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        return pem.decode('utf-8')
    
    def export_private_key(self):
        """Export private key as PEM string"""
        pem = self.private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        return pem.decode('utf-8')
    
    @staticmethod
    def import_public_key(pem_string):
        """Import public key from PEM string"""
        pem_bytes = pem_string.encode('utf-8')
        public_key = serialization.load_pem_public_key(
            pem_bytes,
            backend=default_backend()
        )
        return public_key
    
    def get_public_key(self):
        """Get public key object"""
        return self.public_key

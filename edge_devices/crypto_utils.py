from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes
import uuid
import time

class EdgeCrypto:
    def __init__(self):
        self.device_id = str(uuid.uuid4())
        # Generate RSA key pair
        self.private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
        )
        self.public_key = self.private_key.public_key()

    def get_public_key_pem(self) -> str:
        """Returns the public key in PEM format as a string."""
        pem = self.public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        return pem.decode('utf-8')

    def generate_nonce(self) -> str:
        """Generate a unique nonce for replay protection."""
        return str(uuid.uuid4())

    def sign_payload(self, data: str) -> str:
        """Sign a string payload using the private key and return hex signature."""
        signature = self.private_key.sign(
            data.encode('utf-8'),
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        return signature.hex()

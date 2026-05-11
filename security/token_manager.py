"""
Token Manager
Simple token generation and verification for device session security.
"""

import hmac
import hashlib
import os
import time

class TokenManager:
    def __init__(self, secret_key: bytes = None, token_ttl: int = 3600):
        self.secret_key = secret_key or os.urandom(32)
        self.token_ttl = token_ttl
        self.issued_tokens = {}

    def issue_token(self, device_id: str) -> str:
        timestamp = int(time.time())
        payload = f"{device_id}:{timestamp}"
        token = hmac.new(self.secret_key, payload.encode('utf-8'), hashlib.sha256).hexdigest()
        self.issued_tokens[token] = {
            'device_id': device_id,
            'issued_at': timestamp
        }
        return token

    def verify_token(self, token: str, device_id: str) -> bool:
        details = self.issued_tokens.get(token)
        if not details:
            return False
        if details['device_id'] != device_id:
            return False

        if int(time.time()) - details['issued_at'] > self.token_ttl:
            return False

        expected = hmac.new(self.secret_key, f"{device_id}:{details['issued_at']}".encode('utf-8'), hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, token)

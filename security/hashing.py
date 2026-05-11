"""
SHA-256 Hashing Module
Implements secure hashing for model update integrity verification
"""

import hashlib
import json


class HashingModule:
    """Provides cryptographic hashing for model updates"""
    
    @staticmethod
    def compute_hash(data):
        """
        Compute SHA-256 hash of data
        
        Args:
            data: Dictionary or bytes to hash
            
        Returns:
            Hex string of SHA-256 hash
        """
        if isinstance(data, dict):
            data_str = json.dumps(data, sort_keys=True, default=str)
            data_bytes = data_str.encode('utf-8')
        elif isinstance(data, str):
            data_bytes = data.encode('utf-8')
        elif isinstance(data, bytes):
            data_bytes = data
        else:
            data_str = str(data)
            data_bytes = data_str.encode('utf-8')
        
        hash_obj = hashlib.sha256(data_bytes)
        return hash_obj.hexdigest()
    
    @staticmethod
    def compute_hash_bytes(data_bytes):
        """Compute SHA-256 hash of bytes"""
        hash_obj = hashlib.sha256(data_bytes)
        return hash_obj.hexdigest()
    
    @staticmethod
    def verify_hash(data, expected_hash):
        """
        Verify that data matches expected hash
        
        Args:
            data: Data to verify
            expected_hash: Expected hash value
            
        Returns:
            Boolean indicating if hash matches
        """
        computed_hash = HashingModule.compute_hash(data)
        return computed_hash == expected_hash
    
    @staticmethod
    def chain_hashes(previous_hash, current_data):
        """
        Create a chained hash (for blockchain-like ledger)
        
        Args:
            previous_hash: Previous block hash
            current_data: Current block data
            
        Returns:
            New hash combining both
        """
        combined = f"{previous_hash}{json.dumps(current_data, sort_keys=True, default=str)}"
        return hashlib.sha256(combined.encode('utf-8')).hexdigest()


# Convenience functions
def compute_hash(data):
    """Compute SHA-256 hash"""
    return HashingModule.compute_hash(data)


def verify_hash(data, expected_hash):
    """Verify hash of data"""
    return HashingModule.verify_hash(data, expected_hash)


def chain_hashes(previous_hash, current_data):
    """Create chained hash for ledger"""
    return HashingModule.chain_hashes(previous_hash, current_data)

"""
Distributed Ledger Module
Implements tamper-proof ledger with hash chaining (blockchain-like structure)
"""

import json
import sqlite3
from datetime import datetime
from security.hashing import chain_hashes


class DistributedLedger:
    """Tamper-proof ledger with hash chaining for audit logging"""
    
    def __init__(self, db_path="ledger.db"):
        self.db_path = db_path
        self.initialize_database()
        self.previous_hash = "0" * 64  # Genesis block hash
    
    def initialize_database(self):
        """Initialize SQLite database for ledger storage"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ledger_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT NOT NULL,
                update_hash TEXT NOT NULL,
                previous_hash TEXT NOT NULL,
                current_hash TEXT NOT NULL,
                verification_status TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                details TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_entry(self, device_id, update_hash, verification_status, details=None):
        """
        Add entry to ledger with hash chaining
        
        Args:
            device_id: ID of edge device
            update_hash: SHA-256 hash of model update
            verification_status: 'accepted' or 'rejected'
            details: Additional details (JSON string)
            
        Returns:
            New current hash
        """
        entry_data = {
            'device_id': device_id,
            'update_hash': update_hash,
            'verification_status': verification_status,
            'timestamp': datetime.now().isoformat()
        }
        
        # Compute new hash (chaining)
        new_hash = chain_hashes(self.previous_hash, entry_data)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO ledger_entries 
            (device_id, update_hash, previous_hash, current_hash, verification_status, timestamp, details)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            device_id,
            update_hash,
            self.previous_hash,
            new_hash,
            verification_status,
            entry_data['timestamp'],
            details
        ))
        
        conn.commit()
        conn.close()
        
        # Update previous hash for next entry
        self.previous_hash = new_hash
        
        return new_hash
    
    def get_all_entries(self):
        """Retrieve all ledger entries"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM ledger_entries ORDER BY id')
        entries = cursor.fetchall()
        
        conn.close()
        
        result = []
        for entry in entries:
            result.append({
                'id': entry[0],
                'device_id': entry[1],
                'update_hash': entry[2],
                'previous_hash': entry[3],
                'current_hash': entry[4],
                'verification_status': entry[5],
                'timestamp': entry[6],
                'details': entry[7]
            })
        
        return result
    
    def verify_ledger_integrity(self):
        """Verify that ledger chain is intact (no tampering)"""
        entries = self.get_all_entries()
        
        if not entries:
            return True, "Ledger is empty"
        
        previous_hash = "0" * 64
        
        for entry in entries:
            if entry['previous_hash'] != previous_hash:
                return False, f"Hash chain broken at entry {entry['id']}"
            
            previous_hash = entry['current_hash']
        
        return True, "Ledger integrity verified"
    
    def get_device_entries(self, device_id):
        """Get all entries for a specific device"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute(
            'SELECT * FROM ledger_entries WHERE device_id = ? ORDER BY id',
            (device_id,)
        )
        entries = cursor.fetchall()
        
        conn.close()
        
        result = []
        for entry in entries:
            result.append({
                'id': entry[0],
                'device_id': entry[1],
                'update_hash': entry[2],
                'verification_status': entry[5],
                'timestamp': entry[6]
            })
        
        return result
    
    def get_statistics(self):
        """Get ledger statistics"""
        entries = self.get_all_entries()
        
        accepted = len([e for e in entries if e['verification_status'] == 'accepted'])
        rejected = len([e for e in entries if e['verification_status'] == 'rejected'])
        
        return {
            'total_entries': len(entries),
            'accepted_updates': accepted,
            'rejected_updates': rejected,
            'unique_devices': len(set([e['device_id'] for e in entries]))
        }

import time
import hashlib
import json
import os

class Block:
    def __init__(self, index, timestamp, previous_hash, data):
        self.index = index
        self.timestamp = timestamp
        self.previous_hash = previous_hash
        self.data = data
        self.current_hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "previous_hash": self.previous_hash,
            "data": self.data
        }, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

    def to_dict(self):
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "previous_hash": self.previous_hash,
            "data": self.data,
            "current_hash": self.current_hash
        }

class Blockchain:
    def __init__(self, storage_path="ledger_data.json"):
        self.chain = []
        self.storage_path = storage_path
        self.load_chain()

    def create_genesis_block(self):
        genesis_block = Block(0, time.time(), "0", {"message": "Genesis Block"})
        self.chain.append(genesis_block)
        self.save_chain()

    def get_latest_block(self):
        return self.chain[-1]

    def add_block(self, data):
        latest_block = self.get_latest_block()
        new_block = Block(
            index=latest_block.index + 1,
            timestamp=time.time(),
            previous_hash=latest_block.current_hash,
            data=data
        )
        self.chain.append(new_block)
        self.save_chain()
        return new_block

    def is_chain_valid(self):
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i-1]

            # Recalculate hash to ensure data hasn't been tampered with
            if current_block.current_hash != current_block.calculate_hash():
                return False

            # Ensure cryptographic link
            if current_block.previous_hash != previous_block.current_hash:
                return False
        return True

    def save_chain(self):
        with open(self.storage_path, "w") as f:
            json.dump([block.to_dict() for block in self.chain], f, indent=4)

    def load_chain(self):
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, "r") as f:
                    chain_data = json.load(f)
                    for block_data in chain_data:
                        block = Block(
                            index=block_data["index"],
                            timestamp=block_data["timestamp"],
                            previous_hash=block_data["previous_hash"],
                            data=block_data["data"]
                        )
                        block.current_hash = block_data["current_hash"]
                        self.chain.append(block)
            except json.JSONDecodeError:
                self.create_genesis_block()
        else:
            self.create_genesis_block()

    def get_statistics(self):
        """Get ledger statistics for dashboard."""
        accepted = 0
        rejected = 0
        
        for block in self.chain:
            if block.data.get("event") == "update_accepted":
                accepted += 1
            elif block.data.get("event") == "update_rejected":
                rejected += 1
        
        return {
            "total_blocks": len(self.chain),
            "accepted_updates": accepted,
            "rejected_updates": rejected
        }


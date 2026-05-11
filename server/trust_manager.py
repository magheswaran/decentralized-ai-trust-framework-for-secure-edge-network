import time

class TrustManager:
    def __init__(self):
        # Maps device_id to trust score (0.0 to 1.0)
        self.device_trust = {}
        self.registered_devices = {}  # Maps device_id to public_key_pem
        self.device_last_seen = {}
        self.device_status = {}  # active/disconnected
        self.INITIAL_TRUST = 0.8
        self.TRUST_PENALTY = 0.3
        self.TRUST_REWARD = 0.05
        self.INACTIVE_THRESHOLD = 30  # seconds before device is considered idle
        
    def register_device(self, device_id: str, public_key_pem: str) -> bool:
        if device_id in self.registered_devices:
            return False
            
        self.registered_devices[device_id] = public_key_pem
        self.device_trust[device_id] = self.INITIAL_TRUST
        self.device_last_seen[device_id] = time.time()
        self.device_status[device_id] = "Active"
        return True
        
    def penalize_device(self, device_id: str):
        if device_id in self.device_trust:
            self.device_trust[device_id] = max(0.0, self.device_trust[device_id] - self.TRUST_PENALTY)
            
    def reward_device(self, device_id: str):
        if device_id in self.device_trust:
            self.device_trust[device_id] = min(1.0, self.device_trust[device_id] + self.TRUST_REWARD)
            
    def update_last_seen(self, device_id: str):
        if device_id in self.registered_devices:
            self.device_last_seen[device_id] = time.time()
            self.device_status[device_id] = "Active"

    def disconnect_device(self, device_id: str):
        if device_id in self.registered_devices:
            self.device_status[device_id] = "Disconnected"

    def get_trust_score(self, device_id: str) -> float:
        return self.device_trust.get(device_id, 0.0)
        
    def get_public_key(self, device_id: str) -> str:
        return self.registered_devices.get(device_id, None)

    def is_trusted(self, device_id: str, threshold: float = 0.3) -> bool:
        return self.get_trust_score(device_id) >= threshold

    def get_active_devices(self) -> list[str]:
        now = time.time()
        return [device_id for device_id, status in self.device_status.items()
                if status == "Active" and now - self.device_last_seen.get(device_id, 0) <= self.INACTIVE_THRESHOLD]

    def get_inactive_devices(self) -> list[str]:
        now = time.time()
        return [device_id for device_id, status in self.device_status.items()
                if status == "Disconnected" or (status == "Active" and now - self.device_last_seen.get(device_id, 0) > self.INACTIVE_THRESHOLD)]

    def get_device_status(self, device_id: str) -> str:
        if device_id in self.device_status:
            status = self.device_status[device_id]
            if status == "Disconnected":
                return "Disconnected"
            if time.time() - self.device_last_seen.get(device_id, 0) > self.INACTIVE_THRESHOLD:
                return "Inactive"
            return "Active"
        return "Unknown"

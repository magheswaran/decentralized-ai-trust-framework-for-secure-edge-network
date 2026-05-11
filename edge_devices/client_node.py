import time
import requests
import asyncio
import websockets
import json
import threading

from edge_devices.crypto_utils import EdgeCrypto
from edge_devices.local_trainer import LocalTrainer
from models.model_utils import serialize_weights, deserialize_model

class EdgeClientNode:
    def __init__(self, server_url="http://localhost:8000", attack_type: str = None):
        self.server_url = server_url
        self.ws_url = server_url.replace("http", "ws") + "/ws"
        self.crypto = EdgeCrypto()
        self.trainer = LocalTrainer()
        self.is_registered = False
        self.token = None
        self.attack_type = attack_type
        self.last_submission = None

    def register(self) -> bool:
        """Register the device with the server."""
        print(f"[Device {self.crypto.device_id[:8]}] Registering with server...")
        try:
            response = requests.post(
                f"{self.server_url}/register",
                json={
                    "device_id": self.crypto.device_id,
                    "public_key_pem": self.crypto.get_public_key_pem()
                },
                timeout=10
            )
            if response.status_code == 200:
                self.is_registered = True
                body = response.json()
                self.token = body.get("token")
                print(f"[Device {self.crypto.device_id[:8]}] Registration successful! Token acquired.")
                return True
            else:
                print(f"[Device {self.crypto.device_id[:8]}] Registration failed: {response.text}")
                return False
        except Exception as e:
            print(f"[Device {self.crypto.device_id[:8]}] Error connecting to server: {e}")
            return False

    def fetch_global_model(self):
        """Fetch the latest global model from the server."""
        print(f"[Device {self.crypto.device_id[:8]}] Fetching global model...")
        try:
            response = requests.get(f"{self.server_url}/model/latest", timeout=10)
            if response.status_code == 200:
                data = response.json()
                deserialize_model(self.trainer.model, data["model_base64"])
                print(f"[Device {self.crypto.device_id[:8]}] Downloaded global model (Round {data['round']}).")
            else:
                print(f"[Device {self.crypto.device_id[:8]}] Failed to fetch model: {response.text}")
        except Exception as e:
            print(f"[Device {self.crypto.device_id[:8]}] Model fetch error: {e}")

    def prepare_submission(self, weights_base64: str, nonce: str, timestamp: float, signature: str):
        return {
            "device_id": self.crypto.device_id,
            "weights_base64": weights_base64,
            "signature": signature,
            "nonce": nonce,
            "timestamp": timestamp,
            "token": self.token
        }

    def build_attack_payload(self, weights_base64: str, nonce: str, timestamp: float, signature: str):
        if self.attack_type == "signature_forgery":
            return {
                "device_id": self.crypto.device_id,
                "weights_base64": weights_base64,
                "signature": "00" * 128,
                "nonce": nonce,
                "timestamp": timestamp,
                "token": self.token
            }

        if self.attack_type == "replay_attack" and self.last_submission:
            print(f"[Device {self.crypto.device_id[:8]}] Replaying old update payload...")
            return self.last_submission

        if self.attack_type == "hash_tampering":
            # intentionally break the payload after signing to produce an invalid signature
            return {
                "device_id": self.crypto.device_id,
                "weights_base64": weights_base64[::-1],
                "signature": signature,
                "nonce": nonce,
                "timestamp": timestamp,
                "token": self.token
            }

        return self.prepare_submission(weights_base64, nonce, timestamp, signature)

    def poison_weights(self, weights):
        poisoned = {}
        for name, tensor in weights.items():
            poisoned[name] = tensor * 100.0
        return poisoned

    def run_training_cycle(self):
        """Execute one local training cycle and submit the update."""
        if not self.is_registered:
            print("Cannot train. Device not registered.")
            return

        self.fetch_global_model()

        print(f"[Device {self.crypto.device_id[:8]}] Starting local training...")
        updated_weights = self.trainer.train(epochs=2)

        if self.attack_type == "model_poisoning":
            updated_weights = self.poison_weights(updated_weights)
            print(f"[Device {self.crypto.device_id[:8]}] [ATTACK] Poisoned weights prepared.")

        weights_base64 = serialize_weights(updated_weights)
        nonce = self.crypto.generate_nonce()
        timestamp = time.time()
        data_to_sign = weights_base64 + nonce + str(timestamp)
        signature = self.crypto.sign_payload(data_to_sign)

        if self.attack_type == "hash_tampering":
            submit_payload = {
                "device_id": self.crypto.device_id,
                "weights_base64": weights_base64,
                "signature": signature,
                "nonce": nonce,
                "timestamp": timestamp,
                "token": self.token
            }
            submit_payload["weights_base64"] = weights_base64[::-1]
            print(f"[Device {self.crypto.device_id[:8]}] [ATTACK] Tampered payload sent after signing.")
        else:
            submit_payload = self.build_attack_payload(weights_base64, nonce, timestamp, signature)

        self.last_submission = submit_payload.copy()

        print(f"[Device {self.crypto.device_id[:8]}] Submitting secure update...")
        try:
            response = requests.post(
                f"{self.server_url}/update/submit",
                json=submit_payload,
                timeout=10
            )
            if response.status_code == 200:
                print(f"[Device {self.crypto.device_id[:8]}] Update accepted by server.")
            else:
                print(f"[Device {self.crypto.device_id[:8]}] Update rejected: {response.text}")
        except Exception as e:
            print(f"[Device {self.crypto.device_id[:8]}] Error submitting update: {e}")

    async def listen_to_server(self):
        """Connect to WebSocket for real-time events."""
        try:
            async with websockets.connect(self.ws_url) as websocket:
                print(f"[Device {self.crypto.device_id[:8]}] Connected to WebSocket.")
                while True:
                    msg = await websocket.recv()
                    data = json.loads(msg)
                    if data.get("type") == "global_model_updated":
                        print(f"\n[Device {self.crypto.device_id[:8]}] >>> SERVER BROADCAST: Global model updated (Round {data['round']})! Triggering next training cycle.\n")
                        threading.Thread(target=self.run_training_cycle).start()
        except Exception as e:
            print(f"WebSocket Error: {e}")

    def send_completion(self):
        if not self.is_registered:
            return False
        try:
            response = requests.post(
                f"{self.server_url}/device/complete",
                json={"device_id": self.crypto.device_id},
                timeout=10
            )
            if response.status_code == 200:
                print(f"[Device {self.crypto.device_id[:8]}] Completion reported to server.")
                return True
            print(f"[Device {self.crypto.device_id[:8]}] Completion report failed: {response.text}")
            return False
        except Exception as e:
            print(f"[Device {self.crypto.device_id[:8]}] Error sending completion: {e}")
            return False

    def start(self, run_once: bool = False):
        """Start the client node operations."""
        if self.register():
            if run_once:
                self.run_training_cycle()
                self.send_completion()
                return
            threading.Thread(target=self.run_training_cycle, daemon=True).start()
            asyncio.run(self.listen_to_server())

if __name__ == "__main__":
    node = EdgeClientNode()
    node.start()

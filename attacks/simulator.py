import time
import requests
import json
import numpy as np
from edge_devices.crypto_utils import EdgeCrypto
from models.model_utils import serialize_weights

class AttackSimulator:
    def __init__(self, server_url="http://localhost:8000"):
        self.server_url = server_url

    def launch_sybil_attack(self, num_nodes=5):
        """Register multiple fake devices to overwhelm the network (Sybil Attack)."""
        print(f"\n[ATTACK] Launching Sybil Attack with {num_nodes} nodes...")
        for i in range(num_nodes):
            crypto = EdgeCrypto()
            response = requests.post(
                f"{self.server_url}/register",
                json={
                    "device_id": crypto.device_id,
                    "public_key_pem": crypto.get_public_key_pem()
                }
            )
            print(f"  -> Sybil Node {i+1} Registered: {response.status_code == 200}")
        print("[ATTACK] Sybil Attack Complete.")

    def launch_model_poisoning(self):
        """Register a node and send highly anomalous weights (Model Poisoning)."""
        print("\n[ATTACK] Launching Model Poisoning Attack...")
        # 1. Register Malicious Node
        crypto = EdgeCrypto()
        requests.post(
            f"{self.server_url}/register",
            json={"device_id": crypto.device_id, "public_key_pem": crypto.get_public_key_pem()}
        )
        
        # 2. Fetch latest model to get structure
        response = requests.get(f"{self.server_url}/model/latest")
        if response.status_code != 200:
            print("Failed to fetch global model.")
            return

        # 3. Create Poisoned Weights (multiply by 100 to trigger Z-Score)
        import torch
        from models.cnn_model import SimpleCNN
        from models.model_utils import deserialize_model
        
        model = SimpleCNN()
        deserialize_model(model, response.json()["model_base64"])
        
        poisoned_weights = {}
        for name, param in model.named_parameters():
            # Add massive noise and scale up
            noise = torch.randn_like(param.data) * 100
            poisoned_weights[name] = param.data + noise
            
        weights_base64 = serialize_weights(poisoned_weights)
        nonce = crypto.generate_nonce()
        timestamp = time.time()
        
        data_to_sign = weights_base64 + nonce + str(timestamp)
        signature = crypto.sign_payload(data_to_sign)

        # 4. Submit Poisoned Update
        print("  -> Submitting poisoned weights...")
        response = requests.post(
            f"{self.server_url}/update/submit",
            json={
                "device_id": crypto.device_id,
                "weights_base64": weights_base64,
                "signature": signature,
                "nonce": nonce,
                "timestamp": timestamp
            }
        )
        print(f"  -> Server Response: {response.status_code} - {response.text}")
        print("[ATTACK] Poisoning Attack Complete.")

    def launch_replay_attack(self):
        """Capture a valid update and resend it with an old nonce/timestamp."""
        print("\n[ATTACK] Launching Replay Attack...")
        # 1. Register Node
        crypto = EdgeCrypto()
        requests.post(
            f"{self.server_url}/register",
            json={"device_id": crypto.device_id, "public_key_pem": crypto.get_public_key_pem()}
        )
        
        # 2. Create Valid Update Payload
        from models.cnn_model import SimpleCNN
        model = SimpleCNN()
        weights_base64 = serialize_weights(model.state_dict())
        nonce = crypto.generate_nonce()
        timestamp = time.time()
        
        data_to_sign = weights_base64 + nonce + str(timestamp)
        signature = crypto.sign_payload(data_to_sign)

        payload = {
            "device_id": crypto.device_id,
            "weights_base64": weights_base64,
            "signature": signature,
            "nonce": nonce,
            "timestamp": timestamp
        }

        # 3. Send Valid Update (Should succeed)
        print("  -> Sending legitimate update...")
        res1 = requests.post(f"{self.server_url}/update/submit", json=payload)
        print(f"  -> Original Response: {res1.status_code}")

        # 4. Replay the exact same payload
        print("  -> Replaying the exact same payload...")
        res2 = requests.post(f"{self.server_url}/update/submit", json=payload)
        print(f"  -> Replay Response: {res2.status_code} - {res2.text}")
        print("[ATTACK] Replay Attack Complete.")

if __name__ == "__main__":
    simulator = AttackSimulator()
    simulator.launch_sybil_attack()
    time.sleep(2)
    simulator.launch_model_poisoning()
    time.sleep(2)
    simulator.launch_replay_attack()

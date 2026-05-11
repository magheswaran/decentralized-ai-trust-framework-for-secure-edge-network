## Multi-Device Deployment Guide

### Prerequisites
- Python 3.10+
- FastAPI, uvicorn, torch, scikit-learn
- Multiple laptops or virtual machines on same LAN/WiFi

### Architecture Overview
```
┌──────────────────────────┐
│  Central Server (Port 8000)
│  ├─ FastAPI REST API
│  ├─ WebSocket broadcast
│  ├─ Trust Aggregator
│  ├─ FedAvg engine
│  └─ Blockchain ledger
└────────┬─────────────────┘
         │
   ┌─────┼─────┬──────┬──────┐
   │     │     │      │      │
┌──▼──┐ ┌─▼──┐ ┌─▼──┐ ┌─▼──┐ ┌─▼──┐
│Edge1│ │Edge2│ │Edge3│ │Mal1│ │Mal2│
│LAN  │ │LAN  │ │LAN  │ │LAN │ │LAN │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘
```

### Step 1: Configure Server IP
Edit `edge_devices/client_node.py` line 15 to replace `localhost` with server IP:
```python
def __init__(self, server_url="http://<SERVER_IP>:8000", attack_type: str = None):
```

### Step 2: Start Central Server
On the server machine:
```bash
python run_server.py
```
Server runs at `http://<SERVER_IP>:8000`

### Step 3: Register Edge Devices
On each edge device laptop, run:
```bash
# Normal device
python run_edge_client.py --server http://<SERVER_IP>:8000

# Malicious device (optional, for testing)
python run_edge_client.py --server http://<SERVER_IP>:8000 --attack model_poisoning
python run_edge_client.py --server http://<SERVER_IP>:8000 --attack signature_forgery
```

### Step 4: Monitor System
Open dashboard or inspect ledger:
```bash
# View ledger entries
curl http://<SERVER_IP>:8000/ledger

# List connected devices
curl http://<SERVER_IP>:8000/devices

# Get system status
curl http://<SERVER_IP>:8000/status
```

### Step 5: Run Attack Simulation
```bash
python attacks/simulator.py
```

---

## API Endpoints

### Device Registration
```
POST /register
Content-Type: application/json
{
  "device_id": "device-uuid",
  "public_key_pem": "-----BEGIN PUBLIC KEY-----..."
}
Response: {"status": "success", "device_id": "...", "token": "..."}
```

### Fetch Global Model
```
GET /model/latest
Response: {"round": 5, "model_base64": "..."}
```

### Submit Local Update
```
POST /update/submit
Content-Type: application/json
{
  "device_id": "device-uuid",
  "weights_base64": "...",
  "signature": "...",
  "nonce": "...",
  "timestamp": 1234567890.5,
  "token": "..."
}
Response: {"status": "success", "message": "Update accepted"}
```

### WebSocket Events
```
GET /ws
Events broadcasted:
- device_registered: New device joined
- update_accepted: Update added to buffer
- update_rejected: Malicious or anomalous update detected
- attack_detected: Security threat identified
- global_model_updated: FedAvg executed, new round started
```

### System Status
```
GET /devices
GET /status
GET /ledger
```

---

## Failure & Recovery

### Device Goes Offline
- Last seen timestamp tracked
- Aggregator uses available updates after timeout
- Device can re-register with same ID if needed

### Malicious Device Detected
- Trust score drops to 0.0 (banned threshold is 0.3)
- Future submissions rejected
- Entry logged in blockchain

### Update Buffer Timeout
- If no aggregation triggered within 20 seconds, FedAvg executes on partial buffer
- Enables system to progress even with slow/missing devices

---

## Performance Tuning

### Aggregation Threshold
Edit `server/api.py`:
```python
aggregator = FederatedAggregator(aggregation_threshold=3, aggregation_timeout=20)
```
- Lower threshold = faster rounds but noisier gradients
- Higher threshold = cleaner gradients but slower rounds

### Token TTL
Edit `security/token_manager.py`:
```python
TokenManager(secret_key=None, token_ttl=3600)  # 1 hour
```

### Device Inactivity Threshold
Edit `server/trust_manager.py`:
```python
self.INACTIVE_THRESHOLD = 120  # seconds
```

---

## Security Checklist

✓ RSA 2048-bit digital signatures  
✓ SHA-256 hash integrity verification  
✓ Replay attack prevention (nonce + timestamp TTL)  
✓ Model poisoning detection (Z-score + Isolation Forest)  
✓ Token-based session security  
✓ Trust scoring and device banning  
✓ Blockchain audit log with immutability  
✓ WebSocket push notifications  

---

## Troubleshooting

### "Device not registered" error
→ Ensure `/register` is called first and token is included in `/update/submit`

### "Replay attack detected"
→ Client is reusing old nonce/timestamp; system generates new ones automatically

### "Anomaly detected" error
→ Model weights fall outside normal distribution; check for poisoning or extreme scaling

### "Device trust score too low"
→ Device has failed > 3 verification steps; trust score dropped below 0.3 threshold

### Server hangs on startup
→ Blockchain file may be corrupted; delete `ledger_data.json` and restart

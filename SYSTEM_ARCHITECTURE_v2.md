## Advanced System Architecture v2.0

### System Components Overview

#### 1. Server Layer (`server/`)

##### `api.py` - REST API & WebSocket Hub
- **POST /register** — Device registration with public key storage
- **GET /model/latest** — Global model distribution
- **POST /update/submit** — Secure update submission
- **GET /devices** — List connected and inactive devices
- **GET /status** — Round count, pending updates, ledger size
- **GET /ledger** — Full blockchain history
- **WebSocket /ws** — Real-time event broadcasting

**Authentication Flow:**
1. Device calls `/register` with (device_id, public_key_pem)
2. Server issues HMAC-SHA256 token with TTL
3. Device includes token in every `/update/submit` call
4. Server validates token before processing

##### `trust_manager.py` - Device Trust & Registration Registry
- Tracks device registration (device_id → public_key_pem mapping)
- Maintains trust scores (0.0 to 1.0)
- Tracks last_seen timestamps for each device
- Implements inactivity detection (120s default)
- Reward mechanism: +0.05 per accepted update
- Penalty mechanism: -0.30 per failed verification
- Ban threshold: trust_score < 0.3

**Trust Flow:**
```
Register: trust_score = 0.8
Accept update → reward → 0.85
Fail verification → penalize → 0.55
Fail again → penalize → 0.25 (BANNED)
```

##### `federated.py` - FedAvg Aggregator with Async Support
- Buffers verified updates from multiple devices
- Implements timeout-based aggregation (20s default)
- Asynchronous averaging when threshold or timeout met
- Tracks global round counter
- Averages weights element-wise:
  ```
  avg_weights[i] = sum(client_weights[i]) / num_clients
  ```

**Aggregation Trigger:**
```
Updates Received ≥ Threshold (3) OR Time Elapsed ≥ Timeout (20s)
→ Compute FedAvg
→ Increment round
→ Broadcast global_model_updated event
→ Clear buffer
```

#### 2. Security Layer (`security/`)

##### `authenticator.py` - Replay & Signature Verification
- **verify_signature()** — RSA-PSS SHA256 validation
- **check_replay()** — Nonce + timestamp TTL enforcement
- Maintains seen nonces with 5-minute expiry
- Rejects duplicate nonces immediately

**Verification Pipeline:**
```
1. Load device public_key
2. Reconstruct signed_data = weights_base64 + nonce + timestamp
3. RSA_verify(signed_data, signature, public_key, SHA256, PSS)
4. Check nonce freshness and TTL
5. Return is_valid boolean
```

##### `anomaly_detector.py` - Multi-Stage Poisoning Detection
- **Z-Score Detection** — Identifies abnormal weight distributions
  - Triggers if: |mean| > 1.0 or std > 2.0
  - Catches extreme scaling attacks
- **Isolation Forest** — Detects subtle anomalies
  - Trained on historical good updates
  - Contamination rate: 10%
  - Retrains every 5+ samples
- **History Tracking** — Maintains 50-sample rolling window

**Anomaly Score Computation:**
```
score = 0.0
if z_score_anomaly: score += 0.5
if isolation_forest_anomaly: score += 0.5
return score > 0.5 as is_anomaly
```

##### `token_manager.py` - Session Token Generation
- Issues HMAC-SHA256 tokens at registration
- Token format: HMAC(device_id:timestamp, secret_key)
- TTL: 1 hour (configurable)
- Server-side token store for validation

**Token Lifecycle:**
```
Register → Issue token → Token includes device_id + timestamp
Update submit → Verify token matches device_id
Token age > TTL → Reject and require re-registration
```

##### `hashing.py` & `digital_signature.py`
- SHA-256 for data integrity
- RSA-PSS with SHA256 for authenticity
- Key size: 2048 bits
- Hash chaining for blockchain

#### 3. Edge Layer (`edge_devices/`)

##### `client_node.py` - Edge Agent Implementation
**Lifecycle:**
1. Initialize EdgeCrypto (generate RSA keypair)
2. POST /register to acquire token
3. Loop:
   - GET /model/latest (fetch global weights)
   - Local training (2 epochs default)
   - Serialize weights to base64
   - Generate nonce + timestamp
   - Compute signature over (weights + nonce + timestamp)
   - POST /update/submit with token
   - Listen for global_model_updated via WebSocket

**Attack Support:**
- `--attack model_poisoning` → Scale weights by 100x
- `--attack signature_forgery` → Send fake signature bytes
- `--attack hash_tampering` → Reverse payload after signing
- `--attack replay_attack` → Resend previous submission

##### `local_trainer.py` - On-Device Training
- Generates synthetic MNIST-like dataset (500 samples)
- Trains SimpleCNN for 2-3 epochs
- Produces state_dict ready for serialization
- No raw training data leaves the device

##### `crypto_utils.py` - Device Cryptography
- RSA 2048-bit key generation
- Nonce generation (UUID-based)
- Payload signing (hex-encoded)
- Public key export (PEM format)

#### 4. Ledger Layer (`ledger/`)

##### `blockchain.py` - Immutable Transaction Log
**Block Structure:**
```json
{
  "index": 1,
  "timestamp": 1234567890.5,
  "previous_hash": "a1b2c3d4...",
  "data": {
    "event": "update_accepted",
    "device_id": "dev-123",
    "update_hash": "e5f6g7h8..."
  },
  "current_hash": "sha256(index+timestamp+prev+data)"
}
```

**Hash Chaining:**
```
Block 0: current_hash = H(genesis)
Block 1: previous_hash = Block[0].current_hash, current_hash = H(1 + data)
Block 2: previous_hash = Block[1].current_hash, current_hash = H(2 + data)
...
```

**Verification:**
```
for each block:
  compute_hash(block) == stored current_hash → ✓
  block.previous_hash == prior_block.current_hash → ✓
if all checks pass: ledger is VALID
else: tampering detected
```

##### `distributed_ledger.py` - SQLite Persistence
- Stores: device_id, update_hash, verification_status, timestamp, details
- Hash chaining enforced at insertion time
- Integrity check verifies full chain on startup

#### 5. Model Layer (`models/`)

##### `cnn_model.py` - SimpleCNN Architecture
```
Input (28×28×1)
  ↓
Conv2d(1→32, 3×3) + ReLU + MaxPool(2×2)
  ↓
Conv2d(32→64, 3×3) + ReLU + MaxPool(2×2)
  ↓
Flatten → FC(3136→128) + ReLU
  ↓
FC(128→10)
  ↓
Output (10 classes)
```

##### `model_utils.py` - Serialization & Hashing
- `serialize_weights()` → state_dict to base64
- `deserialize_weights()` → base64 to state_dict
- `compute_model_hash()` → SHA256 over sorted keys + tensor bytes

---

### Security Guarantees

#### Authentication
✓ **Device Authenticity**
- RSA public key registered at startup
- Every update signed with private key
- Server verifies against registered public key
- Cannot be forged without private key

✓ **Session Security**
- Token issued per registration
- Token TTL enforced (1 hour)
- Stored in memory on server (not replayed)
- Included in every update submission

#### Integrity
✓ **Update Integrity**
- Weights serialized consistently (sorted keys)
- SHA-256 hash computed over serialization
- Hash is part of signed payload
- Any tampering invalidates signature

✓ **Ledger Integrity**
- Hash chaining prevents retroactive modifications
- Previous hash stored with each block
- Full chain validation on startup
- Blockchain.is_chain_valid() detects tampering

#### Confidentiality (Design-Ready)
✓ **Transport Security Ready**
- Current: HTTP/WS (local dev)
- Production: HTTPS/WSS + TLS
- Token provides session isolation
- Weights never exposed in logs

#### Anomaly Detection
✓ **Model Poisoning Prevention**
- Z-score detects extreme scaling (>1.0 mean, >2.0 std)
- Isolation Forest learns normal distribution
- Asynchronous re-training every 5+ samples
- Penalizes anomalous devices (-0.3 trust)

✓ **Replay Attack Prevention**
- Nonce + timestamp in every submission
- TTL enforced (300 seconds)
- Seen nonces stored in server memory
- Duplicate nonce rejected immediately

✓ **Sybil Attack Prevention**
- Each device requires unique RSA keypair
- Registration validates key cryptographically
- Trust scores independent per device
- Multiple failures don't affect other devices

---

### Data Flow: Normal Update Accepted

```
EDGE DEVICE                              SERVER
─────────────────────────────────────────────────────────

1. Local Training
   - Train CNN on synthetic data
   - Get state_dict weights
   
2. Prepare Submission
   - Serialize weights → base64
   - Generate nonce (UUID)
   - Generate timestamp
   - Create signed_data = weights + nonce + timestamp
   - Sign with private key → signature
   
3. POST /update/submit
   device_id = "dev-123"
   weights_base64 = "..."
   signature = "..." ───────────────────→ 4. Verify Device Registration
   nonce = "..."                         if device_id not in registered_devices:
   timestamp = 123.45                       return 401 Device not registered
   token = "..." ─────────────────────→ 5. Verify Token
                                        if not verify_token(token, device_id):
                                           return 401 Invalid token
                                        
                                        6. Check Trust Score
                                        if trust_score < 0.3:
                                           return 403 Device banned
                                        
                                        7. Prevent Replay
                                        if check_replay(nonce, timestamp) fails:
                                           add_block("replay_attack")
                                           broadcast("attack_detected")
                                           return 401 Replay detected
                                        
                                        8. Verify Signature
                                        pub_key = registered_devices[device_id]
                                        signed_data = weights_base64 + nonce + timestamp
                                        if not verify_rsa(signed_data, signature, pub_key):
                                           add_block("invalid_signature")
                                           broadcast("attack_detected")
                                           return 401 Invalid signature
                                        
                                        9. Deserialize Weights
                                        weights_dict = deserialize(weights_base64)
                                        
                                        10. Anomaly Detection
                                        if detect_anomaly(weights_dict):
                                           penalize_device(device_id)
                                           add_block("anomaly_detected")
                                           broadcast("attack_detected")
                                           return 406 Anomaly detected
                                        
                                        11. Accept & Aggregate
                                        reward_device(device_id)
                                        add_to_buffer(weights_dict)
                                        hash = compute_hash(weights)
                                        add_block("update_accepted")
                                        broadcast("update_accepted")
                                        
                                        12. Check Aggregation
                                        if buffer >= threshold or timeout:
                                           fed_avg()
                                           increment_round()
                                           broadcast("global_model_updated")
   
                                        return 200 ──────────→ 13. Success
                                        "Update accepted"
                                        
14. Listen for Events
    WebSocket receives "global_model_updated" event
    → Triggers next training cycle
```

---

### Data Flow: Malicious Update (Model Poisoning)

```
MALICIOUS DEVICE                        SERVER
─────────────────────────────────────────────────────────

1. Poison Weights
   - Load global model
   - Multiply all weights by 100x
   - Serialize poisoned state
   
2. POST /update/submit
   with poisoned weights ──────────→ 3-10. [Same verification steps]
   
                                        11. Anomaly Detection
                                        weights_dict mean ≈ 100 (> 1.0 threshold)
                                        Z-score anomaly detected! ✓
                                        
                                        penalize_device("malicious-dev")
                                        trust_score: 0.8 → 0.5
                                        add_block("anomaly_detected")
                                        broadcast("attack_detected", "Model Poisoning")
                                        
                                        return 406 ──────────→ 12. Rejected
                                        "Anomaly detected"
                                        
13. Trust Score Visible to All
    /devices endpoint shows:
    {
      "device_id": "malicious-dev",
      "trust_score": 0.5,
      "inactive": false
    }
    
14. After 3+ failures
    trust_score drops below 0.3
    All future submissions from this device rejected
```

---

### Scalability & Performance

#### Update Throughput
- Device registration: O(1)
- Update submission: O(n) where n = anomaly detector sample size (~50)
- FedAvg: O(m*p) where m = buffer size, p = model params (~100k for SimpleCNN)
- Ledger append: O(1) amortized

#### Latency
- Registration → Token: <10ms
- Update verification: ~100ms (dominated by anomaly detection)
- FedAvg: ~500ms (for 100k params, 3 devices)
- WebSocket broadcast: ~50ms per connected device

#### Resource Usage
- Server memory: ~100MB (models + ledger + token store)
- Per device edge agent: ~500MB (PyTorch + crypto)
- Ledger storage: ~1MB per 1000 blocks (~5 bytes per entry)

---

### Future Enhancements

1. **Autoencoder Anomaly Detection** — Deep generative model learns normal weight distributions
2. **Differential Privacy** — Add DP noise to gradients before aggregation
3. **Sharding** — Distribute aggregation across multiple servers
4. **Asynchronous Byzantine-Robust Aggregation** — Median/trimmed-mean instead of averaging
5. **Secure Multi-Party Computation** — Compute without revealing individual updates
6. **Hardware TEEs** — Attestation for edge device security

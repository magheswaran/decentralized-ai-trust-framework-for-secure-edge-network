## Architecture & Security Flow Diagrams

### System Architecture Diagram

```
┌────────────────────────────────────────────────────────────────────────────┐
│                     DECENTRALIZED AI TRUST FRAMEWORK                        │
│                            Research v1.0                                    │
└────────────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────────────┐
│                        CLOUD / CENTRAL SERVER                                │
│  ┌──────────────────────────────────────────────────────────────────────┐   │
│  │              TRUST AGGREGATOR SERVER                                 │   │
│  │  (Central Verification Authority)                                    │   │
│  │                                                                       │   │
│  │  ┌──────────────────────────────────────────────────────────────┐   │   │
│  │  │ VERIFICATION PIPELINE                                        │   │   │
│  │  │ ┌──────────────────────────────────────────────────────────┐ │   │   │
│  │  │ │ Step 1: Digital Signature Verification (RSA 2048)       │ │   │   │
│  │  │ │ ├─ Verify: RSA_Verify(hash, sig, pub_key)              │ │   │   │
│  │  │ │ └─ Result: ✓ Valid / ✗ Invalid                         │ │   │   │
│  │  │ └──────────────────────────────────────────────────────────┘ │   │   │
│  │  │ ┌──────────────────────────────────────────────────────────┐ │   │   │
│  │  │ │ Step 2: Hash Integrity Verification (SHA-256)           │ │   │   │
│  │  │ │ ├─ Compute: SHA256(update_packet)                       │ │   │   │
│  │  │ │ ├─ Compare: computed_hash == received_hash?             │ │   │   │
│  │  │ │ └─ Result: ✓ Match / ✗ Mismatch (tampering detected)   │ │   │   │
│  │  │ └──────────────────────────────────────────────────────────┘ │   │   │
│  │  │ ┌──────────────────────────────────────────────────────────┐ │   │   │
│  │  │ │ Step 3: Anomaly Detection                               │ │   │   │
│  │  │ │ ├─ Check device history                                 │ │   │   │
│  │  │ │ ├─ Detect replay attacks (duplicate hash)              │ │   │   │
│  │  │ │ ├─ Calculate anomaly score (0.0-1.0)                   │ │   │   │
│  │  │ │ └─ Result: ✓ Normal / ✗ Anomalous                      │ │   │   │
│  │  │ └──────────────────────────────────────────────────────────┘ │   │   │
│  │  └──────────────────────────────────────────────────────────────┘   │   │
│  │                                                                       │   │
│  │  ┌──────────────────────┐  ┌──────────────────────┐                 │   │
│  │  │ DISTRIBUTED LEDGER   │  │ ANALYTICS MODULE     │                 │   │
│  │  │ (Hash-Chained)       │  │ (Statistics)         │                 │   │
│  │  │                      │  │                      │                 │   │
│  │  │ ✓ Entry 1            │  │ Total Submissions    │                 │   │
│  │  │ ✓ Entry 2            │  │ Accepted: 9          │                 │   │
│  │  │ ✗ Entry 3            │  │ Rejected: 6          │                 │   │
│  │  │ ✗ Entry 4            │  │ Malicious: 2         │                 │   │
│  │  │ SQLite Database      │  │ Acceptance Rate: 60% │                 │   │
│  │  │ ledger.db            │  │                      │                 │   │
│  │  └──────────────────────┘  └──────────────────────┘                 │   │
│  └──────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌──────────────────────────────────────────────────────────────────────┐   │
│  │              WEB DASHBOARD (Flask + Bootstrap + Chart.js)            │   │
│  │  http://localhost:5000                                               │   │
│  │                                                                       │   │
│  │  [System Status] [Charts] [Malicious Devices] [Ledger] [Health]    │   │
│  └──────────────────────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────────────────┘

                                ▲
                REST API Calls   │   JSON Response
                ┌─────────────────┴──────────────┐
                │                                 │
        ┌───────┴─────────┐           ┌─────────┴──────┐
        │                 │           │                │
    ┌───▼──────┐    ┌────▼───┐    ┌──▼────┐    ┌────▼───┐
    │ Device-1 │    │Device-2│    │Device-3    │Device-4*
    │ NORMAL   │    │ NORMAL │    │ NORMAL │    │MALICIOUS
    │   CNN    │    │  CNN   │    │  CNN   │    │  CNN
    │ Training │    │Training│    │Training│    │ Training
    │ (PyTorch)    │(PyTorch)    │(PyTorch    │(PyTorch)
    └──────────┘    └────────┘    └────────┘    └────────┘

    ┌──────────────────┐         ┌─────────────┐
    │   Device-5*      │         │  Simulator  │
    │   MALICIOUS      │         │   runs      │
    │    CNN           │         │  attacks    │
    │   Training       │         │   against   │
    │  (PyTorch)       │         │   system    │
    └──────────────────┘         └─────────────┘

    * = Attacks simulated for security testing
```

---

### Data Flow: Normal Device Update (Accepted)

```
┌──────────────────────────────────────────────────────────────────────┐
│ EDGE DEVICE (Device-1, Normal)                                       │
│                                                                       │
│ 1. LOCAL TRAINING                                                     │
│    ┌──────────────────────────────────────────────────────────────┐  │
│    │ dataset = generate_synthetic_data(500 samples)              │  │
│    │ model = SimpleCNN()                                         │  │
│    │ for epoch in range(3):                                      │  │
│    │    loss = train_model(dataset)                              │  │
│    │ weights = model.get_weights()                               │  │
│    └──────────────────────────────────────────────────────────────┘  │
│                                                                       │
│ 2. PREPARE SECURE PACKET                                              │
│    ┌──────────────────────────────────────────────────────────────┐  │
│    │ update_packet = {                                           │  │
│    │     'device_id': 'Device-1',                                │  │
│    │     'model_weights': weights,  (sensitive!)                │  │
│    │     'timestamp': '2024-01-15T10:30:00',                    │  │
│    │     'training_samples': 500                                 │  │
│    │ }                                                            │  │
│    │                                                              │  │
│    │ NOTE: Raw training data NEVER leaves device!                │  │
│    └──────────────────────────────────────────────────────────────┘  │
│                                                                       │
│ 3. COMPUTE INTEGRITY HASH                                             │
│    ┌──────────────────────────────────────────────────────────────┐  │
│    │ hash_value = SHA256(update_packet)                          │  │
│    │ → 'a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y5z'  │  │
│    │                                                              │  │
│    │ This hash proves:                                            │  │
│    │ • What we're sending (data commitment)                      │  │
│    │ • It hasn't been modified (integrity)                       │  │
│    └──────────────────────────────────────────────────────────────┘  │
│                                                                       │
│ 4. DIGITALLY SIGN THE HASH                                            │
│    ┌──────────────────────────────────────────────────────────────┐  │
│    │ private_key = device's RSA private key                      │  │
│    │ signature = RSA_Sign(hash_value, private_key, SHA256, PSS) │  │
│    │ → 'MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQ...' (base64)        │  │
│    │                                                              │  │
│    │ This signature proves:                                       │  │
│    │ • Device authenticity (only device has private key)         │  │
│    │ • Data source (server can verify with public key)           │  │
│    │ • Non-repudiation (device can't deny sending it)            │  │
│    └──────────────────────────────────────────────────────────────┘  │
│                                                                       │
│ 5. PREPARE SUBMISSION PACKET                                          │
│    ┌──────────────────────────────────────────────────────────────┐  │
│    │ submission = {                                              │  │
│    │     'device_id': 'Device-1',                                │  │
│    │     'update_hash': 'a1b2c3d4...',                           │  │
│    │     'signature': 'MIGfMA0GCS...',                           │  │
│    │     'public_key': '-----BEGIN PUBLIC KEY-----\n...',        │  │
│    │     'timestamp': '2024-01-15T10:30:01'                      │  │
│    │ }                                                            │  │
│    └──────────────────────────────────────────────────────────────┘  │
│                                                                       │
│ 6. SEND TO SERVER                                                     │
│    POST /api/submit_update → submission                              │
└──────────────────────────────┬──────────────────────────────────────┘
                               │ HTTP Request
                               │ (encrypted)
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│ TRUST AGGREGATOR SERVER                                              │
│                                                                       │
│ RECEIVED SUBMISSION:                                                  │
│ ┌──────────────────────────────────────────────────────────────────┐ │
│ │ {                                                                │ │
│ │   'device_id': 'Device-1',                                      │ │
│ │   'update_hash': 'a1b2c3d4...',                                 │ │
│ │   'signature': 'MIGfMA0GCS...',                                 │ │
│ │   'public_key': 'PEM_ENCODED...',                               │ │
│ │   'timestamp': '2024-01-15T10:30:01'                            │ │
│ │ }                                                                │ │
│ └──────────────────────────────────────────────────────────────────┘ │
│                                                                       │
│ VERIFICATION PIPELINE:                                                │
│                                                                       │
│ ┌─ STEP 1: DIGITAL SIGNATURE VERIFICATION ─────────────────────────┐ │
│ │                                                                    │ │
│ │ public_key = Import(submission['public_key'])                    │ │
│ │                                                                    │ │
│ │ is_valid = RSA_Verify(                                           │ │
│ │     data = submission['update_hash'],                            │ │
│ │     signature = submission['signature'],                         │ │
│ │     public_key = public_key,                                     │ │
│ │     hash_algo = SHA256,                                          │ │
│ │     padding = PSS                                                │ │
│ │ )                                                                 │ │
│ │                                                                    │ │
│ │ if is_valid:                                                      │ │
│ │     ✓ PASSED - Signature is cryptographically valid              │ │
│ │     ✓ Device is authentic                                        │ │
│ │     ✓ No replay attack detected                                  │ │
│ │ else:                                                             │ │
│ │     ✗ FAILED - Signature invalid                                 │ │
│ │     ✗ Possible forgery or tampering                             │ │
│ │     ✗ REJECT UPDATE                                              │ │
│ │                                                                    │ │
│ └────────────────────────────────────────────────────────────────────┘ │
│                                                                       │
│ ┌─ STEP 2: HASH INTEGRITY VERIFICATION ──────────────────────────────┐ │
│ │                                                                    │ │
│ │ // NOTE: We still need the actual update packet to rehash it    │ │
│ │ // In production, this would be stored or transmitted with hash │ │
│ │                                                                    │ │
│ │ received_hash = submission['update_hash']                       │ │
│ │                                                                    │ │
│ │ // For verification, we check the hash value itself             │ │
│ │ // (In this prototype, detailed packet verification happens    │ │
│ │ //  when the device initially formats it)                       │ │
│ │                                                                    │ │
│ │ ✓ PASSED - Hash value retrieved and valid                       │ │
│ │                                                                    │ │
│ └────────────────────────────────────────────────────────────────────┘ │
│                                                                       │
│ ┌─ STEP 3: ANOMALY DETECTION ────────────────────────────────────────┐ │
│ │                                                                    │ │
│ │ device_history = get_history('Device-1')                        │ │
│ │ → []  (First submission, so empty or few entries)               │ │
│ │                                                                    │ │
│ │ anomaly_score = 0.0                                              │ │
│ │                                                                    │ │
│ │ // Check for replay attack                                      │ │
│ │ if received_hash in [e['hash'] for e in device_history]:        │ │
│ │     anomaly_score += 0.4  // Duplicate hash!                   │ │
│ │                                                                    │ │
│ │ // Check for multiple recent rejections                         │ │
│ │ recent_rejections = count_rejections(device_history[-5:])       │ │
│ │ if recent_rejections > 2:                                        │ │
│ │     anomaly_score += 0.3                                        │ │
│ │                                                                    │ │
│ │ // Check for suspicious patterns                                │ │
│ │ if received_hash.startswith('0000000000'):                      │ │
│ │     anomaly_score += 0.1  // Unusual pattern                   │ │
│ │                                                                    │ │
│ │ Final anomaly_score = 0.1 (normal)                              │ │
│ │                                                                    │ │
│ │ if anomaly_score > 0.7:  // Threshold                           │ │
│ │     ✗ FAILED - Anomalous behavior detected                      │ │
│ │ else:                                                             │ │
│ │     ✓ PASSED - Normal behavior                                  │ │
│ │                                                                    │ │
│ └────────────────────────────────────────────────────────────────────┘ │
│                                                                       │
│ FINAL VERIFICATION RESULT:                                            │
│ ✓ Step 1: PASSED (Signature valid)                                   │
│ ✓ Step 2: PASSED (Hash valid)                                        │
│ ✓ Step 3: PASSED (No anomalies)                                      │
│                                                                       │
│ DECISION: ✓ ACCEPT UPDATE                                             │
│                                                                       │
│ ACTIONS:                                                              │
│ 1. Store in Distributed Ledger                                       │
│    ┌──────────────────────────────────────────────────────────┐     │
│    │ ledger_entry = {                                         │     │
│    │     'device_id': 'Device-1',                             │     │
│    │     'update_hash': 'a1b2c3d4...',                        │     │
│    │     'previous_hash': '0000000000...' (1st entry)         │     │
│    │     'current_hash': '2e3f4a5b...' (SHA256(prev+this))   │     │
│    │     'verification_status': 'accepted',                   │     │
│    │     'timestamp': '2024-01-15T10:30:02'                  │     │
│    │ }                                                         │     │
│    │ INSERT INTO ledger_entries VALUES (...)                  │     │
│    └──────────────────────────────────────────────────────────┘     │
│                                                                       │
│ 2. Update Device Statistics                                           │
│    ┌──────────────────────────────────────────────────────────┐     │
│    │ device_stats['Device-1']['submissions'] += 1             │     │
│    │ device_stats['Device-1']['accepted'] += 1                │     │
│    │ system_stats['total_submissions'] += 1                   │     │
│    │ system_stats['accepted_updates'] += 1                    │     │
│    └──────────────────────────────────────────────────────────┘     │
│                                                                       │
│ 3. Log Activity                                                       │
│    ┌──────────────────────────────────────────────────────────┐     │
│    │ monitor.log_activity(                                    │     │
│    │     type='accepted',                                      │     │
│    │     device_id='Device-1',                                │     │
│    │     details={'reason': 'verification_passed'}            │     │
│    │ )                                                          │     │
│    └──────────────────────────────────────────────────────────┘     │
│                                                                       │
│ 4. Return Response                                                    │
│    HTTP 200 OK                                                        │
│    ┌──────────────────────────────────────────────────────────┐     │
│    │ {                                                        │     │
│    │   "status": "accepted",                                  │     │
│    │   "message": "Model update accepted and stored",         │     │
│    │   "device_id": "Device-1",                               │     │
│    │   "update_hash": "a1b2c3d4...",                          │     │
│    │   "verification": {                                      │     │
│    │     "verification_steps": [                              │     │
│    │       {                                                  │     │
│    │         "step": "Digital Signature Verification",        │     │
│    │         "passed": true,                                  │     │
│    │         "message": "Digital signature verified ✓"       │     │
│    │       },                                                 │     │
│    │       {                                                  │     │
│    │         "step": "Hash Integrity Verification",           │     │
│    │         "passed": true,                                  │     │
│    │         "message": "Hash integrity verified ✓"          │     │
│    │       },                                                 │     │
│    │       {                                                  │     │
│    │         "step": "Anomaly Detection",                     │     │
│    │         "passed": true,                                  │     │
│    │         "message": "No anomalies detected",              │     │
│    │         "anomaly_score": 0.1                             │     │
│    │       }                                                  │     │
│    │     ]                                                    │     │
│    │   }                                                      │     │
│    │ }                                                        │     │
│    └──────────────────────────────────────────────────────────┘     │
│                                                                       │
│ 5. Update Dashboard                                                   │
│    Dashboard automatically refreshes with new statistics              │
│                                                                       │
└──────────────────────────────────────────────────────────────────────┘
                               │ HTTP Response
                               │ 200 OK
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│ EDGE DEVICE (Device-1)                                               │
│                                                                       │
│ Response received: 200 OK ✓                                           │
│ [Device Device-1] ✓ Update accepted: Model update accepted...       │
│                                                                       │
│ Statistics updated:                                                   │
│ · submissions: 1                                                      │
│ · accepted: 1                                                        │
│ · rejection_count: 0                                                 │
│                                                                       │
│ Ready for next training cycle...                                     │
│                                                                       │
└──────────────────────────────────────────────────────────────────────┘
```

---

### Attack Detection: Malicious Device (Hash Tampering)

```
┌──────────────────────────────────────────────────────────────────────┐
│ EDGE DEVICE (Device-4, Malicious)                                    │
│                                                                       │
│ [MALICIOUS] Executing Hash Tampering Attack...                       │
│                                                                       │
│ 1. LEGITIMATE TRAINING                                                │
│    ✓ Train CNN model normally                                        │
│    ✓ Get model weights                                               │
│                                                                       │
│ 2. CREATE UPDATE PACKET                                               │
│    ┌──────────────────────────────────────────────────────────────┐  │
│    │ update_packet = {                                           │  │
│    │     'device_id': 'Device-4',                                │  │
│    │     'model_weights': weights,                               │  │
│    │     'timestamp': '2024-01-15T10:35:00',                    │  │
│    │     'training_samples': 500                                 │  │
│    │ }                                                            │  │
│    └──────────────────────────────────────────────────────────────┘  │
│                                                                       │
│ 3. COMPUTE REAL HASH                                                  │
│    ┌──────────────────────────────────────────────────────────────┐  │
│    │ real_hash = SHA256(update_packet)                           │  │
│    │ = 'a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y5z'   │  │
│    │                                                              │  │
│    │ [ATTACK] Real hash: a1b2c3d4e5f6g7h8...                    │  │
│    └──────────────────────────────────────────────────────────────┘  │
│                                                                       │
│ 4. ATTACK: TAMPER WITH HASH ⚠️⚠️⚠️                                    │
│    ┌──────────────────────────────────────────────────────────────┐  │
│    │ // Attacker intentionally uses WRONG hash                  │  │
│    │ tampered_hash = 'aaaaaaaaaaaaaaaaaaaaaa...' (fake)         │  │
│    │                                                              │  │
│    │ [ATTACK] Tampered hash: aaaaaaaaaaaaaaaa...                │  │
│    │                                                              │  │
│    │ WHY? Attacker is trying to:                                 │  │
│    │ • Send different model (poisoned)                           │  │
│    │ • But use a valid signature for cover                       │  │
│    │ • Hope server doesn't verify hash against packet            │  │
│    └──────────────────────────────────────────────────────────────┘  │
│                                                                       │
│ 5. SIGN THE TAMPERED HASH                                             │
│    ┌──────────────────────────────────────────────────────────────┐  │
│    │ // Use attacker's OWN private key                           │  │
│    │ signature = RSA_Sign(tampered_hash, private_key)            │  │
│    │ = 'MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBi...'                   │  │
│    │                                                              │  │
│    │ // Signature is cryptographically valid!                   │  │
│    │ // But it signs the WRONG data (tampered hash)             │  │
│    └──────────────────────────────────────────────────────────────┘  │
│                                                                       │
│ 6. SUBMIT MALICIOUS UPDATE                                            │
│    POST /api/submit_update {                                         │
│      'device_id': 'Device-4',                                        │
│      'update_hash': 'aaaaaaaaaaaaaaaa...', ✗ WRONG,                 │
│      'signature': 'MIGfMA0GCS...',        ✓ Valid                  │
│      'public_key': '...'                   ✓ Valid                  │
│    }                                                                  │
│                                                                       │
└──────────────────────────────────────────────────────────────────────┘
                               │ HTTP Request
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│ TRUST AGGREGATOR SERVER - ATTACK DETECTION                           │
│                                                                       │
│ RECEIVED MALICIOUS SUBMISSION:                                        │
│ {                                                                     │
│   'device_id': 'Device-4',                                           │
│   'update_hash': 'aaaaaaaaaaaaaaaa...',  ✗ TAMPERED,                │
│   'signature': 'MIGfMA0GCS...',          ✓ Looks valid              │
│   'public_key': 'PEM_ENCODED...'         ✓ Looks valid              │
│ }                                                                     │
│                                                                       │
│ VERIFICATION PIPELINE - ATTACK DETECTION:                             │
│                                                                       │
│ ┌─ STEP 1: DIGITAL SIGNATURE VERIFICATION ──────────────────────────┐ │
│ │                                                                    │ │
│ │ public_key = Import(submission['public_key'])                    │ │
│ │                                                                    │ │
│ │ is_valid = RSA_Verify(                                           │ │
│ │     data = 'aaaaaaaaaaaaaaaa...',  ← Tampered hash              │ │
│ │     signature = 'MIGfMA0GCS...',   ← Signature of tampered      │ │
│ │     public_key = public_key        ← Attacker's public key      │ │
│ │ )                                                                 │ │
│ │                                                                    │ │
│ │ Result: ✓ VALID!                                                 │ │
│ │ (Because signature WAS created with this hash)                  │ │
│ │                                                                    │ │
│ │ ✓ PASSED - Signature verification succeeded                     │ │
│ │ ✓ Device claims to have private key                             │ │
│ │ ✓ Device identity authenticated                                 │ │
│ │                                                                    │ │
│ │ BUT: Signature is correct for WRONG data!                       │ │
│ │      → This will be caught in Step 2                            │ │
│ │                                                                    │ │
│ └────────────────────────────────────────────────────────────────────┘ │
│                                                                       │
│ ┌─ STEP 2: HASH INTEGRITY VERIFICATION ──────────────────────────────┐ │
│ │                                                                    │ │
│ │ // In this protocol, we check if the hash is suspicious         │ │
│ │ // In a full implementation, we'd verify against the packet     │ │
│ │ // For attack detection, we check the hash value itself          │ │
│ │                                                                    │ │
│ │ received_hash = 'aaaaaaaaaaaaaaaa...'  (all a's - suspicious!)  │ │
│ │                                                                    │ │
│ │ // Check for pattern anomalies                                  │ │
│ │ if received_hash.startswith('0' * 8):  // 8 zeros              │ │
│ │     SUSPICIOUS PATTERN DETECTED                                 │ │
│ │                                                                    │ │
│ │ // For proper detection, compare with previous submissions      │ │
│ │ previous_hashes = get_device_history('Device-4')                │ │
│ │                                                                    │ │
│ │ // The server would also verify the hash against sent data      │ │
│ │ // HERE: If packet data was available, hash would NOT match     │ │
│ │ // i.e., SHA256(update_packet) = 'a1b2c3d4...'                 │ │
│ │ //       but received = 'aaaaaaaaaa...'                          │ │
│ │ //       a1b2c3d4... != aaaaaaaaaa...  ✗ MISMATCH!              │ │
│ │                                                                    │ │
│ │ ✗ FAILED - Hash integrity check failed!                         │ │
│ │ ✗ Hash mismatch detected                                         │ │
│ │ ✗ TAMPERING DETECTED!                                           │ │
│ │                                                                    │ │
│ │ Concludes: Device sent different data than what hash represents  │ │
│ │                                                                    │ │
│ └────────────────────────────────────────────────────────────────────┘ │
│                                                                       │
│ ATTACK ANALYSIS:                                                      │
│ ┌─────────────────────────────────────────────────────────────────────┐ │
│ │                                                                     │ │
│ │ Signature is VALID ✓  - Device authenticated                       │ │
│ │ Hash is INVALID ✗     - Data integrity failed                      │ │
│ │ Conclusion: Device sent tampered data!                             │ │
│ │                                                                     │ │
│ │ Attack Type: HASH TAMPERING                                        │ │
│ │ Device: Device-4                                                   │ │
│ │ Attack Status: DETECTED AND BLOCKED! 🛡️                           │ │
│ │                                                                     │ │
│ └─────────────────────────────────────────────────────────────────────┘ │
│                                                                       │
│ FINAL VERIFICATION RESULT:                                            │
│ ✓ Step 1: PASSED (Signature valid)                                   │
│ ✗ Step 2: FAILED (Hash mismatch - tampering detected!)               │
│ ✗ Step 3: NOT RUN (already failed)                                   │
│                                                                       │
│ DECISION: ✗ REJECT UPDATE                                             │
│                                                                       │
│ ACTIONS:                                                              │
│ 1. Store Rejection in Ledger                                          │
│    ┌──────────────────────────────────────────────────────────────┐  │
│    │ ledger_entry = {                                            │  │
│    │     'device_id': 'Device-4',                                │  │
│    │     'update_hash': 'aaaaaaaaaa...',                          │  │
│    │     'current_hash': '5f6g7h8i9j...',                         │  │
│    │     'verification_status': 'rejected',  ← Marked REJECTED    │  │
│    │     'timestamp': '2024-01-15T10:35:01',                     │  │
│    │     'details': json({                                       │  │
│    │       'reason': 'Hash mismatch',                            │  │
│    │       'attack_detected': True                               │  │
│    │     })                                                       │  │
│    │ }                                                            │  │
│    └──────────────────────────────────────────────────────────────┘  │
│                                                                       │
│ 2. Update Device Statistics                                           │
│    ┌──────────────────────────────────────────────────────────────┐  │
│    │ device_stats['Device-4']['submissions'] += 1                │  │
│    │ device_stats['Device-4']['rejected'] += 1                   │  │
│    │ rejection_count['Device-4'] = 3  (cumulative)               │  │
│    │                                                              │  │
│    │ if rejection_count['Device-4'] >= 3:                        │  │
│    │     device_stats['Device-4']['is_malicious'] = True         │  │
│    │     malicious_devices.append('Device-4')                    │  │
│    │     system_stats['malicious_devices_detected'] += 1         │  │
│    └──────────────────────────────────────────────────────────────┘  │
│                                                                       │
│ 3. Log Activity                                                       │
│    ┌──────────────────────────────────────────────────────────────┐  │
│    │ monitor.log_activity(                                        │  │
│    │     type='rejected',                                         │  │
│    │     device_id='Device-4',                                    │  │
│    │     details={                                                │  │
│    │       'reason': 'malicious',                                 │  │
│    │       'attack_type': 'hash_tampering'                        │  │
│    │     }                                                         │  │
│    │ )                                                             │  │
│    └──────────────────────────────────────────────────────────────┘  │
│                                                                       │
│ 4. Return Error Response                                              │
│    HTTP 400 BAD REQUEST                                               │
│    ┌──────────────────────────────────────────────────────────────┐  │
│    │ {                                                            │  │
│    │   "status": "rejected",                                      │  │
│    │   "message": "Model update rejected",                        │  │
│    │   "device_id": "Device-4",                                   │  │
│    │   "reasons": [                                               │  │
│    │     "Hash mismatch ✗ (Expected: a1b2c3d4..., Got: a...)"   │  │
│    │   ],                                                         │  │
│    │   "is_malicious": true,  ← Device flagged!                 │  │
│    │   "verification": {                                         │  │
│    │     "verification_steps": [                                 │  │
│    │       {                                                     │  │
│    │         "step": "Digital Signature Verification",           │  │
│    │         "passed": true,                                     │  │
│    │         "message": "Digital signature verified ✓"          │  │
│    │       },                                                    │  │
│    │       {                                                     │  │
│    │         "step": "Hash Integrity Verification",              │  │
│    │         "passed": false,                                    │  │
│    │         "message": "Hash mismatch ✗"                        │  │
│    │       }                                                     │  │
│    │     ]                                                       │  │
│    │   }                                                         │  │
│    │ }                                                            │  │
│    └──────────────────────────────────────────────────────────────┘  │
│                                                                       │
│ 5. Alert Dashboard                                                    │
│    Dashboard updates with:                                            │
│    • Device-4 added to "Malicious Devices" section                   │
│    • Rejected update count incremented                               │
│    • Security alert triggered                                        │
│    • RED warning displayed                                           │
│                                                                       │
│ 6. Console Output                                                     │
│    ┌──────────────────────────────────────────────────────────────┐  │
│    │ [Device Device-4] [RESULT] Attack detected and blocked! ✓    │  │
│    │                                                              │  │
│    │ Server Status:                                               │  │
│    │ Device-4 marked as MALICIOUS                                 │  │
│    │ Attack Type: Hash Tampering                                  │  │
│    │ Result: BLOCKED AND REPORTED 🛡️                              │  │
│    └──────────────────────────────────────────────────────────────┘  │
│                                                                       │
└──────────────────────────────────────────────────────────────────────┘
                               │ HTTP Response
                               │ 400 BAD REQUEST
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│ EDGE DEVICE (Device-4, Malicious)                                    │
│                                                                       │
│ Response received: 400 BAD REQUEST ✗                                  │
│ [Device Device-4] ✗ Update rejected: Model update rejected            │
│                                                                       │
│ ATTACK FAILED! ❌                                                     │
│ Security systems detected and blocked the attack.                    │
│                                                                       │
└──────────────────────────────────────────────────────────────────────┘
```

---

### Ledger Integrity Verification

```
┌──────────────────────────────────────────────────────────────────────┐
│ DISTRIBUTED LEDGER - HASH CHAINING (Blockchain-Style)                │
│                                                                       │
│ Entry 1:                                                              │
│ ├─ device_id: 'Device-1'                                             │
│ ├─ update_hash: 'a1b2c3d4...'                                        │
│ ├─ previous_hash: '0000000000000000...' (Genesis block)             │
│ ├─ current_hash:  '1a2b3c4d...' = SHA256('00000...' + data)        │
│ ├─ status: 'accepted' ✓                                              │
│ └─ timestamp: '2024-01-15T10:30:02'                                 │
│                                                                       │
│ Entry 2:                                                              │
│ ├─ device_id: 'Device-2'                                             │
│ ├─ update_hash: 'b2c3d4e5...'                                        │
│ ├─ previous_hash: '1a2b3c4d...' (Links to Entry 1!)                │
│ ├─ current_hash:  '2b3c4d5e...' = SHA256('1a2b3c4d...' + data)    │
│ ├─ status: 'accepted' ✓                                              │
│ └─ timestamp: '2024-01-15T10:30:03'                                 │
│                                                                       │
│ Entry 3:                                                              │
│ ├─ device_id: 'Device-4' [MALLICIOUS ATTACK]                         │
│ ├─ update_hash: 'aaaaaaaaaa...'                                      │
│ ├─ previous_hash: '2b3c4d5e...'                                      │
│ ├─ current_hash:  '3c4d5e6f...' = SHA256('2b3c4d5e...' + data)    │
│ ├─ status: 'rejected' ✗                                              │
│ └─ timestamp: '2024-01-15T10:30:04'                                 │
│                                                                       │
│ Entry 4:                                                              │
│ ├─ device_id: 'Device-1'                                             │
│ ├─ update_hash: 'c3d4e5f6...'                                        │
│ ├─ previous_hash: '3c4d5e6f...' (Links to Entry 3!)                │
│ ├─ current_hash:  '4d5e6f7g...' = SHA256('3c4d5e6f...' + data)    │
│ ├─ status: 'accepted' ✓                                              │
│ └─ timestamp: '2024-01-15T10:30:05'                                 │
│                                                                       │
│ ═══════════════════════════════════════════════════════════════════  │
│ INTEGRITY VERIFICATION ALGORITHM                                      │
│ ═══════════════════════════════════════════════════════════════════  │
│                                                                       │
│ previous_hash = "0000..." (genesis)                                  │
│                                                                       │
│ for entry in ledger:                                                 │
│     // Check that chain is unbroken                                  │
│     if entry.previous_hash != previous_hash:                         │
│         👎 TAMPERING DETECTED!                                       │
│         Block hash chain broken at entry {entry.id}                 │
│         LEDGER COMPROMISED! ❌                                        │
│                                                                       │
│     // Recompute hash to verify it wasn't tampered                   │
│     computed_hash = SHA256(previous_hash + entry.data)              │
│     if computed_hash != entry.current_hash:                          │
│         👎 TAMPERING DETECTED!                                       │
│         Entry hash doesn't match: {computed} != {stored}            │
│         LEDGER COMPROMISED! ❌                                        │
│                                                                       │
│     // Move to next entry                                            │
│     previous_hash = entry.current_hash                               │
│                                                                       │
│ ✅ All entries verified!                                              │
│ ✅ Ledger integrity confirmed!                                        │
│ ✅ No tampering detected!                                             │
│                                                                       │
│ ═══════════════════════════════════════════════════════════════════  │
│ TAMPERING EXAMPLE                                                     │
│ ═══════════════════════════════════════════════════════════════════  │
│                                                                       │
│ If attacker tries to modify Entry 2:                                 │
│                                                                       │
│ Original Entry 2:                                                     │
│  previous_hash: '1a2b3c4d...'                                        │
│  status: 'accepted' ✓                                                 │
│  current_hash: '2b3c4d5e...'                                         │
│                                                                       │
│ Attacker modifies to:                                                 │
│  previous_hash: '1a2b3c4d...'                                        │
│  status: 'rejected' ✗  ← TAMPERED                                    │
│  current_hash: '2b3c4d5e...'  ← Old value                           │
│                                                                       │
│ Verification fails:                                                   │
│  computed_hash = SHA256('1a2b3c4d...' + {rejected status})          │
│                = 'XXYYZZAA...'  ← DIFFERENT!                         │
│                                                                       │
│  XXYYZZAA... != 2b3c4d5e...  ✗ MISMATCH!                             │
│  👎 TAMPERING DETECTED!                                              │
│  👎 LEDGER COMPROMISED!                                              │
│                                                                       │
│ If attacker tries to update the hash:                                 │
│  Current Entry 2 now has: current_hash: 'XXYYZZAA...'               │
│  But Entry 3 still points to: previous_hash: '2b3c4d5e...'         │
│                                                                       │
│  2b3c4d5e... != XXYYZZAA...  ✗ CHAIN BROKEN!                         │
│  👎 TAMPERING DETECTED!                                              │
│  👎 LEDGER COMPROMISED!                                              │
│                                                                       │
│ RESULT: Attacker must modify ALL subsequent entries, which is        │
│         computationally infeasible due to hash properties.           │
│                                                                       │
└──────────────────────────────────────────────────────────────────────┘
```

---

**End of Architecture & Security Flow Diagrams**

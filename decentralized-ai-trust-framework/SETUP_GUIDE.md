## Decentralized AI Trust Framework - Complete Setup & Usage Guide

**Research Prototype Version 1.0**  
**Secure Edge Networks with Federated Learning & Cryptographic Trust**

---

### 📋 PROJECT OVERVIEW

This research prototype demonstrates a **secure decentralized AI training system** that addresses the security gaps in federated learning networks.

**Problem:** Traditional decentralized AI systems are vulnerable to:
- Model poisoning attacks (malicious weight injection)
- Update tampering (man-in-the-middle modifications)
- Unauthorized submissions (forge digital signatures)
- Undetected malicious nodes (no audit trails)

**Solution:** Our framework implements:
1. **Cryptographic Authentication** (RSA 2048-bit digital signatures)
2. **Integrity Verification** (SHA-256 hashing)
3. **Tamper-Proof Logging** (hash-chained distributed ledger)
4. **Anomaly Detection** (behavioral analysis + pattern detection)
5. **Trust Aggregation** (central verification authority)

---

### 🏗️ PROJECT STRUCTURE

```
decentralized-ai-trust-framework/
│
├── 📂 edge_devices/
│   ├── __init__.py
│   └── device_simulator.py          # Edge device that trains models locally
│
├── 📂 models/
│   ├── __init__.py
│   └── cnn_model.py                 # SimpleCNN for federated learning
│
├── 📂 security/
│   ├── __init__.py
│   ├── hashing.py                   # SHA-256 integrity verification
│   └── digital_signature.py          # RSA authentication (2048-bit)
│
├── 📂 server/
│   ├── __init__.py
│   ├── trust_aggregator.py          # Central verification authority
│   └── verification.py              # Multi-step verification logic
│
├── 📂 ledger/
│   ├── __init__.py
│   └── distributed_ledger.py        # Hash-chained audit log (SQLite)
│
├── 📂 monitoring/
│   ├── __init__.py
│   └── analytics.py                 # System statistics & analytics
│
├── 📂 dashboard/
│   ├── __init__.py
│   ├── app.py                       # Flask dashboard server
│   ├── templates/
│   │   └── dashboard.html           # Web UI (Bootstrap 5)
│   └── static/
│       ├── dashboard.css            # Styling
│       └── dashboard.js             # Real-time updates (Chart.js)
│
├── 📂 attacks/
│   ├── __init__.py
│   └── malicious_device.py          # Simulates attack scenarios
│
├── main.py                          # Main orchestrator & entry point
├── requirements.txt                 # Python dependencies
├── README.md                        # Quick reference
├── SETUP_GUIDE.md                   # This file
└── .gitignore                       # Git configuration
```

---

### 🚀 QUICK START

#### Step 1: Prerequisites
- **Python 3.10+** installed
- ~500MB disk space for PyTorch
- 4GB RAM recommended

#### Step 2: Install Dependencies
```bash
cd decentralized-ai-trust-framework
pip install -r requirements.txt
```

**Installation time:** ~3-5 minutes (mainly PyTorch download)

#### Step 3: Run the System
```bash
python main.py
```

**What happens:**
1. ✓ System initializes (Trust Aggregator + Database)
2. ✓ Creates 3 normal edge devices (Device-1, Device-2, Device-3)
3. ✓ Creates 2 malicious devices (Device-4, Device-5)
4. ✓ Runs 3 federated learning cycles
5. ✓ Demonstrates attack detection
6. ✓ Prints security report
7. ✓ Starts Flask dashboard on http://localhost:5000

#### Step 4: View Dashboard
Open browser → **http://localhost:5000**

See real-time:
- System status & statistics
- Accepted vs rejected updates
- Malicious device list
- Distributed ledger entries
- Activity log
- System health

#### Step 5: Stop Server
Press **Ctrl+C** in terminal

---

### 💻 SYSTEM COMPONENTS

#### 1️⃣ Edge Device Simulator (`edge_devices/device_simulator.py`)

**Purpose:** Simulates edge devices that train AI models locally

**What it does:**
```python
device = EdgeDevice("Device-1")

# Step 1: Train CNN model locally (no data leaves device)
device.train_model(epochs=3)

# Step 2: Prepare secure update
update_packet, hash_value, signature = device.prepare_update()

# Step 3: Submit to Trust Aggregator
success, result = device.submit_update(update_packet, hash_value, signature)
```

**Key Features:**
- Local training on synthetic MNIST-like data
- Generates model weights locally
- Computes SHA-256 hash
- Creates RSA digital signature
- Submits via REST API to server

---

#### 2️⃣ CNN Model (`models/cnn_model.py`)

**Architecture:**
```
Input (1x28x28)
  ↓
Conv2d(1→32, k=3) + ReLU + MaxPool
  ↓
Conv2d(32→64, k=3) + ReLU + MaxPool
  ↓
Flatten
  ↓
Linear(3136→128) + ReLU
  ↓
Linear(128→10)
  ↓
Output (10 logits)
```

**Features:**
- Lightweight CNN (suitable for edge devices)
- PyTorch implementation
- Supports local training
- Serializable weights for submissions

---

#### 3️⃣ Security Modules

##### `security/hashing.py` - SHA-256 Integrity
```python
from security.hashing import compute_hash, verify_hash, chain_hashes

# Compute hash
data = {'model_weights': [...], 'device_id': 'Device-1'}
hash_value = compute_hash(data)
# Output: 'a1b2c3d4e5f6g7h8...' (64 hex chars)

# Verify hash
is_valid = verify_hash(data, hash_value)
# Output: True/False

# Chain hashes (for ledger)
new_hash = chain_hashes(previous_hash, current_data)
# Creates tamper-proof chain
```

**Purpose:**
- Detects if model updates were modified
- Prevents tampering
- Validates authenticity

##### `security/digital_signature.py` - RSA Authentication
```python
from security.digital_signature import DigitalSignatureManager

# Create signature manager
sig_manager = DigitalSignatureManager(key_size=2048)

# Sign data
signature = sig_manager.sign_data(update_hash)
# Output: Base64-encoded RSA signature

# Verify signature (server-side)
is_valid = sig_manager.verify_signature(
    update_hash, 
    signature, 
    public_key
)
# Output: True/False
```

**Purpose:**
- Authenticates model updates
- Proves device identity
- Prevents signature forgery

---

#### 4️⃣ Trust Aggregator Server (`server/trust_aggregator.py`)

**Central verification authority** - Receives, validates, and stores model updates

**REST API Endpoints:**

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/submit_update` | POST | Submit model update |
| `/api/status` | GET | Server status |
| `/api/statistics` | GET | System statistics |
| `/api/ledger` | GET | Ledger entries |
| `/api/devices` | GET | Device statistics |

**Submit Update Flow:**
```
1. Receive from edge device
   ├─ device_id
   ├─ update_hash (SHA-256)
   ├─ signature (RSA signed)
   └─ public_key (for verification)

2. Run verification pipeline
   ├─ Step 1: Verify digital signature
   ├─ Step 2: Verify hash integrity
   └─ Step 3: Run anomaly detection

3. If valid:
   ├─ Store in ledger
   ├─ Log as accepted
   └─ Return 200 OK

4. If invalid:
   ├─ Store rejection in ledger
   ├─ Mark device if repeated
   └─ Return 400 Error
```

---

#### 5️⃣ Verification Module (`server/verification.py`)

**Three-step security verification:**

**Step 1: Digital Signature Verification**
- Verifies RSA signature authenticity
- Ensures device is legitimate
- Uses public key cryptography

**Step 2: Hash Integrity Check**
- Computes SHA-256 of update packet
- Compares with received hash
- Detects tampering

**Step 3: Anomaly Detection**
- Checks device history
- Detects replay attacks
- Identifies suspicious patterns
- Calculates anomaly score (0.0-1.0)

**Rejection Triggers:**
- ✗ Invalid signature → likely compromise
- ✗ Hash mismatch → tampering detected
- ✗ Anomaly score > 0.7 → suspicious behavior
- ✗ Multiple rejections → device marked malicious

---

#### 6️⃣ Distributed Ledger (`ledger/distributed_ledger.py`)

**Tamper-proof audit log** with hash chaining (blockchain-style)

**Database Schema:**
```sql
CREATE TABLE ledger_entries (
    id INTEGER PRIMARY KEY,
    device_id TEXT,
    update_hash TEXT,              -- SHA-256 of update
    previous_hash TEXT,            -- Previous block hash
    current_hash TEXT,             -- Hash of this entry
    verification_status TEXT,      -- 'accepted' or 'rejected'
    timestamp TEXT,
    details TEXT                   -- JSON with details
)
```

**Hash Chaining Example:**
```
Block 1: hash1 = SHA256(device1_data)
Block 2: hash2 = SHA256(hash1 + device2_data)
Block 3: hash3 = SHA256(hash2 + device3_data)

If Block 2 is tampered:
  ✗ hash2' ≠ SHA256(hash1 + device2_modified_data)
  ✗ hash3' ≠ SHA256(hash2' + device3_data)
  ✗ Tampering detected! 🔒
```

**Key Methods:**
```python
ledger = DistributedLedger("ledger.db")

# Add entry
new_hash = ledger.add_entry(
    device_id="Device-1",
    update_hash="a1b2c3...",
    verification_status="accepted"
)

# Verify integrity
is_valid, message = ledger.verify_ledger_integrity()

# Get statistics
stats = ledger.get_statistics()
```

---

#### 7️⃣ Analytics Module (`monitoring/analytics.py`)

**System monitoring and statistics tracking**

**Tracked Metrics:**
- Total submissions received
- Accepted updates
- Rejected updates
- Malicious devices detected
- Verification failures
- Device-level statistics
- Activity history
- Rejection reasons

**Key Methods:**
```python
monitor = SystemMonitor()

# Log activity
monitor.log_activity('submission', 'Device-1')
monitor.log_activity('accepted', 'Device-1', {'reason': 'verified'})
monitor.log_activity('rejected', 'Device-4', {'reason': 'malicious'})

# Get statistics
stats = monitor.get_system_stats()
device_stats = monitor.get_device_stats()
malicious = monitor.get_malicious_devices()

# Print summary
monitor.print_summary()
```

---

#### 8️⃣ Malicious Device Simulator (`attacks/malicious_device.py`)

**Tests system security against various attacks**

**Attack Types:**

| Attack | Behavior | Detection |
|--------|----------|-----------|
| **Hash Tampering** | Modify hash without valid signature | Signature verification fails |
| **Signature Forgery** | Forge RSA signature using random bytes | Signature verification fails |
| **Model Poisoning** | Inject extreme values (×100000) into weights | Anomaly detection |
| **Replay Attack** | Resubmit previous update | Anomaly detection (duplicate hash) |

**Example:**
```python
# Create malicious device
attacker = MaliciousDevice("Device-4", attack_type="hash_tampering")

# Execute attack cycle
result = attacker.execute_training_cycle()

# Server detects and rejects attack
print(result)
# {
#     'device_id': 'Device-4',
#     'attack_type': 'hash_tampering',
#     'success': False  # Attack detected!
# }
```

---

#### 9️⃣ Dashboard UI (`dashboard/`)

**Real-time web monitoring interface**

**Technology Stack:**
- Flask (Python web framework)
- Bootstrap 5 (responsive UI)
- Chart.js (data visualization)
- JavaScript (real-time updates)

**Dashboard Panels:**

1. **System Status Cards**
   - Total Submissions
   - Accepted Updates
   - Rejected Updates
   - Malicious Devices Detected

2. **Charts**
   - Updates by Device (bar chart)
   - Acceptance Rate (pie chart)

3. **Malicious Device Alert**
   - Shows detected malicious devices
   - Lists submission statistics
   - Color-coded as danger alert

4. **Distributed Ledger**
   - Last 10 ledger entries
   - Device ID, hash, status, timestamp
   - Real-time updates

5. **Recent Activity Log**
   - Timestamped activity stream
   - Color-coded by type
   - Scrollable history

6. **System Health**
   - Ledger integrity verification
   - Last update timestamp

---

### 🎯 ORCHESTRATION (`main.py`)

**Main entry point that coordinates everything**

**Execution Flow:**

```
1. Initialize System
   ├─ Create Trust Aggregator server
   ├─ Setup database
   ├─ Create normal devices (Device-1, 2, 3)
   └─ Create malicious devices (Device-4, 5)

2. Run Demo Cycles (default: 3 cycles)
   ├─ Cycle 1:
   │  ├─ Device-1 trains → submits → accepted ✓
   │  ├─ Device-2 trains → submits → accepted ✓
   │  ├─ Device-3 trains → submits → accepted ✓
   │  ├─ Device-4 [malicious] attacks → rejected ✗
   │  └─ Device-5 [malicious] attacks → rejected ✗
   ├─ Cycle 2: ... (repeat)
   └─ Cycle 3: ... (repeat)

3. Print Security Report
   ├─ System statistics
   ├─ Ledger integrity verification
   ├─ Device classification (normal vs malicious)
   └─ Attack summary

4. Start Flask Dashboard
   └─ Listen on http://localhost:5000
```

**Command-Line Options:**
```bash
# Run with custom cycles
python main.py --cycles 5

# Change dashboard port
python main.py --port 8080

# Demo without server
python main.py --demo-only
```

---

### 🔐 SECURITY FLOW IN DETAIL

#### Normal Device Update (Accepted)
```
┌─────────────────────────────────────────────────────┐
│ Device-1 (Normal Device)                            │
│                                                     │
│ 1. Train CNN model locally                         │
│    - Generate synthetic data on device              │
│    - Train for 3 epochs                             │
│    - Extract model weights                          │
│                                                     │
│ 2. Create secure packet                             │
│    update = {                                       │
│      'device_id': 'Device-1',                       │
│      'model_weights': [...],                        │
│      'timestamp': '2024-01-15T10:30:00'             │
│    }                                                │
│                                                     │
│ 3. Compute integrity hash                           │
│    hash = SHA256(update) → 'a1b2c3d4...'           │
│                                                     │
│ 4. Create authentication signature                  │
│    signature = RSA_Sign(hash, private_key)          │
│    → 'signature_b64...'                             │
│                                                     │
│ 5. Submit to server                                 │
│    POST /api/submit_update {                        │
│      'device_id': 'Device-1',                       │
│      'update_hash': 'a1b2c3d4...',                  │
│      'signature': 'signature_b64...',               │
│      'public_key': 'pem_encoded_key...'             │
│    }                                                │
└────────────────────────────┬──────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────┐
│ Trust Aggregator Server                             │
│                                                     │
│ VERIFICATION PIPELINE:                              │
│                                                     │
│ Step 1: Signature Verification                      │
│ ──────────────────────────────────                  │
│ RSA_Verify(hash, signature, public_key)             │
│ ✓ PASSED - Signature is authentic                   │
│                                                     │
│ Step 2: Hash Integrity Verification                 │
│ ─────────────────────────────────                   │
│ computed_hash = SHA256(update)                      │
│ ✓ PASSED - computed_hash == received_hash           │
│                                                     │
│ Step 3: Anomaly Detection                           │
│ ─────────────────────────                           │
│ device_history = [...]                              │
│ anomaly_score = 0.1 (low)                           │
│ ✓ PASSED - Normal behavior detected                 │
│                                                     │
│ FINAL DECISION: ✓ ACCEPTED                          │
│                                                     │
│ Actions:                                            │
│ └─ Store in ledger with hash chain                  │
│ └─ Update device statistics                         │
│ └─ Return 200 OK response                           │
└─────────────────────────────────────────────────────┘
```

#### Malicious Device Update (Rejected)
```
┌─────────────────────────────────────────────────────┐
│ Device-4 (Malicious Device - Hash Tampering)       │
│                                                     │
│ 1. Train model (legitimately)                       │
│                                                     │
│ 2. Create packet                                    │
│    update = {...}  (legitimate)                     │
│                                                     │
│ 3. Compute hash                                     │
│    real_hash = SHA256(update)                       │
│    → 'a1b2c3d4...'                                  │
│                                                     │
│ 4. ATTACK: Tamper with hash ⚠️                      │
│    tampered_hash = 'aaaaaaaaaa...'  (fake)          │
│                                                     │
│ 5. Sign tampered hash (with OWN key)                │
│    signature = RSA_Sign(tampered_hash, key)         │
│                                                     │
│ 6. Submit attack                                    │
│    POST /api/submit_update {                        │
│      'update_hash': 'aaaaaaaaaa...' ✗ WRONG,       │
│      'signature': 'sig_of_fake_hash...',            │
│      'public_key': 'attacker_key...'                │
│    }                                                │
└────────────────────────────┬──────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────┐
│ Trust Aggregator Server                             │
│                                                     │
│ VERIFICATION PIPELINE:                              │
│                                                     │
│ Step 1: Signature Verification                      │
│ ──────────────────────────────────                  │
│ RSA_Verify(tampered_hash, signature, public_key)    │
│ ✓ PASSED - Signature is cryptographically valid     │
│ (But signed wrong data!)                            │
│                                                     │
│ Step 2: Hash Integrity Verification                 │
│ ─────────────────────────────────                   │
│ computed_hash = SHA256(update)                      │
│ = 'a1b2c3d4...' (correct)                           │
│                                                     │
│ received_hash = 'aaaaaaaaaa...' (fake)              │
│ ✗ FAILED - Hashes do NOT match!                     │
│                                                     │
│ Tampering detected: a1b2c3d4... ≠ aaaaaaaaaa...    │
│                                                     │
│ FINAL DECISION: ✗ REJECTED                          │
│                                                     │
│ Actions:                                            │
│ └─ Log rejection in ledger                          │
│ └─ Increment rejection counter for Device-4         │
│ └─ Check: rejections >= 3? → Mark as MALICIOUS     │
│ └─ Add to malicious device list                     │
│ └─ Return 400 Error response                        │
│ └─ Alert dashboard                                  │
└─────────────────────────────────────────────────────┘
```

---

### 📊 EXAMPLE CONSOLE OUTPUT

```
════════════════════════════════════════════════════════════════════════════════
DECENTRALIZED AI TRUST FRAMEWORK - INITIALIZATION
════════════════════════════════════════════════════════════════════════════════
Research Prototype v1.0
Secure Edge Networks with Federated Learning
════════════════════════════════════════════════════════════════════════════════

[*] Initializing Trust Aggregator Server...
[✓] Trust Aggregator initialized
[*] Initializing Dashboard UI...
[✓] Dashboard initialized
[*] Creating edge devices...
  [+] Device-1 created (NORMAL)
  [+] Device-2 created (NORMAL)
  [+] Device-3 created (NORMAL)
[*] Creating malicious edge devices...
  [+] Device-4 created (MALICIOUS - hash_tampering)
  [+] Device-5 created (MALICIOUS - signature_forgery)

════════════════════════════════════════════════════════════════════════════════
System initialized with 3 normal and 2 malicious devices
════════════════════════════════════════════════════════════════════════════════

════════════════════════════════════════════════════════════════════════════════
DEMONSTRATION CYCLES - SECURE FEDERATED LEARNING
════════════════════════════════════════════════════════════════════════════════

████████████████████████████████████████████████████████████████████████████████
CYCLE 1 OF 3
████████████████████████████████████████████████████████████████████████████████

════════════════════════════════════════════════════════════════════════════════
Device Device-1 - Training Cycle
════════════════════════════════════════════════════════════════════════════════

[Device Device-1] Training model locally...
[Device Device-1] ✓ Training complete. Final loss: 2.3045
[Device Device-1] Preparing model update...
[Device Device-1] Update hashed: a1b2c3d4e5f6g7h8...
[Device Device-1] Digital signature created
[Device Device-1] Submitting update to server...
[Device Device-1] ✓ Update accepted: Model update accepted and stored

════════════════════════════════════════════════════════════════════════════════
Device Device-2 - Training Cycle
════════════════════════════════════════════════════════════════════════════════

[Device Device-2] Training model locally...
[Device Device-2] ✓ Training complete. Final loss: 2.2891
[Device Device-2] Preparing model update...
[Device Device-2] Update hashed: c3d4e5f6a1b2g7h8...
[Device Device-2] Digital signature created
[Device Device-2] Submitting update to server...
[Device Device-2] ✓ Update accepted: Model update accepted and stored

════════════════════════════════════════════════════════════════════════════════
[MALICIOUS] Device Device-4 - Attack Cycle (hash_tampering)
════════════════════════════════════════════════════════════════════════════════

[Device Device-4] Training model locally...
[Device Device-4] ✓ Training complete. Final loss: 2.3156
[Device Device-4] [ATTACK] Executing hash tampering attack...
[Device Device-4] [ATTACK] Real hash:    a1b2c3d4e5f6g7h8...
[Device Device-4] [ATTACK] Tampered hash: aaaaaaaaaaaaaaaa...
[Device Device-4] Submitting update to server...
[Device Device-4] ✗ Update rejected: Model update rejected

[Device Device-4] [RESULT] Attack detected and blocked! ✓

════════════════════════════════════════════════════════════════════════════════
SECURITY ANALYSIS REPORT
════════════════════════════════════════════════════════════════════════════════

══════════════════════════════════════════════════════════════════════════════
SYSTEM STATISTICS
══════════════════════════════════════════════════════════════════════════════
Total Devices:                  5
Total Submissions:              15
Accepted Updates:               9
Rejected Updates:               6
Acceptance Rate:                60.00%
Malicious Devices Detected:     2
Verification Failures:          6

----------------------------------------------------------------------
DEVICE STATISTICS
----------------------------------------------------------------------
Device-1        [NORMAL]        Submissions:   3 Accepted:   3 Rejected:   0
Device-2        [NORMAL]        Submissions:   3 Accepted:   3 Rejected:   0
Device-3        [NORMAL]        Submissions:   3 Accepted:   3 Rejected:   0
Device-4        [MALICIOUS]     Submissions:   3 Accepted:   0 Rejected:   3
Device-5        [MALICIOUS]     Submissions:   3 Accepted:   0 Rejected:   3
══════════════════════════════════════════════════════════════════════════════

LEDGER INTEGRITY CHECK
────────────────────────────────────────────────────────────────────────────────
Status: ✓ VERIFIED
Message: Ledger integrity verified

────────────────────────────────────────────────────────────────────────────────
DEVICE CLASSIFICATION
────────────────────────────────────────────────────────────────────────────────

Normal Devices:
  ✓ Device-1
  ✓ Device-2
  ✓ Device-3

Detected Malicious Devices:
  ✗ Device-4 (Submissions: 3, Rejected: 3)
  ✗ Device-5 (Submissions: 3, Rejected: 3)

════════════════════════════════════════════════════════════════════════════════
END OF REPORT
════════════════════════════════════════════════════════════════════════════════

════════════════════════════════════════════════════════════════════════════════
WEB DASHBOARD
════════════════════════════════════════════════════════════════════════════════

The system will now start the Flask server.
Open your browser to: http://localhost:5000

Press Ctrl+C in the terminal to stop the server

════════════════════════════════════════════════════════════════════════════════

 * Running on http://127.0.0.1:5000
 * Press CTRL+C to quit
```

---

### 🎓 RESEARCH BACKGROUND

**Base Paper:** Nguyen et al., 2023 - "Anomaly Detection in Decentralized AI Networks"

**Improvements Implemented:**
1. **Cryptographic Authentication** (not in base paper)
   - RSA 2048-bit digital signatures
   - Device identity verification

2. **Integrity Verification** (not in base paper)
   - SHA-256 hashing
   - Tamper detection

3. **Tamper-Proof Logging** (not in base paper)
   - Hash-chained distributed ledger
   - Blockchain-style security

4. **Trust Management Framework** (expansion)
   - Comprehensive verification pipeline
   - Device reputation tracking
   - Malicious device quarantine

**Research Gap Addressed:**
- Base paper focuses on anomaly detection only
- Our framework adds authentication layer
- Prevents both detection evasion and attacks
- Provides provable security guarantees

---

### 🚀 ADVANCED USAGE

#### Custom Configurations

**Modify number of devices** (`main.py`):
```python
# In initialize_system method
normal_devices = 5  # Change from 3 to 5
malicious_configs = [
    ("Device-6", "model_poisoning"),
    ("Device-7", "replay_attack"),
    ("Device-8", "signature_forgery")
]
```

**Adjust training parameters** (`edge_devices/device_simulator.py`):
```python
def train_model(self, epochs=5):  # Increase from 3 to 5
    losses = self.trainer.train_local_model(
        epochs=epochs,
        batch_size=64  # Increase from 32 to 64
    )
```

**Modify anomaly thresholds** (`server/verification.py`):
```python
# Change anomaly score threshold
if anomaly_score > 0.6:  # From 0.7 to 0.6 (stricter)
    details['is_valid'] = False
```

---

### 📈 PERFORMANCE METRICS

**Expected Results (3 cycles, 5 devices):**
- **Total Submissions:** 15
- **Accepted Updates:** 9-10
- **Rejected Updates:** 5-6
- **Acceptance Rate:** 60-67%
- **Execution Time:** ~2-3 minutes (PyTorch training)
- **Malicious Detection Rate:** 100%

**System Resources:**
- **RAM Used:** ~2-3 GB (mostly PyTorch)
- **Disk Used:** ~500 MB (PyTorch models)
- **CPU:** ~50% utilization during training
- **Network:** Minimal (local REST calls)

---

### 🔧 TROUBLESHOOTING

**Problem:** `ModuleNotFoundError: No module named 'torch'`
```bash
# Solution: Install PyTorch
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

**Problem:** `Address already in use: http://127.0.0.1:5000`
```bash
# Solution: Use different port
python main.py --port 8080
```

**Problem:** `Database is locked` error
```bash
# Solution: Delete old database
rm ledger.db
python main.py
```

**Problem:** `SSL: CERTIFICATE_VERIFY_FAILED`
```bash
# Solution: Disable SSL verification for development
export REQUESTS_CA_BUNDLE=""
python main.py
```

---

### 📚 API REFERENCE

#### Trust Aggregator API

**Submit Update**
```
POST /api/submit_update
Content-Type: application/json

{
  "device_id": "Device-1",
  "update_hash": "a1b2c3d4...",
  "signature": "base64_encoded_signature...",
  "public_key": "-----BEGIN PUBLIC KEY-----\n...",
  "timestamp": "2024-01-15T10:30:00"
}

Response 200 (Success):
{
  "status": "accepted",
  "message": "Model update accepted and stored",
  "device_id": "Device-1",
  "update_hash": "a1b2c3d4...",
  "verification": {...}
}

Response 400 (Rejected):
{
  "status": "rejected",
  "message": "Model update rejected",
  "device_id": "Device-1",
  "reasons": ["Hash mismatch detected"],
  "is_malicious": false
}
```

**Get Status**
```
GET /api/status

Response 200:
{
  "server_status": "running",
  "timestamp": "2024-01-15T10:30:00",
  "system_statistics": {...},
  "ledger_integrity": {
    "verified": true,
    "message": "Ledger integrity verified"
  },
  "malicious_devices": ["Device-4", "Device-5"]
}
```

---

### 🎯 KEY TAKEAWAYS

✅ **Security First:** Cryptographic authentication + integrity verification  
✅ **Trust Verification:** Multi-step validation pipeline  
✅ **Attack Detection:** Identifies all common attack types  
✅ **Tamper-Proof:** Hash-chained ledger prevents audit log manipulation  
✅ **Real-Time Monitoring:** Web dashboard for system visibility  
✅ **Research Grade:** Implements academic security principles  
✅ **Extensible:** Easy to add new verification steps or attack types  

---

### 📞 SUPPORT & DOCUMENTATION

- **main.py**: Orchestration and system coordination
- **README.md**: Quick reference guide  
- **SETUP_GUIDE.md**: This detailed guide (you are here!)
- **Inline Comments**: Every module has detailed comments

---

**Decentralized AI Trust Framework**  
*Research Prototype v1.0*  
*"Securing the Future of Edge AI"* 🔐

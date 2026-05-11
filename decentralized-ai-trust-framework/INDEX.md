# 📑 Project Index & Navigation Guide

## 🎯 Choose Your Starting Point

### 👤 First Time Here?
**Start with → [QUICK_START.md](QUICK_START.md)**
- 5-minute overview
- Project summary
- What was created
- Key features list

### 🚀 Ready to Run?
**Go to → [README.md](README.md)**
- Quick start (60 seconds)
- Features overview
- Technologies used
- Example console output

### 📋 Need Setup Help?
**Read → [SETUP_GUIDE.md](SETUP_GUIDE.md)**
- Detailed installation
- Component descriptions
- Security explanations
- Troubleshooting

### 🏗️ Want to Understand Architecture?
**Study → [ARCHITECTURE.md](ARCHITECTURE.md)**
- System architecture diagrams
- Security flow diagrams
- Attack detection flows
- Ledger verification flows

### ⚡ Quick Reference?
**Use → [QUICK_REF.md](QUICK_REF.md)**
- Commands cheat sheet
- File guide
- Configuration points
- API endpoints

---

## 📂 Project Structure with File Descriptions

```
decentralized-ai-trust-framework/
│
├─ 📚 DOCUMENTATION
│  ├─ QUICK_START.md .................. You are here! Project overview
│  ├─ README.md ....................... Quick start & features
│  ├─ SETUP_GUIDE.md ................. Detailed setup guide
│  ├─ ARCHITECTURE.md ................ System design & flows
│  ├─ QUICK_REF.md ................... Command reference
│  └─ INDEX.md ....................... This file
│
├─ 🎯 MAIN APPLICATION
│  ├─ main.py ........................ Entry point - Run this!
│  │                                   • Orchestrates all components
│  │                                   • Creates edge devices
│  │                                   • Runs demonstration
│  │                                   • Starts Flask server
│  │                                   (248 lines)
│  │
│  └─ requirements.txt ............... Install dependencies with:
│                                       pip install -r requirements.txt
│                                       (8 lines)
│
├─ 🔧 EDGE DEVICES MODULE (Local Training)
│  └─ edge_devices/
│     ├─ __init__.py
│     └─ device_simulator.py ......... EdgeDevice class
│                                     • Trains CNN locally
│                                     • Generates model updates
│                                     • Creates secure packets
│                                     • Submits to server
│                                     (260 lines)
│
├─ 🧠 AI MODEL MODULE (Federated Learning)
│  └─ models/
│     ├─ __init__.py
│     └─ cnn_model.py ............... SimpleCNN class
│                                     • CNN architecture
│                                     • Local training logic
│                                     • Weight serialization
│                                     • Synthetic data generation
│                                     (190 lines)
│
├─ 🔐 SECURITY MODULES (Cryptography)
│  └─ security/
│     ├─ __init__.py
│     ├─ hashing.py ................. SHA-256 integrity
│     │                              • compute_hash()
│     │                              • verify_hash()
│     │                              • chain_hashes()
│     │                              (90 lines)
│     │
│     └─ digital_signature.py ....... RSA authentication
│                                     • DigitalSignatureManager
│                                     • sign_data()
│                                     • verify_signature()
│                                     • Key management
│                                     (140 lines)
│
├─ 🖥️ SERVER MODULE (Trust Aggregator)
│  └─ server/
│     ├─ __init__.py
│     ├─ trust_aggregator.py ........ REST API server
│     │                              • Flask integration
│     │                              • /api/submit_update
│     │                              • /api/status
│     │                              • /api/statistics
│     │                              • Receives & verifies updates
│     │                              (180 lines)
│     │
│     └─ verification.py ............ Security verification
│                                     • VerificationModule
│                                     • 3-step verification
│                                     • Signature check
│                                     • Hash verification
│                                     • Anomaly detection
│                                     (160 lines)
│
├─ 📚 LEDGER MODULE (Audit Log)
│  └─ ledger/
│     ├─ __init__.py
│     └─ distributed_ledger.py ...... Hash-chained ledger
│                                     • DistributedLedger
│                                     • add_entry()
│                                     • verify_integrity()
│                                     • SQLite storage
│                                     • Hash chaining
│                                     (180 lines)
│
├─ 📊 MONITORING MODULE (Analytics)
│  └─ monitoring/
│     ├─ __init__.py
│     └─ analytics.py ............... System monitoring
│                                     • SystemMonitor
│                                     • Statistics tracking
│                                     • Device analytics
│                                     • Activity logging
│                                     • Report generation
│                                     (200 lines)
│
├─ 🎨 DASHBOARD MODULE (Web UI)
│  └─ dashboard/
│     ├─ __init__.py
│     ├─ app.py ..................... Flask web server
│     │                              • API routes
│     │                              • Real-time endpoints
│     │                              • Dashboard integration
│     │                              (120 lines)
│     │
│     ├─ templates/
│     │  └─ dashboard.html .......... Web interface
│     │                              • Bootstrap 5 UI
│     │                              • Real-time charts
│     │                              • Status cards
│     │                              • Ledger viewer
│     │                              • Activity log
│     │                              (150 lines HTML)
│     │
│     └─ static/
│        ├─ dashboard.css ......... Styling
│        │                         • Responsive design
│        │                         • Card styling
│        │                         • Color scheme
│        │                         (80 lines CSS)
│        │
│        └─ dashboard.js ......... Client logic
│                                 • Chart.js integration
│                                 • Real-time updates
│                                 • Data fetching
│                                 • Event handlers
│                                 (250 lines JS)
│
├─ ⚔️ ATTACKS MODULE (Security Testing)
│  └─ attacks/
│     ├─ __init__.py
│     └─ malicious_device.py ....... Malicious device simulator
│                                     • MaliciousDevice class
│                                     • Hash tampering attack
│                                     • Signature forgery
│                                     • Model poisoning
│                                     • Replay attacks
│                                     (250 lines)
│
└─ 🔧 CONFIGURATION
   └─ .gitignore .................... Git configuration
```

---

## 🎯 Module Dependency Map

```
main.py (Orchestrator)
  ├── edge_devices/device_simulator.py (EdgeDevice)
  │   ├── models/cnn_model.py (EdgeModelTrainer)
  │   ├── security/hashing.py (SHA-256)
  │   └── security/digital_signature.py (RSA)
  │
  ├── attacks/malicious_device.py (MaliciousDevice)
  │   ├── edge_devices/device_simulator.py
  │   └── security/digital_signature.py
  │
  ├── server/trust_aggregator.py (TrustAggregatorServer)
  │   ├── server/verification.py (VerificationModule)
  │   │   ├── security/hashing.py
  │   │   └── security/digital_signature.py
  │   ├── ledger/distributed_ledger.py (DistributedLedger)
  │   │   └── security/hashing.py
  │   └── monitoring/analytics.py (SystemMonitor)
  │
  ├── dashboard/app.py (Flask Dashboard)
  │   └── server/trust_aggregator.py
  │
  └── monitoring/analytics.py (SystemMonitor)
```

---

## 🚀 Quick Navigation

### I want to...

**Run the system**
```bash
python main.py
```
→ See: [main.py](main.py)

**View the dashboard**
→ Open: http://localhost:5000
→ Code: [dashboard/app.py](dashboard/app.py)

**Understand security**
→ Read: [SETUP_GUIDE.md](SETUP_GUIDE.md) → "Security Features" section
→ Study: [ARCHITECTURE.md](ARCHITECTURE.md)

**Modify training parameters**
→ Edit: [models/cnn_model.py](models/cnn_model.py) → Line ~56
→ Adjust: `train_local_model(epochs=3)` parameter

**Add new attack type**
→ Edit: [attacks/malicious_device.py](malicious_device.py)
→ Add new attack method to `MaliciousDevice` class

**Change verification thresholds**
→ Edit: [server/verification.py](server/verification.py)
→ Adjust: anomaly_score threshold (Line ~77)

**Customize UI**
→ Edit: [dashboard/templates/dashboard.html](dashboard/templates/dashboard.html)
→ Style: [dashboard/static/dashboard.css](dashboard/static/dashboard.css)

**Understand data flow**
→ Read: [ARCHITECTURE.md](ARCHITECTURE.md) → "Data Flow" section

---

## 📋 File Statistics

| Component | Files | Lines | Purpose |
|-----------|-------|-------|---------|
| Documentation | 6 | 1,600+ | Guides & references |
| Main Application | 1 | 248 | Entry point |
| Configuration | 1 | 8 | Dependencies |
| Edge Devices | 2 | 260 | Local training |
| AI Models | 2 | 190 | CNN implementation |
| Security | 3 | 230 | Cryptography |
| Server | 3 | 340 | Verification |
| Ledger | 2 | 180 | Audit logging |
| Monitoring | 2 | 200 | Analytics |
| Dashboard | 5 | 600+ | Web UI |
| Attacks | 2 | 250 | Attack simulation |

**TOTAL: 30+ files, 3,000+ lines**

---

## 🔍 Finding Specific Information

### What code handles...

**Model Updates?**
- Generation: [models/cnn_model.py](models/cnn_model.py) → `compute_model_update()`
- Preparation: [edge_devices/device_simulator.py](edge_devices/device_simulator.py) → `prepare_update()`
- Submission: [edge_devices/device_simulator.py](edge_devices/device_simulator.py) → `submit_update()`
- Reception: [server/trust_aggregator.py](server/trust_aggregator.py) → `handle_submit_update()`

**Digital Signatures?**
- Creation: [security/digital_signature.py](security/digital_signature.py) → `sign_data()`
- Verification: [security/digital_signature.py](security/digital_signature.py) → `verify_signature()`
- Used in: [server/verification.py](server/verification.py) → `verify_digital_signature()`

**Hash Verification?**
- Hashing: [security/hashing.py](security/hashing.py) → `compute_hash()`
- Verification: [security/hashing.py](security/hashing.py) → `verify_hash()`
- Chaining: [security/hashing.py](security/hashing.py) → `chain_hashes()`
- Used in: [server/verification.py](server/verification.py) → `verify_hash_integrity()`

**Anomaly Detection?**
- Implementation: [server/verification.py](server/verification.py) → `anomaly_detect()`
- Scoring: Lines 50-75 in [server/verification.py](server/verification.py)

**Dashboard Updates?**
- Server routes: [dashboard/app.py](dashboard/app.py) → `@app.route()`
- Client updates: [dashboard/static/dashboard.js](dashboard/static/dashboard.js) → `refreshDashboard()`
- UI: [dashboard/templates/dashboard.html](dashboard/templates/dashboard.html)

**Malicious Attacks?**
- Hash tampering: [attacks/malicious_device.py](attacks/malicious_device.py) → `attack_hash_tampering()`
- Signature forgery: [attacks/malicious_device.py](attacks/malicious_device.py) → `attack_signature_forgery()`
- Model poisoning: [attacks/malicious_device.py](attacks/malicious_device.py) → `attack_model_poisoning()`
- Replay attacks: [attacks/malicious_device.py](attacks/malicious_device.py) → `attack_replay()`

**Ledger Storage?**
- Initialization: [ledger/distributed_ledger.py](ledger/distributed_ledger.py) → `__init__()`
- Adding entries: [ledger/distributed_ledger.py](ledger/distributed_ledger.py) → `add_entry()`
- Verification: [ledger/distributed_ledger.py](ledger/distributed_ledger.py) → `verify_ledger_integrity()`

**Statistics?**
- Tracking: [monitoring/analytics.py](monitoring/analytics.py) → `log_activity()`
- Display: [monitoring/analytics.py](monitoring/analytics.py) → `get_system_stats()`
- Report: [monitoring/analytics.py](monitoring/analytics.py) → `print_summary()`

---

## 📚 Documentation Reading Order

**For Different Audiences:**

**Business/Non-Technical:**
1. [README.md](README.md) - Overview & features (5 min)
2. [QUICK_START.md](QUICK_START.md) - What was built (10 min)

**Developers (Setup):**
1. [README.md](README.md) - Quick start (5 min)
2. [QUICK_REF.md](QUICK_REF.md) - Commands (5 min)
3. [SETUP_GUIDE.md](SETUP_GUIDE.md) - Installation (10 min)

**Security Researchers:**
1. [ARCHITECTURE.md](ARCHITECTURE.md) - System design (20 min)
2. [SETUP_GUIDE.md](SETUP_GUIDE.md) - Security details (15 min)
3. [Source code comments](main.py) - Implementation (30 min)

**Developers (Customization):**
1. [QUICK_REF.md](QUICK_REF.md) - Configuration points (5 min)
2. [SETUP_GUIDE.md](SETUP_GUIDE.md) - Advanced usage (10 min)
3. [Source files](models/cnn_model.py) - Code comments (varies)

**Students (Learning):**
1. [README.md](README.md) - Overview (10 min)
2. [ARCHITECTURE.md](ARCHITECTURE.md) - Concepts (30 min)
3. [Source code](security/hashing.py) - Implementation (60 min)

---

## 🎯 Popular Tasks

### Run System (3 minutes)
```bash
cd decentralized-ai-trust-framework
pip install -r requirements.txt
python main.py
```

### View Dashboard (Immediate)
Open browser → http://localhost:5000

### Modify Training Epochs (2 minutes)
Edit: [models/cnn_model.py](models/cnn_model.py) Line ~56
```python
# Change from:
def train_local_model(self, epochs=5, batch_size=32):

# To:
def train_local_model(self, epochs=10, batch_size=32):
```

### Add New Attack (10 minutes)
Edit: [attacks/malicious_device.py](attacks/malicious_device.py)
Add new method to `MaliciousDevice` class

### Understand Security Flow (15 minutes)
Read: [ARCHITECTURE.md](ARCHITECTURE.md) → "Attack Detection" section

### Deploy for Production (varies)
See: [SETUP_GUIDE.md](SETUP_GUIDE.md) → "Advanced Usage" section

---

## ✨ What's Included

✅ **Complete Python project** with 30+ files  
✅ **Well-documented code** with inline comments  
✅ **Comprehensive guides** (README, SETUP, ARCHITECTURE, QUICK_REF)  
✅ **Federated learning** with secure model updates  
✅ **Cryptographic security** (RSA + SHA-256)  
✅ **Attack simulation** for testing  
✅ **Real-time dashboard** (http://localhost:5000)  
✅ **Production-ready code** following best practices  

---

## 🎉 Ready to Begin?

**→ Run: `python main.py`**

Questions? Check the relevant guide:
- Setup issue? → [SETUP_GUIDE.md](SETUP_GUIDE.md)
- How does it work? → [ARCHITECTURE.md](ARCHITECTURE.md)
- Quick reference? → [QUICK_REF.md](QUICK_REF.md)
- Overview? → [README.md](README.md)

---

**Decentralized AI Trust Framework v1.0** ✨  
*Research-Grade Security for Edge AI*

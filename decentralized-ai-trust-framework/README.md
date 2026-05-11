# Decentralized AI Trust Framework
## Research Prototype v1.0

**Secure Decentralized AI Training with Trust Verification for Edge Networks**

### Overview

This research prototype demonstrates a secure decentralized AI collaboration framework where:
- Multiple edge devices train AI models locally (federated learning)
- Model updates are cryptographically secured with SHA-256 hashing and RSA signatures
- A central Trust Aggregator validates all updates before acceptance
- A tamper-proof distributed ledger logs all activities
- Malicious device attacks are detected and prevented

### Key Features

✅ **Federated Learning** - Local CNN model training on edge devices  
✅ **Cryptographic Security** - SHA-256 hashing + RSA digital signatures  
✅ **Trust Verification** - Multi-step authentication and validation  
✅ **Distributed Ledger** - Hash-chained audit logging (blockchain-style)  
✅ **Anomaly Detection** - Identifies suspicious model updates  
✅ **Attack Simulation** - Tests system against multiple attack types  
✅ **Web Dashboard** - Real-time monitoring and statistics  
✅ **Python 3.10+** - PyTorch, Flask, Cryptography libraries  

### Quick Start

#### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

#### 2. Run the System
```bash
python main.py
```

This will:
- Initialize 3 normal and 2 malicious edge devices
- Run 3 training cycles with federated learning
- Simulate attacks and demonstrate detection
- Print security analysis report
- Start Flask dashboard on http://localhost:5000

#### 3. Run individual device clients
Use separate terminals or laptops to run one or more edge device clients that submit updates to the central server.

```bash
python run_device.py --device-id Device-1 --server-url http://<server-ip>:5000 --cycles 1
```

For a malicious device:

```bash
python run_device.py --device-id Device-4 --server-url http://<server-ip>:5000 --malicious --cycles 1
```

If the server is running on a remote host, start the main server with:

```bash
python main.py --host 0.0.0.0 --port 5000
```

#### 3. View Dashboard
Open browser to **http://localhost:5000**

### Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   Central Trust Aggregator Server            │
│  • Receives model updates from edge devices                  │
│  • Verifies digital signatures                               │
│  • Validates SHA-256 hashes                                  │
│  • Runs anomaly detection                                    │
│  • Stores verified updates in distributed ledger             │
└────────────────┬────────────────────────────────────────────┘
                 │
        ┌────────┼────────┬────────┬────────┐
        │        │        │        │        │
    ┌───▼──┐ ┌──▼──┐ ┌───▼──┐ ┌──▼───┐ ┌──▼───┐
    │Dev 1 │ │Dev 2│ │Dev 3 │ │Dev 4*│ │Dev 5*│
    │Normal│ │Normal│ │Normal│ │Malici│ │Malici│
    │  AI  │ │  AI  │ │  AI  │ │  AI  │ │  AI  │
    └──────┘ └──────┘ └──────┘ └──────┘ └──────┘
    (* = Malicious devices for attack simulation)
```

### System Modules

```
decentralized-ai-trust-framework/
├── edge_devices/           # Edge device simulators
│   └── device_simulator.py
├── models/                 # CNN model for federated learning
│   └── cnn_model.py
├── security/               # Cryptographic security
│   ├── hashing.py         # SHA-256 integrity
│   └── digital_signature.py # RSA authentication
├── server/                 # Trust Aggregator
│   ├── trust_aggregator.py # Main verification server
│   └── verification.py     # Verification logic
├── ledger/                 # Distributed ledger
│   └── distributed_ledger.py # Tamper-proof logging
├── monitoring/             # System analytics
│   └── analytics.py        # Statistics tracking
├── dashboard/              # Web UI
│   ├── app.py             # Flask dashboard
│   ├── templates/
│   └── static/
├── attacks/                # Attack simulations
│   └── malicious_device.py # Malicious behaviors
├── main.py                 # Main orchestrator
└── requirements.txt        # Dependencies
```

### Security Features

1. **Digital Signature Verification**
   - RSA 2048-bit encryption
   - PSS padding with SHA-256
   - Prevents unauthorized updates

2. **Hash Integrity Check**
   - SHA-256 hashing of model updates
   - Detects tampering
   - Validates update authenticity

3. **Anomaly Detection**
   - Detects unusual patterns
   - Identifies replay attacks
   - Flags suspicious devices

4. **Distributed Ledger**
   - Hash chaining (blockchain-style)
   - Tamper-proof audit log
   - Verifiable integrity

### Attack Types Simulated

- **Hash Tampering** - Attacker modifies hash without valid signature
- **Signature Forgery** - Attacker forges digital signature
- **Model Poisoning** - Attacker injects extreme values into weights
- **Replay Attacks** - Attacker resubmits old updates

All attacks are detected and blocked by the Trust Aggregator.

### Dashboard Metrics

- **System Status** - Total devices, submissions, acceptance rate
- **Security Monitoring** - Malicious devices detected, verification failures
- **Ledger Viewer** - Recent ledger entries with hash chains
- **Device Analytics** - Per-device acceptance/rejection rates
- **Activity Log** - Real-time system activity stream
- **System Health** - Ledger integrity verification

### Example Output

```
████████████████████████████████████████████████████████████████████████████

Device-1: Training model locally
Device-1: Update hashed
Device-1: Digital signature created

Server: Signature verified ✓
Server: Hash integrity verified ✓
Server: Update accepted ✓

Ledger: Entry stored with hash chaining

████████████████████████████████████████████████████████████████████████████

[MALICIOUS] Device-4: Executing hash tampering attack...
[ATTACK] Real hash:    a1b2c3d4e5f6g7h8...
[ATTACK] Tampered hash: aaaaaaaaaaaaaaaa...

Server: Signature verification failed ✗
Server: Update rejected ✗

Device-4 marked as MALICIOUS
```

### Research Background

This prototype improves upon:
- **Nguyen et al., 2023** - "Anomaly Detection in Decentralized AI Networks"

#### Improvements:
- Adds cryptographic authentication mechanisms
- Implements integrity verification with SHA-256
- Provides tamper-proof audit logging
- Introduces comprehensive trust management
- Prevents model poisoning attacks
- Detects malicious edge nodes

### Technologies

- **Python 3.10+**
- **PyTorch** - Neural network training
- **Flask** - Web dashboard
- **Cryptography** - RSA signatures
- **SQLite** - Ledger storage
- **Bootstrap 5** - Dashboard UI
- **Chart.js** - Data visualization

### Advanced Usage

#### Run custom cycles
```bash
python main.py --cycles 5
```

#### Change dashboard port
```bash
python main.py --port 8080
```

#### Demo mode (no server)
```bash
python main.py --demo-only
```

### Future Enhancements

- [ ] Multi-signature consensus
- [ ] Advanced anomaly detection (ML-based)
- [ ] Differential privacy for weight updates
- [ ] Model aggregation algorithms
- [ ] Performance metrics (accuracy, latency)
- [ ] Distributed trust scoring
- [ ] Byzantine fault tolerance
- [ ] Cross-device model validation

### License

Research Prototype - v1.0

### References

- Nguyen et al. (2023) - "Anomaly Detection in Decentralized AI Networks"
- Federated Learning concepts
- Distributed systems and blockchain technologies
- Cryptographic security standards

---

**For questions or improvements, refer to the research documentation.**

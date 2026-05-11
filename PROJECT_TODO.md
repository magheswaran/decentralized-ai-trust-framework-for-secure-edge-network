# Project TODO

## Current Goals
- Upgrade the federated learning system to support real-world multi-device deployment.
- Implement FedAvg with asynchronous update handling and device failure tolerance.
- Build REST APIs with FastAPI for device registration, model sync, and secure update submission.
- Enhance security with replay protection, token-ready design, and stronger trust scoring.
- Improve anomaly detection with Z-score and Isolation Forest methods.
- Upgrade blockchain ledger with full block structure and immutability.
- Add attack simulation module for poisoning, replay, forgery, and Sybil attacks.
- Build a dashboard showing device status, trust scores, accepted/rejected updates, and attack logs.

## In Progress
- Implemented FastAPI server routes for registration, model retrieval, update submission, status, and ledger inspection.
- Added token-based session support with `security/token_manager.py`.
- Upgraded federated aggregator to support async FedAvg and timeout-based aggregation.
- Added edge client node support for attack modes and real-time websocket listening.

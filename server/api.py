from typing import Optional
import os

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import asyncio
import json

from server.trust_manager import TrustManager
from server.federated import FederatedAggregator
from security.authenticator import Authenticator
from security.anomaly_detector import AnomalyDetector
from security.token_manager import TokenManager
from ledger.blockchain import Blockchain
from models.model_utils import serialize_model, deserialize_weights, compute_model_hash

app = FastAPI(title="Decentralized AI Trust Framework Server")

# Serve static files for dashboard
dashboard_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard"))
static_path = os.path.join(dashboard_path, "static")
if os.path.exists(static_path):
    app.mount("/static", StaticFiles(directory=static_path), name="static")

# Add CORS middleware for the dashboard
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Components
trust_manager = TrustManager()
aggregator = FederatedAggregator(aggregation_threshold=3, aggregation_timeout=20)
authenticator = Authenticator()
anomaly_detector = AnomalyDetector(use_isolation_forest=True)
token_manager = TokenManager()
blockchain = Blockchain(storage_path="ledger_data.json")

# WebSocket Connection Manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in list(self.active_connections):
            try:
                await connection.send_text(message)
            except Exception:
                self.active_connections.remove(connection)

ws_manager = ConnectionManager()

# Pydantic Models for REST APIs
class RegisterRequest(BaseModel):
    device_id: str
    public_key_pem: str

class UpdateRequest(BaseModel):
    device_id: str
    weights_base64: str
    signature: str
    nonce: str
    timestamp: float
    token: Optional[str] = None

class DeviceCompleteRequest(BaseModel):
    device_id: str

@app.get("/")
async def serve_dashboard():
    dashboard_html = os.path.join(dashboard_path, "index.html")
    if os.path.exists(dashboard_html):
        return FileResponse(dashboard_html)
    return {"message": "Dashboard not found"}

@app.get("/api/dashboard/overview")
async def get_dashboard_overview():
    inactive = trust_manager.get_inactive_devices()
    active = trust_manager.get_active_devices()
    pending = len(aggregator.update_buffer)
    ledger_stats = blockchain.get_statistics()
    
    devices_list = []
    for device_id in trust_manager.registered_devices.keys():
        trust_score = trust_manager.get_trust_score(device_id)
        status = trust_manager.get_device_status(device_id)
        is_banned = trust_score < 0.3
        devices_list.append({
            "device_id": device_id,
            "trust_score": trust_score,
            "status": status,
            "active": status == "Active",
            "inactive": status == "Inactive",
            "disconnected": status == "Disconnected",
            "banned": is_banned
        })
    
    return {
        "round": aggregator.round,
        "pending_updates": pending,
        "connected_devices": len(active),
        "inactive_devices": len(inactive),
        "ledger_blocks": len(blockchain.chain),
        "accepted_updates": ledger_stats.get('accepted_updates', 0),
        "rejected_updates": ledger_stats.get('rejected_updates', 0),
        "devices": devices_list
    }

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)

@app.post("/register")
async def register_device(req: RegisterRequest):
    success = trust_manager.register_device(req.device_id, req.public_key_pem)
    if not success:
        raise HTTPException(status_code=400, detail="Device ID already registered")

    token = token_manager.issue_token(req.device_id)
    trust_manager.update_last_seen(req.device_id)
    await ws_manager.broadcast(json.dumps({
        "type": "device_registered",
        "device_id": req.device_id,
        "trust_score": trust_manager.get_trust_score(req.device_id),
        "connected_devices": len(trust_manager.get_active_devices())
    }))
    
    return {"status": "success", "device_id": req.device_id, "token": token}

@app.get("/model/latest")
async def get_latest_model():
    model = aggregator.get_global_model()
    model_str = serialize_model(model)
    return {"round": aggregator.round, "model_base64": model_str}

@app.get("/devices")
async def list_devices():
    devices = [
        {
            "device_id": device_id,
            "trust_score": trust_manager.get_trust_score(device_id),
            "last_seen": trust_manager.device_last_seen.get(device_id),
            "inactive": device_id in trust_manager.get_inactive_devices()
        }
        for device_id in trust_manager.registered_devices.keys()
    ]
    return {"devices": devices}

@app.get("/status")
async def get_system_status():
    inactive = trust_manager.get_inactive_devices()
    pending = len(aggregator.update_buffer)
    return {
        "round": aggregator.round,
        "pending_updates": pending,
        "connected_devices": len(trust_manager.registered_devices),
        "inactive_devices": inactive,
        "ledger_blocks": len(blockchain.chain)
    }

@app.get("/ledger")
async def get_ledger():
    return {"blocks": [block.to_dict() for block in blockchain.chain]}

@app.post("/update/submit")
async def submit_update(req: UpdateRequest):
    # 1. Check if device is registered
    pub_key = trust_manager.get_public_key(req.device_id)
    if not pub_key:
        raise HTTPException(status_code=401, detail="Device not registered")

    # 2. Verify token
    if not req.token or not token_manager.verify_token(req.token, req.device_id):
        raise HTTPException(status_code=401, detail="Invalid or missing token")

    trust_manager.update_last_seen(req.device_id)

    # 3. Check Trust Score
    if not trust_manager.is_trusted(req.device_id):
        raise HTTPException(status_code=403, detail="Device trust score too low. Banned.")

    # 4. Prevent Replay Attack
    if not authenticator.check_replay(req.nonce, req.timestamp):
        await ws_manager.broadcast(json.dumps({
            "type": "attack_detected",
            "device_id": req.device_id,
            "attack_type": "Replay Attack"
        }))
        blockchain.add_block({
            "event": "update_rejected",
            "device_id": req.device_id,
            "reason": "replay_attack"
        })
        raise HTTPException(status_code=401, detail="Replay attack detected")

    # 5. Verify Signature
    signed_data = req.weights_base64 + req.nonce + str(req.timestamp)
    if not authenticator.verify_signature(pub_key, signed_data, req.signature):
        await ws_manager.broadcast(json.dumps({
            "type": "attack_detected",
            "device_id": req.device_id,
            "attack_type": "Signature Forgery"
        }))
        blockchain.add_block({
            "event": "update_rejected",
            "device_id": req.device_id,
            "reason": "invalid_signature"
        })
        raise HTTPException(status_code=401, detail="Invalid signature")

    # 6. Deserialize weights
    try:
        weights_dict = deserialize_weights(req.weights_base64)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid model weights format")

    # 7. Anomaly Detection (Model Poisoning Check)
    if anomaly_detector.detect_anomaly(weights_dict):
        trust_manager.penalize_device(req.device_id)
        new_score = trust_manager.get_trust_score(req.device_id)
        
        await ws_manager.broadcast(json.dumps({
            "type": "attack_detected",
            "device_id": req.device_id,
            "attack_type": "Model Poisoning",
            "new_trust_score": new_score
        }))
        blockchain.add_block({
            "event": "update_rejected",
            "device_id": req.device_id,
            "reason": "anomaly_detected",
            "trust_score": new_score
        })
        raise HTTPException(status_code=406, detail="Anomaly detected. Update rejected.")

    # 8. Accept Update
    trust_manager.reward_device(req.device_id)
    aggregator.add_update(weights_dict, device_id=req.device_id)
    update_hash = compute_model_hash(weights_dict)
    blockchain.add_block({
        "event": "update_accepted",
        "device_id": req.device_id,
        "update_hash": update_hash
    })
    
    await ws_manager.broadcast(json.dumps({
        "type": "update_accepted",
        "device_id": req.device_id,
        "new_trust_score": trust_manager.get_trust_score(req.device_id)
    }))

    # 9. Check for aggregation
    aggregated = aggregator.check_and_aggregate()
    if aggregated:
        await ws_manager.broadcast(json.dumps({
            "type": "global_model_updated",
            "round": aggregator.round
        }))

    return {"status": "success", "message": "Update accepted"}

@app.post("/device/complete")
async def complete_device(req: DeviceCompleteRequest):
    if req.device_id not in trust_manager.registered_devices:
        raise HTTPException(status_code=404, detail="Device not registered")

    trust_manager.disconnect_device(req.device_id)
    await ws_manager.broadcast(json.dumps({
        "type": "device_completed",
        "device_id": req.device_id,
        "connected_devices": len(trust_manager.get_active_devices())
    }))
    return {"status": "success", "device_id": req.device_id}

import io
import base64
import torch
import numpy as np

def serialize_model(model: torch.nn.Module) -> str:
    """Serialize a PyTorch model's state_dict to a base64 string."""
    buffer = io.BytesIO()
    torch.save(model.state_dict(), buffer)
    return base64.b64encode(buffer.getvalue()).decode('utf-8')

def deserialize_model(model: torch.nn.Module, model_str: str) -> torch.nn.Module:
    """Deserialize a base64 string back into a PyTorch model's state_dict."""
    buffer = io.BytesIO(base64.b64decode(model_str))
    state_dict = torch.load(buffer, map_location=torch.device('cpu'))
    model.load_state_dict(state_dict)
    return model

def serialize_weights(state_dict: dict) -> str:
    """Serialize weights dict directly to base64."""
    buffer = io.BytesIO()
    torch.save(state_dict, buffer)
    return base64.b64encode(buffer.getvalue()).decode('utf-8')

def deserialize_weights(weights_str: str) -> dict:
    """Deserialize weights dict from base64."""
    buffer = io.BytesIO(base64.b64decode(weights_str))
    return torch.load(buffer, map_location=torch.device('cpu'))

def compute_model_hash(state_dict: dict) -> str:
    """Compute a SHA-256 hash of the model weights."""
    import hashlib
    # We sort the keys to ensure consistent hashing
    hash_obj = hashlib.sha256()
    for key in sorted(state_dict.keys()):
        tensor_bytes = state_dict[key].cpu().numpy().tobytes()
        hash_obj.update(key.encode('utf-8'))
        hash_obj.update(tensor_bytes)
    return hash_obj.hexdigest()

import numpy as np
from sklearn.ensemble import IsolationForest
import torch

class AnomalyDetector:
    def __init__(self, use_isolation_forest=True):
        self.use_isolation_forest = use_isolation_forest
        self.isolation_forest = IsolationForest(contamination=0.1, random_state=42)
        self.historical_updates = []
        self.is_fitted = False

    def detect_anomaly(self, new_weights: dict) -> bool:
        """
        Returns True if the update is an anomaly (malicious), False if benign.
        """
        # Flatten all weights into a single vector
        flat_weights = self._flatten_weights(new_weights)
        
        # 1. Z-Score Statistical Check
        if self._check_z_score(flat_weights):
            return True # Anomaly detected via Z-Score
            
        # 2. Isolation Forest ML Check
        if self.use_isolation_forest:
            if self.is_fitted:
                # Reshape for sklearn
                prediction = self.isolation_forest.predict(flat_weights.reshape(1, -1))
                if prediction[0] == -1:
                    return True # Anomaly detected via Isolation Forest
            
            # Store for future fitting
            self.historical_updates.append(flat_weights)
            
            # Fit IF when we have enough data points (e.g., 5)
            if len(self.historical_updates) >= 5:
                X = np.vstack(self.historical_updates)
                self.isolation_forest.fit(X)
                self.is_fitted = True
                # Keep only recent history to avoid memory bloat
                if len(self.historical_updates) > 50:
                    self.historical_updates = self.historical_updates[-50:]
                    
        return False

    def _flatten_weights(self, weights_dict: dict) -> np.ndarray:
        vectors = []
        for key in sorted(weights_dict.keys()):
            # Assuming values are PyTorch tensors
            vectors.append(weights_dict[key].cpu().numpy().flatten())
        return np.concatenate(vectors)

    def _check_z_score(self, flat_weights: np.ndarray, threshold: float = 3.0) -> bool:
        """
        Detects if the incoming weights have an abnormally high standard deviation
        or mean compared to typical initialization/training bounds.
        """
        mean = np.mean(flat_weights)
        std = np.std(flat_weights)
        
        # Simple heuristic: If absolute mean is extremely high, it's likely poisoned (e.g., sign-flipping or scaling attacks)
        if np.abs(mean) > 1.0 or std > 2.0: 
            return True
        return False

import time
import torch
from models.cnn_model import SimpleCNN

class FederatedAggregator:
    def __init__(self, aggregation_threshold=3, aggregation_timeout=30):
        self.global_model = SimpleCNN()  # Uses CPU by default for the server
        self.update_buffer = []
        self.aggregation_threshold = aggregation_threshold
        self.aggregation_timeout = aggregation_timeout
        self.round = 0
        self.last_aggregation = time.time()

    def get_global_model(self) -> SimpleCNN:
        return self.global_model

    def get_global_weights(self) -> dict:
        return self.global_model.state_dict()
        
    def add_update(self, weights: dict, device_id: str = None):
        """Add verified update weights to the buffer."""
        self.update_buffer.append({
            'device_id': device_id,
            'weights': weights,
            'timestamp': time.time()
        })
        
    def check_and_aggregate(self) -> bool:
        """
        Check if we have enough updates or if timeout has elapsed.
        Returns True if aggregation occurred, False otherwise.
        """
        if len(self.update_buffer) >= self.aggregation_threshold:
            self._fed_avg()
            return True

        if self.update_buffer and (time.time() - self.update_buffer[0]['timestamp']) >= self.aggregation_timeout:
            self._fed_avg()
            return True

        return False

    def _fed_avg(self):
        """
        Federated Averaging Algorithm.
        Takes the average of all weights in the update buffer.
        """
        print(f"[Aggregator] Running FedAvg on {len(self.update_buffer)} updates...")
        
        avg_weights = {}
        # Initialize avg_weights with zeros of the same shape
        for name, param in self.global_model.named_parameters():
            avg_weights[name] = torch.zeros_like(param.data)
            
        # Sum all weights
        for update in self.update_buffer:
            for name, weight_tensor in update['weights'].items():
                avg_weights[name] += weight_tensor
                
        # Divide by number of updates to get average
        num_updates = len(self.update_buffer)
        for name in avg_weights.keys():
            avg_weights[name] = avg_weights[name] / max(num_updates, 1)
            
        # Load the new averaged weights into the global model
        self.global_model.load_state_dict(avg_weights)
        
        # Clear buffer and increment round
        self.update_buffer = []
        self.round += 1
        self.last_aggregation = time.time()
        print(f"[Aggregator] FedAvg completed. Global model is now at round {self.round}.")

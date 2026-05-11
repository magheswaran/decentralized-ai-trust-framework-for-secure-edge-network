"""
CNN Model for Edge Device Training
Implements a simple CNN for federated learning
"""

import torch
import torch.nn as nn

class SimpleCNN(nn.Module):
    """Simple CNN architecture for image classification (e.g., MNIST)"""
    
    def __init__(self, num_classes=10):
        super(SimpleCNN, self).__init__()
        self.conv1 = nn.Conv2d(1, 32, kernel_size=3, padding=1)
        self.conv2 = nn.Conv2d(32, 64, kernel_size=3, padding=1)
        self.pool = nn.MaxPool2d(2, 2)
        self.fc1 = nn.Linear(64 * 7 * 7, 128)
        self.fc2 = nn.Linear(128, num_classes)
        self.relu = nn.ReLU()
        
    def forward(self, x):
        x = self.pool(self.relu(self.conv1(x)))
        x = self.pool(self.relu(self.conv2(x)))
        x = x.view(-1, 64 * 7 * 7)
        x = self.relu(self.fc1(x))
        x = self.fc2(x)
        return x

# ---------------------------------------------------------------------------
# EdgeModelTrainer: a thin wrapper around SimpleCNN for edge device training.
# ---------------------------------------------------------------------------
class EdgeModelTrainer:
    """Utility class to train a SimpleCNN model on synthetic data.

    The class provides the API required by ``EdgeDevice``:
    * ``train_local_model`` – runs a few epochs of training and returns a list of loss values.
    * ``get_model_weights`` – returns the model's ``state_dict`` for serialization.
    """
    def __init__(self, device_id: str, num_classes: int = 10):
        self.device_id = device_id
        self.model = SimpleCNN(num_classes=num_classes)
        self.criterion = nn.CrossEntropyLoss()
        self.optimizer = torch.optim.SGD(self.model.parameters(), lr=0.01)
        # Use CPU for simplicity; can be changed to GPU if available.
        self.device = torch.device('cpu')
        self.model.to(self.device)

    def train_local_model(self, epochs: int = 3, batch_size: int = 32):
        """Train on random MNIST‑like data.

        Returns a list of loss values per epoch for logging.
        """
        losses = []
        # Generate synthetic data: random images (1,28,28) and random labels.
        for epoch in range(epochs):
            # Create a batch of random inputs and labels.
            inputs = torch.randn(batch_size, 1, 28, 28, device=self.device)
            labels = torch.randint(0, self.model.fc2.out_features, (batch_size,), device=self.device)
            self.optimizer.zero_grad()
            outputs = self.model(inputs)
            loss = self.criterion(outputs, labels)
            loss.backward()
            self.optimizer.step()
            losses.append(loss.item())
        return losses

    def get_model_weights(self) -> dict:
        """Return the model's state dict for serialization.
        """
        return self.model.state_dict()


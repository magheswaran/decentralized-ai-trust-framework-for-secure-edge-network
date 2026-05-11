"""
CNN Model for Edge Device Training
Implements a simple CNN for federated learning on MNIST-like datasets
"""

import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from torch.utils.data import DataLoader, TensorDataset
import pickle
import copy


class SimpleCNN(nn.Module):
    """Simple CNN architecture for image classification"""
    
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


class EdgeModelTrainer:
    """Trainer for edge devices - trains models locally without sharing raw data"""
    
    def __init__(self, device_id, num_classes=10):
        self.device_id = device_id
        self.device = torch.device('cpu')
        self.model = SimpleCNN(num_classes).to(self.device)
        self.criterion = nn.CrossEntropyLoss()
        self.optimizer = optim.SGD(self.model.parameters(), lr=0.01)
        self.num_classes = num_classes
        
    def generate_synthetic_data(self, num_samples=1000, img_size=28):
        """Generate synthetic MNIST-like dataset"""
        X = np.random.randn(num_samples, 1, img_size, img_size).astype(np.float32)
        y = np.random.randint(0, self.num_classes, num_samples)
        
        X = (X - X.mean()) / (X.std() + 1e-7)
        X = np.clip(X, -1, 1)
        
        return torch.FloatTensor(X), torch.LongTensor(y)
    
    def train_local_model(self, epochs=5, batch_size=32):
        """Train model locally on edge device"""
        X, y = self.generate_synthetic_data(num_samples=500)
        dataset = TensorDataset(X, y)
        dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)
        
        losses = []
        for epoch in range(epochs):
            epoch_loss = 0.0
            for batch_X, batch_y in dataloader:
                batch_X = batch_X.to(self.device)
                batch_y = batch_y.to(self.device)
                
                self.optimizer.zero_grad()
                outputs = self.model(batch_X)
                loss = self.criterion(outputs, batch_y)
                loss.backward()
                self.optimizer.step()
                
                epoch_loss += loss.item()
            
            avg_loss = epoch_loss / len(dataloader)
            losses.append(avg_loss)
        
        return losses
    
    def get_model_weights(self):
        """Extract model weights as dictionary"""
        weights = {}
        for name, param in self.model.named_parameters():
            weights[name] = param.data.cpu().numpy().tobytes()
        return weights
    
    def set_model_weights(self, weights):
        """Set model weights from dictionary"""
        for name, param in self.model.named_parameters():
            if name in weights:
                param.data = torch.from_numpy(np.frombuffer(weights[name], dtype=np.float32).reshape(param.data.shape))
    
    def compute_model_update(self):
        """Compute model update (weights)"""
        update = {}
        for name, param in self.model.named_parameters():
            update[name] = param.data.cpu().numpy()
        return update
    
    def serialize_model(self):
        """Serialize model to bytes"""
        state_dict = self.model.state_dict()
        return pickle.dumps(state_dict)
    
    def deserialize_model(self, serialized_model):
        """Deserialize model from bytes"""
        state_dict = pickle.loads(serialized_model)
        self.model.load_state_dict(state_dict)

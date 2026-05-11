import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from torch.utils.data import DataLoader, TensorDataset
from models.cnn_model import SimpleCNN

class LocalTrainer:
    def __init__(self, num_classes=10):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = SimpleCNN(num_classes).to(self.device)
        self.criterion = nn.CrossEntropyLoss()
        self.optimizer = optim.SGD(self.model.parameters(), lr=0.01, momentum=0.9)
        self.num_classes = num_classes

    def load_global_model(self, global_state_dict: dict):
        """Update local model with global weights from the server."""
        self.model.load_state_dict(global_state_dict)

    def generate_synthetic_data(self, num_samples=500, img_size=28):
        """Generate synthetic MNIST-like dataset for training if real data is absent."""
        X = np.random.randn(num_samples, 1, img_size, img_size).astype(np.float32)
        y = np.random.randint(0, self.num_classes, num_samples)
        
        # Normalize and clip
        X = (X - X.mean()) / (X.std() + 1e-7)
        X = np.clip(X, -1, 1)
        
        return torch.FloatTensor(X), torch.LongTensor(y)

    def train(self, epochs=3, batch_size=32) -> dict:
        """
        Train the model locally on Edge Device data.
        Returns the updated model weights (state_dict).
        """
        # For simulation, we generate synthetic data
        X, y = self.generate_synthetic_data(num_samples=200)
        dataset = TensorDataset(X, y)
        dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)
        
        self.model.train()
        for epoch in range(epochs):
            epoch_loss = 0.0
            for batch_X, batch_y in dataloader:
                batch_X, batch_y = batch_X.to(self.device), batch_y.to(self.device)
                
                self.optimizer.zero_grad()
                outputs = self.model(batch_X)
                loss = self.criterion(outputs, batch_y)
                loss.backward()
                self.optimizer.step()
                
                epoch_loss += loss.item()
                
            print(f"Local Epoch {epoch+1}/{epochs} - Loss: {epoch_loss/len(dataloader):.4f}")
            
        return self.model.state_dict()

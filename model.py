import torch
import torch.nn as nn
import torchvision.models as models

class BroilerMultimodalModel(nn.Module):
    def __init__(self, num_symptom_features=4, num_disease_classes=5):
        super(BroilerMultimodalModel, self).__init__()
        
        # 1. Vision Stream: Pre-trained ResNet18 for Necropsy Images
        self.cnn = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
        # Replace final output layer to produce a 128-dimensional feature vector
        self.cnn.fc = nn.Linear(self.cnn.fc.in_features, 128)
        
        # 2. Tabular Stream: MLP for Symptoms & Bird Age
        self.tabular_mlp = nn.Sequential(
            nn.Linear(num_symptom_features, 64),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(64, 64),
            nn.ReLU()
        )
        
        # 3. Feature Merge Layer: Combines Vision (128) + Tabular (64) = 192
        self.final_dense_layers = nn.Sequential(
            nn.Linear(128 + 64, 64),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(64, num_disease_classes)
        )

    def forward(self, image, tabular_data):
        # Extract image features (Batch, 128)
        img_features = self.cnn(image)
        
        # Extract tabular features (Batch, 64)
        tab_features = self.tabular_mlp(tabular_data)
        
        # Merge feature vectors along dimension 1
        combined = torch.cat((img_features, tab_features), dim=1)
        
        # Pass merged features through final classification layers
        output = self.final_dense_layers(combined)
        return output

if __name__ == "__main__":
    # Test to verify model architecture
    model = BroilerMultimodalModel(num_symptom_features=4, num_disease_classes=5)
    dummy_img = torch.randn(1, 3, 224, 224)  # Batch of 1 image (3 channels, 224x224)
    dummy_tab = torch.randn(1, 4)             # Batch of 1 tabular record (4 features)
    
    output = model(dummy_img, dummy_tab)
    print("Model architecture built and verified successfully!")
    print("Output shape (Batch Size, Classes):", output.shape)
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.models as models
import torchvision.transforms as transforms
from torch.utils.data import Dataset, DataLoader
import json
import cv2
import os
import numpy as np
from PIL import Image
from typing import List, Dict, Tuple, Optional

class ActionRecognitionDataset(Dataset):
    """Dataset for loading video sequences for action recognition"""
    
    def __init__(self, annotations_file: str, frames_dir: str, sequence_length: int = 16, 
                 transform=None, target_size: Tuple[int, int] = (224, 224)):
        self.frames_dir = frames_dir
        self.sequence_length = sequence_length
        self.transform = transform
        self.target_size = target_size
        
        # Load annotations
        with open(annotations_file, 'r') as f:
            self.annotations = json.load(f)
        
        self.sequences = self.annotations['sequences']
        self.action_to_idx = {action: idx for idx, action in enumerate(self.annotations['actions'])}
        self.idx_to_action = {idx: action for action, idx in self.action_to_idx.items()}
        
        # Process sequences to create training samples
        self.samples = self._create_samples()
        
    def _create_samples(self) -> List[Dict]:
        """Create training samples from annotated sequences"""
        samples = []
        
        for seq in self.sequences:
            start_frame = seq['start_frame']
            end_frame = seq['end_frame']
            action = seq['action']
            
            # Create overlapping windows from the sequence
            seq_length = end_frame - start_frame + 1
            
            if seq_length >= self.sequence_length:
                # Multiple samples from long sequences
                for i in range(0, seq_length - self.sequence_length + 1, self.sequence_length // 2):
                    sample_start = start_frame + i  
                    sample_end = sample_start + self.sequence_length - 1
                    
                    samples.append({
                        'start_frame': sample_start,
                        'end_frame': sample_end,
                        'action': action,
                        'label': self.action_to_idx[action]
                    })
            else:
                # Pad short sequences
                samples.append({
                    'start_frame': start_frame,
                    'end_frame': end_frame,
                    'action': action,
                    'label': self.action_to_idx[action]
                })
        
        return samples
    
    def _load_frame(self, frame_idx: int) -> np.ndarray:
        """Load a single frame"""
        frame_file = f"frame_{frame_idx:06d}.jpg"
        frame_path = os.path.join(self.frames_dir, frame_file)
        
        if not os.path.exists(frame_path):
            # Return black frame if file doesn't exist
            return np.zeros((self.target_size[1], self.target_size[0], 3), dtype=np.uint8)
        
        frame = cv2.imread(frame_path)
        if frame is None:
            # Return black frame if imread fails
            return np.zeros((self.target_size[1], self.target_size[0], 3), dtype=np.uint8)
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame = cv2.resize(frame, self.target_size)
        return frame
    
    def __len__(self) -> int:
        return len(self.samples)
    
    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, int]:
        sample = self.samples[idx]
        start_frame = sample['start_frame']
        end_frame = sample['end_frame']
        label = sample['label']
        
        # Load sequence of frames
        frames = []
        actual_length = end_frame - start_frame + 1
        
        if actual_length >= self.sequence_length:
            # Sample frames uniformly from the sequence
            frame_indices = np.linspace(start_frame, end_frame, self.sequence_length, dtype=int)
        else:
            # Repeat frames to reach sequence_length
            frame_indices = np.arange(start_frame, end_frame + 1)
            # Pad by repeating the last frame
            while len(frame_indices) < self.sequence_length:
                frame_indices = np.append(frame_indices, frame_indices[-1])
        
        for frame_idx in frame_indices:
            frame = self._load_frame(frame_idx)
            if self.transform:
                frame = Image.fromarray(frame)
                frame = self.transform(frame)
            else:
                frame = torch.from_numpy(frame).permute(2, 0, 1).float() / 255.0
            frames.append(frame)
        
        # Stack frames: (T, C, H, W)
        sequence = torch.stack(frames)
        
        return sequence, label

class CNN3D(nn.Module):
    """3D CNN for action recognition"""
    
    def __init__(self, num_classes: int = 3, sequence_length: int = 16):
        super(CNN3D, self).__init__()
        
        # 3D Convolutional layers
        self.conv3d1 = nn.Conv3d(3, 64, kernel_size=(3, 3, 3), padding=(1, 1, 1))
        self.pool1 = nn.MaxPool3d(kernel_size=(1, 2, 2), stride=(1, 2, 2))
        
        self.conv3d2 = nn.Conv3d(64, 128, kernel_size=(3, 3, 3), padding=(1, 1, 1))
        self.pool2 = nn.MaxPool3d(kernel_size=(2, 2, 2), stride=(2, 2, 2))
        
        self.conv3d3 = nn.Conv3d(128, 256, kernel_size=(3, 3, 3), padding=(1, 1, 1))
        self.pool3 = nn.MaxPool3d(kernel_size=(2, 2, 2), stride=(2, 2, 2))
        
        self.conv3d4 = nn.Conv3d(256, 512, kernel_size=(3, 3, 3), padding=(1, 1, 1))
        self.pool4 = nn.MaxPool3d(kernel_size=(2, 2, 2), stride=(2, 2, 2))
        
        # Calculate the size after convolutions
        # Input: (T, H, W) = (16, 224, 224)
        # After pool1: (16, 112, 112)
        # After pool2: (8, 56, 56)  
        # After pool3: (4, 28, 28)
        # After pool4: (2, 14, 14)
        
        self.adaptive_pool = nn.AdaptiveAvgPool3d((1, 1, 1))
        
        # Fully connected layers
        self.dropout = nn.Dropout(0.5)
        self.fc1 = nn.Linear(512, 256)
        self.fc2 = nn.Linear(256, 128)
        self.fc3 = nn.Linear(128, num_classes)
        
    def forward(self, x):
        # Input: (B, T, C, H, W) -> (B, C, T, H, W)
        x = x.permute(0, 2, 1, 3, 4)
        
        x = F.relu(self.conv3d1(x))
        x = self.pool1(x)
        
        x = F.relu(self.conv3d2(x))
        x = self.pool2(x)
        
        x = F.relu(self.conv3d3(x))
        x = self.pool3(x)
        
        x = F.relu(self.conv3d4(x))
        x = self.pool4(x)
        
        # Global average pooling
        x = self.adaptive_pool(x)
        x = x.view(x.size(0), -1)  # Flatten
        
        x = self.dropout(x)
        x = F.relu(self.fc1(x))
        x = self.dropout(x)
        x = F.relu(self.fc2(x))
        x = self.fc3(x)
        
        return x

class LSTMActionRecognizer(nn.Module):
    """LSTM-based action recognition using CNN features"""
    
    def __init__(self, num_classes: int = 3, sequence_length: int = 16, 
                 feature_dim: int = 512, hidden_dim: int = 256):
        super(LSTMActionRecognizer, self).__init__()
        
        # Use pretrained ResNet as feature extractor
        self.feature_extractor = models.resnet18(pretrained=True)
        self.feature_extractor.fc = nn.Linear(self.feature_extractor.fc.in_features, feature_dim)
        
        # LSTM for temporal modeling
        self.lstm = nn.LSTM(feature_dim, hidden_dim, batch_first=True, num_layers=2, dropout=0.3)
        
        # Classification head
        self.classifier = nn.Sequential(
            nn.Dropout(0.5),
            nn.Linear(hidden_dim, 128),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(128, num_classes)
        )
        
    def forward(self, x):
        # Input: (B, T, C, H, W)
        batch_size, seq_len, C, H, W = x.size()
        
        # Process each frame through CNN
        features = []
        for t in range(seq_len):
            frame = x[:, t, :, :, :]  # (B, C, H, W)
            feat = self.feature_extractor(frame)  # (B, feature_dim)
            features.append(feat)
        
        # Stack features: (B, T, feature_dim)
        features = torch.stack(features, dim=1)
        
        # LSTM processing
        lstm_out, _ = self.lstm(features)  # (B, T, hidden_dim)
        
        # Use the last output for classification
        final_output = lstm_out[:, -1, :]  # (B, hidden_dim)
        
        # Classification
        output = self.classifier(final_output)
        
        return output

def get_transforms(training: bool = True):
    """Get data transforms for training/validation"""
    if training:
        return transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ColorJitter(brightness=0.2, contrast=0.2),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
    else:
        return transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])

def create_dataloaders(annotations_file: str, frames_dir: str, 
                      batch_size: int = 8, sequence_length: int = 16,
                      train_split: float = 0.8):
    """Create train and validation dataloaders"""
    
    # Create datasets
    train_transform = get_transforms(training=True)
    val_transform = get_transforms(training=False)
    
    full_dataset = ActionRecognitionDataset(
        annotations_file, frames_dir, sequence_length, val_transform
    )
    
    # Split dataset
    dataset_size = len(full_dataset)
    train_size = int(train_split * dataset_size)
    val_size = dataset_size - train_size
    
    train_dataset, val_dataset = torch.utils.data.random_split(
        full_dataset, [train_size, val_size]
    )
    
    # Apply different transforms
    train_dataset.dataset.transform = train_transform
    
    # Create dataloaders
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, num_workers=2)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, num_workers=2)
    
    return train_loader, val_loader, full_dataset.action_to_idx, full_dataset.idx_to_action
#!/usr/bin/env python3

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
import numpy as np
import os
import json
import argparse
from tqdm import tqdm
import matplotlib.pyplot as plt
from sklearn.metrics import classification_report, confusion_matrix
import seaborn as sns

from action_recognition_model import (
    ActionRecognitionDataset, CNN3D, LSTMActionRecognizer, 
    create_dataloaders, get_transforms
)

class ActionTrainer:
    def __init__(self, model, device, train_loader, val_loader, 
                 action_to_idx, idx_to_action, save_dir="models"):
        self.model = model.to(device)
        self.device = device
        self.train_loader = train_loader
        self.val_loader = val_loader
        self.action_to_idx = action_to_idx
        self.idx_to_action = idx_to_action
        self.save_dir = save_dir
        
        # Create save directory
        os.makedirs(save_dir, exist_ok=True)
        
        # Training history
        self.train_losses = []
        self.train_accuracies = []
        self.val_losses = []
        self.val_accuracies = []
        
    def train_epoch(self, optimizer, criterion):
        """Train for one epoch"""
        self.model.train()
        running_loss = 0.0
        correct = 0
        total = 0
        
        pbar = tqdm(self.train_loader, desc="Training")
        for batch_idx, (sequences, labels) in enumerate(pbar):
            sequences, labels = sequences.to(self.device), labels.to(self.device)
            
            optimizer.zero_grad()
            outputs = self.model(sequences)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            
            running_loss += loss.item()
            _, predicted = torch.max(outputs.data, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()
            
            # Update progress bar
            pbar.set_postfix({
                'Loss': f'{loss.item():.4f}',
                'Acc': f'{100.*correct/total:.2f}%'
            })
        
        epoch_loss = running_loss / len(self.train_loader)
        epoch_acc = 100. * correct / total
        
        return epoch_loss, epoch_acc
    
    def validate_epoch(self, criterion):
        """Validate for one epoch"""
        self.model.eval()
        running_loss = 0.0
        correct = 0
        total = 0
        all_predictions = []
        all_labels = []
        
        with torch.no_grad():
            pbar = tqdm(self.val_loader, desc="Validation")
            for sequences, labels in pbar:
                sequences, labels = sequences.to(self.device), labels.to(self.device)
                
                outputs = self.model(sequences)
                loss = criterion(outputs, labels)
                
                running_loss += loss.item()
                _, predicted = torch.max(outputs.data, 1)
                total += labels.size(0)
                correct += (predicted == labels).sum().item()
                
                all_predictions.extend(predicted.cpu().numpy())
                all_labels.extend(labels.cpu().numpy())
                
                pbar.set_postfix({
                    'Loss': f'{loss.item():.4f}',
                    'Acc': f'{100.*correct/total:.2f}%'
                })
        
        epoch_loss = running_loss / len(self.val_loader)
        epoch_acc = 100. * correct / total
        
        return epoch_loss, epoch_acc, all_predictions, all_labels
    
    def train(self, num_epochs=50, learning_rate=0.001, weight_decay=1e-4):
        """Main training loop"""
        criterion = nn.CrossEntropyLoss()
        optimizer = optim.Adam(self.model.parameters(), lr=learning_rate, weight_decay=weight_decay)
        scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='min', patience=5, factor=0.5)
        
        best_val_acc = 0.0
        best_model_path = os.path.join(self.save_dir, "best_action_model.pth")
        
        print(f"Starting training for {num_epochs} epochs...")
        print(f"Device: {self.device}")
        print(f"Model: {self.model.__class__.__name__}")
        print(f"Train samples: {len(self.train_loader.dataset)}")
        print(f"Val samples: {len(self.val_loader.dataset)}")
        
        for epoch in range(num_epochs):
            print(f"\nEpoch {epoch+1}/{num_epochs}")
            print("-" * 50)
            
            # Training
            train_loss, train_acc = self.train_epoch(optimizer, criterion)
            self.train_losses.append(train_loss)
            self.train_accuracies.append(train_acc)
            
            # Validation
            val_loss, val_acc, val_preds, val_labels = self.validate_epoch(criterion)
            self.val_losses.append(val_loss)
            self.val_accuracies.append(val_acc)
            
            # Learning rate scheduling
            scheduler.step(val_loss)
            
            print(f"Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.2f}%")
            print(f"Val Loss: {val_loss:.4f}, Val Acc: {val_acc:.2f}%")
            
            # Save best model
            if val_acc > best_val_acc:
                best_val_acc = val_acc
                torch.save({
                    'epoch': epoch,
                    'model_state_dict': self.model.state_dict(),
                    'optimizer_state_dict': optimizer.state_dict(),
                    'val_acc': val_acc,
                    'action_to_idx': self.action_to_idx,
                    'idx_to_action': self.idx_to_action
                }, best_model_path)
                print(f"New best model saved! Val Acc: {val_acc:.2f}%")
            
            # Save checkpoint every 10 epochs
            if (epoch + 1) % 10 == 0:
                checkpoint_path = os.path.join(self.save_dir, f"checkpoint_epoch_{epoch+1}.pth")
                torch.save({
                    'epoch': epoch,
                    'model_state_dict': self.model.state_dict(),
                    'optimizer_state_dict': optimizer.state_dict(),
                    'train_losses': self.train_losses,
                    'train_accuracies': self.train_accuracies,
                    'val_losses': self.val_losses,
                    'val_accuracies': self.val_accuracies,
                    'action_to_idx': self.action_to_idx,
                    'idx_to_action': self.idx_to_action
                }, checkpoint_path)
        
        print(f"\nTraining completed! Best validation accuracy: {best_val_acc:.2f}%")
        
        # Generate final report
        self.generate_training_report(val_preds, val_labels)
        
        return best_val_acc
    
    def generate_training_report(self, val_preds, val_labels):
        """Generate training report with plots and metrics"""
        # Plot training curves
        plt.figure(figsize=(15, 5))
        
        # Loss plot
        plt.subplot(1, 3, 1)
        plt.plot(self.train_losses, label='Train Loss')
        plt.plot(self.val_losses, label='Val Loss')
        plt.title('Training and Validation Loss')
        plt.xlabel('Epoch')
        plt.ylabel('Loss')
        plt.legend()
        plt.grid(True)
        
        # Accuracy plot
        plt.subplot(1, 3, 2)
        plt.plot(self.train_accuracies, label='Train Acc')
        plt.plot(self.val_accuracies, label='Val Acc')
        plt.title('Training and Validation Accuracy')
        plt.xlabel('Epoch')
        plt.ylabel('Accuracy (%)')
        plt.legend()
        plt.grid(True)
        
        # Confusion matrix
        plt.subplot(1, 3, 3)
        cm = confusion_matrix(val_labels, val_preds)
        action_names = [self.idx_to_action[i] for i in range(len(self.idx_to_action))]
        sns.heatmap(cm, annot=True, fmt='d', xticklabels=action_names, yticklabels=action_names)
        plt.title('Confusion Matrix')
        plt.ylabel('True Label')
        plt.xlabel('Predicted Label')
        
        plt.tight_layout()
        plot_path = os.path.join(self.save_dir, "training_report.png")
        plt.savefig(plot_path, dpi=300, bbox_inches='tight')
        print(f"Training plots saved to {plot_path}")
        
        # Classification report
        report = classification_report(val_labels, val_preds, 
                                     target_names=action_names, 
                                     output_dict=True)
        
        # Save metrics
        metrics = {
            'classification_report': report,
            'confusion_matrix': cm.tolist(),
            'final_train_loss': self.train_losses[-1],
            'final_train_acc': self.train_accuracies[-1],
            'final_val_loss': self.val_losses[-1],
            'final_val_acc': self.val_accuracies[-1],
            'best_val_acc': max(self.val_accuracies)
        }
        
        metrics_path = os.path.join(self.save_dir, "training_metrics.json")
        with open(metrics_path, 'w') as f:
            json.dump(metrics, f, indent=2)
        
        print(f"Training metrics saved to {metrics_path}")
        print("\nClassification Report:")
        print(classification_report(val_labels, val_preds, target_names=action_names))

def main():
    parser = argparse.ArgumentParser(description='Train action recognition model')
    parser.add_argument('--annotations', default='action_annotations.json', 
                       help='Path to annotations file')
    parser.add_argument('--frames_dir', default='raw_frames', 
                       help='Directory containing frames')
    parser.add_argument('--model_type', choices=['cnn3d', 'lstm'], default='lstm',
                       help='Model architecture to use')
    parser.add_argument('--batch_size', type=int, default=8, 
                       help='Batch size for training')
    parser.add_argument('--sequence_length', type=int, default=16,
                       help='Number of frames per sequence')
    parser.add_argument('--epochs', type=int, default=50,
                       help='Number of training epochs')
    parser.add_argument('--learning_rate', type=float, default=0.001,
                       help='Learning rate')
    parser.add_argument('--save_dir', default='models',
                       help='Directory to save models')
    
    args = parser.parse_args()
    
    # Check if annotations exist
    if not os.path.exists(args.annotations):
        print(f"Error: Annotations file '{args.annotations}' not found!")
        print("Please run the annotation tool first:")
        print(f"python annotate_actions.py --frames_dir {args.frames_dir} --annotations_file {args.annotations}")
        return
    
    # Check if frames directory exists
    if not os.path.exists(args.frames_dir):
        print(f"Error: Frames directory '{args.frames_dir}' not found!")
        return
    
    # Set device
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    
    try:
        # Create data loaders
        print("Creating data loaders...")
        train_loader, val_loader, action_to_idx, idx_to_action = create_dataloaders(
            args.annotations, args.frames_dir, args.batch_size, args.sequence_length
        )
        
        print(f"Actions: {list(action_to_idx.keys())}")
        print(f"Number of classes: {len(action_to_idx)}")
        
        # Create model
        print(f"Creating {args.model_type} model...")
        if args.model_type == 'cnn3d':
            model = CNN3D(num_classes=len(action_to_idx), sequence_length=args.sequence_length)
        else:  # lstm
            model = LSTMActionRecognizer(num_classes=len(action_to_idx), sequence_length=args.sequence_length)
        
        # Create trainer
        trainer = ActionTrainer(model, device, train_loader, val_loader, 
                              action_to_idx, idx_to_action, args.save_dir)
        
        # Train model
        best_acc = trainer.train(args.epochs, args.learning_rate)
        
        print(f"\nTraining completed successfully!")
        print(f"Best validation accuracy: {best_acc:.2f}%")
        print(f"Model saved to: {args.save_dir}/best_action_model.pth")
        
    except Exception as e:
        print(f"Error during training: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
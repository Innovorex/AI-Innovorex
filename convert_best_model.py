#!/usr/bin/env python3
import pickle
import torch
import os
from action_recognition_model import LSTMActionRecognizer

def convert_best_model_to_pickle():
    """Convert your best_action_model.pth to pickle format"""
    
    model_path = "models/best_action_model.pth"
    pickle_path = "action_model.pkl"
    
    print("🔍 Converting your trained model to pickle format...")
    print(f"📂 Source: {model_path}")
    print(f"💾 Target: {pickle_path}")
    
    try:
        # Check if model exists
        if not os.path.exists(model_path):
            print(f"❌ Model file not found: {model_path}")
            return False
        
        # Load the trained model
        print("📥 Loading trained model...")
        checkpoint = torch.load(model_path, map_location='cpu')
        
        # Print model info
        print(f"📊 Model info:")
        if 'epoch' in checkpoint:
            print(f"   - Epoch: {checkpoint['epoch']}")
        if 'val_acc' in checkpoint:
            print(f"   - Validation Accuracy: {checkpoint['val_acc']:.2f}%")
        if 'action_to_idx' in checkpoint:
            print(f"   - Actions: {list(checkpoint['action_to_idx'].keys())}")
        
        # Create model and load weights
        model = LSTMActionRecognizer(num_classes=3, sequence_length=16)
        model.load_state_dict(checkpoint['model_state_dict'])
        model.eval()
        model.cpu()
        
        print("✅ Model loaded successfully!")
        
        # Save as pickle
        print("💾 Saving as pickle file...")
        with open(pickle_path, 'wb') as f:
            pickle.dump(model, f)
        
        # Verify pickle file
        file_size_mb = os.path.getsize(pickle_path) / (1024 * 1024)
        print(f"📏 Pickle file size: {file_size_mb:.2f} MB")
        
        # Test loading pickle
        with open(pickle_path, 'rb') as f:
            test_model = pickle.load(f)
        test_model.eval()
        
        print("✅ Pickle file created and verified!")
        print(f"📦 Your trained model is now saved as: {pickle_path}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error converting model: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🤖 Best Action Model to Pickle Converter")
    print("=" * 50)
    
    success = convert_best_model_to_pickle()
    
    if success:
        print("\n🎉 SUCCESS! Your trained model is ready!")
        print("📋 Next steps:")
        print("   1. Start backend: python3 backend.py")
        print("   2. Open browser: http://localhost:8002")
        print("   3. Switch to 'Shopping' zone")
        print("   4. Test AI action recognition!")
    else:
        print("\n❌ Conversion failed. Check errors above.")
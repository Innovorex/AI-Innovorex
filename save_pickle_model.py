#!/usr/bin/env python3
import pickle
import torch
import os
from action_recognition_model import LSTMActionRecognizer

# Load your trained model and save as pickle
def save_trained_model_to_pickle():
    print("🔍 Looking for trained models...")
    
    # Check for existing trained models
    model_paths = [
        'models/best_action_model.pth',
        'models/checkpoint_epoch_100.pth',
        'models/checkpoint_epoch_90.pth',
        'models/checkpoint_epoch_80.pth',
        'models/checkpoint_epoch_70.pth'
    ]
    
    model = None
    loaded_from = None
    
    # Try to load existing trained model
    for path in model_paths:
        if os.path.exists(path):
            try:
                print(f"📂 Trying to load: {path}")
                checkpoint = torch.load(path, map_location='cpu')
                model = LSTMActionRecognizer(num_classes=3, sequence_length=16)
                model.load_state_dict(checkpoint['model_state_dict'])
                model.eval()
                model.cpu()  # Ensure it's on CPU for pickle
                loaded_from = path
                print(f"✅ Successfully loaded model from: {path}")
                break
            except Exception as e:
                print(f"❌ Failed to load {path}: {e}")
                continue
    
    # If no model found, create and train a basic one
    if model is None:
        print("⚠️ No valid trained model found. Creating fresh model...")
        print("📝 Note: This will be an untrained model. Train it first for better results!")
        model = LSTMActionRecognizer(num_classes=3, sequence_length=16)
        model.eval()
        model.cpu()
        loaded_from = "fresh_model"
    
    # Save as pickle
    pickle_filename = 'action_model.pkl'
    print(f"💾 Saving model to: {pickle_filename}")
    
    with open(pickle_filename, 'wb') as f:
        pickle.dump(model, f)
    
    # Verify the pickle file
    file_size_mb = os.path.getsize(pickle_filename) / (1024 * 1024)
    
    print(f"✅ Model successfully saved!")
    print(f"📄 Source: {loaded_from}")
    print(f"📦 Pickle file: {pickle_filename}")
    print(f"📏 File size: {file_size_mb:.2f} MB")
    
    # Test loading the pickle
    try:
        with open(pickle_filename, 'rb') as f:
            test_model = pickle.load(f)
        print("✅ Pickle file verified - loads correctly!")
        return True
    except Exception as e:
        print(f"❌ Pickle verification failed: {e}")
        return False

if __name__ == "__main__":
    print("🤖 Action Model to Pickle Converter")
    print("=" * 40)
    success = save_trained_model_to_pickle()
    
    if success:
        print("\n🎉 SUCCESS! Your model is ready to use.")
        print("📋 Next steps:")
        print("   1. Restart your backend: python3 backend.py")
        print("   2. The system will automatically load action_model.pkl")
        print("   3. Go to http://localhost:8002 to test")
    else:
        print("\n❌ FAILED! Check the errors above.")
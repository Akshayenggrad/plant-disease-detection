"""
Download Pre-trained Model (Optional)
Use this if you want to skip training and use a pre-trained model
"""

import os
import gdown

def download_pretrained_model():
    """
    Download a pre-trained plant disease detection model
    Note: You'll need to upload your trained model to Google Drive
    and share it publicly, then use that URL here
    """
    print("="*60)
    print("Pre-trained Model Download")
    print("="*60)
    
    # Create models directory if it doesn't exist
    os.makedirs('models', exist_ok=True)
    
    print("\nOptions for getting a pre-trained model:")
    print("\n1. Train your own (recommended):")
    print("   python train_model.py")
    
    print("\n2. Download from model zoo:")
    print("   - TensorFlow Hub")
    print("   - Model repositories")
    
    print("\n3. Use transfer learning with existing model:")
    print("   - Start from ImageNet weights (included in train_model.py)")
    
    print("\n" + "="*60)
    print("Training your own model is recommended for best results!")
    print("="*60)

if __name__ == "__main__":
    download_pretrained_model()

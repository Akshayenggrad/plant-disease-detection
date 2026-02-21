"""
Download and prepare PlantVillage dataset for training
"""

import os
import urllib.request
import zipfile
import shutil
from pathlib import Path

def download_dataset():
    """
    Download PlantVillage dataset from Kaggle
    
    Note: You'll need to set up Kaggle API credentials first
    Follow these steps:
    1. Go to https://www.kaggle.com/account
    2. Click "Create New API Token"
    3. Place the downloaded kaggle.json in ~/.kaggle/
    """
    
    print("=" * 80)
    print("PlantVillage Dataset Setup")
    print("=" * 80)
    
    dataset_dir = "data/PlantVillage"
    
    # Check if dataset already exists
    if os.path.exists(dataset_dir) and len(os.listdir(dataset_dir)) > 0:
        print(f"\nDataset already exists at {dataset_dir}")
        response = input("Do you want to re-download? (y/n): ")
        if response.lower() != 'y':
            print("Using existing dataset.")
            return
        else:
            print("Removing existing dataset...")
            shutil.rmtree(dataset_dir)
    
    # Create data directory
    os.makedirs("data", exist_ok=True)
    
    print("\nDownloading PlantVillage dataset...")
    print("This may take several minutes depending on your internet connection.")
    
    try:
        # Try using Kaggle API
        import kaggle
        
        print("\nUsing Kaggle API to download dataset...")
        kaggle.api.dataset_download_files(
            'abdallahalidev/plantvillage-dataset',
            path='data/',
            unzip=True
        )
        
        # The dataset might be in a subfolder, let's reorganize
        if os.path.exists('data/PlantVillage'):
            print("\nDataset downloaded successfully!")
        else:
            # Look for the dataset in downloaded folders
            for root, dirs, files in os.walk('data'):
                if 'color' in dirs or 'grayscale' in dirs:
                    print(f"Found dataset at {root}")
                    # Move to correct location
                    if 'color' in dirs:
                        source = os.path.join(root, 'color')
                        if os.path.exists(source):
                            shutil.move(source, dataset_dir)
                    break
        
    except ImportError:
        print("\nKaggle API not found. Please install it:")
        print("pip install kaggle")
        print("\nAlternatively, you can manually download the dataset:")
        print("1. Go to: https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset")
        print("2. Download the dataset")
        print("3. Extract it to: data/PlantVillage/")
        return False
    
    except Exception as e:
        print(f"\nError downloading dataset: {e}")
        print("\nPlease manually download the dataset:")
        print("1. Go to: https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset")
        print("2. Download the dataset")
        print("3. Extract it to: data/PlantVillage/")
        return False
    
    # Verify dataset
    if os.path.exists(dataset_dir):
        num_classes = len(os.listdir(dataset_dir))
        total_images = sum([len(files) for r, d, files in os.walk(dataset_dir)])
        
        print("\n" + "=" * 80)
        print("Dataset Setup Complete!")
        print("=" * 80)
        print(f"Location: {dataset_dir}")
        print(f"Number of classes: {num_classes}")
        print(f"Total images: {total_images}")
        print("\nYou can now run train_model.py to train the model!")
        return True
    else:
        print("\nDataset setup failed. Please download manually.")
        return False


def setup_kaggle_api():
    """
    Helper function to set up Kaggle API
    """
    print("\n" + "=" * 80)
    print("Kaggle API Setup Instructions")
    print("=" * 80)
    print("\nTo use the Kaggle API, follow these steps:")
    print("\n1. Create a Kaggle account at https://www.kaggle.com")
    print("2. Go to your account settings: https://www.kaggle.com/account")
    print("3. Scroll down to 'API' section and click 'Create New API Token'")
    print("4. This will download a 'kaggle.json' file")
    print("5. Place this file in:")
    print("   - Linux/Mac: ~/.kaggle/kaggle.json")
    print("   - Windows: C:\\Users\\<YourUsername>\\.kaggle\\kaggle.json")
    print("6. Run this script again")
    print("\nAlternatively, install kaggle package:")
    print("pip install kaggle")


if __name__ == "__main__":
    try:
        download_dataset()
    except Exception as e:
        print(f"\nError: {e}")
        setup_kaggle_api()

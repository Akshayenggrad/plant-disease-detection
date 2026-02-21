"""
Installation and Setup Verification Script
Run this to check if everything is set up correctly
"""

import sys
import os

def check_python_version():
    """Check Python version"""
    print("Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor}.{version.micro} - Need Python 3.8+")
        return False

def check_dependencies():
    """Check if required packages are installed"""
    print("\nChecking dependencies...")
    required_packages = [
        'flask',
        'tensorflow',
        'keras',
        'numpy',
        'PIL',
        'cv2',
        'matplotlib',
        'sklearn',
        'pandas'
    ]
    
    missing = []
    for package in required_packages:
        try:
            if package == 'PIL':
                __import__('PIL')
            elif package == 'cv2':
                __import__('cv2')
            else:
                __import__(package)
            print(f"✓ {package} - Installed")
        except ImportError:
            print(f"✗ {package} - Missing")
            missing.append(package)
    
    return len(missing) == 0, missing

def check_directory_structure():
    """Check if required directories exist"""
    print("\nChecking directory structure...")
    required_dirs = [
        'models',
        'templates',
        'static',
        'static/uploads',
        'static/css',
        'static/js'
    ]
    
    missing_dirs = []
    for dir_path in required_dirs:
        if os.path.exists(dir_path):
            print(f"✓ {dir_path}/ - Exists")
        else:
            print(f"✗ {dir_path}/ - Missing")
            missing_dirs.append(dir_path)
    
    return len(missing_dirs) == 0, missing_dirs

def check_files():
    """Check if required files exist"""
    print("\nChecking required files...")
    required_files = [
        'app.py',
        'train_model.py',
        'predict.py',
        'requirements.txt',
        'templates/index.html',
        'README.md'
    ]
    
    missing_files = []
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✓ {file_path} - Exists")
        else:
            print(f"✗ {file_path} - Missing")
            missing_files.append(file_path)
    
    return len(missing_files) == 0, missing_files

def check_dataset():
    """Check if dataset is downloaded"""
    print("\nChecking dataset...")
    if os.path.exists('PlantVillage') and os.path.isdir('PlantVillage'):
        subdirs = [d for d in os.listdir('PlantVillage') if os.path.isdir(os.path.join('PlantVillage', d))]
        if len(subdirs) > 0:
            print(f"✓ PlantVillage dataset found ({len(subdirs)} classes)")
            return True
        else:
            print("✗ PlantVillage directory exists but is empty")
            return False
    else:
        print("✗ PlantVillage dataset not found")
        print("  Please download from: https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset")
        return False

def check_model():
    """Check if trained model exists"""
    print("\nChecking trained model...")
    model_path = 'models/plant_disease_model.h5'
    if os.path.exists(model_path):
        print(f"✓ Model found at {model_path}")
        return True
    else:
        print(f"✗ Model not found at {model_path}")
        print("  Train the model using: python train_model.py")
        return False

def main():
    """Run all checks"""
    print("="*60)
    print("Plant Disease Detection - Setup Verification")
    print("="*60)
    
    results = {
        'Python Version': check_python_version(),
        'Dependencies': check_dependencies()[0],
        'Directory Structure': check_directory_structure()[0],
        'Required Files': check_files()[0],
        'Dataset': check_dataset(),
        'Trained Model': check_model()
    }
    
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    
    for check, status in results.items():
        status_icon = "✓" if status else "✗"
        print(f"{status_icon} {check}: {'PASS' if status else 'FAIL'}")
    
    print("\n" + "="*60)
    
    if all(results.values()):
        print("✓ All checks passed! System is ready.")
        print("\nNext steps:")
        print("1. If model is not trained: python train_model.py")
        print("2. Start web app: python app.py")
        print("3. Or use CLI: python predict.py <image_path>")
    else:
        print("✗ Some checks failed. Please fix the issues above.")
        
        # Provide specific guidance
        if not results['Dependencies']:
            print("\nInstall dependencies:")
            print("  pip install -r requirements.txt")
        
        if not results['Dataset']:
            print("\nDownload dataset:")
            print("  https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset")
        
        if not results['Trained Model']:
            print("\nTrain model:")
            print("  python train_model.py")
    
    print("="*60)

if __name__ == "__main__":
    main()

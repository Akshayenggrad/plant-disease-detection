# 🚀 Quick Start Guide

Get your Plant Disease Detection system running in 5 minutes!

## Step 1: Install Dependencies (2 minutes)

```bash
pip install -r requirements.txt
```

## Step 2: Download Dataset (3-10 minutes)

### Option A: Automatic Download (Recommended)
```bash
# Install Kaggle
pip install kaggle

# Set up Kaggle API Token
# 1. Go to https://www.kaggle.com/account
# 2. Click "Create New API Token"
# 3. Place kaggle.json in ~/.kaggle/ (Linux/Mac) or C:\Users\<You>\.kaggle\ (Windows)

# Download dataset
python download_dataset.py
```

### Option B: Manual Download
1. Visit https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset
2. Download and extract to `data/PlantVillage/`

## Step 3: Train Model (30-60 minutes with GPU, 3-6 hours with CPU)

```bash
python train_model.py
```

This will:
- Load and augment 54,000+ plant images
- Train using transfer learning (MobileNetV2)
- Fine-tune for optimal accuracy
- Save model to `models/fine_tuned_model.h5`

**Tip**: You can skip this step and use a pre-trained model if provided.

## Step 4: Run the Web Application (1 minute)

```bash
python app.py
```

Open your browser to: **http://localhost:5000**

## Step 5: Test It Out!

1. Upload a plant leaf image
2. Click "Analyze Disease"
3. Get instant diagnosis with confidence scores!

---

## Alternative Usage Methods

### Command Line Prediction
```bash
# Single image
python predict.py --image test_image.jpg

# Batch processing
python predict.py --batch test_images/ --output results.json
```

### Python API
```python
from tensorflow import keras
import numpy as np
from PIL import Image
import json

# Load model
model = keras.models.load_model('models/fine_tuned_model.h5')
with open('models/class_names.json') as f:
    classes = json.load(f)

# Predict
img = Image.open('leaf.jpg').resize((224, 224))
img_array = np.expand_dims(np.array(img) / 255.0, 0)
pred = model.predict(img_array)
disease = classes[np.argmax(pred)]
print(f"Disease: {disease}")
```

---

## Troubleshooting

**"Out of memory" error?**
- Reduce batch_size in train_model.py (line 191): `BATCH_SIZE = 16`

**Model not loading?**
- Make sure you trained it first: `python train_model.py`
- Check `models/fine_tuned_model.h5` exists

**Dataset not downloading?**
- Use manual download option (see Step 2, Option B)

**Slow training?**
- This is normal on CPU. Consider using Google Colab with free GPU:
  1. Upload files to Google Drive
  2. Open in Colab
  3. Enable GPU: Runtime → Change runtime type → GPU

---

## Quick Test (No Training Required)

Want to test without training? Download a pre-trained model:

```bash
# If someone provides a pre-trained model, place it in:
# models/fine_tuned_model.h5
# models/class_names.json

# Then run:
python app.py
```

---

## Docker Deployment

```bash
# Build
docker build -t plant-disease-detector .

# Run
docker run -p 5000:5000 plant-disease-detector

# Access at http://localhost:5000
```

---

## What's Next?

- 📱 Test different plant images
- 🔧 Adjust model parameters for better accuracy
- 🌐 Deploy to cloud (Heroku, AWS, Google Cloud)
- 📊 Add more disease classes
- 🚀 Build a mobile app

Happy disease detection! 🌿

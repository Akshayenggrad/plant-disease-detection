# 🚀 Quick Start Guide

## Complete Setup in 5 Steps

### Step 1: Install Dependencies (2 minutes)
```bash
# Create virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

### Step 2: Download Dataset (5-10 minutes)
Visit: https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset

1. Download the dataset
2. Extract to folder named `PlantVillage`
3. Place in project root directory

Your structure should look like:
```
plant_disease_detection/
├── PlantVillage/
│   ├── Tomato___Bacterial_spot/
│   ├── Tomato___Early_blight/
│   └── ...
├── app.py
└── ...
```

### Step 3: Verify Setup (30 seconds)
```bash
python verify_setup.py
```

This will check:
- Python version
- Dependencies
- Directory structure
- Dataset presence

### Step 4: Train Model (30-60 minutes with GPU, 3-6 hours with CPU)
```bash
python train_model.py
```

What happens:
- Loads PlantVillage dataset (~50,000 images)
- Creates MobileNetV2 model
- Trains for 30 epochs (initial training)
- Fine-tunes for 20 epochs
- Saves best model to `models/plant_disease_model.h5`

**Training Tips:**
- GPU highly recommended for speed
- Monitor training progress in console
- Final accuracy typically 96-98%

### Step 5: Run Application (30 seconds)
```bash
python app.py
```

Then open: http://localhost:5000

## Usage Examples

### Web Interface
1. Upload plant image
2. Click "Analyze Plant"
3. View results with treatment recommendations

### Command Line
```bash
# Single image
python predict.py test_images/plant.jpg

# Batch processing
python predict.py test_images/

# Save to JSON
python predict.py plant.jpg --save-json
```

## Expected Results

### Training Output
```
Epoch 30/30
loss: 0.0234 - accuracy: 0.9823 - val_loss: 0.0456 - val_accuracy: 0.9734
```

### Prediction Output
```
1. Tomato - Early Blight
   Confidence: 95.67%
   ████████████████████████████████████████████████

2. Tomato - Septoria Leaf Spot
   Confidence: 3.21%
   ██

3. Tomato - Late Blight
   Confidence: 1.12%
   █
```

## Troubleshooting

### "Model not found"
→ Train the model first: `python train_model.py`

### "Out of memory"
→ Reduce batch size in `train_model.py` (line 120):
```python
batch_size = 16  # Change from 32 to 16 or 8
```

### "Dataset not found"
→ Download and extract PlantVillage dataset to project root

### Slow training
→ Use GPU or reduce image size/batch size

## What's Next?

After successful setup:

1. **Test with your images**: Upload real plant photos
2. **Improve model**: Adjust hyperparameters, add more data
3. **Deploy**: Use Docker or cloud platforms
4. **Customize**: Add more diseases, languages, features

## Need Help?

- Check `README.md` for detailed documentation
- Run `python verify_setup.py` to diagnose issues
- Review training logs in console output

## Performance Benchmarks

| Component | Time | Accuracy |
|-----------|------|----------|
| Training (GPU) | 30-60 min | 96-98% |
| Training (CPU) | 3-6 hours | 96-98% |
| Inference | <100ms | - |
| Web Response | <2 seconds | - |

Happy Disease Detection! 🌿

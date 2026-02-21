# 🌿 Plant Disease Detection System

A comprehensive deep learning-based system for detecting plant diseases from images. Uses transfer learning with MobileNetV2 for efficient and accurate disease classification.

## 📋 Features

- **38 Disease Classes**: Detects diseases across multiple plant species (Tomato, Potato, Corn, Grape, etc.)
- **High Accuracy**: Uses transfer learning with MobileNetV2 architecture
- **Web Interface**: User-friendly Flask web application
- **Real-time Prediction**: Instant disease detection with confidence scores
- **Treatment Recommendations**: Provides treatment and prevention advice
- **Batch Processing**: Support for analyzing multiple images
- **Easy Deployment**: Ready for production deployment

## 🎯 Supported Plants & Diseases

### Tomato
- Bacterial Spot
- Early Blight
- Late Blight
- Leaf Mold
- Septoria Leaf Spot
- Spider Mites
- Target Spot
- Yellow Leaf Curl Virus
- Mosaic Virus
- Healthy

### Potato
- Early Blight
- Late Blight
- Healthy

### Other Plants
- Corn, Grape, Apple, Pepper, Cherry, Strawberry, and more...

## 📊 Dataset

**PlantVillage Dataset**
- **Size**: ~50,000+ high-quality images
- **Classes**: 38 disease categories
- **Source**: [Kaggle PlantVillage Dataset](https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset)

### Download Instructions

#### Option 1: Manual Download
1. Visit: https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset
2. Download the dataset
3. Extract to a folder named `PlantVillage` in the project root

#### Option 2: Kaggle API
```bash
# Install Kaggle API
pip install kaggle

# Configure API credentials (https://www.kaggle.com/docs/api)
kaggle datasets download -d abdallahalidev/plantvillage-dataset

# Extract the dataset
unzip plantvillage-dataset.zip
```

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager
- 8GB RAM minimum (16GB recommended)
- GPU (optional, but recommended for training)

### Step 1: Clone/Download the Project
```bash
cd plant_disease_detection
```

### Step 2: Create Virtual Environment (Recommended)
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Download Dataset
Follow the dataset download instructions above and place the `PlantVillage` folder in the project root.

## 🎓 Training the Model

### Quick Start Training
```bash
python train_model.py
```

This will:
1. Load and preprocess the PlantVillage dataset
2. Create a MobileNetV2-based model
3. Train in two phases:
   - Phase 1: Initial training with frozen base model (30 epochs)
   - Phase 2: Fine-tuning with unfrozen layers (20 epochs)
4. Save the best model to `models/plant_disease_model.h5`
5. Save training history plots

### Training Configuration

You can modify training parameters in `train_model.py`:
- `img_size`: Input image size (default: 224x224)
- `batch_size`: Batch size for training (default: 32)
- `epochs`: Number of training epochs

### Expected Training Time
- **CPU**: 3-6 hours
- **GPU**: 30-60 minutes

### Training Output
```
models/
├── plant_disease_model.h5      # Best trained model
├── best_model.h5                # Checkpoint during initial training
├── fine_tuned_model.h5          # Checkpoint during fine-tuning
├── class_names.json             # Disease class names
└── training_history.png         # Training metrics plot
```

## 🌐 Running the Web Application

### Start the Flask Server
```bash
python app.py
```

### Access the Application
Open your browser and navigate to:
```
http://localhost:5000
```

### Using the Web Interface
1. **Upload Image**: Click the upload box or drag & drop a plant image
2. **Analyze**: Click "Analyze Plant" button
3. **View Results**: See top 3 predictions with:
   - Disease name
   - Confidence score
   - Description
   - Treatment recommendations
   - Prevention tips

## 💻 Command-Line Prediction

### Single Image Prediction
```bash
python predict.py path/to/plant_image.jpg
```

### Batch Prediction
```bash
python predict.py path/to/image_folder/
```

### Advanced Options
```bash
# Specify custom model
python predict.py image.jpg --model models/custom_model.h5

# Show top 5 predictions
python predict.py image.jpg --top-k 5

# Save results to JSON
python predict.py image.jpg --save-json
```

## 📁 Project Structure

```
plant_disease_detection/
├── app.py                      # Flask web application
├── train_model.py              # Model training script
├── predict.py                  # Command-line inference
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── models/                     # Saved models directory
│   ├── plant_disease_model.h5
│   ├── class_names.json
│   └── training_history.png
├── templates/                  # HTML templates
│   └── index.html
├── static/                     # Static files
│   ├── css/
│   ├── js/
│   └── uploads/               # Uploaded images
└── PlantVillage/              # Dataset (download separately)
    ├── Tomato___Bacterial_spot/
    ├── Tomato___Early_blight/
    └── ...
```

## 🔧 API Endpoints

### Web Application Endpoints

#### `GET /`
Main application page

#### `POST /predict`
Upload and analyze plant image
```bash
curl -X POST -F "file=@plant.jpg" http://localhost:5000/predict
```

Response:
```json
{
  "success": true,
  "image_url": "/static/uploads/plant.jpg",
  "predictions": [
    {
      "disease": "Tomato - Early Blight",
      "confidence": "95.67%",
      "description": "...",
      "treatment": "...",
      "prevention": "..."
    }
  ]
}
```

#### `GET /health`
Health check endpoint
```bash
curl http://localhost:5000/health
```

#### `GET /classes`
Get all available disease classes
```bash
curl http://localhost:5000/classes
```

## 🎯 Model Architecture

### Base Model
- **Architecture**: MobileNetV2 (pre-trained on ImageNet)
- **Input Size**: 224x224x3
- **Transfer Learning**: Fine-tuned for plant disease classification

### Custom Layers
```
GlobalAveragePooling2D
Dropout (0.3)
Dense (512, ReLU)
BatchNormalization
Dropout (0.4)
Dense (256, ReLU)
Dropout (0.3)
Dense (38, Softmax)
```

### Performance Metrics
- **Accuracy**: ~96-98% on validation set
- **Top-3 Accuracy**: ~99%
- **Inference Time**: <100ms per image

## 🚀 Deployment

### Local Deployment
```bash
python app.py
```

### Production Deployment

#### Using Gunicorn (Linux/Mac)
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

#### Using Waitress (Windows)
```bash
pip install waitress
waitress-serve --listen=0.0.0.0:5000 app:app
```

### Docker Deployment
```dockerfile
# Dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5000
CMD ["python", "app.py"]
```

Build and run:
```bash
docker build -t plant-disease-detection .
docker run -p 5000:5000 plant-disease-detection
```

### Cloud Deployment

#### Heroku
```bash
# Add Procfile
echo "web: gunicorn app:app" > Procfile

# Deploy
heroku create plant-disease-app
git push heroku main
```

#### AWS/GCP/Azure
Upload the project and configure web server to run Flask application.

## 📈 Performance Optimization

### Training Optimization
- Use GPU for faster training
- Increase batch size if memory permits
- Use mixed precision training for speed boost

### Inference Optimization
- Use TensorFlow Lite for mobile deployment
- Implement model caching
- Use batch prediction for multiple images

## 🔍 Troubleshooting

### Common Issues

**1. Out of Memory Error**
```python
# Reduce batch size in train_model.py
batch_size = 16  # or lower
```

**2. Model Not Found**
```bash
# Make sure you trained the model first
python train_model.py
```

**3. Low Accuracy**
- Ensure dataset is properly extracted
- Check data augmentation parameters
- Increase training epochs
- Try different learning rates

**4. Slow Predictions**
- Use GPU if available
- Reduce image size
- Enable TensorFlow optimizations

## 📊 Evaluation

### Evaluate Model Performance
```python
from tensorflow import keras

model = keras.models.load_model('models/plant_disease_model.h5')
# Load test data and evaluate
results = model.evaluate(test_data)
print(f"Test Accuracy: {results[1]:.4f}")
```

## 🤝 Contributing

Contributions are welcome! Here's how:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📝 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- **PlantVillage Dataset**: For providing high-quality plant disease images
- **TensorFlow/Keras**: For the deep learning framework
- **MobileNetV2**: For the efficient architecture
- **Flask**: For the web framework

## 📧 Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Contact: your-email@example.com

## 🔮 Future Enhancements

- [ ] Mobile app (iOS/Android)
- [ ] Support for more plant species
- [ ] Severity assessment
- [ ] Multi-language support
- [ ] Integration with agricultural databases
- [ ] Real-time video analysis
- [ ] Offline mode with TensorFlow Lite

## 📚 References

1. PlantVillage Dataset: https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset
2. MobileNetV2 Paper: https://arxiv.org/abs/1801.04381
3. Transfer Learning Guide: https://www.tensorflow.org/tutorials/images/transfer_learning

---

**Version**: 1.0.0  
**Last Updated**: 2024  
**Status**: Production Ready ✅

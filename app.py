"""
Flask Web Application for Plant Disease Detection
Real-time disease classification with confidence scores
"""

from flask import Flask, render_template, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
import os
import json
import numpy as np
from PIL import Image
import tensorflow as tf
from tensorflow import keras
import cv2

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}

# Global variables
model = None
class_names = None
IMG_SIZE = 224


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']


def load_model_and_classes():
    """Load the trained model and class names"""
    global model, class_names
    
    model_path = 'models/plant_disease_model.h5'
    class_names_path = 'models/class_names.json'
    
    if not os.path.exists(model_path):
        print(f"Error: Model not found at {model_path}")
        print("Please train the model first using train_model.py")
        return False
    
    try:
        model = keras.models.load_model(model_path)
        print("Model loaded successfully!")
        
        with open(class_names_path, 'r') as f:
            class_names = json.load(f)
        print(f"Loaded {len(class_names)} disease classes")
        
        return True
    except Exception as e:
        print(f"Error loading model: {e}")
        return False


def preprocess_image(image_path):
    """Preprocess image for model prediction"""
    # Load image
    img = Image.open(image_path).convert('RGB')
    
    # Resize to model input size
    img = img.resize((IMG_SIZE, IMG_SIZE))
    
    # Convert to numpy array
    img_array = np.array(img)
    
    # Expand dimensions to match model input
    img_array = np.expand_dims(img_array, axis=0)
    
    return img_array


def get_disease_info(disease_name):
    """Get information and recommendations for detected disease"""
    disease_info = {
        # Tomato diseases
        'Tomato___Bacterial_spot': {
            'description': 'Bacterial spot causes dark spots on leaves and fruit.',
            'treatment': 'Use copper-based bactericides, remove infected plants, practice crop rotation.',
            'prevention': 'Use disease-free seeds, avoid overhead irrigation, maintain proper spacing.'
        },
        'Tomato___Early_blight': {
            'description': 'Fungal disease causing concentric rings on older leaves.',
            'treatment': 'Apply fungicides containing chlorothalonil or copper, remove infected leaves.',
            'prevention': 'Mulch plants, water at base, ensure good air circulation.'
        },
        'Tomato___Late_blight': {
            'description': 'Serious fungal disease causing rapid plant death.',
            'treatment': 'Use fungicides immediately, remove and destroy infected plants.',
            'prevention': 'Plant resistant varieties, avoid wet foliage, monitor weather conditions.'
        },
        'Tomato___Leaf_Mold': {
            'description': 'Fungal disease causing pale spots on upper leaf surface.',
            'treatment': 'Improve air circulation, reduce humidity, apply appropriate fungicides.',
            'prevention': 'Use resistant varieties, avoid overhead watering, prune lower leaves.'
        },
        'Tomato___Septoria_leaf_spot': {
            'description': 'Fungal disease with small circular spots with dark borders.',
            'treatment': 'Apply fungicides, remove infected leaves, improve air circulation.',
            'prevention': 'Mulch to prevent soil splash, stake plants, rotate crops.'
        },
        'Tomato___Spider_mites Two-spotted_spider_mite': {
            'description': 'Tiny pests causing yellow stippling on leaves.',
            'treatment': 'Use miticides or insecticidal soap, spray with water, introduce predatory mites.',
            'prevention': 'Maintain proper humidity, avoid water stress, monitor regularly.'
        },
        'Tomato___Target_Spot': {
            'description': 'Fungal disease with concentric ring patterns.',
            'treatment': 'Apply appropriate fungicides, remove infected leaves.',
            'prevention': 'Good sanitation, proper spacing, crop rotation.'
        },
        'Tomato___Yellow_Leaf_Curl_Virus': {
            'description': 'Viral disease causing upward curling of leaves.',
            'treatment': 'Remove infected plants, control whitefly vectors.',
            'prevention': 'Use resistant varieties, control whiteflies, use reflective mulches.'
        },
        'Tomato___mosaic_virus': {
            'description': 'Viral disease causing mottled leaf patterns.',
            'treatment': 'Remove infected plants, sanitize tools, control aphid vectors.',
            'prevention': 'Use virus-free seeds, wash hands before handling plants.'
        },
        'Tomato___healthy': {
            'description': 'Plant appears healthy with no visible disease symptoms.',
            'treatment': 'No treatment needed. Continue regular care.',
            'prevention': 'Maintain good practices: proper watering, nutrition, and monitoring.'
        },
        
        # Potato diseases
        'Potato___Early_blight': {
            'description': 'Fungal disease with dark concentric rings on leaves.',
            'treatment': 'Apply fungicides, remove infected foliage.',
            'prevention': 'Crop rotation, resistant varieties, proper nutrition.'
        },
        'Potato___Late_blight': {
            'description': 'Devastating fungal disease causing rapid plant collapse.',
            'treatment': 'Apply fungicides immediately, destroy infected plants.',
            'prevention': 'Plant certified seed, monitor weather, use resistant varieties.'
        },
        'Potato___healthy': {
            'description': 'Healthy potato plant with no disease symptoms.',
            'treatment': 'Continue normal care practices.',
            'prevention': 'Maintain soil health, proper watering, regular monitoring.'
        },
        
        # Default for other diseases
        'default': {
            'description': 'Disease detected in plant.',
            'treatment': 'Consult with agricultural extension service for specific treatment.',
            'prevention': 'Practice good sanitation, crop rotation, and monitor plants regularly.'
        }
    }
    
    return disease_info.get(disease_name, disease_info['default'])


@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():
    """Handle image upload and prediction"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Please upload an image file.'}), 400
    
    try:
        # Save uploaded file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Preprocess image
        img_array = preprocess_image(filepath)
        
        # Make prediction
        predictions = model.predict(img_array, verbose=0)
        
        # Get top 3 predictions
        top_3_idx = np.argsort(predictions[0])[-3:][::-1]
        
        results = []
        for idx in top_3_idx:
            disease_name = class_names[idx]
            confidence = float(predictions[0][idx] * 100)
            
            # Get disease information
            disease_info = get_disease_info(disease_name)
            
            results.append({
                'disease': disease_name.replace('___', ' - ').replace('_', ' '),
                'confidence': f"{confidence:.2f}%",
                'confidence_value': confidence,
                'description': disease_info['description'],
                'treatment': disease_info['treatment'],
                'prevention': disease_info['prevention']
            })
        
        return jsonify({
            'success': True,
            'image_url': f'/static/uploads/{filename}',
            'predictions': results
        })
    
    except Exception as e:
        return jsonify({'error': f'Prediction failed: {str(e)}'}), 500


@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None,
        'classes': len(class_names) if class_names else 0
    })


@app.route('/classes')
def get_classes():
    """Return all available disease classes"""
    if class_names is None:
        return jsonify({'error': 'Model not loaded'}), 500
    
    formatted_classes = [name.replace('___', ' - ').replace('_', ' ') for name in class_names]
    return jsonify({'classes': formatted_classes})


if __name__ == '__main__':
    # Create upload folder if it doesn't exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Load model
    print("Loading model...")
    if not load_model_and_classes():
        print("\n" + "="*60)
        print("ERROR: Could not load model!")
        print("Please train the model first:")
        print("  python train_model.py")
        print("="*60 + "\n")
        exit(1)
    
    # Run app
    print("\n" + "="*60)
    print("Starting Plant Disease Detection Web App")
    print("Open your browser to: http://localhost:5000")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)

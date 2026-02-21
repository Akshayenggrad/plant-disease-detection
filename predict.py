"""
Standalone Inference Script for Plant Disease Detection
Can be used without the web interface
"""

import os
import sys
import json
import numpy as np
from PIL import Image
import tensorflow as tf
from tensorflow import keras
import argparse


class PlantDiseasePredictor:
    def __init__(self, model_path='models/plant_disease_model.h5'):
        """Initialize the predictor with trained model"""
        self.model = None
        self.class_names = None
        self.img_size = 224
        self.load_model(model_path)
    
    def load_model(self, model_path):
        """Load the trained model and class names"""
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model not found at {model_path}")
        
        print(f"Loading model from {model_path}...")
        self.model = keras.models.load_model(model_path)
        print("Model loaded successfully!")
        
        # Load class names
        class_names_path = 'models/class_names.json'
        with open(class_names_path, 'r') as f:
            self.class_names = json.load(f)
        print(f"Loaded {len(self.class_names)} classes")
    
    def preprocess_image(self, image_path):
        """Preprocess image for prediction"""
        # Load and resize image
        img = Image.open(image_path).convert('RGB')
        img = img.resize((self.img_size, self.img_size))
        
        # Convert to array and normalize
        img_array = np.array(img)
        img_array = np.expand_dims(img_array, axis=0)
        
        return img_array
    
    def predict(self, image_path, top_k=3):
        """
        Predict disease from image
        
        Args:
            image_path: Path to plant image
            top_k: Number of top predictions to return
            
        Returns:
            List of dictionaries with predictions
        """
        # Preprocess image
        img_array = self.preprocess_image(image_path)
        
        # Make prediction
        predictions = self.model.predict(img_array, verbose=0)
        
        # Get top k predictions
        top_k_idx = np.argsort(predictions[0])[-top_k:][::-1]
        
        results = []
        for idx in top_k_idx:
            disease_name = self.class_names[idx]
            confidence = float(predictions[0][idx] * 100)
            
            results.append({
                'disease': disease_name,
                'confidence': confidence,
                'formatted_name': disease_name.replace('___', ' - ').replace('_', ' ')
            })
        
        return results
    
    def predict_batch(self, image_paths, top_k=3):
        """Predict for multiple images"""
        all_results = []
        
        for img_path in image_paths:
            print(f"\nProcessing: {img_path}")
            try:
                results = self.predict(img_path, top_k)
                all_results.append({
                    'image': img_path,
                    'predictions': results
                })
            except Exception as e:
                print(f"Error processing {img_path}: {e}")
                all_results.append({
                    'image': img_path,
                    'error': str(e)
                })
        
        return all_results
    
    def print_results(self, results):
        """Print prediction results in a formatted way"""
        print("\n" + "="*70)
        print("PREDICTION RESULTS")
        print("="*70)
        
        for i, pred in enumerate(results, 1):
            print(f"\n{i}. {pred['formatted_name']}")
            print(f"   Confidence: {pred['confidence']:.2f}%")
            print(f"   " + "█" * int(pred['confidence'] / 2))


def main():
    parser = argparse.ArgumentParser(description='Plant Disease Detection - Inference')
    parser.add_argument('image_path', type=str, help='Path to plant image or directory')
    parser.add_argument('--model', type=str, default='models/plant_disease_model.h5',
                       help='Path to trained model')
    parser.add_argument('--top-k', type=int, default=3,
                       help='Number of top predictions to show')
    parser.add_argument('--save-json', action='store_true',
                       help='Save results to JSON file')
    
    args = parser.parse_args()
    
    # Initialize predictor
    try:
        predictor = PlantDiseasePredictor(args.model)
    except Exception as e:
        print(f"Error: {e}")
        print("\nPlease train the model first using: python train_model.py")
        return
    
    # Check if path is file or directory
    if os.path.isfile(args.image_path):
        # Single image prediction
        print(f"\nAnalyzing image: {args.image_path}")
        results = predictor.predict(args.image_path, args.top_k)
        predictor.print_results(results)
        
        if args.save_json:
            output_file = 'prediction_result.json'
            with open(output_file, 'w') as f:
                json.dump(results, f, indent=2)
            print(f"\nResults saved to: {output_file}")
    
    elif os.path.isdir(args.image_path):
        # Batch prediction
        image_files = [os.path.join(args.image_path, f) 
                      for f in os.listdir(args.image_path)
                      if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp'))]
        
        print(f"\nFound {len(image_files)} images")
        results = predictor.predict_batch(image_files, args.top_k)
        
        # Print summary
        for result in results:
            print("\n" + "="*70)
            print(f"Image: {result['image']}")
            
            if 'error' in result:
                print(f"Error: {result['error']}")
            else:
                predictor.print_results(result['predictions'])
        
        if args.save_json:
            output_file = 'batch_predictions.json'
            with open(output_file, 'w') as f:
                json.dump(results, f, indent=2)
            print(f"\nAll results saved to: {output_file}")
    
    else:
        print(f"Error: {args.image_path} is not a valid file or directory")


if __name__ == "__main__":
    main()

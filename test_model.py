"""
Model Testing and Evaluation Script
Tests the trained model on sample images and generates evaluation metrics
"""

import os
import json
import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import classification_report, confusion_matrix
import seaborn as sns
from tensorflow import keras
from tensorflow.keras.preprocessing.image import ImageDataGenerator


class ModelTester:
    def __init__(self, model_path='models/plant_disease_model.h5'):
        """Initialize tester with trained model"""
        self.model = None
        self.class_names = None
        self.img_size = 224
        
        # Load model
        print(f"Loading model from {model_path}...")
        self.model = keras.models.load_model(model_path)
        
        # Load class names
        with open('models/class_names.json', 'r') as f:
            self.class_names = json.load(f)
        
        print(f"Model loaded successfully with {len(self.class_names)} classes")
    
    def evaluate_on_test_set(self, test_dir):
        """Evaluate model on test set"""
        print("\nPreparing test data...")
        
        test_datagen = ImageDataGenerator()
        test_generator = test_datagen.flow_from_directory(
            test_dir,
            target_size=(self.img_size, self.img_size),
            batch_size=32,
            class_mode='categorical',
            shuffle=False
        )
        
        print("\nEvaluating model...")
        results = self.model.evaluate(test_generator, verbose=1)
        
        print(f"\nTest Loss: {results[0]:.4f}")
        print(f"Test Accuracy: {results[1]:.4f}")
        
        # Get predictions
        print("\nGenerating predictions...")
        predictions = self.model.predict(test_generator, verbose=1)
        predicted_classes = np.argmax(predictions, axis=1)
        
        # Get true labels
        true_classes = test_generator.classes
        
        # Classification report
        print("\n" + "="*60)
        print("Classification Report")
        print("="*60)
        print(classification_report(
            true_classes,
            predicted_classes,
            target_names=self.class_names,
            digits=4
        ))
        
        return predictions, true_classes, predicted_classes
    
    def plot_confusion_matrix(self, true_classes, predicted_classes, save_path='models/confusion_matrix.png'):
        """Plot confusion matrix"""
        print("\nGenerating confusion matrix...")
        
        cm = confusion_matrix(true_classes, predicted_classes)
        
        plt.figure(figsize=(20, 16))
        sns.heatmap(
            cm,
            annot=True,
            fmt='d',
            cmap='Blues',
            xticklabels=self.class_names,
            yticklabels=self.class_names
        )
        plt.title('Confusion Matrix', fontsize=16, pad=20)
        plt.ylabel('True Label', fontsize=12)
        plt.xlabel('Predicted Label', fontsize=12)
        plt.xticks(rotation=45, ha='right')
        plt.yticks(rotation=0)
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Confusion matrix saved to {save_path}")
        plt.close()
    
    def analyze_per_class_accuracy(self, true_classes, predicted_classes):
        """Analyze accuracy for each class"""
        print("\n" + "="*60)
        print("Per-Class Accuracy Analysis")
        print("="*60)
        
        class_accuracies = []
        
        for i, class_name in enumerate(self.class_names):
            # Get indices for this class
            class_indices = np.where(true_classes == i)[0]
            
            if len(class_indices) > 0:
                # Calculate accuracy for this class
                correct = np.sum(predicted_classes[class_indices] == i)
                accuracy = correct / len(class_indices) * 100
                class_accuracies.append({
                    'class': class_name,
                    'accuracy': accuracy,
                    'correct': correct,
                    'total': len(class_indices)
                })
        
        # Sort by accuracy
        class_accuracies.sort(key=lambda x: x['accuracy'])
        
        print("\nLowest Performing Classes:")
        print("-" * 60)
        for item in class_accuracies[:5]:
            print(f"{item['class']:<40} {item['accuracy']:>6.2f}% ({item['correct']}/{item['total']})")
        
        print("\nHighest Performing Classes:")
        print("-" * 60)
        for item in class_accuracies[-5:]:
            print(f"{item['class']:<40} {item['accuracy']:>6.2f}% ({item['correct']}/{item['total']})")
        
        # Save to JSON
        with open('models/class_accuracies.json', 'w') as f:
            json.dump(class_accuracies, f, indent=2)
        print("\nClass accuracies saved to models/class_accuracies.json")
    
    def plot_top_k_accuracy(self, predictions, true_classes, max_k=5):
        """Plot top-k accuracy"""
        top_k_accuracies = []
        
        for k in range(1, max_k + 1):
            # Get top k predictions
            top_k_preds = np.argsort(predictions, axis=1)[:, -k:]
            
            # Check if true class is in top k
            correct = 0
            for i, true_class in enumerate(true_classes):
                if true_class in top_k_preds[i]:
                    correct += 1
            
            accuracy = correct / len(true_classes) * 100
            top_k_accuracies.append(accuracy)
            print(f"Top-{k} Accuracy: {accuracy:.2f}%")
        
        # Plot
        plt.figure(figsize=(10, 6))
        plt.plot(range(1, max_k + 1), top_k_accuracies, marker='o', linewidth=2, markersize=8)
        plt.xlabel('K (Top-K Predictions)', fontsize=12)
        plt.ylabel('Accuracy (%)', fontsize=12)
        plt.title('Top-K Accuracy', fontsize=14, pad=20)
        plt.grid(True, alpha=0.3)
        plt.xticks(range(1, max_k + 1))
        plt.ylim([90, 101])
        
        # Add value labels
        for i, acc in enumerate(top_k_accuracies):
            plt.text(i + 1, acc + 0.5, f'{acc:.1f}%', ha='center', va='bottom')
        
        plt.tight_layout()
        plt.savefig('models/top_k_accuracy.png', dpi=300, bbox_inches='tight')
        print("\nTop-K accuracy plot saved to models/top_k_accuracy.png")
        plt.close()


def main():
    """Main testing pipeline"""
    print("="*60)
    print("Model Testing and Evaluation")
    print("="*60)
    
    # Check if model exists
    if not os.path.exists('models/plant_disease_model.h5'):
        print("\nError: Model not found!")
        print("Please train the model first: python train_model.py")
        return
    
    # Check if test data exists
    test_dir = 'PlantVillage'  # Use validation split from dataset
    if not os.path.exists(test_dir):
        print("\nError: Dataset not found!")
        print("Please download the PlantVillage dataset first.")
        return
    
    # Initialize tester
    tester = ModelTester()
    
    # Evaluate on test set
    predictions, true_classes, predicted_classes = tester.evaluate_on_test_set(test_dir)
    
    # Plot confusion matrix
    tester.plot_confusion_matrix(true_classes, predicted_classes)
    
    # Analyze per-class accuracy
    tester.analyze_per_class_accuracy(true_classes, predicted_classes)
    
    # Plot top-k accuracy
    print("\n" + "="*60)
    print("Top-K Accuracy Analysis")
    print("="*60)
    tester.plot_top_k_accuracy(predictions, true_classes, max_k=5)
    
    print("\n" + "="*60)
    print("Testing completed successfully!")
    print("Results saved to models/ directory")
    print("="*60)


if __name__ == "__main__":
    main()

"""
Plant Disease Detection Model Training Script
Uses PlantVillage Dataset with Transfer Learning (MobileNetV2)
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau
import json

# Set random seeds for reproducibility
np.random.seed(42)
tf.random.set_seed(42)

class PlantDiseaseModel:
    def __init__(self, img_size=224, batch_size=32):
        self.img_size = img_size
        self.batch_size = batch_size
        self.model = None
        self.history = None
        self.class_names = None
        
    def create_model(self, num_classes):
        """Create transfer learning model using MobileNetV2"""
        # Load pre-trained MobileNetV2
        base_model = MobileNetV2(
            input_shape=(self.img_size, self.img_size, 3),
            include_top=False,
            weights='imagenet'
        )
        
        # Freeze base model layers
        base_model.trainable = False
        
        # Build model
        inputs = keras.Input(shape=(self.img_size, self.img_size, 3))
        
        # Preprocessing
        x = layers.Rescaling(1./127.5, offset=-1)(inputs)
        
        # Base model
        x = base_model(x, training=False)
        
        # Classification head
        x = layers.GlobalAveragePooling2D()(x)
        x = layers.Dropout(0.3)(x)
        x = layers.Dense(512, activation='relu')(x)
        x = layers.BatchNormalization()(x)
        x = layers.Dropout(0.4)(x)
        x = layers.Dense(256, activation='relu')(x)
        x = layers.Dropout(0.3)(x)
        outputs = layers.Dense(num_classes, activation='softmax')(x)
        
        model = keras.Model(inputs, outputs)
        
        # Compile model
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy', keras.metrics.TopKCategoricalAccuracy(k=3, name='top_3_accuracy')]
        )
        
        self.model = model
        return model
    
    def prepare_data_generators(self, data_dir):
        """Create data generators with augmentation"""
        # Training data augmentation
        train_datagen = ImageDataGenerator(
            rotation_range=40,
            width_shift_range=0.2,
            height_shift_range=0.2,
            shear_range=0.2,
            zoom_range=0.2,
            horizontal_flip=True,
            vertical_flip=True,
            fill_mode='nearest',
            validation_split=0.2
        )
        
        # Validation/Test data (no augmentation)
        test_datagen = ImageDataGenerator(validation_split=0.2)
        
        # Create generators
        train_generator = train_datagen.flow_from_directory(
            data_dir,
            target_size=(self.img_size, self.img_size),
            batch_size=self.batch_size,
            class_mode='categorical',
            subset='training',
            shuffle=True
        )
        
        validation_generator = test_datagen.flow_from_directory(
            data_dir,
            target_size=(self.img_size, self.img_size),
            batch_size=self.batch_size,
            class_mode='categorical',
            subset='validation',
            shuffle=False
        )
        
        self.class_names = list(train_generator.class_indices.keys())
        
        return train_generator, validation_generator
    
    def train(self, train_generator, validation_generator, epochs=50):
        """Train the model"""
        # Callbacks
        callbacks = [
            EarlyStopping(
                monitor='val_loss',
                patience=10,
                restore_best_weights=True,
                verbose=1
            ),
            ModelCheckpoint(
                'models/best_model.h5',
                monitor='val_accuracy',
                save_best_only=True,
                verbose=1
            ),
            ReduceLROnPlateau(
                monitor='val_loss',
                factor=0.5,
                patience=5,
                min_lr=1e-7,
                verbose=1
            )
        ]
        
        # Train model
        print("Starting training...")
        self.history = self.model.fit(
            train_generator,
            validation_data=validation_generator,
            epochs=epochs,
            callbacks=callbacks,
            verbose=1
        )
        
        return self.history
    
    def fine_tune(self, train_generator, validation_generator, epochs=20):
        """Fine-tune the model by unfreezing some layers"""
        # Unfreeze the base model
        base_model = self.model.layers[2]  # MobileNetV2 is the 3rd layer
        base_model.trainable = True
        
        # Freeze earlier layers, only train last 30 layers
        for layer in base_model.layers[:-30]:
            layer.trainable = False
        
        # Recompile with lower learning rate
        self.model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=1e-5),
            loss='categorical_crossentropy',
            metrics=['accuracy', keras.metrics.TopKCategoricalAccuracy(k=3, name='top_3_accuracy')]
        )
        
        print("\nFine-tuning model...")
        
        # Callbacks for fine-tuning
        callbacks = [
            EarlyStopping(
                monitor='val_loss',
                patience=7,
                restore_best_weights=True,
                verbose=1
            ),
            ModelCheckpoint(
                'models/fine_tuned_model.h5',
                monitor='val_accuracy',
                save_best_only=True,
                verbose=1
            )
        ]
        
        history_fine = self.model.fit(
            train_generator,
            validation_data=validation_generator,
            epochs=epochs,
            callbacks=callbacks,
            verbose=1
        )
        
        return history_fine
    
    def plot_training_history(self, save_path='models/training_history.png'):
        """Plot training metrics"""
        if self.history is None:
            print("No training history available")
            return
        
        fig, axes = plt.subplots(1, 2, figsize=(15, 5))
        
        # Plot accuracy
        axes[0].plot(self.history.history['accuracy'], label='Train Accuracy')
        axes[0].plot(self.history.history['val_accuracy'], label='Val Accuracy')
        axes[0].set_title('Model Accuracy')
        axes[0].set_xlabel('Epoch')
        axes[0].set_ylabel('Accuracy')
        axes[0].legend()
        axes[0].grid(True)
        
        # Plot loss
        axes[1].plot(self.history.history['loss'], label='Train Loss')
        axes[1].plot(self.history.history['val_loss'], label='Val Loss')
        axes[1].set_title('Model Loss')
        axes[1].set_xlabel('Epoch')
        axes[1].set_ylabel('Loss')
        axes[1].legend()
        axes[1].grid(True)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Training history plot saved to {save_path}")
        plt.close()
    
    def save_model(self, model_path='models/plant_disease_model.h5'):
        """Save the trained model"""
        self.model.save(model_path)
        print(f"Model saved to {model_path}")
        
        # Save class names
        with open('models/class_names.json', 'w') as f:
            json.dump(self.class_names, f)
        print("Class names saved to models/class_names.json")
    
    def evaluate(self, test_generator):
        """Evaluate model on test data"""
        results = self.model.evaluate(test_generator, verbose=1)
        print(f"\nTest Loss: {results[0]:.4f}")
        print(f"Test Accuracy: {results[1]:.4f}")
        print(f"Test Top-3 Accuracy: {results[2]:.4f}")
        
        return results


def download_plantvillage_dataset():
    """
    Download PlantVillage dataset
    Note: You'll need to manually download from Kaggle or use Kaggle API
    Dataset: https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset
    """
    print("\n" + "="*60)
    print("DATASET DOWNLOAD INSTRUCTIONS")
    print("="*60)
    print("\nOption 1: Manual Download")
    print("-" * 40)
    print("1. Go to: https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset")
    print("2. Download the dataset (plantvillage dataset.zip)")
    print("3. Extract to a folder named 'PlantVillage'")
    print("4. Place it in the same directory as this script")
    
    print("\n\nOption 2: Using Kaggle API")
    print("-" * 40)
    print("1. Install Kaggle: pip install kaggle")
    print("2. Setup API credentials: https://www.kaggle.com/docs/api")
    print("3. Run: kaggle datasets download -d abdallahalidev/plantvillage-dataset")
    print("4. Unzip the dataset")
    
    print("\n\nDataset Info:")
    print("-" * 40)
    print("- 38 classes of plant diseases")
    print("- ~50,000+ images")
    print("- Plants: Apple, Corn, Grape, Potato, Tomato, etc.")
    print("- Diseases: Early blight, Late blight, Leaf scorch, etc.")
    print("="*60 + "\n")


def main():
    """Main training pipeline"""
    print("Plant Disease Detection - Model Training")
    print("=" * 60)
    
    # Check if dataset exists
    data_dir = 'PlantVillage'
    if not os.path.exists(data_dir):
        download_plantvillage_dataset()
        print("\nPlease download the dataset first and rerun this script.")
        return
    
    # Initialize model
    plant_model = PlantDiseaseModel(img_size=224, batch_size=32)
    
    # Prepare data
    print("\nPreparing data generators...")
    train_gen, val_gen = plant_model.prepare_data_generators(data_dir)
    
    num_classes = len(plant_model.class_names)
    print(f"\nNumber of classes: {num_classes}")
    print(f"Class names: {plant_model.class_names[:5]}... (showing first 5)")
    
    # Create model
    print("\nCreating model...")
    plant_model.create_model(num_classes)
    print(plant_model.model.summary())
    
    # Train model
    print("\nPhase 1: Initial Training")
    plant_model.train(train_gen, val_gen, epochs=30)
    
    # Fine-tune model
    print("\nPhase 2: Fine-tuning")
    plant_model.fine_tune(train_gen, val_gen, epochs=20)
    
    # Evaluate
    print("\nEvaluating model...")
    plant_model.evaluate(val_gen)
    
    # Save model and plots
    plant_model.save_model('models/plant_disease_model.h5')
    plant_model.plot_training_history()
    
    print("\n" + "="*60)
    print("Training completed successfully!")
    print("Model saved to: models/plant_disease_model.h5")
    print("="*60)


if __name__ == "__main__":
    main()

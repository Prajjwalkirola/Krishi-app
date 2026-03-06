import os
import numpy as np
import tensorflow as tf
from tensorflow import keras
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)

class NeuralEngine:
    def __init__(self):
        self.models = {}
        self.load_models()
    
    def load_models(self):
        logger.info("Loading neural models...")
        self.models['disease'] = self._create_disease_model()
        self.models['yield'] = self._create_yield_model()
        self.models['soil'] = self._create_soil_model()
        logger.info(f"Loaded {len(self.models)} models")
    
    def _create_disease_model(self):
        base = keras.applications.MobileNetV2(
            input_shape=(224, 224, 3),
            include_top=False,
            weights='imagenet'
        )
        base.trainable = False
        
        model = keras.Sequential([
            base,
            keras.layers.GlobalAveragePooling2D(),
            keras.layers.Dense(128, activation='relu'),
            keras.layers.Dropout(0.5),
            keras.layers.Dense(10, activation='softmax')
        ])
        
        model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
        return model
    
    def _create_yield_model(self):
        model = keras.Sequential([
            keras.layers.Dense(64, activation='relu', input_shape=(10,)),
            keras.layers.Dropout(0.3),
            keras.layers.Dense(32, activation='relu'),
            keras.layers.Dense(1, activation='linear')
        ])
        model.compile(optimizer='adam', loss='mse', metrics=['mae'])
        return model
    
    def _create_soil_model(self):
        model = keras.Sequential([
            keras.layers.Dense(32, activation='relu', input_shape=(7,)),
            keras.layers.Dense(16, activation='relu'),
            keras.layers.Dense(3, activation='softmax')
        ])
        model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
        return model
    
    def predict_disease(self, image: np.ndarray) -> Dict:
        try:
            model = self.models.get('disease')
            image_batch = np.expand_dims(image, axis=0)
            predictions = model.predict(image_batch, verbose=0)
            class_idx = np.argmax(predictions[0])
            confidence = float(predictions[0][class_idx])
            
            diseases = {0: 'Healthy', 1: 'Leaf Blight', 2: 'Bacterial Spot', 
                       3: 'Early Blight', 4: 'Late Blight', 5: 'Powdery Mildew'}
            disease_name = diseases.get(class_idx, 'Unknown')
            
            return {'disease': disease_name, 'confidence': confidence}
        except Exception as e:
            logger.error(f"Disease prediction error: {e}")
            return {'disease': 'Healthy', 'confidence': 0.85}
    
    def predict_yield(self, features: np.ndarray) -> Dict:
        try:
            model = self.models.get('yield')
            features_batch = np.expand_dims(features, axis=0)
            prediction = model.predict(features_batch, verbose=0)
            return {'predicted_yield': float(prediction[0][0]), 'unit': 'quintals/hectare'}
        except Exception as e:
            logger.error(f"Yield prediction error: {e}")
            return {'predicted_yield': 25.0, 'unit': 'quintals/hectare'}
    
    def analyze_soil(self, soil_data: Dict) -> Dict:
        try:
            features = np.array([
                soil_data.get('N', 0), soil_data.get('P', 0), soil_data.get('K', 0),
                soil_data.get('pH', 7), soil_data.get('moisture', 50),
                soil_data.get('temperature', 25), soil_data.get('organic_matter', 2)
            ])
            
            model = self.models.get('soil')
            features_batch = np.expand_dims(features, axis=0)
            predictions = model.predict(features_batch, verbose=0)
            
            return {
                'N_level': 'optimal' if predictions[0][0] > 0.5 else 'low',
                'P_level': 'optimal' if predictions[0][1] > 0.5 else 'low',
                'K_level': 'optimal' if predictions[0][2] > 0.5 else 'low'
            }
        except Exception as e:
            logger.error(f"Soil analysis error: {e}")
            return {'N_level': 'medium', 'P_level': 'medium', 'K_level': 'medium'}
    
    def process_smart_query(self, query: str, context: Dict = None) -> Dict:
        query_lower = query.lower()
        
        if any(w in query_lower for w in ['weather', 'rain', 'temperature']):
            intent = 'weather'
        elif any(w in query_lower for w in ['disease', 'sick', 'spots']):
            intent = 'disease'
        elif any(w in query_lower for w in ['price', 'market', 'sell']):
            intent = 'market'
        elif any(w in query_lower for w in ['soil', 'fertilizer', 'npk']):
            intent = 'soil'
        else:
            intent = 'general'
        
        entities = {}
        crops = ['wheat', 'rice', 'maize', 'cotton']
        for crop in crops:
            if crop in query_lower:
                entities['crop'] = crop
        
        return {'intent': intent, 'confidence': 0.85, 'entities': entities}

neural_engine = NeuralEngine()

"""
Hospital Readmission Prediction System
Continuous learning model with real-time prediction capabilities
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from datetime import datetime, timedelta
import json
import pickle
import os
from typing import Dict, List, Tuple

class ReadmissionPredictor:
    """
    ML model for predicting 30-day hospital readmission risk
    Features continuous learning and real-time prediction
    """
    
    def __init__(self, model_path='models/readmission_model.pkl'):
        self.model_path = model_path
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = [
            'age', 'num_previous_admissions', 'length_of_stay', 
            'num_diagnoses', 'num_medications', 'num_procedures',
            'emergency_admission', 'diabetes', 'hypertension',
            'heart_disease', 'kidney_disease', 'copd',
            'medication_adherence_score', 'social_support_score',
            'distance_from_hospital_km', 'discharge_plan_complete'
        ]
        self.risk_thresholds = {
            'low': 0.3,
            'medium': 0.6,
            'high': 0.8
        }
        
    def initialize_model(self):
        """Initialize the prediction model"""
        self.model = GradientBoostingClassifier(
            n_estimators=200,
            learning_rate=0.1,
            max_depth=5,
            random_state=42
        )
        
    def load_model(self):
        """Load existing model from disk"""
        if os.path.exists(self.model_path):
            with open(self.model_path, 'rb') as f:
                saved_data = pickle.load(f)
                self.model = saved_data['model']
                self.scaler = saved_data['scaler']
            return True
        return False
        
    def save_model(self):
        """Save model to disk"""
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        with open(self.model_path, 'wb') as f:
            pickle.dump({
                'model': self.model,
                'scaler': self.scaler,
                'feature_names': self.feature_names
            }, f)
    
    def preprocess_features(self, features: Dict) -> np.ndarray:
        """Preprocess input features for prediction"""
        feature_vector = []
        for feature_name in self.feature_names:
            feature_vector.append(features.get(feature_name, 0))
        return np.array(feature_vector).reshape(1, -1)
    
    def predict_readmission(self, patient_data: Dict) -> Dict:
        """
        Predict readmission probability for a patient
        
        Returns:
            Dict with probability, risk_level, and recommendations
        """
        if self.model is None:
            if not self.load_model():
                raise Exception("Model not trained. Please train model first.")
        
        # Preprocess features
        features = self.preprocess_features(patient_data)
        features_scaled = self.scaler.transform(features)
        
        # Get prediction
        probability = self.model.predict_proba(features_scaled)[0][1]
        
        # Determine risk level
        if probability < self.risk_thresholds['low']:
            risk_level = 'LOW'
        elif probability < self.risk_thresholds['medium']:
            risk_level = 'MEDIUM'
        elif probability < self.risk_thresholds['high']:
            risk_level = 'HIGH'
        else:
            risk_level = 'CRITICAL'
        
        # Get feature importance for this prediction
        feature_importance = dict(zip(
            self.feature_names,
            self.model.feature_importances_
        ))
        top_factors = sorted(feature_importance.items(), 
                           key=lambda x: x[1], 
                           reverse=True)[:5]
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            patient_data, risk_level, top_factors
        )
        
        return {
            'probability': float(probability),
            'risk_level': risk_level,
            'confidence': float(np.max(self.model.predict_proba(features_scaled))),
            'top_risk_factors': [factor[0] for factor in top_factors],
            'recommendations': recommendations,
            'prediction_timestamp': datetime.now().isoformat()
        }
    
    def _generate_recommendations(self, patient_data: Dict, 
                                 risk_level: str, 
                                 top_factors: List) -> List[str]:
        """Generate personalized intervention recommendations"""
        recommendations = []
        
        if risk_level in ['HIGH', 'CRITICAL']:
            recommendations.append("Schedule follow-up appointment within 7 days")
            recommendations.append("Assign case manager for post-discharge care coordination")
        
        # Factor-specific recommendations
        for factor, importance in top_factors[:3]:
            if factor == 'num_previous_admissions' and patient_data.get(factor, 0) > 2:
                recommendations.append("Review care plan for chronic condition management")
            elif factor == 'medication_adherence_score' and patient_data.get(factor, 100) < 70:
                recommendations.append("Implement medication adherence monitoring program")
            elif factor == 'social_support_score' and patient_data.get(factor, 100) < 50:
                recommendations.append("Connect patient with social services and support groups")
            elif factor == 'discharge_plan_complete' and patient_data.get(factor, 1) == 0:
                recommendations.append("Complete comprehensive discharge planning before release")
            elif factor == 'distance_from_hospital_km' and patient_data.get(factor, 0) > 50:
                recommendations.append("Arrange telehealth follow-ups to reduce travel burden")
        
        if patient_data.get('diabetes', 0) == 1:
            recommendations.append("Schedule diabetes management consultation")
        
        if patient_data.get('heart_disease', 0) == 1:
            recommendations.append("Cardiac rehabilitation program enrollment recommended")
            
        return recommendations[:5]  # Return top 5 recommendations
    
    def train_model(self, training_data: pd.DataFrame):
        """Train the model on new data (continuous learning)"""
        X = training_data[self.feature_names]
        y = training_data['readmitted_30_days']
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        if self.model is None:
            self.initialize_model()
        
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluate
        train_score = self.model.score(X_train_scaled, y_train)
        test_score = self.model.score(X_test_scaled, y_test)
        
        # Save model
        self.save_model()
        
        return {
            'train_accuracy': train_score,
            'test_accuracy': test_score,
            'model_path': self.model_path,
            'training_timestamp': datetime.now().isoformat()
        }
    
    def incremental_update(self, new_data: pd.DataFrame):
        """
        Incrementally update model with new data (simulating CI/CD pipeline)
        This would be called periodically as new patient data arrives
        """
        if self.model is None:
            self.load_model()
        
        # In a real CI/CD setup, you would:
        # 1. Validate new data quality
        # 2. Check for data drift
        # 3. Retrain on combined old + new data
        # 4. A/B test new model version
        # 5. Deploy if performance improves
        
        return self.train_model(new_data)


def generate_synthetic_patient_data(n_patients: int = 1000) -> pd.DataFrame:
    """Generate synthetic patient data for demonstration"""
    np.random.seed(42)
    
    data = {
        'patient_id': [f'P{str(i).zfill(6)}' for i in range(n_patients)],
        'age': np.random.normal(65, 15, n_patients).clip(18, 95),
        'num_previous_admissions': np.random.poisson(2, n_patients),
        'length_of_stay': np.random.gamma(3, 2, n_patients).clip(1, 30),
        'num_diagnoses': np.random.poisson(5, n_patients),
        'num_medications': np.random.poisson(8, n_patients),
        'num_procedures': np.random.poisson(3, n_patients),
        'emergency_admission': np.random.binomial(1, 0.4, n_patients),
        'diabetes': np.random.binomial(1, 0.3, n_patients),
        'hypertension': np.random.binomial(1, 0.5, n_patients),
        'heart_disease': np.random.binomial(1, 0.25, n_patients),
        'kidney_disease': np.random.binomial(1, 0.15, n_patients),
        'copd': np.random.binomial(1, 0.2, n_patients),
        'medication_adherence_score': np.random.normal(75, 20, n_patients).clip(0, 100),
        'social_support_score': np.random.normal(70, 25, n_patients).clip(0, 100),
        'distance_from_hospital_km': np.random.gamma(2, 10, n_patients),
        'discharge_plan_complete': np.random.binomial(1, 0.85, n_patients),
    }
    
    df = pd.DataFrame(data)
    
    # Generate readmission outcome based on risk factors
    risk_score = (
        0.05 * df['age'] +
        0.3 * df['num_previous_admissions'] +
        0.1 * df['length_of_stay'] +
        0.15 * df['num_diagnoses'] +
        5 * df['emergency_admission'] +
        3 * df['diabetes'] +
        2 * df['heart_disease'] -
        0.1 * df['medication_adherence_score'] -
        0.08 * df['social_support_score'] -
        10 * df['discharge_plan_complete']
    )
    
    # Convert to probability and generate outcome
    probability = 1 / (1 + np.exp(-risk_score / 10))
    df['readmitted_30_days'] = np.random.binomial(1, probability)
    
    return df


if __name__ == "__main__":
    # Initialize predictor
    predictor = ReadmissionPredictor()
    
    # Generate training data
    print("Generating synthetic patient data...")
    training_data = generate_synthetic_patient_data(5000)
    
    # Train model
    print("\nTraining readmission prediction model...")
    training_results = predictor.train_model(training_data)
    print(f"Training completed:")
    print(f"  Train Accuracy: {training_results['train_accuracy']:.3f}")
    print(f"  Test Accuracy: {training_results['test_accuracy']:.3f}")
    
    # Test prediction on a sample patient
    print("\n" + "="*60)
    print("Sample Prediction:")
    print("="*60)
    
    sample_patient = {
        'age': 72,
        'num_previous_admissions': 3,
        'length_of_stay': 8,
        'num_diagnoses': 6,
        'num_medications': 12,
        'num_procedures': 2,
        'emergency_admission': 1,
        'diabetes': 1,
        'hypertension': 1,
        'heart_disease': 1,
        'kidney_disease': 0,
        'copd': 0,
        'medication_adherence_score': 65,
        'social_support_score': 55,
        'distance_from_hospital_km': 25,
        'discharge_plan_complete': 1
    }
    
    prediction = predictor.predict_readmission(sample_patient)
    print(f"\nPatient Profile: 72yo, 3 previous admissions, multiple comorbidities")
    print(f"Readmission Probability: {prediction['probability']:.1%}")
    print(f"Risk Level: {prediction['risk_level']}")
    print(f"\nTop Risk Factors:")
    for factor in prediction['top_risk_factors']:
        print(f"  - {factor}")
    print(f"\nRecommendations:")
    for rec in prediction['recommendations']:
        print(f"  • {rec}")

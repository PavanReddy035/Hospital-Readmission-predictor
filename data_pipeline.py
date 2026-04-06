"""
Continuous Data Ingestion Pipeline for Hospital Readmission System
Simulates CI/CD approach with real-time data processing
"""

import json
import time
import random
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np
from typing import Dict, List
import threading
import queue

class DataIngestionPipeline:
    """
    Continuous data ingestion pipeline that:
    - Receives patient data streams
    - Validates and processes incoming data
    - Triggers predictions
    - Stores results for dashboard
    """
    
    def __init__(self, output_dir='data/streams'):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.data_queue = queue.Queue()
        self.is_running = False
        
        # Statistics tracking
        self.stats = {
            'total_processed': 0,
            'total_high_risk': 0,
            'total_critical': 0,
            'processing_errors': 0,
            'last_updated': datetime.now().isoformat()
        }
        
    def generate_streaming_patient(self) -> Dict:
        """Generate a single patient admission (simulating real-time data)"""
        patient_id = f"P{random.randint(100000, 999999)}"
        
        # Randomly generate patient characteristics
        patient = {
            'patient_id': patient_id,
            'admission_timestamp': datetime.now().isoformat(),
            'age': int(np.random.normal(65, 15)),
            'num_previous_admissions': int(np.random.poisson(2)),
            'length_of_stay': int(np.random.gamma(3, 2)) + 1,
            'num_diagnoses': int(np.random.poisson(5)),
            'num_medications': int(np.random.poisson(8)),
            'num_procedures': int(np.random.poisson(3)),
            'emergency_admission': int(np.random.binomial(1, 0.4)),
            'diabetes': int(np.random.binomial(1, 0.3)),
            'hypertension': int(np.random.binomial(1, 0.5)),
            'heart_disease': int(np.random.binomial(1, 0.25)),
            'kidney_disease': int(np.random.binomial(1, 0.15)),
            'copd': int(np.random.binomial(1, 0.2)),
            'medication_adherence_score': int(np.random.normal(75, 20)),
            'social_support_score': int(np.random.normal(70, 25)),
            'distance_from_hospital_km': float(np.random.gamma(2, 10)),
            'discharge_plan_complete': int(np.random.binomial(1, 0.85)),
            'hospital_id': random.choice(['H001', 'H002', 'H003', 'H004']),
            'department': random.choice(['Cardiology', 'Orthopedics', 'General Medicine', 
                                        'Neurology', 'Surgery', 'Emergency'])
        }
        
        # Ensure values are in valid ranges
        patient['age'] = max(18, min(95, patient['age']))
        patient['medication_adherence_score'] = max(0, min(100, patient['medication_adherence_score']))
        patient['social_support_score'] = max(0, min(100, patient['social_support_score']))
        
        return patient
    
    def validate_patient_data(self, patient_data: Dict) -> tuple[bool, List[str]]:
        """Validate incoming patient data"""
        errors = []
        
        required_fields = [
            'patient_id', 'age', 'num_previous_admissions', 'length_of_stay'
        ]
        
        for field in required_fields:
            if field not in patient_data:
                errors.append(f"Missing required field: {field}")
        
        # Range validations
        if patient_data.get('age', 0) < 0 or patient_data.get('age', 0) > 120:
            errors.append("Age out of valid range")
        
        if patient_data.get('length_of_stay', 0) < 0:
            errors.append("Length of stay cannot be negative")
        
        return len(errors) == 0, errors
    
    def process_patient(self, patient_data: Dict, predictor) -> Dict:
        """Process a single patient through the pipeline"""
        # Validate data
        is_valid, errors = self.validate_patient_data(patient_data)
        
        if not is_valid:
            self.stats['processing_errors'] += 1
            return {
                'status': 'error',
                'errors': errors,
                'patient_id': patient_data.get('patient_id', 'UNKNOWN')
            }
        
        # Get prediction
        try:
            prediction = predictor.predict_readmission(patient_data)
            
            # Combine patient data with prediction
            result = {
                **patient_data,
                **prediction,
                'processing_timestamp': datetime.now().isoformat(),
                'status': 'success'
            }
            
            # Update statistics
            self.stats['total_processed'] += 1
            if prediction['risk_level'] == 'HIGH':
                self.stats['total_high_risk'] += 1
            elif prediction['risk_level'] == 'CRITICAL':
                self.stats['total_critical'] += 1
            self.stats['last_updated'] = datetime.now().isoformat()
            
            return result
            
        except Exception as e:
            self.stats['processing_errors'] += 1
            return {
                'status': 'error',
                'errors': [str(e)],
                'patient_id': patient_data.get('patient_id', 'UNKNOWN')
            }
    
    def save_prediction_result(self, result: Dict):
        """Save prediction result to file for dashboard consumption"""
        # Save individual result
        patient_id = result.get('patient_id', 'UNKNOWN')
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = self.output_dir / f"prediction_{patient_id}_{timestamp}.json"
        
        with open(filename, 'w') as f:
            json.dump(result, f, indent=2)
        
        # Update aggregated results for dashboard
        self.update_dashboard_data(result)
    
    def update_dashboard_data(self, result: Dict):
        """Update aggregated dashboard data"""
        dashboard_file = self.output_dir / 'dashboard_data.json'
        
        # Load existing data
        if dashboard_file.exists():
            with open(dashboard_file, 'r') as f:
                dashboard_data = json.load(f)
        else:
            dashboard_data = {
                'recent_predictions': [],
                'statistics': self.stats,
                'risk_distribution': {'LOW': 0, 'MEDIUM': 0, 'HIGH': 0, 'CRITICAL': 0},
                'department_stats': {},
                'hourly_admissions': []
            }
        
        # Add new prediction to recent list (keep last 100)
        dashboard_data['recent_predictions'].insert(0, result)
        dashboard_data['recent_predictions'] = dashboard_data['recent_predictions'][:100]
        
        # Update risk distribution
        if result.get('status') == 'success':
            risk_level = result.get('risk_level', 'LOW')
            dashboard_data['risk_distribution'][risk_level] = \
                dashboard_data['risk_distribution'].get(risk_level, 0) + 1
        
        # Update department statistics
        dept = result.get('department', 'Unknown')
        if dept not in dashboard_data['department_stats']:
            dashboard_data['department_stats'][dept] = {
                'total': 0,
                'high_risk_count': 0,
                'avg_risk_score': 0
            }
        
        dept_stats = dashboard_data['department_stats'][dept]
        dept_stats['total'] += 1
        if result.get('risk_level') in ['HIGH', 'CRITICAL']:
            dept_stats['high_risk_count'] += 1
        
        # Update statistics
        dashboard_data['statistics'] = self.stats
        
        # Save updated data
        with open(dashboard_file, 'w') as f:
            json.dump(dashboard_data, f, indent=2)
    
    def continuous_stream_processor(self, predictor, interval_seconds=5):
        """
        Continuous processing loop (simulates CI/CD pipeline)
        In production, this would be triggered by actual patient admissions/discharges
        """
        print(f"\n{'='*70}")
        print("CONTINUOUS DATA INGESTION PIPELINE STARTED")
        print(f"{'='*70}\n")
        print(f"Processing interval: {interval_seconds} seconds")
        print(f"Output directory: {self.output_dir}")
        print("\nPress Ctrl+C to stop\n")
        
        self.is_running = True
        batch_number = 0
        
        try:
            while self.is_running:
                batch_number += 1
                batch_size = random.randint(1, 5)  # Random batch size
                
                print(f"\n[Batch {batch_number}] Processing {batch_size} patient(s)...")
                
                for i in range(batch_size):
                    # Generate or receive patient data
                    patient_data = self.generate_streaming_patient()
                    
                    # Process through pipeline
                    result = self.process_patient(patient_data, predictor)
                    
                    # Save result
                    self.save_prediction_result(result)
                    
                    # Log result
                    if result['status'] == 'success':
                        print(f"  ✓ Patient {result['patient_id']}: "
                              f"{result['risk_level']} risk "
                              f"({result['probability']:.1%} probability)")
                    else:
                        print(f"  ✗ Patient {result['patient_id']}: ERROR")
                
                # Print statistics
                print(f"\n  Stats: {self.stats['total_processed']} processed | "
                      f"{self.stats['total_high_risk']} high risk | "
                      f"{self.stats['total_critical']} critical | "
                      f"{self.stats['processing_errors']} errors")
                
                # Wait for next batch
                time.sleep(interval_seconds)
                
        except KeyboardInterrupt:
            print("\n\nPipeline stopped by user")
            self.is_running = False
    
    def get_statistics(self) -> Dict:
        """Get current pipeline statistics"""
        return self.stats.copy()


if __name__ == "__main__":
    from readmission_predictor import ReadmissionPredictor, generate_synthetic_patient_data
    
    # Initialize components
    print("Initializing Hospital Readmission Prediction System...")
    
    predictor = ReadmissionPredictor()
    
    # Train model if not already trained
    if not predictor.load_model():
        print("\nTraining initial model...")
        training_data = generate_synthetic_patient_data(3000)
        predictor.train_model(training_data)
        print("Model training complete!")
    else:
        print("\nLoaded existing model")
    
    # Start continuous pipeline
    pipeline = DataIngestionPipeline()
    pipeline.continuous_stream_processor(predictor, interval_seconds=3)

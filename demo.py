"""
Demo script to showcase the Hospital Readmission Prediction System
Runs through various scenarios to demonstrate capabilities
"""

from readmission_predictor import ReadmissionPredictor, generate_synthetic_patient_data
import pandas as pd
import time

def print_section(title):
    """Print formatted section header"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70 + "\n")

def print_patient(patient_data, prediction):
    """Print patient information and prediction"""
    print(f"Patient ID: {patient_data['patient_id'] if 'patient_id' in patient_data else 'DEMO'}")
    print(f"Age: {patient_data['age']} | Previous Admissions: {patient_data['num_previous_admissions']}")
    print(f"Length of Stay: {patient_data['length_of_stay']} days | Diagnoses: {patient_data['num_diagnoses']}")
    
    print(f"\n🎯 PREDICTION RESULTS:")
    print(f"   Readmission Probability: {prediction['probability']:.1%}")
    print(f"   Risk Level: {prediction['risk_level']}")
    print(f"   Confidence: {prediction['confidence']:.1%}")
    
    print(f"\n📊 Top Risk Factors:")
    for i, factor in enumerate(prediction['top_risk_factors'][:5], 1):
        print(f"   {i}. {factor}")
    
    print(f"\n💡 Recommended Interventions:")
    for i, rec in enumerate(prediction['recommendations'], 1):
        print(f"   {i}. {rec}")
    print()

def demo_scenario_1(predictor):
    """Scenario 1: Low-risk patient"""
    print_section("SCENARIO 1: Low-Risk Patient")
    
    patient = {
        'patient_id': 'DEMO_001',
        'age': 45,
        'num_previous_admissions': 0,
        'length_of_stay': 2,
        'num_diagnoses': 1,
        'num_medications': 2,
        'num_procedures': 1,
        'emergency_admission': 0,
        'diabetes': 0,
        'hypertension': 0,
        'heart_disease': 0,
        'kidney_disease': 0,
        'copd': 0,
        'medication_adherence_score': 95,
        'social_support_score': 90,
        'distance_from_hospital_km': 5,
        'discharge_plan_complete': 1
    }
    
    print("Profile: 45-year-old, first admission, minor procedure, excellent support")
    prediction = predictor.predict_readmission(patient)
    print_patient(patient, prediction)

def demo_scenario_2(predictor):
    """Scenario 2: High-risk patient"""
    print_section("SCENARIO 2: High-Risk Patient")
    
    patient = {
        'patient_id': 'DEMO_002',
        'age': 78,
        'num_previous_admissions': 4,
        'length_of_stay': 10,
        'num_diagnoses': 8,
        'num_medications': 15,
        'num_procedures': 3,
        'emergency_admission': 1,
        'diabetes': 1,
        'hypertension': 1,
        'heart_disease': 1,
        'kidney_disease': 1,
        'copd': 1,
        'medication_adherence_score': 55,
        'social_support_score': 40,
        'distance_from_hospital_km': 75,
        'discharge_plan_complete': 0
    }
    
    print("Profile: 78-year-old, multiple chronic conditions, poor adherence, limited support")
    prediction = predictor.predict_readmission(patient)
    print_patient(patient, prediction)

def demo_scenario_3(predictor):
    """Scenario 3: Medium-risk patient"""
    print_section("SCENARIO 3: Medium-Risk Patient")
    
    patient = {
        'patient_id': 'DEMO_003',
        'age': 62,
        'num_previous_admissions': 2,
        'length_of_stay': 6,
        'num_diagnoses': 4,
        'num_medications': 8,
        'num_procedures': 2,
        'emergency_admission': 1,
        'diabetes': 1,
        'hypertension': 1,
        'heart_disease': 0,
        'kidney_disease': 0,
        'copd': 0,
        'medication_adherence_score': 70,
        'social_support_score': 65,
        'distance_from_hospital_km': 20,
        'discharge_plan_complete': 1
    }
    
    print("Profile: 62-year-old, diabetes + hypertension, moderate adherence")
    prediction = predictor.predict_readmission(patient)
    print_patient(patient, prediction)

def demo_batch_processing(predictor):
    """Demonstrate batch processing of multiple patients"""
    print_section("BATCH PROCESSING DEMO")
    
    print("Processing 5 patients in batch...")
    print()
    
    # Generate 5 patients
    test_data = generate_synthetic_patient_data(5)
    
    results = []
    for idx, row in test_data.iterrows():
        patient_data = row.to_dict()
        prediction = predictor.predict_readmission(patient_data)
        results.append({
            'patient_id': patient_data['patient_id'],
            'age': patient_data['age'],
            'risk_level': prediction['risk_level'],
            'probability': prediction['probability']
        })
    
    # Print summary
    print(f"{'Patient ID':<12} {'Age':<6} {'Risk Level':<12} {'Probability':<12}")
    print("-" * 50)
    for r in results:
        print(f"{r['patient_id']:<12} {r['age']:<6.0f} {r['risk_level']:<12} {r['probability']:<12.1%}")
    
    print()
    print(f"Summary:")
    risk_counts = {}
    for r in results:
        risk_counts[r['risk_level']] = risk_counts.get(r['risk_level'], 0) + 1
    
    for level, count in sorted(risk_counts.items()):
        print(f"  {level}: {count} patients")

def demo_model_performance(predictor):
    """Show model performance metrics"""
    print_section("MODEL PERFORMANCE METRICS")
    
    print("Generating test dataset (1000 patients)...")
    test_data = generate_synthetic_patient_data(1000)
    
    X_test = test_data[predictor.feature_names]
    y_test = test_data['readmitted_30_days']
    
    # Get predictions
    X_scaled = predictor.scaler.transform(X_test)
    y_pred = predictor.model.predict(X_scaled)
    y_proba = predictor.model.predict_proba(X_scaled)[:, 1]
    
    # Calculate metrics
    from sklearn.metrics import accuracy_score, precision_score, recall_score, roc_auc_score
    
    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred)
    recall = recall_score(y_test, y_pred)
    roc_auc = roc_auc_score(y_test, y_proba)
    
    print(f"Test Set Size: {len(test_data)} patients")
    print(f"Actual Readmissions: {y_test.sum()} ({y_test.mean():.1%})")
    print()
    print(f"Performance Metrics:")
    print(f"  Accuracy:  {accuracy:.3f}")
    print(f"  Precision: {precision:.3f}")
    print(f"  Recall:    {recall:.3f}")
    print(f"  ROC-AUC:   {roc_auc:.3f}")
    print()
    print("Feature Importances (Top 5):")
    feature_importance = sorted(
        zip(predictor.feature_names, predictor.model.feature_importances_),
        key=lambda x: x[1],
        reverse=True
    )
    for i, (feature, importance) in enumerate(feature_importance[:5], 1):
        print(f"  {i}. {feature}: {importance:.3f}")

def main():
    """Run complete demo"""
    print("\n" + "█"*70)
    print("█" + " "*68 + "█")
    print("█" + "  HOSPITAL READMISSION PREDICTION SYSTEM - DEMO  ".center(68) + "█")
    print("█" + " "*68 + "█")
    print("█"*70)
    
    # Initialize predictor
    print("\n⚙️  Initializing prediction system...")
    predictor = ReadmissionPredictor()
    
    # Load or train model
    if not predictor.load_model():
        print("📚 Training new model (this may take a moment)...")
        training_data = generate_synthetic_patient_data(5000)
        results = predictor.train_model(training_data)
        print(f"✓ Model trained successfully!")
        print(f"   Train Accuracy: {results['train_accuracy']:.3f}")
        print(f"   Test Accuracy: {results['test_accuracy']:.3f}")
    else:
        print("✓ Loaded existing model")
    
    time.sleep(1)
    
    # Run demos
    demo_scenario_1(predictor)
    time.sleep(1)
    
    demo_scenario_2(predictor)
    time.sleep(1)
    
    demo_scenario_3(predictor)
    time.sleep(1)
    
    demo_batch_processing(predictor)
    time.sleep(1)
    
    demo_model_performance(predictor)
    
    print_section("DEMO COMPLETE")
    print("Next Steps:")
    print("1. Run 'python data_pipeline.py' to start continuous monitoring")
    print("2. Open 'dashboard.html' to view real-time predictions")
    print("3. Integrate with your EMR/hospital systems")
    print()

if __name__ == "__main__":
    main()

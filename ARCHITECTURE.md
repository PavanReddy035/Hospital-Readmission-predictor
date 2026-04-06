# 🏗️ SYSTEM ARCHITECTURE
## Hospital Readmission Prediction System

---

## Overview

This document explains the technical architecture, data flow, and integration points for the hospital readmission prediction system.

---

## 🔄 Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                         DATA SOURCES                                │
│                                                                     │
│  • Electronic Medical Records (EMR)                                 │
│  • Hospital Information Systems (HIS)                               │
│  • Clinical Data Warehouse                                          │
│  • Real-time Patient Monitoring                                     │
│  • Discharge Planning Systems                                       │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                           │ Patient admission/discharge events
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    DATA INGESTION LAYER                             │
│                   (data_pipeline.py)                                │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ 1. DATA COLLECTION                                          │   │
│  │    • Stream patient records                                 │   │
│  │    • Batch processing support                               │   │
│  │    • Queue management                                       │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                           │                                         │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ 2. DATA VALIDATION                                          │   │
│  │    • Schema validation                                      │   │
│  │    • Range checks (age, dates, etc.)                        │   │
│  │    • Required field verification                            │   │
│  │    • Data type validation                                   │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                           │                                         │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ 3. DATA TRANSFORMATION                                      │   │
│  │    • Feature extraction                                     │   │
│  │    • Value normalization                                    │   │
│  │    • Missing data handling                                  │   │
│  └─────────────────────────────────────────────────────────────┘   │
└──────────────────────────┬──────────────────────────────────────────┘
                           │ Validated patient features
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│                   PREDICTION ENGINE                                 │
│              (readmission_predictor.py)                             │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ FEATURE PREPROCESSING                                       │   │
│  │    • StandardScaler normalization                           │   │
│  │    • Feature vector construction                            │   │
│  │    • 16 clinical features                                   │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                           │                                         │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ ML MODEL (Gradient Boosting)                                │   │
│  │    • 200 estimators                                         │   │
│  │    • Max depth: 5                                           │   │
│  │    • Learning rate: 0.1                                     │   │
│  │    • Binary classification (readmit/not)                    │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                           │                                         │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ RISK STRATIFICATION                                         │   │
│  │    • LOW: < 30% probability                                 │   │
│  │    • MEDIUM: 30-60%                                         │   │
│  │    • HIGH: 60-80%                                           │   │
│  │    • CRITICAL: > 80%                                        │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                           │                                         │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ RECOMMENDATION ENGINE                                       │   │
│  │    • Factor-based interventions                             │   │
│  │    • Condition-specific guidance                            │   │
│  │    • Priority ranking                                       │   │
│  └─────────────────────────────────────────────────────────────┘   │
└──────────────────────────┬──────────────────────────────────────────┘
                           │ Prediction results
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    DATA STORAGE LAYER                               │
│                                                                     │
│  ┌──────────────────────┐  ┌─────────────────────────────────┐     │
│  │ Individual Results   │  │ Aggregated Dashboard Data       │     │
│  │ prediction_*.json    │  │ dashboard_data.json             │     │
│  │                      │  │                                 │     │
│  │ • Patient ID         │  │ • Statistics                    │     │
│  │ • Prediction         │  │ • Risk distribution             │     │
│  │ • Recommendations    │  │ • Recent predictions            │     │
│  │ • Timestamp          │  │ • Department stats              │     │
│  └──────────────────────┘  └─────────────────────────────────┘     │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                           │ Auto-refresh every 5 seconds
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    VISUALIZATION LAYER                              │
│                    (dashboard.html)                                 │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ REAL-TIME STATISTICS                                        │   │
│  │    • Total patients processed                               │   │
│  │    • Critical risk count                                    │   │
│  │    • High risk count                                        │   │
│  │    • Processing errors                                      │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ RISK DISTRIBUTION CHART                                     │   │
│  │    • Doughnut chart (Chart.js)                              │   │
│  │    • Color-coded by risk level                              │   │
│  │    • Interactive tooltips                                   │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ RECENT PREDICTIONS LIST                                     │   │
│  │    • Last 10 patients                                       │   │
│  │    • Risk badges                                            │   │
│  │    • Patient demographics                                   │   │
│  │    • Department information                                 │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ TOP RECOMMENDATIONS                                         │   │
│  │    • Most frequent interventions                            │   │
│  │    • Actionable guidance                                    │   │
│  │    • Patient count per recommendation                       │   │
│  └─────────────────────────────────────────────────────────────┘   │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    CLINICAL ACTIONS                                 │
│                                                                     │
│  • Care team notifications                                          │
│  • Follow-up scheduling                                             │
│  • Case manager assignment                                          │
│  • Intervention implementation                                      │
│  • Outcome tracking                                                 │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 🔧 Component Details

### 1. Data Ingestion Pipeline (data_pipeline.py)

**Purpose**: Continuous processing of patient data in a CI/CD fashion

**Key Classes**:
- `DataIngestionPipeline`: Main pipeline orchestrator
  - `generate_streaming_patient()`: Simulates patient data (replace with EMR connector)
  - `validate_patient_data()`: Data quality checks
  - `process_patient()`: End-to-end patient processing
  - `continuous_stream_processor()`: Main loop for continuous processing

**Configurable Parameters**:
```python
interval_seconds = 3        # Processing interval
batch_size = 1-5           # Patients per batch
output_dir = 'data/streams' # Output location
```

**Output Files**:
- `prediction_<PATIENT_ID>_<TIMESTAMP>.json` - Individual predictions
- `dashboard_data.json` - Aggregated data for dashboard

---

### 2. Prediction Engine (readmission_predictor.py)

**Purpose**: Machine learning model for readmission prediction

**Key Classes**:
- `ReadmissionPredictor`: ML model wrapper
  - `predict_readmission()`: Get prediction for single patient
  - `train_model()`: Train/retrain model
  - `incremental_update()`: Continuous learning
  - `save_model()` / `load_model()`: Persistence

**Model Architecture**:
```
Input: 16 features
  ↓
StandardScaler (normalization)
  ↓
Gradient Boosting Classifier
  - 200 trees
  - Max depth: 5
  - Learning rate: 0.1
  ↓
Output: Probability (0-1)
  ↓
Risk Stratification
  ↓
Recommendations
```

**Features Used** (16 total):
1. **Demographics**: age
2. **Medical History**: num_previous_admissions, num_diagnoses
3. **Current Admission**: length_of_stay, num_medications, num_procedures
4. **Admission Type**: emergency_admission
5. **Chronic Conditions**: diabetes, hypertension, heart_disease, kidney_disease, copd
6. **Patient Factors**: medication_adherence_score, social_support_score
7. **Logistics**: distance_from_hospital_km
8. **Process**: discharge_plan_complete

---

### 3. Dashboard (dashboard.html)

**Purpose**: Real-time visualization and monitoring

**Technology Stack**:
- **Frontend**: HTML5, CSS3, JavaScript
- **Charting**: Chart.js 4.4.0
- **Fonts**: JetBrains Mono (monospace), Crimson Pro (serif)
- **Design**: Custom dark theme with cyan accents

**Features**:
- Auto-refresh every 5 seconds
- Responsive design (mobile-friendly)
- Animated transitions
- Live indicator
- Custom scrollbars

**Data Updates**:
```javascript
loadDashboardData() {
  fetch('data/streams/dashboard_data.json')
  → updateDashboard(data)
    → updateRiskChart()
    → updatePatientList()
    → updateRecommendations()
}
```

---

## 🔄 CI/CD Pipeline Analogy

The system operates like a software CI/CD pipeline:

| CI/CD Stage | Healthcare Equivalent |
|-------------|----------------------|
| **Source Control** | Patient data sources (EMR) |
| **Build** | Feature extraction & validation |
| **Test** | Data quality checks |
| **Deploy** | Make prediction available |
| **Monitor** | Dashboard tracking |
| **Feedback** | Outcome data for retraining |

**Continuous Learning Loop**:
```
New Patient Data → Prediction → Store Result → 
Aggregate Outcomes → Retrain Model → Better Predictions
                        ↑___________________|
```

---

## 🔌 Integration Points

### EMR Integration
```python
# Example: Epic EHR
def fetch_from_epic(patient_id):
    response = epic_client.get_patient(patient_id)
    return {
        'age': response['demographics']['age'],
        'num_previous_admissions': len(response['encounters']),
        # ... map other fields
    }
```

### HL7/FHIR Integration
```python
# Example: FHIR Bundle processing
def process_fhir_bundle(bundle):
    for resource in bundle['entry']:
        if resource['resourceType'] == 'Patient':
            patient_data = transform_fhir(resource)
            prediction = predictor.predict(patient_data)
            save_to_dashboard(prediction)
```

### Database Integration
```python
# Example: SQL database
def fetch_from_db(conn, patient_id):
    query = """
        SELECT age, previous_admissions, ...
        FROM patients WHERE id = %s
    """
    return pd.read_sql(query, conn, params=[patient_id])
```

---

## 📊 Data Format Specifications

### Input Format (Patient Data)
```json
{
  "patient_id": "P123456",
  "age": 72,
  "num_previous_admissions": 3,
  "length_of_stay": 8,
  "num_diagnoses": 6,
  "num_medications": 12,
  "num_procedures": 2,
  "emergency_admission": 1,
  "diabetes": 1,
  "hypertension": 1,
  "heart_disease": 1,
  "kidney_disease": 0,
  "copd": 0,
  "medication_adherence_score": 65,
  "social_support_score": 55,
  "distance_from_hospital_km": 25,
  "discharge_plan_complete": 1
}
```

### Output Format (Prediction Result)
```json
{
  "patient_id": "P123456",
  "probability": 0.734,
  "risk_level": "HIGH",
  "confidence": 0.734,
  "top_risk_factors": [
    "num_previous_admissions",
    "medication_adherence_score",
    "age"
  ],
  "recommendations": [
    "Schedule follow-up appointment within 7 days",
    "Implement medication adherence monitoring program"
  ],
  "prediction_timestamp": "2024-03-18T14:30:00.000Z",
  "status": "success"
}
```

---

## 🚀 Deployment Architectures

### Option 1: Single Server
```
[EMR System] → [Prediction Server] → [Dashboard]
                      ↓
               [Model Storage]
```

### Option 2: Microservices
```
[EMR] → [API Gateway] → [Ingestion Service]
                              ↓
                    [Prediction Service] ← [Model Service]
                              ↓
                    [Storage Service]
                              ↓
                    [Dashboard Service]
```

### Option 3: Cloud Native
```
[EMR] → [Cloud Function] → [ML Service (SageMaker/Vertex AI)]
                                    ↓
                        [Cloud Storage (S3/GCS)]
                                    ↓
                        [Dashboard (Static Hosting)]
```

---

## 📈 Performance Considerations

### Throughput
- **Single patient**: < 50ms prediction time
- **Batch (100 patients)**: < 2 seconds
- **Concurrent predictions**: Horizontally scalable

### Resource Requirements
- **CPU**: 2+ cores recommended
- **Memory**: 4GB+ RAM
- **Storage**: Minimal (< 100MB for model)
- **Network**: Low bandwidth requirements

### Scalability
- **Vertical**: More CPU/RAM for faster processing
- **Horizontal**: Multiple prediction instances
- **Database**: For large-scale storage
- **Cache**: Redis for frequently accessed predictions

---

## 🔒 Security & Compliance

### Data Security
1. **Encryption at rest**: AES-256 for stored data
2. **Encryption in transit**: TLS 1.3 for API calls
3. **Access control**: Role-based authentication
4. **Audit logging**: All predictions tracked

### HIPAA Compliance Checklist
- [ ] Encrypted storage
- [ ] Encrypted transmission
- [ ] Access controls implemented
- [ ] Audit logs enabled
- [ ] PHI minimization
- [ ] Business Associate Agreements
- [ ] Incident response plan
- [ ] Regular security assessments

---

## 🧪 Testing Strategy

### Unit Tests
- Feature preprocessing
- Model predictions
- Data validation

### Integration Tests
- End-to-end pipeline
- EMR connectivity
- Dashboard updates

### Performance Tests
- Load testing (1000+ patients)
- Latency measurements
- Concurrent user testing

---

## 📞 Monitoring & Alerting

### Key Metrics to Monitor
1. **Prediction accuracy** (tracked over time)
2. **Processing latency** (p50, p95, p99)
3. **Error rates** (validation failures, model errors)
4. **Data drift** (feature distribution changes)
5. **System health** (CPU, memory, disk)

### Alerting Rules
- Critical risk patient detected → Immediate alert
- Processing error rate > 5% → Warning
- Model accuracy drops > 10% → Retrain trigger
- System downtime → Page on-call

---

This architecture provides a robust, scalable foundation for hospital readmission prediction with continuous learning and real-time monitoring capabilities.

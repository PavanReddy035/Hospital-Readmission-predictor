# 🚀 QUICK START GUIDE
## Hospital Readmission Prediction System

**Get started in 3 simple steps:**

---

## Step 1: Setup (One-time)

### Option A: Automatic Setup
```bash
bash setup.sh
```

### Option B: Manual Setup
```bash
# Install dependencies
pip install numpy pandas scikit-learn

# Train initial model
python readmission_predictor.py
```

---

## Step 2: Start the System

### Run the Demo (Recommended First)
```bash
python demo.py
```
This shows you example predictions across different patient scenarios.

### Start Continuous Pipeline
```bash
python data_pipeline.py
```
This simulates real-time patient data streaming and processing (like CI/CD).

**You'll see:**
```
======================================================================
CONTINUOUS DATA INGESTION PIPELINE STARTED
======================================================================

[Batch 1] Processing 3 patient(s)...
  ✓ Patient P384729: CRITICAL risk (87.3% probability)
  ✓ Patient P847293: HIGH risk (73.1% probability)
  ✓ Patient P194857: MEDIUM risk (51.2% probability)
```

Leave this running in the background!

---

## Step 3: View the Dashboard

### Open the Dashboard
Simply open `dashboard.html` in your web browser.

**Or use a local server:**
```bash
python -m http.server 8000
```
Then navigate to: **http://localhost:8000/dashboard.html**

### What You'll See:
- 📊 Real-time statistics (total patients, critical/high risk counts)
- 📈 Risk distribution chart
- 👥 Recent patient predictions
- 💡 Top intervention recommendations

The dashboard **auto-refreshes every 5 seconds** to show new predictions!

---

## 📁 Files Included

| File | Purpose |
|------|---------|
| `readmission_predictor.py` | ML model and prediction engine |
| `data_pipeline.py` | Continuous data ingestion (CI/CD) |
| `dashboard.html` | Real-time monitoring dashboard |
| `demo.py` | Demo scenarios to showcase system |
| `setup.sh` | Automated setup script |
| `README.md` | Complete documentation |
| `requirements.txt` | Python dependencies |

---

## 🎯 Use Cases

### 1. **Testing the System**
```bash
python demo.py
```

### 2. **Continuous Monitoring**
```bash
# Terminal 1: Run pipeline
python data_pipeline.py

# Terminal 2 or Browser: View dashboard
open dashboard.html
```

### 3. **Single Patient Prediction**
```python
from readmission_predictor import ReadmissionPredictor

predictor = ReadmissionPredictor()
predictor.load_model()

patient = {
    'age': 72,
    'num_previous_admissions': 3,
    'length_of_stay': 8,
    # ... other features
}

prediction = predictor.predict_readmission(patient)
print(f"Risk: {prediction['risk_level']}")
print(f"Probability: {prediction['probability']:.1%}")
```

---

## 🔧 Configuration

### Change Pipeline Speed
Edit `data_pipeline.py`:
```python
pipeline.continuous_stream_processor(predictor, interval_seconds=3)
#                                                    ↑ Change this
```

### Change Risk Thresholds
Edit `readmission_predictor.py`:
```python
self.risk_thresholds = {
    'low': 0.3,     # < 30%
    'medium': 0.6,  # 30-60%
    'high': 0.8,    # 60-80%
}                   # > 80% = CRITICAL
```

### Change Dashboard Refresh Rate
Edit `dashboard.html`:
```javascript
updateInterval = setInterval(loadDashboardData, 5000);
//                                               ↑ milliseconds
```

---

## 💡 Tips

1. **Run the demo first** to understand how predictions work
2. **Keep the pipeline running** while viewing the dashboard
3. **Check `data/streams/` folder** for individual prediction files
4. **Press Ctrl+C** to stop the pipeline
5. **Refresh the dashboard manually** using the "↻ Refresh" button

---

## 🚨 Troubleshooting

**Dashboard shows "Loading..."**
→ Make sure `data_pipeline.py` is running, or it will use demo data

**Import errors**
→ Run: `pip install numpy pandas scikit-learn`

**Model not found**
→ Run: `python readmission_predictor.py` to train initial model

---

## 📊 Understanding the Output

### Risk Levels
- **LOW**: < 30% readmission probability → Standard care
- **MEDIUM**: 30-60% → Enhanced monitoring
- **HIGH**: 60-80% → Intervention recommended
- **CRITICAL**: > 80% → Immediate action required

### Recommendations
The system generates personalized interventions based on:
- Individual risk factors
- Patient conditions (diabetes, heart disease, etc.)
- Social support levels
- Medication adherence
- Distance from hospital

---

## 🔄 Integration with Your Systems

To integrate with real EMR/hospital systems:

1. Replace `generate_streaming_patient()` in `data_pipeline.py` with your data source
2. Map your data fields to the required features
3. Add authentication/security as needed
4. Deploy as a service

**See README.md for detailed integration examples**

---

## 📞 Next Steps

1. ✅ Run the demo
2. ✅ Start the pipeline
3. ✅ Open the dashboard
4. 📖 Read README.md for advanced features
5. 🔌 Plan your EMR integration
6. 🚀 Deploy to production

---

**For full documentation, see README.md**

**For questions or issues, refer to the Troubleshooting section in README.md**

---

Built with ❤️ for better patient outcomes

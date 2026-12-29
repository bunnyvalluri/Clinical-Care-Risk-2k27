# Enhancing Clinical Decision Support Systems Through Patient Risk Level Prediction Using Machine Learning Techniques

A complete academic Flask project for patient risk-level classification.

## Modules
### Admin
- Fixed Admin Login
- Dashboard
- Dataset Upload / Preview
- Data Preprocessing
- Feature Selection / Ranking
- Train 5 ML algorithms
- Accuracy, Precision, Recall, F1 comparison
- Confusion Matrix
- Existing vs Proposed model comparison
- User Management
- Prediction History

### User
- Registration / Login
- Dashboard
- Single Patient Prediction
- Multiple Patient CSV Upload Prediction
- Bulk Result Download
- Prediction History

## Included Data
- `data/clinical_risk_dataset_10000.csv` — 10,000 synthetic rows
- `data/bulk_test_samples.csv` — ready-to-upload bulk test file

## Admin Credentials
- Email: `admin@clinical.local`
- Password: `admin123`

## Windows Execution
```bat
cd Clinical_Risk_CDSS
py -3.10 -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```
Open: `http://127.0.0.1:5000`

## Recommended First Run
1. Open Admin Login.
2. Login with the fixed credentials.
3. Open **Dataset** and inspect the included 10,000-row dataset.
4. Click **Preprocess**.
5. Open **Train** and click **Train / Retrain Models**.
6. Register a normal user.
7. Use **Single Predict** or upload `data/bulk_test_samples.csv` in **Bulk Predict**.

## CSV Feature Columns
`age, gender, bmi, systolic_bp, diastolic_bp, glucose, cholesterol, heart_rate, smoking, diabetes_history, family_history, physical_activity, symptom_score`

Training data must also contain `risk_level` with `Low`, `Medium`, or `High`.

## Important Safety Note
This is an educational / academic prototype. The dataset is synthetic, the ML model is not clinically validated, and the outputs must not be used for diagnosis, treatment, triage, or real-world medical decisions.

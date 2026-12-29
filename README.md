<div align="center">
  <img src="assets/favicon.svg" alt="CARERISK AI Logo" width="72" height="72" />
  <h1>CARERISK AI</h1>
  <p><strong>Enhancing Clinical Decision Support Systems Through Patient Risk Level Prediction Using Machine Learning Techniques</strong></p>

  <p>
    <img src="https://img.shields.io/badge/Python-3.10%2B-0f766e?style=flat-square&logo=python&logoColor=white" alt="Python" />
    <img src="https://img.shields.io/badge/Flask-3.1.0-0f172a?style=flat-square&logo=flask&logoColor=white" alt="Flask" />
    <img src="https://img.shields.io/badge/scikit--learn-1.7.2-0d9488?style=flat-square&logo=scikit-learn&logoColor=white" alt="scikit-learn" />
    <img src="https://img.shields.io/badge/Bootstrap-5.3-475569?style=flat-square&logo=bootstrap&logoColor=white" alt="Bootstrap 5.3" />
    <img src="https://img.shields.io/badge/License-MIT-059669?style=flat-square" alt="License" />
  </p>
</div>

> **Academic Disclaimer:** *CARERISK AI is an educational Clinical Decision Support System (CDSS) prototype. Predictions are for academic and demonstration use only and must not replace qualified clinical judgment.*

---

## Project Description

**CARERISK AI** is a full-stack machine-learning web application designed to classify patients into **Low**, **Medium**, or **High** clinical risk categories. It provides an explainable, end-to-end academic workflow:

- **Healthcare User Portal:** Single-patient risk assessment with rule-based clinical flags, bulk CSV cohort scoring with downloadable results, and personal prediction history.
- **Admin Control Center:** Dataset upload & schema validation, automated preprocessing summary, feature inspection, 5-model ML training & evaluation (with Confusion Matrix & Chart.js comparison), user directory, and system-wide prediction audit logs.

---

## Features

- **5-Model ML Comparison:** Trains and evaluates **Logistic Regression**, **Decision Tree**, **SVM**, **Gradient Boosting (Proposed)**, and **Random Forest** using stratified 80/20 splits.
- **10,000-Row Synthetic Clinical Dataset:** Reproducible cohort with 16 clinical features (`age`, `gender`, `bmi`, `systolic_bp`, `diastolic_bp`, `glucose`, `cholesterol`, `heart_rate`, `smoking`, `diabetes`, etc.).
- **Single & Bulk CSV Prediction:** Interactive single-patient form and drag-and-drop bulk CSV scoring with downloadable results.
- **Explainable Rule-Based Flags:** Surfaces clinically meaningful input flags alongside ML confidence scores.
- **Role-Based Access Control:** Separate User and Admin portals with `werkzeug.security` password hashing and session-protected routes.
- **Responsive Clinical UI:** Frosted-white desktop navbar, floating glassmorphic mobile bottom navigation bar, and hide-on-scroll behavior.

---

## Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Backend** | Python 3.10+, Flask 3.1.0, Werkzeug 3.1.3 |
| **Machine Learning** | scikit-learn 1.7.2, pandas 2.2.3, NumPy 2.2.2, joblib 1.4.2 |
| **Database** | SQLite (`cdss.db`) with parameterized queries |
| **Frontend** | Jinja2, Bootstrap 5.3, Chart.js, custom CSS & vanilla JS |

---

## Folder Structure

```text
carerisk-ai/
├── backend/
│   ├── app.py                      # Application factory create_app() & entrypoint
│   ├── ml/                         # ML pipeline modules
│   ├── models/                     # Persisted trained artifacts (.joblib, metrics.json)
│   └── outputs/                    # Generated bulk prediction CSVs
├── api/
│   └── health.py                   # /api/health readiness endpoint
├── auth/
│   └── decorators.py               # @login_required('user' | 'admin')
├── admin-panel/
│   └── templates/                  # Admin dashboard, dataset, preprocess, train, users, history
├── frontend/
│   ├── templates/                  # Public & user-facing Jinja2 templates
│   └── static/                     # CSS, JS, and favicon
├── database/
│   ├── db.py                       # SQLite connection helper
│   └── instance/                   # SQLite database (gitignored)
├── assets/
│   └── favicon.svg                 # Brand favicon
├── config/
│   └── settings.py                 # Environment-driven configuration
├── .env.example
├── .gitignore
├── requirements.txt
├── run_windows.bat
└── README.md
```

---

## Installation Guide

1. **Clone the repository**
   ```bash
   git clone https://github.com/bunnyvalluri/Clinical-Care-Risk-2k27.git
   cd Clinical-Care-Risk-2k27
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS / Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   copy .env.example .env   # Windows
   # cp .env.example .env   # macOS / Linux
   ```
   Update `SECRET_KEY`, `ADMIN_USER`, and `ADMIN_PASS` in `.env` as needed.

---

## How to Run the Project

### Option 1: Run via Python
```bash
python backend/app.py
```

### Option 2: Run on Windows
Double-click `run_windows.bat` or run:
```bat
run_windows.bat
```

Open **http://127.0.0.1:5000** in your browser.

---

## API Documentation

| Endpoint | Method | Auth | Description |
| :--- | :--- | :--- | :--- |
| `/` | `GET` | Public | Landing page with interactive Risk Intelligence preview |
| `/api/health` | `GET` | Public | Service healthcheck (`{"status": "ok", "service": "carerisk-ai"}`) |
| `/register` | `GET, POST` | Public | Healthcare user registration |
| `/login` | `GET, POST` | Public | Healthcare user login |
| `/user/dashboard` | `GET` | User | User KPI summary & recent predictions |
| `/user/predict` | `GET, POST` | User | Single-patient risk prediction + rule-based flags |
| `/user/bulk` | `GET, POST` | User | Bulk CSV upload, scoring & download |
| `/user/history` | `GET` | User | Personal prediction history |
| `/admin/login` | `GET, POST` | Public | Admin portal login |
| `/admin/dashboard` | `GET` | Admin | Admin control center & ML workflow overview |
| `/admin/dataset` | `GET, POST` | Admin | Upload, validate & preview clinical CSV |
| `/admin/preprocess` | `GET` | Admin | Data cleaning & 80/20 split summary |
| `/admin/train` | `GET, POST` | Admin | Train & compare 5 ML classifiers + Confusion Matrix |
| `/admin/users` | `GET` | Admin | Searchable registered users directory |
| `/admin/history` | `GET` | Admin | System-wide prediction audit log |

---

## Screenshots

| Landing Page | Admin Dashboard |
| :---: | :---: |
| *Clean clinical-teal hero with interactive Risk Intelligence preview* | *KPI strip, 4-stage ML workflow, and active dataset status* |

| Model Training & Comparison | Mobile Floating Navigation |
| :---: | :---: |
| *5-classifier metrics table, Confusion Matrix & Chart.js bar chart* | *Frosted glassmorphic bottom bar with More sheet* |

---

## Deployment Guide

1. Set `SECRET_KEY` to a strong random value in your production environment.
2. Serve the Flask app with a production WSGI server:
   ```bash
   # Linux / macOS
   gunicorn -w 4 -b 0.0.0.0:8000 "backend.app:create_app()"

   # Windows
   waitress-serve --host=0.0.0.0 --port=8000 backend.app:app
   ```
3. Place behind Nginx or a cloud load balancer with HTTPS enabled.

---

## Contributing

1. Fork the repository.
2. Create a feature branch (`git checkout -b feature/your-feature`).
3. Commit your changes (`git commit -m "Add your feature"`).
4. Push to the branch (`git push origin feature/your-feature`).
5. Open a Pull Request.

---

## License

This project is licensed under the **MIT License**.

---

## Author / Contact

- **Author:** Bunny Valluri
- **GitHub:** [@bunnyvalluri](https://github.com/bunnyvalluri)
- **Repository:** [Clinical-Care-Risk-2k27](https://github.com/bunnyvalluri/Clinical-Care-Risk-2k27)

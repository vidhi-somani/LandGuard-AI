# 🌍 LandGuard-AI
### AI-Powered Land Acquisition Delay Prediction & Risk Assessment System

LandGuard-AI is a machine learning-powered web application designed to predict potential delays in land acquisition projects and help project stakeholders identify and monitor associated risks.

The system analyzes project-related parameters, including parcel completion, ownership verification, compensation status, approval delays, environmental clearances, and project progress to estimate the probability of acquisition delays.

It combines a React-based dashboard, a FastAPI backend, and a Random Forest classification model to provide project-level risk assessments and actionable insights.

---

## 🚀 Key Features

### 1. Interactive Dashboard
- View total registered projects and their risk distribution.
- Monitor project stages and parcel completion progress.
- Track upcoming project deadlines.
- Identify the five highest-risk projects.

### 2. Project Management
- Create and register new land acquisition projects.
- View detailed project information.
- Update and delete existing projects.
- Search, filter, and sort projects.
- Monitor project-specific prediction history.

### 3. AI-Based Delay Prediction
- Predict the probability of potential land acquisition delays.
- Classify projects into three risk categories:
  - 🟢 **Low Risk:** Probability below 35%.
  - 🟡 **Medium Risk:** Probability from 35% to below 65%.
  - 🔴 **High Risk:** Probability of 65% or above.
- Identify important project parameters that require attention through rule-based review flags.

### 4. Batch Prediction
- Upload CSV files containing multiple project records.
- Perform predictions for multiple projects simultaneously.
- Validate individual records and identify invalid entries.
- Download prediction results.

### 5. Model Information
- View machine learning model details.
- Explore evaluation metrics.
- Review feature importance and model performance.

### 6. Follow-Up Action Tracking
- Create follow-up actions for individual projects.
- Assign responsibilities and due dates.
- Track action status and update completed tasks.

### 7. Data Export
- Export prediction records in CSV format for further analysis.

---

## 🛠️ Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React.js, Vite, JavaScript |
| UI & Visualization | CSS, Chart.js, React Chart.js 2 |
| Backend | Python, FastAPI |
| Machine Learning | Scikit-learn, Random Forest Classifier |
| Data Processing | Pandas, NumPy |
| Model Serialization | Joblib |
| Database | SQLite |
| API Testing | Pytest, HTTPX |
| Version Control | Git, GitHub |

---

## 🧠 Machine Learning Approach

LandGuard-AI uses a **Random Forest Classification Model** to estimate the likelihood of delays in land acquisition projects.

### Model Workflow

1. **Data Collection:** Load the land acquisition dataset containing project-related parameters.
2. **Data Preprocessing:** Separate categorical and numerical features.
3. **Feature Encoding:** Apply One-Hot Encoding to categorical variables.
4. **Model Training:** Train a Random Forest Classifier using the processed dataset.
5. **Model Evaluation:** Evaluate performance using standard classification metrics.
6. **Prediction:** Generate delay probabilities and classify projects into risk categories.

### Model Evaluation Metrics

The model is evaluated using:

- Accuracy
- Precision
- Recall
- F1-Score
- ROC-AUC Score
- Confusion Matrix

Feature importance is also calculated to identify parameters that contribute to the model's predictions.

### Risk Classification

| Risk Category | Delay Probability |
|---|---|
| Low | Below 35% |
| Medium | 35% – below 65% |
| High | 65% or above |

*Note: These risk thresholds are illustrative design thresholds and are not independently validated decision boundaries.*

---

## 📂 Project Structure

```text
LandGuard-AI/
│
├── backend/
│   ├── app/
│   │   ├── routes/
│   │   │   ├── actions.py
│   │   │   ├── predictions.py
│   │   │   └── projects.py
│   │   │
│   │   ├── __init__.py
│   │   ├── database.py
│   │   ├── main.py
│   │   ├── schemas.py
│   │   └── services.py
│   │
│   ├── saved_models/
│   │   ├── delay_pipeline.joblib
│   │   └── metrics.json
│   │
│   ├── requirements.txt
│   ├── train_model.py
│   └── seed_demo.py
│
├── dataset/
│   └── land_acquisition_delay_synthetic_dataset.csv
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── main.jsx
│   │
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
├── tests/
│   └── test_api.py
│
├── .gitignore
└── README.md
```

---

## ⚙️ Installation & Setup

Follow these steps to run LandGuard-AI locally.

### Prerequisites

Make sure you have the following installed:

- Python 3.10 or above
- Node.js 18 or above
- npm
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/vidhi-somani/LandGuard-AI.git
```

Navigate to the project directory:

```bash
cd LandGuard-AI
```

### 2. Set Up the Backend

Navigate to the backend directory:

```bash
cd backend
```

Create a Python virtual environment:

**Windows:**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**Linux/macOS:**
```bash
python -m venv .venv
source .venv/bin/activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

### 3. Train the Machine Learning Model

Run the training script from inside the `backend` directory:

```bash
python train_model.py
```

This generates the following files inside `backend/saved_models/`:

- `delay_pipeline.joblib` – Trained machine learning pipeline.
- `metrics.json` – Model evaluation metrics and training metadata.

### 4. Add Demo Data (Optional)

To populate the application with sample projects:

```bash
python seed_demo.py 30
```

This creates up to 30 demo projects using records from the synthetic dataset.

### 5. Start the Backend Server

Run:

```bash
uvicorn app.main:app --reload --port 8000
```

The backend will be available at:

```text
http://localhost:8000
```

Interactive API documentation:

```text
http://localhost:8000/docs
```

### 6. Set Up the Frontend

Open a **new terminal** and navigate to the frontend directory from the project root:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

The frontend will be available at:

```text
http://localhost:5173
```

You can now access LandGuard-AI through your browser.

---

## 🔗 API Endpoints

The backend provides RESTful APIs through FastAPI.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Check backend and model status |
| GET | `/api/meta` | Retrieve supported project categories and metadata |
| GET | `/api/model` | Retrieve model information and evaluation metrics |
| GET | `/api/dashboard/summary` | Retrieve dashboard statistics |
| GET | `/api/projects` | Retrieve all projects |
| POST | `/api/projects` | Create a new project |
| GET | `/api/projects/{id}` | Retrieve project details |
| PUT | `/api/projects/{id}` | Update project information |
| DELETE | `/api/projects/{id}` | Delete a project |
| POST | `/api/predict` | Predict delay risk for a project |
| POST | `/api/projects/{id}/predict` | Generate a project-specific prediction |
| POST | `/api/predict/batch` | Perform batch predictions using CSV |
| GET | `/api/predictions` | Retrieve prediction history |
| GET | `/api/export/predictions.csv` | Export prediction records |
| GET | `/api/actions` | Retrieve follow-up actions |
| POST | `/api/actions` | Create a follow-up action |
| PUT | `/api/actions/{id}` | Update an action's status |

---

## 🧪 Testing

The project includes automated API tests using Pytest and FastAPI's TestClient.

From the project root, run:

```bash
cd backend
python -m pytest ../tests
```

The tests cover:

- Backend health and model availability.
- Valid and invalid prediction inputs.
- Project creation and management.
- Prediction history.
- Follow-up action management.
- Batch CSV validation and prediction.
- CSV export functionality.
- Handling of missing trained models.

---

## ⚠️ Dataset & Model Limitations

**Important:** The current dataset used in LandGuard-AI is synthetic (simulated), not collected from actual land acquisition projects.

The model demonstrates an end-to-end machine learning workflow, including preprocessing, training, evaluation, and prediction.

Consequently:

- Model evaluation metrics should not be interpreted as evidence of real-world predictive accuracy.
- Predicted probabilities are experimental estimates based on patterns in the synthetic dataset.
- Risk thresholds are illustrative and have not been validated for operational decision-making.
- The factors to review are rule-based indicators derived from project inputs; they do not establish causation.

Real-world deployment would require representative historical land acquisition data, further model validation, and domain-specific evaluation.

---

## 🔮 Future Enhancements

Potential improvements include:

- User authentication and role-based access control.
- SHAP-based model explainability.
- PDF project reports.
- Delay duration prediction using regression models.
- Global prediction history and action management pages.
- PostgreSQL integration for scalable data storage.
- Model validation using real-world land acquisition datasets.

---

## ⭐ Support

If you find this project interesting, consider giving the repository a star!

Your feedback and suggestions are always welcome.

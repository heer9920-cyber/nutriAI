# NutriAI 🥗 — Personalized Diet Recommendation System

NutriAI is a state-of-the-art Web Application designed to deliver highly personalized diet recommendations and health metrics utilizing Machine Learning algorithms. 

The system leverages three different ML techniques to offer balanced, tailored, and content-rich meal suggestions:
1. **K-Nearest Neighbors (KNN)** (Cosine Similarity) — Matches meal nutritional targets to user calorie/macronutrient needs.
2. **Decision Tree Classifier** — Classifies the user's metabolic profile into Weight Loss, Weight Gain, or Balanced Diet categories.
3. **TF-IDF Vector Space Model** — Filters recipes based on raw ingredient text and custom food/cuisine preferences.

---

## 🚀 Live Deployment on Render

This repository is pre-configured for automated, single-click deployment on **[Render](https://render.com/)** using the included `render.yaml` Blueprint file.

### Steps to Deploy:
1. Sign up or log into **[Render](https://dashboard.render.com/)**.
2. Click **New** (top right) -> **Blueprint**.
3. Connect your GitHub repository `nutriAI` (https://github.com/heer9920-cyber/nutriAI).
4. Render will automatically parse `render.yaml` and configure:
   - **Service Type:** Web Service
   - **Environment:** Python
   - **Build Command:** `pip install -r backend/requirements.txt`
   - **Start Command:** `gunicorn --bind 0.0.0.0:$PORT backend.app:app`
5. Click **Approve** / **Deploy**. Once the build finishes, your app will be live on a secure `https://...onrender.com` URL!

---

## 💻 Local Setup & Execution

### Prerequisites:
- Python 3.10+
- Git

### Quick Start (Windows):
Simply double-click the **`start.bat`** script in the project root. It will:
1. Create a Python virtual environment (`.venv`).
2. Install all necessary dependencies from `backend/requirements.txt`.
3. Launch the Flask API server.
4. Open the web interface in your default browser.

### Manual Setup (All OS):
1. **Clone the repository:**
   ```bash
   git clone https://github.com/heer9920-cyber/nutriAI.git
   cd nutriAI
   ```
2. **Create and activate a Virtual Environment:**
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS/Linux:
   source .venv/bin/activate
   ```
3. **Install Dependencies:**
   ```bash
   pip install -r backend/requirements.txt
   ```
4. **Run the Flask application:**
   ```bash
   python backend/app.py
   ```
5. Open your browser and navigate to **`http://localhost:5000`**.

---

## 🛠️ Project Structure
```
nutriAI/
├── backend/
│   ├── app.py                # Flask Server serving backend endpoints & frontend static files
│   ├── health.py             # Biological formula computations (BMI, BMR, Macros, Water, etc.)
│   ├── recommendation.py     # Main ML Recommender Engine (KNN, Decision Tree, TF-IDF)
│   └── requirements.txt      # Python dependencies (Flask, Pandas, scikit-learn, Gunicorn)
├── frontend/
│   ├── index.html            # Premium glassmorphic user interface
│   ├── style.css             # Vanilla CSS containing high-end visual styles
│   └── app.js                # Frontend router, multi-step forms, and API communication logic
├── archive (2)/
│   └── archive (1)/
│       └── healthy_diet_dataset.csv  # Cleaned ML recommendation dataset (20MB)
├── render.yaml               # Infrastructure-as-code Blueprint config for Render deployment
└── .gitignore                # Optimized Git rules for codebases containing large datasets
```

---

## 📄 License
This project is open-source and available under the MIT License.

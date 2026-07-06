# Resistance → Voltage ANN Predictor (Web App)

A Flask website that serves your trained Keras ANN model. Users enter a
resistance value (kΩ) and get predicted Vr, Vg, Vb voltages.

## Folder structure

```
resistance_voltage_app/
├── app.py
├── requirements.txt
├── save_assets_colab.py      <- run this in Colab first
├── model/
│   ├── resistance_to_voltage_ANN.keras
│   ├── scaler_X.pkl
│   └── scaler_y.pkl
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── script.js
```

## Step-by-step

### 1. Export lightweight model files from Colab
Run `export_lightweight_model.py` (paste its contents into a new cell at
the end of your training notebook, after `model`, `scaler_X`, and
`scaler_y` already exist). This downloads two small files:
- `model_weights.npz` (just the numbers — a few hundred KB)
- `scaler_info.json` (tiny)

Move both into the `model/` folder here. **You do NOT need to download
the `.keras` file or the old `.pkl` scaler files anymore** — this new
version doesn't use TensorFlow or scikit-learn at all, so those aren't
needed at runtime.

**Why this works:** your model is just 6 Dense layers doing
`output = activation(input · weights + bias)`. TensorFlow is a huge
library built mainly for *training* models — once trained, running
predictions is simple enough to redo directly in NumPy, which is a tiny
fraction of the size. This avoids memory/timeout crashes on free hosting
tiers and avoids Vercel's function size limits entirely.

### 2. Install dependencies (now much smaller/faster)
```bash
cd resistance_voltage_app
python -m venv venv
venv\Scripts\activate      # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
```

### 3. Run locally
```bash
python app.py
```
Open **http://localhost:5000**.

### 4. Deploy

**Option A: Render** (already set up, same as before)
- Push to GitHub, connect the repo on render.com
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`
- Free tier should now work fine — no more TensorFlow memory/timeout issues.

**Option B: Vercel**
1. Push this project to GitHub (if not already).
2. Go to https://vercel.com → sign in with GitHub → **Add New → Project**.
3. Select your repo.
4. Vercel should auto-detect the Python runtime via `vercel.json` (already
   included in this project).
5. Leave build settings as default — click **Deploy**.
6. Vercel gives you a live URL like `https://your-project.vercel.app`.

Since the whole app is now ~20MB instead of 500MB+, either platform's
free tier should handle it comfortably.

### Notes for your patent documentation
- Keep a copy of `model_weights.npz` and `scaler_info.json` alongside
  your original `.keras` model and notebook — these are the exact
  numbers your deployed website uses to predict.
- The `/predict` endpoint interface is unchanged:
  `POST /predict {"resistances": [10, 50]}`.

**PythonAnywhere (free tier)**
1. Upload the folder via their file manager or git clone.
2. Set up a Flask web app pointing to `app.py`.
3. Install requirements in their bash console.

**Railway.app** works similarly to Render, also free-tier friendly.

### Notes for your patent documentation
- Keep a copy of the exact `.keras` model file and scaler `.pkl` files
  used, since minor retraining changes predictions.
- The `/predict` endpoint is a clean interface you can point to directly
  in documentation/screenshots: `POST /predict {"resistances": [10, 50]}`.

# === RUN THIS IN COLAB, AFTER TRAINING (model, scaler_X, scaler_y already exist) ===
# This extracts just the raw numbers your model needs to make predictions,
# so the website never needs to install TensorFlow or scikit-learn at all.

import numpy as np
import json

# --- 1. Extract every Dense layer's weights and biases ---
weights_data = {}
for i, layer in enumerate(model.layers):
    w, b = layer.get_weights()
    weights_data[f"W{i}"] = w
    weights_data[f"b{i}"] = b

np.savez("model_weights.npz", **weights_data)
print(f"Saved {len(model.layers)} layers to model_weights.npz")

# --- 2. Extract scaler min/max values (this is all MinMaxScaler actually needs) ---
scaler_info = {
    "X_min": scaler_X.data_min_.tolist(),
    "X_max": scaler_X.data_max_.tolist(),
    "y_min": scaler_y.data_min_.tolist(),
    "y_max": scaler_y.data_max_.tolist(),
}
with open("scaler_info.json", "w") as f:
    json.dump(scaler_info, f)

print("Saved scaler_info.json")

# --- 3. Download both files ---
from google.colab import files
files.download("model_weights.npz")
files.download("scaler_info.json")

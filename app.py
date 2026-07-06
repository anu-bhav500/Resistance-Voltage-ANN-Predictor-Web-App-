"""
Flask backend for the Resistance -> Voltage ANN model.

Runs inference using plain NumPy instead of TensorFlow — the model's
architecture is just dense layers with ReLU/linear activations, so we
replay that math directly from the exported weights. This keeps the
whole app under ~20MB total, instead of 500MB+ with TensorFlow, so it
deploys cleanly on any free-tier host (Render, Vercel, etc.) without
hitting memory or bundle-size limits.
"""

from flask import Flask, request, jsonify, render_template
import numpy as np
import json
import os

app = Flask(__name__)

MODEL_DIR = os.path.join(os.path.dirname(__file__), "model")

# --- Load weights + scaler info once, at startup ---
_weights = np.load(os.path.join(MODEL_DIR, "model_weights.npz"))

with open(os.path.join(MODEL_DIR, "scaler_info.json")) as f:
    _scaler = json.load(f)

X_MIN = np.array(_scaler["X_min"])
X_MAX = np.array(_scaler["X_max"])
Y_MIN = np.array(_scaler["y_min"])
Y_MAX = np.array(_scaler["y_max"])

# Number of Dense layers (each has a Wn and bn entry)
N_LAYERS = len(_weights.files) // 2

print(f"Loaded {N_LAYERS} layers and scaler info successfully.")


def _relu(x):
    return np.maximum(0, x)


def _predict_scaled(log_r_scaled):
    """Run the forward pass through all Dense layers manually."""
    a = log_r_scaled
    for i in range(N_LAYERS):
        w = _weights[f"W{i}"]
        b = _weights[f"b{i}"]
        z = a @ w + b
        # ReLU on every hidden layer, linear on the final output layer
        a = _relu(z) if i < N_LAYERS - 1 else z
    return a


def predict_voltages(r_values):
    r_array = np.array(r_values, dtype=float)
    log_r = np.log(r_array).reshape(-1, 1)

    # Min-max scale input the same way MinMaxScaler did during training
    x_scaled = (log_r - X_MIN) / (X_MAX - X_MIN)

    y_scaled = _predict_scaled(x_scaled)

    # Inverse-transform the output back to real voltages
    y = y_scaled * (Y_MAX - Y_MIN) + Y_MIN
    return y


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json(force=True)
        r_values = data.get("resistances", [])

        if not r_values:
            return jsonify({"error": "No resistance values provided"}), 400

        r_array = np.array(r_values, dtype=float)
        if np.any(r_array <= 0):
            return jsonify({"error": "Resistance values must be positive (kΩ)"}), 400

        pred_voltages = predict_voltages(r_values)

        results = []
        for r, v in zip(r_values, pred_voltages):
            results.append({
                "R": r,
                "Vr": round(float(v[0]), 4),
                "Vg": round(float(v[1]), 4),
                "Vb": round(float(v[2]), 4),
            })

        return jsonify({"predictions": results})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)

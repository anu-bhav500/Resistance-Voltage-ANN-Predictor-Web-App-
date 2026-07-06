# === RUN THIS IN COLAB, AT THE END OF YOUR EXISTING NOTEBOOK ===
# (After model.fit and after scaler_X / scaler_y have been created)

import pickle

# Save the model (you already do this — keep it)
model.save('resistance_to_voltage_ANN.keras')

# Save the scalers — REQUIRED so the website preprocesses inputs identically
with open('scaler_X.pkl', 'wb') as f:
    pickle.dump(scaler_X, f)

with open('scaler_y.pkl', 'wb') as f:
    pickle.dump(scaler_y, f)

print("Saved: resistance_to_voltage_ANN.keras, scaler_X.pkl, scaler_y.pkl")

# Download all three files to your computer
from google.colab import files
files.download('resistance_to_voltage_ANN.keras')
files.download('scaler_X.pkl')
files.download('scaler_y.pkl')

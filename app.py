from flask import Flask, request, jsonify, render_template
import joblib
import pandas as pd
import os
from flask import Flask

app = Flask(__name__)

# Load models safely
MODEL_PATH = 'models/best_model.joblib'
PREPROCESSOR_PATH = 'models/preprocessor.joblib'
METRICS_PATH = 'models/model_metrics.csv'

model = None
preprocessor = None
metrics_df = None

if os.path.exists(MODEL_PATH) and os.path.exists(PREPROCESSOR_PATH):
    model = joblib.load(MODEL_PATH)
    preprocessor = joblib.load(PREPROCESSOR_PATH)
    
if os.path.exists(METRICS_PATH):
    metrics_df = pd.read_csv(METRICS_PATH)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    metrics = []
    if metrics_df is not None:
        metrics = metrics_df.to_dict('records')
    return render_template('dashboard.html', metrics=metrics)

@app.route('/predict', methods=['POST'])
def predict():
    if model is None or preprocessor is None:
        return jsonify({'error': 'Model not trained or missing. Pls check models folder.'}), 500
        
    try:
        data = request.json
        # Convert to DataFrame
        # Required columns: ph, Hardness, Solids, Chloramines, Sulfate, Conductivity, Organic_carbon, Trihalomethanes, Turbidity
        features = [
            float(data.get('ph', 0)),
            float(data.get('Hardness', 0)),
            float(data.get('Solids', 0)),
            float(data.get('Chloramines', 0)),
            float(data.get('Sulfate', 0)),
            float(data.get('Conductivity', 0)),
            float(data.get('Organic_carbon', 0)),
            float(data.get('Trihalomethanes', 0)),
            float(data.get('Turbidity', 0))
        ]
        
        feature_cols = ['ph', 'Hardness', 'Solids', 'Chloramines', 'Sulfate', 'Conductivity', 'Organic_carbon', 'Trihalomethanes', 'Turbidity']
        input_df = pd.DataFrame([features], columns=feature_cols)
        
        # Preprocess
        processed_input = preprocessor.transform(input_df)
        
        # Predict
        prediction = model.predict(processed_input)[0]
        prediction_proba = model.predict_proba(processed_input)[0]
        
        # Determine confidence score and text result
        is_potable = bool(prediction == 1)
        confidence = float(max(prediction_proba) * 100)
        
        return jsonify({
            'success': True,
            'potable': is_potable,
            'confidence': round(confidence, 2)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

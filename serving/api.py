import sys
import os
import pandas as pd
import joblib
from fastapi import FastAPI, BackgroundTasks, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional

# Add project root to path to import scripts
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from scripts.features import preprocess_features
from scripts.model_utils import FraudDetectionSystem

app = FastAPI(title="Fraud Detection API")

# Global variables
system = None
encoders = None
ARTIFACTS_DIR = os.path.join(os.path.dirname(__file__), '../artifacts')
DATA_DIR = os.path.join(os.path.dirname(__file__), '../data')
RETRAIN_THRESHOLD_K = 100  # Retrain every 100 feedbacks for demo purposes
SCRIPTS_DIR = os.path.join(os.path.dirname(__file__), '../scripts')

class TransactionInput(BaseModel):
    transaction_id: str
    email: Optional[str] = None
    amount: float
    distance_from_home: float
    transaction_hour: int
    velocity_last_hour: Optional[str] = "{'num_transactions': 0, 'total_amount': 0}"
    merchant_category: str
    merchant_type: str
    country: str
    city_size: str
    card_type: str
    card_present: bool
    weekend_transaction: bool
    high_risk_merchant: bool
    channel: str
    # Add other fields as necessary, ensuring they match feature engineering expectations

class FeedbackInput(BaseModel):
    transaction_id: str
    features: Dict[str, Any]
    feature_engineering_input: Dict[str, Any] # Original raw data to save to csv
    prediction: int
    feedback: bool # True if Fraud, False if Legitimate (Or: Correct/Incorrect?)
    # "validation/correction utilisateur" -> user confirms if it IS fraud or NOT.
    # Let's assume input is the TRUE label: 1 (Fraud) / 0 (Legit)
    true_label: int

def load_system():
    global system, encoders
    print("Loading models...")
    try:
        sys_obj = FraudDetectionSystem()
        sys_obj.load(ARTIFACTS_DIR)
        system = sys_obj
        encoders = joblib.load(os.path.join(ARTIFACTS_DIR, 'encoders.pkl'))
        print("Models loaded successfully.")
    except Exception as e:
        print(f"Error loading models: {e}")
        # Initialize empty if files missing (first run behavior?)
        # For now, we expect files to exist.

@app.on_event("startup")
def startup_event():
    load_system()

def retrain_model():
    print("Triggering retraining...")
    # Call the train script (this is a simplified approach, ideally use a queue/worker)
    import subprocess
    train_script = os.path.join(SCRIPTS_DIR, 'train.py')
    
    # We run it as a subprocess
    try:
        # Assuming python is in path
        result = subprocess.run(["python", train_script], capture_output=True, text=True)
        if result.returncode == 0:
            print("Retraining successful.")
            print(result.stdout)
            load_system() # Reload new model
        else:
            print("Retraining failed.")
            print(result.stderr)
    except Exception as e:
        print(f"Error executing training script: {e}")

@app.post("/predict")
def predict(transaction: TransactionInput):
    if system is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    # Convert input to DataFrame
    data_dict = transaction.dict()
    df = pd.DataFrame([data_dict])
    
    # Preprocess
    # We must handle the fact that features.py expects raw data columns.
    # The input model should match what features.py 'preprocess_features' expects.
    # 'velocity_last_hour' is passed as string in input.
    
    X, _, _ = preprocess_features(df, is_training=False, encoders=encoders)
    
    # Predict
    prob = system.predict_proba(X)[0][1] # Probability of Class 1 (Fraud)
    pred_class = int(prob >= 0.5)
    
    return {
        "transaction_id": transaction.transaction_id,
        "fraud_score": float(prob),
        "is_fraud": pred_class,
        "risk_level": "Critical" if prob >= 0.8 else ("High" if prob >= 0.5 else "Low")
    }

@app.post("/feedback")
def feedback(data: FeedbackInput, background_tasks: BackgroundTasks):
    # Save feedback to prod_data.csv
    # We need to save the features + true_label
    # Ideally we save the TRANSFORMED features or the RAW data?
    # prompt: "Ajoute une ligne à prod_data.csv" -> "comparer ref_data et prod_data"
    # ref_data has transformed features. So prod_data should probably have transformed features too?
    # or both raw?
    # Let's save RAW input + true_label. But wait, `ref_data.csv` was generated with TRANSFORMED features in train.py.
    # Consistency is key. `ref_data.csv` stores X_test (transformed).
    # So `prod_data.csv` should store transformed features.
    
    # Transform
    raw_df = pd.DataFrame([data.feature_engineering_input])
    # Ensure encoders are loaded
    if encoders is None:
         raise HTTPException(status_code=503, detail="Encoders not loaded")
         
    X, _, _ = preprocess_features(raw_df, is_training=False, encoders=encoders)
    
    # Add target and prediction
    X['target'] = data.true_label
    X['prediction'] = data.prediction
    
    # Append to prod_data.csv
    prod_file = os.path.join(DATA_DIR, 'prod_data.csv')
    
    # Load existing to check length or just append
    # If file doesn't exist, create with header
    header = not os.path.exists(prod_file)
    X.to_csv(prod_file, mode='a', header=header, index=False)
    
    # Check for retraining
    # Count lines (efficiently if possible, or just read)
    # For demo, reading is fine.
    try:
        # We can maintain a counter in memory too, but reading is stateless safe
        with open(prod_file) as f:
            count = sum(1 for line in f) - 1 # minus header
        
        if count > 0 and count % RETRAIN_THRESHOLD_K == 0:
            background_tasks.add_task(retrain_model)
            return {"message": "Feedback received. Retraining triggered.", "count": count}
            
    except Exception as e:
        print(f"Error checking retraining threshold: {e}")
        
    return {"message": "Feedback received", "count": count if 'count' in locals() else 0}

import pandas as pd
import os
import joblib
from sklearn.model_selection import train_test_split
from features import load_data, preprocess_features
from model_utils import FraudDetectionSystem

# Configuration
DATA_PATH = r"c:\Users\etulyon1\Desktop\Fraud\synthetic_fraud_data.csv"
ARTIFACTS_DIR = r"c:\Users\etulyon1\Desktop\Fraud\project\artifacts"
DATA_OUTPUT_DIR = r"c:\Users\etulyon1\Desktop\Fraud\project\data"

def main():
    print("Loading data...")
    # Load sample for speed if needed, but using full if feasible. 
    # Attempting full load. If too slow, user might need to adjust.
    # Reading first 100k rows for dev speed if file is huge (2.9GB is large).
    # 2.9GB might crash memory if not careful. Let's read a chunk.
    df = pd.read_csv(DATA_PATH, nrows=200000) 
    
    print(f"Data loaded: {df.shape}")
    
    print("Preprocessing data...")
    X, y, encoders = preprocess_features(df, is_training=True)
    
    # Save encoders for inference usage
    joblib.dump(encoders, f"{ARTIFACTS_DIR}/encoders.pkl")
    
    # Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("Training model...")
    system = FraudDetectionSystem(n_components=10)
    system.fit(X_train, y_train)
    
    print("Saving artifacts...")
    system.save(ARTIFACTS_DIR)
    
    # Save Reference Data (Test set with prediction)
    print("Generating ref_data.csv...")
    # Transform X_test to include embeddings? 
    # Prompt says "Générer ref_data.csv contenant les features transformées"
    # Usually for Evidently we need original features + target + prediction OR transformed features.
    # Given we do embedding, Drift on Embedding is interesting, but Drift on Raw features is also key.
    # I will save the PROCESSED features (X_test) + Target + Prediction.
    
    y_pred = system.predict(X_test)
    
    # Reconstruct dataframe for saving
    ref_df = pd.DataFrame(X_test, columns=X.columns)
    ref_df['target'] = y_test.values
    ref_df['prediction'] = y_pred
    
    ref_df.to_csv(f"{DATA_OUTPUT_DIR}/ref_data.csv", index=False)
    
    # Initialize prod_data.csv (empty or small sample)
    if not os.path.exists(f"{DATA_OUTPUT_DIR}/prod_data.csv"):
        # Create an empty df with same columns as ref_df
        pd.DataFrame(columns=ref_df.columns).to_csv(f"{DATA_OUTPUT_DIR}/prod_data.csv", index=False)
        
    print("Training pipeline completed successfully.")

if __name__ == "__main__":
    main()

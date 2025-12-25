import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder

def load_data(path):
    return pd.read_csv(path)

def preprocess_features(df, is_training=True, encoders=None):
    """
    Preprocesses the dataframe: select features, handle categoricals.
    """
    # Copy to avoid SettingWithCopyWarning
    df = df.copy()
    
    # Convert timestamp
    if 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Select useful numeric features (INITIAL list)
    numeric_features = [
        'amount', 'distance_from_home', 'transaction_hour'
    ]
    
    # Check if velocity_last_hour needs parsing
    if 'velocity_last_hour' in df.columns:
        import ast
        
        def parse_velocity(x):
            try:
                if isinstance(x, str):
                    d = ast.literal_eval(x)
                    return d.get('num_transactions', 0), d.get('total_amount', 0.0)
                return 0, 0.0
            except:
                return 0, 0.0
                
        # Apply parsing
        velocity_data = df['velocity_last_hour'].apply(parse_velocity)
        df['velocity_num_transactions'] = velocity_data.apply(lambda x: x[0])
        df['velocity_total_amount'] = velocity_data.apply(lambda x: x[1])
        
        numeric_features.extend(['velocity_num_transactions', 'velocity_total_amount'])
    
    categorical_features = [
        'merchant_category', 'merchant_type', 'country', 
        'city_size', 'card_type', 'card_present', 
        'weekend_transaction', 'high_risk_merchant', 'channel'
    ]
    
    # Ensure all columns exist, if missing fill with default/NaN
    for col in numeric_features + categorical_features:
        if col not in df.columns:
            df[col] = 0 if col in numeric_features else 'Unknown'

    # Handle Categoricals
    if is_training:
        encoders = {}
        for col in categorical_features:
            le = LabelEncoder()
            # Convert to string to handle mixed types safely
            df[col] = df[col].astype(str)
            df[col] = le.fit_transform(df[col])
            encoders[col] = le
    else:
        if encoders is None:
            raise ValueError("Encoders must be provided for inference.")
        for col in categorical_features:
            le = encoders.get(col)
            known_classes = set(le.classes_)
            df[col] = df[col].astype(str).apply(lambda x: x if x in known_classes else list(known_classes)[0])
            df[col] = le.transform(df[col])

    X = df[numeric_features + categorical_features]
    
    if 'is_fraud' in df.columns:
        y = df['is_fraud']
    else:
        y = None
        
    return X, y, encoders

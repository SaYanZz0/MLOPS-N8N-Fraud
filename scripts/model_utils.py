import joblib
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline

class FraudDetectionSystem:
    def __init__(self, n_components=5):
        self.scaler = StandardScaler()
        self.pca = PCA(n_components=n_components)
        self.model = RandomForestClassifier(n_estimators=50, max_depth=10, random_state=42, n_jobs=-1)
        
    def fit(self, X, y):
        # 1. Scale
        X_scaled = self.scaler.fit_transform(X)
        
        # 2. Embedding (PCA)
        X_pca = self.pca.fit_transform(X_scaled)
        
        # 3. Train Model
        self.model.fit(X_pca, y)
        
    def predict(self, X):
        X_scaled = self.scaler.transform(X)
        X_pca = self.pca.transform(X_scaled)
        return self.model.predict(X_pca)
    
    def predict_proba(self, X):
        X_scaled = self.scaler.transform(X)
        X_pca = self.pca.transform(X_scaled)
        return self.model.predict_proba(X_pca)
        
    def save(self, artifact_dir):
        joblib.dump(self.scaler, f"{artifact_dir}/scaler.pkl")
        joblib.dump(self.pca, f"{artifact_dir}/embedding.pkl")
        joblib.dump(self.model, f"{artifact_dir}/model.pkl")
        print(f"Artifacts saved to {artifact_dir}")

    def load(self, artifact_dir):
        self.scaler = joblib.load(f"{artifact_dir}/scaler.pkl")
        self.pca = joblib.load(f"{artifact_dir}/embedding.pkl")
        self.model = joblib.load(f"{artifact_dir}/model.pkl")

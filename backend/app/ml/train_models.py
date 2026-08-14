"""
Trains the two models described in the project brief's AI Detection Module:

1. Anomaly Detection -- unsupervised Isolation Forest over flow features,
   flags statistically unusual traffic without needing attack labels.
2. Intrusion Prediction / Attack Classification -- supervised XGBoost
   classifier that labels the anomaly with a predicted attack type and
   confidence, used for risk scoring.

Run directly:  python -m app.ml.train_models
Also auto-invoked once on API startup if no saved model is found.
"""
import os
import joblib
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from xgboost import XGBClassifier

from app.data.generate_synthetic_traffic import generate_dataset, FEATURE_COLUMNS, ATTACK_TYPES

MODEL_DIR = os.path.join(os.path.dirname(__file__), "saved_models")
os.makedirs(MODEL_DIR, exist_ok=True)

SCALER_PATH = os.path.join(MODEL_DIR, "scaler.joblib")
ISOFOREST_PATH = os.path.join(MODEL_DIR, "isolation_forest.joblib")
XGB_PATH = os.path.join(MODEL_DIR, "xgb_classifier.joblib")
LABEL_MAP_PATH = os.path.join(MODEL_DIR, "label_map.joblib")


def train_and_save(n_samples: int = 8000, verbose: bool = True):
    df = generate_dataset(n_total=n_samples, attack_ratio=0.35)
    X = df[FEATURE_COLUMNS].values
    y = df["label"].values

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # --- Unsupervised anomaly detector ---
    iso_forest = IsolationForest(
        n_estimators=200, contamination=0.35, random_state=42, n_jobs=-1
    )
    iso_forest.fit(X_scaled)

    # --- Supervised attack-type classifier ---
    label_map = {label: idx for idx, label in enumerate(ATTACK_TYPES)}
    y_encoded = np.array([label_map[label] for label in y])

    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
    )

    xgb_clf = XGBClassifier(
        n_estimators=250,
        max_depth=6,
        learning_rate=0.1,
        subsample=0.9,
        colsample_bytree=0.9,
        objective="multi:softprob",
        num_class=len(ATTACK_TYPES),
        eval_metric="mlogloss",
        random_state=42,
    )
    xgb_clf.fit(X_train, y_train)

    if verbose:
        preds = xgb_clf.predict(X_test)
        print(classification_report(y_test, preds, target_names=ATTACK_TYPES))

    joblib.dump(scaler, SCALER_PATH)
    joblib.dump(iso_forest, ISOFOREST_PATH)
    joblib.dump(xgb_clf, XGB_PATH)
    joblib.dump(label_map, LABEL_MAP_PATH)

    if verbose:
        print(f"Models saved to {MODEL_DIR}")

    return scaler, iso_forest, xgb_clf, label_map


def models_exist() -> bool:
    return all(os.path.exists(p) for p in [SCALER_PATH, ISOFOREST_PATH, XGB_PATH, LABEL_MAP_PATH])


if __name__ == "__main__":
    train_and_save()

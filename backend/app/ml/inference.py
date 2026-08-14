import joblib
import numpy as np

from app.data.generate_synthetic_traffic import FEATURE_COLUMNS, ATTACK_TYPES
from app.ml.train_models import (
    SCALER_PATH, ISOFOREST_PATH, XGB_PATH, LABEL_MAP_PATH, models_exist, train_and_save,
)

_scaler = None
_iso_forest = None
_xgb_clf = None
_label_map = None
_inv_label_map = None


def load_models():
    global _scaler, _iso_forest, _xgb_clf, _label_map, _inv_label_map
    if not models_exist():
        train_and_save(verbose=False)

    _scaler = joblib.load(SCALER_PATH)
    _iso_forest = joblib.load(ISOFOREST_PATH)
    _xgb_clf = joblib.load(XGB_PATH)
    _label_map = joblib.load(LABEL_MAP_PATH)
    _inv_label_map = {v: k for k, v in _label_map.items()}


def _ensure_loaded():
    if _scaler is None:
        load_models()


def score_traffic(features: dict) -> dict:
    """
    features: dict with keys matching FEATURE_COLUMNS
    returns: dict with is_anomaly, anomaly_score, predicted_attack_type,
             attack_confidence, risk_score (0-100)
    """
    _ensure_loaded()

    x = np.array([[features.get(col, 0.0) for col in FEATURE_COLUMNS]], dtype=float)
    x_scaled = _scaler.transform(x)

    # Isolation Forest: -1 = anomaly, 1 = normal. decision_function: higher = more normal.
    raw_pred = _iso_forest.predict(x_scaled)[0]
    raw_score = _iso_forest.decision_function(x_scaled)[0]
    is_anomaly = bool(raw_pred == -1)
    # Normalize anomaly score to 0-1 (higher = more anomalous)
    anomaly_score = float(np.clip(0.5 - raw_score, 0, 1))

    # XGBoost attack classification + confidence
    probs = _xgb_clf.predict_proba(x_scaled)[0]
    pred_idx = int(np.argmax(probs))
    predicted_attack_type = _inv_label_map[pred_idx]
    attack_confidence = float(probs[pred_idx])

    if predicted_attack_type == "Normal" and not is_anomaly:
        risk_score = float(np.clip(anomaly_score * 40, 0, 100))
    else:
        risk_score = float(np.clip((anomaly_score * 50) + (attack_confidence * 50), 0, 100))
        is_anomaly = True if predicted_attack_type != "Normal" else is_anomaly

    return {
        "is_anomaly": is_anomaly,
        "anomaly_score": round(anomaly_score, 4),
        "predicted_attack_type": predicted_attack_type,
        "attack_confidence": round(attack_confidence, 4),
        "risk_score": round(risk_score, 2),
    }


def severity_from_risk(risk_score: float) -> str:
    if risk_score >= 80:
        return "critical"
    if risk_score >= 55:
        return "high"
    if risk_score >= 30:
        return "medium"
    return "low"

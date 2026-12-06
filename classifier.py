"""
classifier.py
=============
Loads the TRAINED vectorizer + model that the notebook saved in `models/`
and classifies new text. Used by:
  * the Streamlit app (app.py)
  * the last section of the notebook (to prove the saved model works)

Nothing here is hardcoded: every prediction comes from the trained model.
"""

import json
from pathlib import Path

import joblib

import preprocessing as pp
from edit_distance import find_lookalikes


class SpamClassifier:
    def __init__(self, model_dir="models"):
        base = Path(model_dir)
        if not base.is_absolute():
            base = Path(__file__).resolve().parent / base
        files = {
            "vectorizer": base / "tfidf_vectorizer.joblib",
            "model": base / "spam_model.joblib",
            "info": base / "model_info.json",
        }
        missing = [p.name for p in files.values() if not p.exists()]
        if missing:
            raise FileNotFoundError(
                f"Missing {missing} in '{base}'. Run all cells of spam_detection.ipynb first "
                "(the last section saves the trained model)."
            )
        self.vectorizer = joblib.load(files["vectorizer"])
        self.model = joblib.load(files["model"])
        with open(files["info"], encoding="utf-8") as f:
            self.info = json.load(f)
        self.config = self.info["preprocessing_config"]       # SAME cleaning as training
        self.threshold = self.info.get("decision_threshold", 0.5)

    def predict(self, text):
        """Classify one message. Returns a dictionary with everything the UI needs."""
        cleaned = pp.clean_text(text, **self.config)           # identical to training
        features = self.vectorizer.transform([cleaned])        # vectorizer was fitted on TRAIN only
        p_spam = float(self.model.predict_proba(features)[0, 1])
        is_spam = p_spam >= self.threshold
        return {
            "text": text,
            "label": "SPAM" if is_spam else "HAM",
            "spam_probability": p_spam,
            "confidence": p_spam if is_spam else 1.0 - p_spam,  # probability of the predicted class
            "clean_text": cleaned,
            "empty_after_cleaning": cleaned.strip() == "",
            "lookalikes": find_lookalikes(text),                # bonus: edit-distance check
        }

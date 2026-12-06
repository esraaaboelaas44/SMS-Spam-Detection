"""
Pytest tests for the FastAPI backend.
Run with: pytest tests/ -v
"""
import pytest
from fastapi.testclient import TestClient
from main import app


client = TestClient(app)


def test_health_endpoint():
    """GET /api/health returns status and model_loaded."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "model_loaded" in data
    assert isinstance(data["model_loaded"], bool)


def test_model_info_endpoint():
    """GET /api/model-info returns model metadata."""
    response = client.get("/api/model-info")
    assert response.status_code == 200
    data = response.json()
    assert "model_name" in data
    assert "test_metrics_spam_class" in data
    assert data["model_name"] == "Linear SVM (calibrated)"
    assert "Precision" in data["test_metrics_spam_class"]
    assert "Recall" in data["test_metrics_spam_class"]
    assert "F1" in data["test_metrics_spam_class"]


def test_examples_endpoint():
    """GET /api/examples returns 12 examples."""
    response = client.get("/api/examples")
    assert response.status_code == 200
    data = response.json()
    assert "examples" in data
    assert len(data["examples"]) == 12
    # Check structure
    for ex in data["examples"]:
        assert "id" in ex
        assert "category" in ex
        assert "label_hint" in ex
        assert "text" in ex
        assert ex["label_hint"] in ("SPAM", "HAM")


def test_predict_spam_example():
    """POST /api/predict with a clear spam message returns SPAM."""
    spam_text = "WINNER!! You have won a £5000 prize. Call 08001234567 now to claim."
    response = client.post("/api/predict", json={"text": spam_text})
    assert response.status_code == 200
    data = response.json()
    assert data["label"] == "SPAM"
    assert data["spam_probability"] > 0.5
    assert data["confidence"] > 0.5
    assert "clean_text" in data
    assert "signals" in data
    assert "highlights" in data
    assert "token_counts" in data
    assert data["signals"]["phone_numbers"] >= 1
    assert data["signals"]["money_amounts"] >= 1


def test_predict_ham_example():
    """POST /api/predict with a clear ham message returns HAM."""
    ham_text = "Hey, are we still meeting for coffee tomorrow? Let me know."
    response = client.post("/api/predict", json={"text": ham_text})
    assert response.status_code == 200
    data = response.json()
    assert data["label"] == "HAM"
    assert data["spam_probability"] < 0.5
    assert data["confidence"] > 0.5


def test_predict_empty_text():
    """POST /api/predict with empty text returns 422."""
    response = client.post("/api/predict", json={"text": ""})
    assert response.status_code == 422


def test_predict_whitespace_only():
    """POST /api/predict with whitespace only returns 422."""
    response = client.post("/api/predict", json={"text": "   \n\t  "})
    assert response.status_code == 422


def test_predict_too_long():
    """POST /api/predict with >2000 chars returns 422."""
    long_text = "x" * 2001
    response = client.post("/api/predict", json={"text": long_text})
    assert response.status_code == 422


def test_predict_signals_structure():
    """Verify signals object has all expected fields."""
    text = "URGENT! Call 09061234567 now. £500 reward at www.example.com"
    response = client.post("/api/predict", json={"text": text})
    assert response.status_code == 200
    data = response.json()
    sigs = data["signals"]
    assert "phone_numbers" in sigs
    assert "money_amounts" in sigs
    assert "urls" in sigs
    assert "emails" in sigs
    assert "all_caps_words" in sigs
    assert "exclamation_marks" in sigs
    assert "digit_count" in sigs
    assert isinstance(sigs["all_caps_words"], list)
    assert sigs["phone_numbers"] >= 1
    assert sigs["money_amounts"] >= 1
    assert sigs["urls"] >= 1
    assert sigs["exclamation_marks"] >= 1


def test_predict_highlights_structure():
    """Verify highlights have start, end, type, text."""
    text = "Call 09061234567 now!"
    response = client.post("/api/predict", json={"text": text})
    assert response.status_code == 200
    data = response.json()
    highlights = data["highlights"]
    assert isinstance(highlights, list)
    for h in highlights:
        assert "start" in h
        assert "end" in h
        assert "type" in h
        assert "text" in h
        assert isinstance(h["start"], int)
        assert isinstance(h["end"], int)
        assert h["start"] < h["end"]
        assert h["type"] in ("phone", "money", "url", "email", "caps", "exclamation")


def test_predict_highlights_content_matches():
    """Verify each highlight's text[start:end] matches the highlighted substring and type."""
    test_cases = [
        ("Call 09061234567 now!", "phone"),
        ("WINNER!! You won £500.", "money"),
        ("Visit www.example.com now", "url"),
        ("Email me at test@example.com", "email"),
        ("URGENT: Call now!", "caps"),
        ("Hey!", "exclamation"),
    ]
    for text, expected_type in test_cases:
        response = client.post("/api/predict", json={"text": text})
        assert response.status_code == 200
        data = response.json()
        highlights = data["highlights"]
        # Find highlights of the expected type
        matching = [h for h in highlights if h["type"] == expected_type]
        assert matching, f"Expected highlight type '{expected_type}' in: {text}"
        for h in matching:
            start, end = h["start"], h["end"]
            extracted = text[start:end]
            assert extracted == h["text"], f"Highlight text mismatch: got '{h['text']}', text[{start}:{end}]='{extracted}'"
            assert extracted, f"Highlight text is empty for {expected_type} at {start}:{end}"


def test_predict_token_counts():
    """Verify token_counts has before/after cleaning."""
    text = "WINNER! Call 09061234567 for £500 prize."
    response = client.post("/api/predict", json={"text": text})
    assert response.status_code == 200
    data = response.json()
    tc = data["token_counts"]
    assert "before_cleaning" in tc
    assert "after_cleaning" in tc
    assert isinstance(tc["before_cleaning"], int)
    assert isinstance(tc["after_cleaning"], int)
    assert tc["before_cleaning"] > 0
    # After cleaning should have placeholder tokens
    assert tc["after_cleaning"] > 0
"""
FastAPI backend for SMS Spam Detector.
Provides REST API for classification, model info, examples, and health checks.
"""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator

from classifier import SpamClassifier
import examples
import backend.signals as signals


# ---------- Global classifier instance (lazy-loaded) ----------
classifier: SpamClassifier | None = None
model_load_error: str | None = None


def get_classifier() -> SpamClassifier:
    """Get or create the classifier instance."""
    global classifier, model_load_error
    if classifier is None:
        try:
            classifier = SpamClassifier("models")
            model_load_error = None
        except FileNotFoundError as e:
            model_load_error = str(e)
            raise HTTPException(
                status_code=503,
                detail="Model files not found. Run the training notebook (spam_detection.ipynb) first to generate models/."
            )
        except Exception as e:
            model_load_error = str(e)
            raise HTTPException(
                status_code=500,
                detail="Failed to load model."
            )
    return classifier


# ---------- Pydantic Models ----------
class PredictRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000, description="SMS message to classify")

    @field_validator("text")
    @classmethod
    def text_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Text must not be empty or whitespace only")
        return v


class PredictResponse(BaseModel):
    label: str
    spam_probability: float
    confidence: float
    clean_text: str
    empty_after_cleaning: bool
    lookalikes: list[list]
    signals: dict
    highlights: list[dict]
    token_counts: dict


class ModelInfoResponse(BaseModel):
    model_name: str
    best_params: dict
    preprocessing_recipe: str
    preprocessing_config: dict
    decision_threshold: float
    label_map: dict
    test_metrics_spam_class: dict
    cv_metrics_spam_class: dict
    n_messages_after_dedup: int
    n_train: int
    n_test: int
    sklearn_version: str


class ExampleItem(BaseModel):
    id: int
    category: str
    label_hint: str
    text: str


class ExamplesResponse(BaseModel):
    examples: list[ExampleItem]


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool


class ErrorResponse(BaseModel):
    detail: str


# ---------- Lifespan ----------
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: pre-load the model
    try:
        get_classifier()
    except HTTPException:
        pass  # Model not found, will error on first request
    yield
    # Shutdown: nothing to clean up


# ---------- FastAPI App ----------
app = FastAPI(
    title="SMS Spam Detector API",
    version="1.0.0",
    description="Classify SMS messages as spam or ham using a trained Linear SVM model.",
    lifespan=lifespan,
)

# CORS for frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- Exception Handlers ----------
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    # Log the error (in production, use proper logging)
    print(f"Unhandled error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


# ---------- Endpoints ----------
@app.get("/api/health", response_model=HealthResponse)
async def health():
    """Health check endpoint."""
    clf = None
    try:
        clf = get_classifier()
    except HTTPException:
        pass
    return HealthResponse(
        status="ok",
        model_loaded=clf is not None
    )


@app.get("/api/model-info", response_model=ModelInfoResponse)
async def model_info():
    """Return model metadata from model_info.json."""
    clf = get_classifier()
    info = clf.info
    return ModelInfoResponse(
        model_name=info["model_name"],
        best_params=info["best_params"],
        preprocessing_recipe=info["preprocessing_recipe"],
        preprocessing_config=info["preprocessing_config"],
        decision_threshold=info["decision_threshold"],
        label_map=info["label_map"],
        test_metrics_spam_class=info["test_metrics_spam_class"],
        cv_metrics_spam_class=info["cv_metrics_spam_class"],
        n_messages_after_dedup=info["n_messages_after_dedup"],
        n_train=info["n_train"],
        n_test=info["n_test"],
        sklearn_version=info["sklearn_version"],
    )


@app.get("/api/examples", response_model=ExamplesResponse)
async def get_examples():
    """Return 12 example messages grouped by category."""
    return ExamplesResponse(examples=examples.get_examples())


@app.post("/api/predict", response_model=PredictResponse)
async def predict(request: PredictRequest):
    """Classify a single SMS message."""
    clf = get_classifier()
    config = clf.config

    # Run prediction
    result = clf.predict(request.text)

    # Detect signals and highlights using preprocessing regexes
    sigs = signals.detect_signals(request.text)
    highlights = signals.generate_highlights(request.text)
    token_counts = signals.count_tokens_before_after(request.text, config)

    return PredictResponse(
        label=result["label"],
        spam_probability=result["spam_probability"],
        confidence=result["confidence"],
        clean_text=result["clean_text"],
        empty_after_cleaning=result["empty_after_cleaning"],
        lookalikes=result["lookalikes"],
        signals=sigs,
        highlights=highlights,
        token_counts=token_counts,
    )
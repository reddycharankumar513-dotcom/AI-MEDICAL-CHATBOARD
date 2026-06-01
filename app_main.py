from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from PIL import Image, UnidentifiedImageError

from app.ai_engine import DISCLAIMER, Prediction, answer_question, predict_image
from app.reporting import build_report
from app.schemas import ChatRequest, ChatResponse, PredictionResponse


BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"
ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp", "image/bmp"}

app = FastAPI(
    title="AI-Powered Medical Chatbot for Heart Disease Detection",
    description="Educational heart disease image analysis chatbot prototype.",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

PREDICTIONS: dict[str, Prediction] = {}


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return (STATIC_DIR / "index.html").read_text(encoding="utf-8")


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/predict", response_model=PredictionResponse)
async def predict(file: UploadFile = File(...)) -> PredictionResponse:
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Please upload a PNG, JPEG, WEBP, or BMP medical image.",
        )

    try:
        image = Image.open(file.file)
        prediction = predict_image(image)
    except UnidentifiedImageError as exc:
        raise HTTPException(status_code=400, detail="The uploaded file is not a valid image.") from exc
    finally:
        await file.close()

    prediction_id = uuid4().hex
    PREDICTIONS[prediction_id] = prediction

    return PredictionResponse(
        prediction_id=prediction_id,
        disease=prediction.disease,
        risk_level=prediction.risk_level,
        confidence=prediction.confidence,
        model_label=prediction.model_label,
        explanation=prediction.explanation,
        recommendations=prediction.recommendations,
        disclaimer=DISCLAIMER,
    )


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    return ChatResponse(
        answer=answer_question(request.question, request.disease, request.risk_level),
        disclaimer=DISCLAIMER,
    )


@app.get("/api/report/{prediction_id}")
def report(prediction_id: str) -> Response:
    prediction = PREDICTIONS.get(prediction_id)
    if prediction is None:
        raise HTTPException(status_code=404, detail="Prediction report not found.")

    html = build_report(prediction_id, prediction)
    return Response(
        content=html,
        media_type="text/html",
        headers={"Content-Disposition": f'attachment; filename="medical-report-{prediction_id}.html"'},
    )


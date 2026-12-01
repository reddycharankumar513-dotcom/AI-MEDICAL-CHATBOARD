from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from typing import Any

import numpy as np
from PIL import Image, ImageStat


DISCLAIMER = (
    "Educational prototype only. This result is not a diagnosis. "
    "Please consult a qualified medical professional for clinical evaluation."
)


@dataclass(frozen=True)
class Prediction:
    disease: str
    risk_level: str
    confidence: float
    model_label: str
    explanation: str
    recommendations: list[str]


def _normalise_image(image: Image.Image) -> Image.Image:
    return image.convert("RGB").resize((224, 224))


@lru_cache(maxsize=1)
def _load_classifier() -> Any | None:
    if os.getenv("DISABLE_HF_MODEL", "").lower() in {"1", "true", "yes"}:
        return None

    try:
        from transformers import pipeline

        model_name = os.getenv("HF_IMAGE_MODEL", "google/vit-base-patch16-224")
        return pipeline("image-classification", model=model_name)
    except Exception:
        return None


def _explain(disease: str, risk_level: str) -> tuple[str, list[str]]:
    if disease == "NORMAL":
        return (
            "No major heart-related abnormality was detected by this prototype.",
            [
                "Maintain a balanced diet and regular physical activity.",
                "Schedule periodic health checkups.",
                "Seek medical care if symptoms such as chest pain or breathlessness occur.",
            ],
        )

    if disease == "ARRHYTHMIA":
        return (
            "The image pattern may be consistent with an irregular heartbeat signal.",
            [
                "Consult a cardiologist for ECG or Holter monitoring.",
                "Track symptoms such as palpitations, dizziness, or fainting.",
                "Avoid self-medication and seek urgent help for severe symptoms.",
            ],
        )

    return (
        "Possible signs associated with heart disease were detected by this prototype.",
        [
            "Consult a cardiologist for proper clinical assessment.",
            "Consider ECG, ECHO, lipid profile, and blood pressure evaluation as advised.",
            "Avoid smoking, manage stress, and follow professional medical guidance.",
        ],
    )


def _map_score_to_condition(score: float, label: str) -> tuple[str, str, float]:
    label_upper = label.upper()

    if any(term in label_upper for term in ["ECG", "CARD", "HEART", "ARRHYTH", "MYOCARD"]):
        adjusted = max(score, 0.58)
    else:
        adjusted = score

    if adjusted >= 0.68:
        return "HEART_DISEASE", "High", adjusted
    if adjusted >= 0.45:
        return "ARRHYTHMIA", "Moderate", adjusted
    return "NORMAL", "Low", adjusted


def _fallback_score(image: Image.Image) -> tuple[float, str]:
    prepared = _normalise_image(image)
    grayscale = prepared.convert("L")
    stat = ImageStat.Stat(grayscale)
    contrast = float(stat.stddev[0]) / 128.0
    brightness = float(stat.mean[0]) / 255.0

    arr = np.asarray(grayscale, dtype=np.float32) / 255.0
    vertical_edges = np.abs(np.diff(arr, axis=0)).mean()
    horizontal_edges = np.abs(np.diff(arr, axis=1)).mean()
    edge_density = min((vertical_edges + horizontal_edges) * 4.0, 1.0)

    score = 0.2 + (contrast * 0.35) + (edge_density * 0.35) + ((1.0 - brightness) * 0.10)
    score = max(0.05, min(score, 0.95))
    return score, "offline-demo-image-pattern"


def predict_image(image: Image.Image) -> Prediction:
    classifier = _load_classifier()

    if classifier is not None:
        prepared = _normalise_image(image)
        results = classifier(prepared)
        top = results[0] if results else {"label": "unknown", "score": 0.0}
        raw_score = float(top.get("score", 0.0))
        model_label = str(top.get("label", "unknown"))
    else:
        raw_score, model_label = _fallback_score(image)

    disease, risk_level, score = _map_score_to_condition(raw_score, model_label)
    explanation, recommendations = _explain(disease, risk_level)

    return Prediction(
        disease=disease,
        risk_level=risk_level,
        confidence=round(score * 100, 2),
        model_label=model_label,
        explanation=explanation,
        recommendations=recommendations,
    )


def answer_question(question: str, disease: str | None, risk_level: str | None) -> str:
    q = question.lower()
    current = disease or "the current result"
    risk = risk_level or "unknown"

    if any(word in q for word in ["emergency", "urgent", "chest pain", "breathless", "faint"]):
        return (
            "If there is chest pain, severe breathlessness, fainting, blue lips, or sudden weakness, "
            "seek emergency medical care immediately. Do not rely on this chatbot for urgent decisions."
        )

    if any(word in q for word in ["what", "meaning", "explain", "result"]):
        return (
            f"The uploaded image was classified as {current} with a {risk} risk level. "
            "This means the prototype found visual patterns that may deserve medical review, "
            "but only a clinician can confirm whether disease is present."
        )

    if any(word in q for word in ["prevent", "precaution", "avoid", "diet", "exercise"]):
        return (
            "General heart-health steps include regular exercise, balanced diet, blood pressure control, "
            "diabetes management, avoiding smoking, sleeping well, and attending routine checkups."
        )

    if any(word in q for word in ["test", "doctor", "cardiologist", "ecg", "echo"]):
        return (
            "A clinician may recommend ECG, echocardiogram, blood pressure measurement, lipid profile, "
            "blood sugar tests, or further imaging depending on symptoms and medical history."
        )

    return (
        "I can explain the prediction, suggest general precautions, and help prepare questions for a doctor. "
        "Please share symptoms, concerns, or what part of the result you want clarified."
    )


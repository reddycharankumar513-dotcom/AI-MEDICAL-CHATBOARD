from PIL import Image

from app.ai_engine import Prediction, predict_image


def test_predict_image_returns_prediction() -> None:
    image = Image.new("RGB", (224, 224), color="white")
    prediction = predict_image(image)

    assert isinstance(prediction, Prediction)
    assert prediction.disease in {"NORMAL", "ARRHYTHMIA", "HEART_DISEASE"}
    assert 0 <= prediction.confidence <= 100
    assert prediction.recommendations


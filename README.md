# AI-Powered Medical Chatbot for Heart Disease Detection

This project is based on the two provided PDF documents. It turns the Colab demo into a fuller web app with:

- Medical image upload for ECG, X-ray, MRI, or CT-style images
- AI-assisted heart disease risk prediction
- Chatbot-style medical explanation and guidance
- Prediction dashboard with confidence score
- Downloadable HTML report
- FastAPI backend and browser frontend

> Important: This is an educational prototype. It is not a medical device and must not be used for real diagnosis. Always consult a qualified clinician.

## Project Structure

```text
.
├── app/
│   ├── ai_engine.py
│   ├── main.py
│   ├── reporting.py
│   └── schemas.py
├── static/
│   ├── app.js
│   ├── index.html
│   └── styles.css
├── Dockerfile
├── requirements.txt
└── README.md
```

## How It Works

1. The user uploads a heart-related medical image.
2. The backend validates and preprocesses the image.
3. The prediction engine tries to use a Hugging Face Vision Transformer model.
4. If the Hugging Face model is unavailable, the app uses a deterministic demo fallback.
5. The chatbot explains the prediction and gives safe next-step recommendations.
6. The user can download a report for the prediction.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
# Optional: install Hugging Face / PyTorch dependencies for ViT inference
# pip install -r requirements-ml.txt
```

## Run

```bash
uvicorn app.main:app --reload
```

Then open:

```text
http://127.0.0.1:8000
```

## Hugging Face Model

By default the app uses:

```text
google/vit-base-patch16-224
```

This is a general image classification model, not a medically trained heart disease model. For a real research version, replace it with a model trained and validated on medical datasets such as ECG Heartbeat, CheXpert, NIH Chest X-ray, or MIMIC-CXR.

To choose another model:

```bash
set HF_IMAGE_MODEL=microsoft/resnet-50
uvicorn app.main:app --reload
```

## API Endpoints

- `GET /` - Web frontend
- `POST /api/predict` - Upload an image and receive prediction
- `POST /api/chat` - Ask the chatbot follow-up questions
- `GET /api/report/{prediction_id}` - Download an HTML report
- `GET /api/health` - Health check

## Ethical And Safety Notes

- This project gives preliminary educational information only.
- It does not replace ECG, ECHO, lab tests, radiology review, or cardiologist assessment.
- Do not upload real patient data unless the app is deployed with proper privacy, security, consent, and regulatory controls.
- For real healthcare use, add authentication, encrypted storage, audit logs, clinical validation, and compliance review.


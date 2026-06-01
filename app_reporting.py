from __future__ import annotations

from datetime import datetime, timezone
from html import escape

from app.ai_engine import DISCLAIMER, Prediction


def build_report(prediction_id: str, prediction: Prediction) -> str:
    recommendations = "".join(f"<li>{escape(item)}</li>" for item in prediction.recommendations)
    created_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Medical Chatbot Report {escape(prediction_id)}</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 40px; color: #17202a; line-height: 1.55; }}
    h1 {{ color: #0f766e; }}
    .badge {{ display: inline-block; padding: 6px 10px; border-radius: 6px; background: #e0f2f1; }}
    .notice {{ padding: 14px; background: #fff7ed; border-left: 4px solid #f97316; }}
    table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
    td {{ border: 1px solid #d6dee6; padding: 10px; }}
    td:first-child {{ font-weight: 700; width: 220px; background: #f8fafc; }}
  </style>
</head>
<body>
  <h1>AI Medical Chatbot Report</h1>
  <p class="badge">Report ID: {escape(prediction_id)}</p>
  <p>Generated: {created_at}</p>
  <table>
    <tr><td>Prediction</td><td>{escape(prediction.disease)}</td></tr>
    <tr><td>Risk Level</td><td>{escape(prediction.risk_level)}</td></tr>
    <tr><td>Confidence</td><td>{prediction.confidence:.2f}%</td></tr>
    <tr><td>Model Label</td><td>{escape(prediction.model_label)}</td></tr>
  </table>
  <h2>Explanation</h2>
  <p>{escape(prediction.explanation)}</p>
  <h2>Recommendations</h2>
  <ul>{recommendations}</ul>
  <div class="notice"><strong>Disclaimer:</strong> {escape(DISCLAIMER)}</div>
</body>
</html>"""


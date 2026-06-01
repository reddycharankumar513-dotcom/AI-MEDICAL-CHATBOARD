from pydantic import BaseModel, Field


class PredictionResponse(BaseModel):
    prediction_id: str
    disease: str
    risk_level: str
    confidence: float = Field(ge=0, le=100)
    model_label: str
    explanation: str
    recommendations: list[str]
    disclaimer: str


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)
    disease: str | None = None
    risk_level: str | None = None


class ChatResponse(BaseModel):
    answer: str
    disclaimer: str


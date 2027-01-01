from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import pickle
import numpy as np
import os

from database import init_db, insert_prediction, get_all_predictions, delete_prediction

app = FastAPI(title="Student Performance Predictor API", version="1.0.0")

# Frontend থেকে API কল করার অনুমতি (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ডাটাবেজ টেবিল তৈরি
init_db()

# ML মডেল লোড করা
MODEL_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "ml_model", "model.pkl")
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"Model not found at {MODEL_PATH}. Run ml_model/train_model.py first.")

with open(MODEL_PATH, "rb") as f:
    model = pickle.load(f)


# ইনপুট ভ্যালিডেশন স্কিমা (Pydantic)
class StudentInput(BaseModel):
    student_name: str = Field(..., min_length=1, max_length=100)
    study_hours: float = Field(..., ge=0, le=24)
    attendance: float = Field(..., ge=0, le=100)
    previous_score: float = Field(..., ge=0, le=100)


def calculate_risk_level(score: float) -> str:
    if score >= 75:
        return "Low Risk (Safe)"
    elif score >= 50:
        return "Medium Risk"
    else:
        return "High Risk"


@app.get("/")
def root():
    return {"message": "Student Performance Predictor API is running!"}


@app.post("/predict")
def predict_performance(data: StudentInput):
    # মডেলের ইনপুট ফরম্যাট (2D array)
    features = np.array([[data.study_hours, data.attendance, data.previous_score]])
    raw_pred = model.predict(features)[0]
    predicted_score = round(float(np.clip(raw_pred, 0, 100)), 2)
    risk_level = calculate_risk_level(predicted_score)

    # ডাটাবেজে সেভ করা
    record_id, created_at = insert_prediction(
        data.student_name.strip(),
        data.study_hours,
        data.attendance,
        data.previous_score,
        predicted_score,
        risk_level,
    )

    return {
        "id": record_id,
        "student_name": data.student_name.strip(),
        "study_hours": data.study_hours,
        "attendance": data.attendance,
        "previous_score": data.previous_score,
        "predicted_score": predicted_score,
        "risk_level": risk_level,
        "created_at": created_at,
    }


@app.get("/history")
def get_history():
    records = get_all_predictions()
    return {"count": len(records), "data": records}


@app.delete("/history/{record_id}")
def remove_history(record_id: int):
    deleted = delete_prediction(record_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Record not found")
    return {"message": f"Record {record_id} deleted successfully"}
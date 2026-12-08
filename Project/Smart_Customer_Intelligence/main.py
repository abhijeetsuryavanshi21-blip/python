
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import joblib
import pandas as pd
from fastapi import UploadFile, File, HTTPException
from fastapi import FastAPI
from pydantic import BaseModel

from Bakend.gemini import ask_gemini



# Project directory
BASE_DIR = Path(__file__).resolve().parent

# Load saved ML files
model = joblib.load(
    BASE_DIR / "models" / "customers_behavior.pkl"
)

transformer = joblib.load(
    BASE_DIR / "models" / "customer_transformer.pkl"
)

# Create FastAPI app
app = FastAPI(
    title="Smart Customer Intelligence System"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Customer input
class CustomerData(BaseModel):
    Fresh: float
    Milk: float
    Grocery: float
    Frozen: float
    Detergents_Paper: float
    Delicassen: float


# Gemini request input
class InsightRequest(BaseModel):
    question: str
    customer: CustomerData


# Home API
@app.get("/")
def home():
    return {
        "message": "Smart Customer Intelligence System Running"
    }


# Prediction API
@app.post("/predict")
def predict_customer(data: CustomerData):

    features = [[
        data.Fresh,
        data.Milk,
        data.Grocery,
        data.Frozen,
        data.Detergents_Paper,
        data.Delicassen
    ]]

    transformed_data = transformer.transform(features)

    prediction = model.predict(transformed_data)

    channel = int(prediction[0])

    return {
        "predicted_channel": channel,
        "customer_category": (
            "Hotel / Restaurant / Cafe"
            if channel == 1
            else "Retail Customer"
        )
    }


# Gemini Insights API
@app.post("/insights")
def customer_insights(data: InsightRequest):

    prompt = f"""
    You are a customer data analyst.

    Customer spending:
    Fresh: {data.customer.Fresh}
    Milk: {data.customer.Milk}
    Grocery: {data.customer.Grocery}
    Frozen: {data.customer.Frozen}
    Detergents_Paper: {data.customer.Detergents_Paper}
    Delicassen: {data.customer.Delicassen}

    Question: {data.question}

    Explain spending patterns and give useful business insights.
    Use simple English.
    Do not make unsupported assumptions.
    """

    answer = ask_gemini(prompt)

    return {
        "question": data.question,
        "gemini_insights": answer
    }
@app.post("/upload-csv")
async def upload_csv(file: UploadFile = File(...)):

    if not file.filename.endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a CSV file"
        )

    try:
        df = pd.read_csv(file.file)

        required_columns = [
            "Fresh",
            "Milk",
            "Grocery",
            "Frozen",
            "Detergents_Paper",
            "Delicassen"
        ]

        missing = [
            col for col in required_columns
            if col not in df.columns
        ]

        if missing:
            raise HTTPException(
                status_code=400,
                detail=f"Missing columns: {missing}"
            )

        features = df[required_columns]

        transformed = transformer.transform(features)
        predictions = model.predict(transformed)

        df["Predicted_Channel"] = predictions.astype(int)
        df["Customer_Category"] = [
            "Hotel / Restaurant / Cafe" if p == 1
            else "Retail Customer"
            for p in predictions
        ]

        return {
            "total_customers": len(df),
            "predictions": df.to_dict(orient="records")
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
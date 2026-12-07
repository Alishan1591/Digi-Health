from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.database.connection import Base, engine

from backend.app.models.user import User
from backend.app.models.prediction import DiseasePrediction

from backend.app.routes.auth import router as auth_router
from backend.app.routes.predictions import router as prediction_router
from backend.app.routes.reports import router as reports_router
from backend.app.routes.admin import router as admin_router


app = FastAPI(
    title="Explainable AI Disease Prediction",
    description="Multi-disease prediction with Explainable AI",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Create new tables if they do not exist.
Base.metadata.create_all(bind=engine)


# Register API routes.
app.include_router(auth_router)
app.include_router(prediction_router)
app.include_router(reports_router)
app.include_router(admin_router)


@app.get("/")
def home():

    return {
        "message": "Explainable AI Disease Prediction API is running",
        "status": "success"
    }


@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }

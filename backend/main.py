from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import Base, engine

from models import user, transaction, budget, bill
from routes import auth_routes, transaction_routes, budget_routes, analytics_routes, anomaly_routes, forecast_routes, recommendation_routes, bank_routes

Base.metadata.create_all(bind=engine)

app = FastAPI(title="PFBA Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_routes.router)
app.include_router(transaction_routes.router)
app.include_router(budget_routes.router)
app.include_router(analytics_routes.router)
app.include_router(anomaly_routes.router)
app.include_router(forecast_routes.router)
app.include_router(recommendation_routes.router)
app.include_router(bank_routes.router)

@app.get("/")
def root():
    return {"message": "PFBA Backend Running 🚀"}
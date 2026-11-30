from pathlib import Path

import numpy as np
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sklearn.linear_model import LinearRegression


BASE_DIR = Path(__file__).resolve().parents[1]
FRONTEND_DIR = BASE_DIR / "frontend"

training_areas = np.array([[70], [80], [90], [100], [110], [120], [130], [140], [150]])
training_prices = np.array(
    [420000000, 800000000, 967000000, 120000000, 150000000, 175000000, 199000000, 210000000, 249000000]
)
model = LinearRegression(fit_intercept=False)
model.fit(training_areas, training_prices)

app = FastAPI(title="Tasador de viviendas", version="1.0.0")

# Permitir llamadas desde el frontend desplegado en otro dominio
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


class ValuationRequest(BaseModel):
    area_m2: float = Field(gt=0, le=1000)


@app.get("/")
def home() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/config.js")
def config_js() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "config.js", media_type="application/javascript")


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/tasar")
def estimate_price(request: ValuationRequest) -> dict[str, int | float]:
    estimated_price = max(0, round(float(model.predict([[request.area_m2]])[0])))
    price_per_m2 = round(estimated_price / request.area_m2)
    return {
        "area_m2": request.area_m2,
        "valor_estimado_cop": estimated_price,
        "valor_por_m2_cop": price_per_m2,
    }
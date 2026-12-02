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

# Datos de entrenamiento (área m², precio COP). Valores demostrativos coherentes.
training_areas = np.array([[40], [60], [70], [80], [90], [100], [110], [120], [140], [160]])
training_prices = np.array(
    [140_000_000, 210_000_000, 245_000_000, 280_000_000, 315_000_000,
     350_000_000, 385_000_000, 420_000_000, 490_000_000, 560_000_000]
)
model = LinearRegression()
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


@app.get("/api/model-info")
def model_info() -> dict[str, float | int]:
    return {
        "coeficiente": float(model.coef_[0]),
        "intercepto": float(model.intercept_),
        "muestras_entrenamiento": int(len(training_areas)),
    }


@app.post("/api/tasar")
def estimate_price(request: ValuationRequest) -> dict[str, int | float]:
    estimated_price = max(0, round(float(model.predict([[request.area_m2]])[0])))
    price_per_m2 = round(estimated_price / request.area_m2)
    return {
        "area_m2": request.area_m2,
        "valor_estimado_cop": estimated_price,
        "valor_por_m2_cop": price_per_m2,
    }
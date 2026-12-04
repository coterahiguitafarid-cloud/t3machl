"""API HTTP para desplegar el bot de motos en Railway.

El bot de Telegram se ejecuta en un hilo de fondo mediante long polling,
mientras FastAPI expone endpoints de salud y estado para la plataforma.

Endpoints:
    GET /            -> información del servicio
    GET /health      -> estado de salud (para el healthcheck de Railway)
    GET /status      -> estado detallado del bot
    GET /categorias  -> temas que responde el bot
"""

import logging
import os
import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse

# Importa el bot y registra sus handlers (bot.py no arranca el polling al importarse).
import bot as bot_module

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger("moto-bot-api")

# Estado compartido del hilo del bot.
estado = {
    "arranques": 0,
    "ultimo_error": None,
}
_hilo_bot = None


def _ejecutar_polling():
    try:
        logger.info("Iniciando polling de Telegram...")
        # non_stop=True lo mantiene reintentando ante cortes de red.
        bot_module.bot.infinity_polling(timeout=30, long_polling_timeout=25)
    except Exception as exc:  # noqa: BLE001
        estado["ultimo_error"] = f"{type(exc).__name__}: {exc}"
        logger.exception("El polling de Telegram se detuvo")
    finally:
        logger.warning("Hilo de polling finalizado.")


def _iniciar_bot():
    global _hilo_bot
    if _hilo_bot is not None and _hilo_bot.is_alive():
        return
    estado["arranques"] += 1
    _hilo_bot = threading.Thread(
        target=_ejecutar_polling, name="telegram-polling", daemon=True
    )
    _hilo_bot.start()
    logger.info("Hilo de Telegram iniciado (arranque #%s)", estado["arranques"])


@asynccontextmanager
async def lifespan(app: FastAPI):
    _iniciar_bot()
    yield
    logger.info("Cerrando API; el proceso termina el hilo daemon del bot.")


app = FastAPI(title="Moto Bot API", version="1.0.0", lifespan=lifespan)


def _bot_vivo() -> bool:
    return bool(_hilo_bot is not None and _hilo_bot.is_alive())


@app.get("/")
def raiz():
    return {
        "servicio": "moto-bot",
        "descripcion": "Bot de Telegram que responde preguntas sobre motos",
        "endpoints": ["/", "/health", "/status", "/categorias"],
    }


@app.get("/health")
def health():
    vivo = _bot_vivo()
    return JSONResponse(
        status_code=200 if vivo else 503,
        content={"status": "ok" if vivo else "degraded", "bot_running": vivo},
    )


@app.get("/status")
def status():
    return {
        "bot_running": _bot_vivo(),
        "arranques": estado["arranques"],
        "ultimo_error": estado["ultimo_error"],
        "token_configurado": bool(os.getenv("TELEGRAM_TOKEN")),
        "temas": len(bot_module.TEMAS),
    }


@app.get("/categorias")
def categorias():
    return {"temas": [tema["titulo"] for tema in bot_module.TEMAS]}

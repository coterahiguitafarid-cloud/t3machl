# 🤖 Machine Learning Projects

Colección de proyectos de Machine Learning listos para demostración y despliegue: regresión lineal, visión por computador y chatbot.

---

## 📦 Proyectos

| Proyecto | Descripción | Tecnología | Despliegue |
|---|---|---|---|
| 🏠 **Linear Regression** | Tasador de viviendas por m² (API + frontend web) | FastAPI, scikit-learn, Nginx | Backend + Frontend separados |
| 👁️ **Computer Vision** | Detección de rostros en vivo con cámara | OpenCV.js, Haar Cascade, Nginx | Frontend estático |
| 💬 **Chatbot** | Bot de Telegram básico | Python, pyTelegramBotAPI | Worker / proceso Python |

---

## 🌐 URLs de despliegue

> Reemplaza los placeholders con las URLs reales de Railway/Render cuando despliegues.

| Servicio | URL | Estado |
|---|---|---|
| 🏠 Linear Regression - Backend | `https://<linear-backend>.up.railway.app` | ⏳ Pendiente |
| 🏠 Linear Regression - Frontend | `https://<linear-frontend>.up.railway.app` | ⏳ Pendiente |
| 👁️ Computer Vision - Web | `https://<computer-vision>.up.railway.app` | ⏳ Pendiente |

---

## 🔐 Variables de entorno

### 🏠 Linear Regression - Frontend
| Variable | Requerida | Descripción | Ejemplo |
|---|---:|---|---|
| `API_URL` | ✅ | URL pública del backend de regresión lineal | `https://linear-backend.up.railway.app` |
| `PORT` | Auto | Puerto inyectado por la plataforma | `8080` |

### 💬 Chatbot
| Variable | Requerida | Descripción | Ejemplo |
|---|---:|---|---|
| `TELEGRAM_TOKEN` | ✅ | Token del bot de Telegram (BotFather) | `123456:ABC...` |

> ⚠️ **Importante:** nunca subas tokens/secretos al repositorio. Usa variables de entorno en la plataforma de despliegue.

---

## 📁 Estructura del repositorio

```text
machinelearning/
├── .dockerignore
├── .gitignore
├── README.md
├── railway.json
├── ml_models/
│   ├── chatbot/
│   │   ├── bot.py
│   │   └── requirements.txt
│   ├── computer_vision/
│   │   ├── Dockerfile
│   │   ├── docker-entrypoint.sh
│   │   ├── faces.jpg
│   │   ├── haarcascade_frontalface_default.xml
│   │   ├── index.html
│   │   ├── main.ipynb
│   │   ├── nginx.conf.template
│   │   ├── railway.json
│   │   └── requirements.txt
│   └── linear_regression/
│       ├── backend/
│       │   ├── Dockerfile
│       │   ├── main.py
│       │   ├── requirements.txt
│       │   └── trainy.py
│       └── frontend/
│           ├── Dockerfile
│           ├── config.js
│           ├── docker-entrypoint.sh
│           ├── index.html
│           ├── nginx.conf.template
│           └── railway.json
```

---

## 🚀 Despliegue

### 🏠 Linear Regression

**Backend** (Railway, desde raíz del repo)
- Dockerfile: `ml_models/linear_regression/backend/Dockerfile`
- Healthcheck: `/api/health`
- `railway.json` en raíz ya apunta al backend.

**Frontend** (Railway, servicio separado)
- Dockerfile: `ml_models/linear_regression/frontend/Dockerfile`
- Variable requerida: `API_URL=https://<linear-backend>.up.railway.app`

### 👁️ Computer Vision

**Web estática** (Railway)
- Dockerfile: `ml_models/computer_vision/Dockerfile`
- Contexto recomendado: `ml_models/computer_vision`
- Requiere HTTPS en producción para acceso a cámara.

### 💬 Chatbot

- Instalar dependencias: `pip install -r ml_models/chatbot/requirements.txt`
- Configurar `TELEGRAM_TOKEN`
- Ejecutar: `python ml_models/chatbot/bot.py`

---

## 🧪 Ejecución local

### 🏠 Linear Regression - Backend
```bash
cd ml_models/linear_regression/backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 🏠 Linear Regression - Frontend
Servir la carpeta `ml_models/linear_regression/frontend` con un servidor estático. Para conectar al backend local, edita `config.js` o sirve con `API_URL` en el contenedor.

### 👁️ Computer Vision
```bash
cd ml_models/computer_vision
py -m http.server 8000
# Abrir http://localhost:8000/index.html
```

### 💬 Chatbot
```bash
set TELEGRAM_TOKEN=<tu_token>   # Windows PowerShell: $env:TELEGRAM_TOKEN="<tu_token>"
python ml_models/chatbot/bot.py
```

---

## ✅ Checklist antes de commit/despliegue

- [x] `.venv/` ignorado en `.gitignore`
- [x] Secretos fuera del código (`TELEGRAM_TOKEN` por variable de entorno)
- [x] `.dockerignore` excluye `.venv`, `data_load`, notebooks/checkpoints
- [x] `requirements.txt` en backends/componentes Python
- [x] README con URLs y variables de entorno

---

## 👤 Autor

**Farid Daniel Cotera Higuita**  
Ficha 3494620 · ADSO

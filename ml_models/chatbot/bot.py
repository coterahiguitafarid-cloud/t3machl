"""Bot de Telegram que responde preguntas sobre motos.

Mejoras respecto a la versión anterior:
- Carga el token desde un archivo .env (python-dotenv).
- Base de conocimiento de motos con detección de temas por palabras clave.
- Ignora acentos y mayúsculas al interpretar los mensajes.
- Responde a /start, /help, /categorias y a mensajes de texto libres.
- Maneja de forma amable mensajes que no son texto (fotos, stickers, etc.).

Ejecución:
    python ml_models/chatbot/bot.py
"""

import logging
import os
import re
import unicodedata

import telebot
from dotenv import load_dotenv

# --------------------------------------------------------------------------- #
# Configuración
# --------------------------------------------------------------------------- #

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# Carga variables desde el archivo .env ubicado junto a este script.
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

TOKEN = os.getenv("TELEGRAM_TOKEN")
if not TOKEN:
    raise RuntimeError(
        "La variable de entorno TELEGRAM_TOKEN no está definida. "
        "Crea un archivo .env con TELEGRAM_TOKEN=tu_token o expórtala en el sistema."
    )

bot = telebot.TeleBot(TOKEN)

# --------------------------------------------------------------------------- #
# Utilidades de texto
# --------------------------------------------------------------------------- #


def normalizar(texto: str) -> str:
    """Pasa a minúsculas, quita acentos y signos, y colapsa espacios."""
    texto = (texto or "").lower()
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = re.sub(r"[^a-z0-9\s]", " ", texto)
    return re.sub(r"\s+", " ", texto).strip()


def _patron(palabra: str) -> re.Pattern:
    """Compila una palabra/frase como coincidencia de palabras completas."""
    return re.compile(r"\b" + re.escape(normalizar(palabra)) + r"\b")


# --------------------------------------------------------------------------- #
# Base de conocimiento (temas de motos)
# --------------------------------------------------------------------------- #

TEMAS = [
    {
        "titulo": "Tipos de motos",
        "palabras": [
            "tipo de moto", "tipos de motos", "clases de moto", "deportiva",
            "naked", "touring", "enduro", "motocross", "custom",
            "cruiser", "trail", "adventure", "semi deportiva",
        ],
        "respuesta": (
            "🏍️ *Tipos de motos más comunes:*\n"
            "• *Deportiva*: alta potencia y velocidad, posición inclinada.\n"
            "• *Naked*: sin carenado, cómoda para ciudad y uso diario.\n"
            "• *Touring*: pensada para viajes largos, mucha comodidad.\n"
            "• *Scooter*: automática, ágil y práctica en ciudad.\n"
            "• *Trail/Adventure*: mixta, sirve para asfalto y destapado.\n"
            "• *Enduro/Motocross*: off-road y competencia.\n"
            "• *Custom/Cruiser*: estilo clásico, posición relajada.\n\n"
            "¿Quieres que te cuente más de alguna en particular?"
        ),
    },
    {
        "titulo": "Mantenimiento general",
        "palabras": [
            "mantenimiento", "revision", "revisar moto", "cuidados",
            "mantenimiento preventivo", "service",
        ],
        "respuesta": (
            "🔧 *Mantenimiento básico de una moto:*\n"
            "• Revisa el *aceite* y su nivel con frecuencia.\n"
            "• Lubrica y tensa la *cadena* (si aplica).\n"
            "• Controla la *presión de las llantas* cada semana.\n"
            "• Verifica *frenos* (pastillas, líquido y discos).\n"
            "• Revisa *bujías*, *filtro de aire* y *batería*.\n"
            "• Sigue el plan del fabricante (cada 2.000–6.000 km según el modelo).\n\n"
            "Pregúntame por cualquiera de estos puntos y te doy más detalle."
        ),
    },
    {
        "titulo": "Aceite del motor",
        "palabras": [
            "aceite", "cambio de aceite", "lubricante", "nivel de aceite",
            "cuando cambiar el aceite", "aceite sintetico", "aceite mineral",
        ],
        "respuesta": (
            "🛢️ *Aceite del motor:*\n"
            "• Cambia el aceite según el manual; suele ser cada *2.000 a 5.000 km* "
            "o cada 6 meses (lo que ocurra primero).\n"
            "• Usa la *viscosidad recomendada* por el fabricante (ej. 10W-40).\n"
            "• El aceite sintético rinde más y protege mejor a alta temperatura; "
            "el mineral es más económico.\n"
            "• Revisa el nivel con la moto en plano y el motor frío.\n"
            "• Cambia también el *filtro de aceite* cuando corresponda."
        ),
    },
    {
        "titulo": "Cadena y transmisión",
        "palabras": [
            "cadena", "transmision", "piñon", "pinon", "catalina", "corona",
            "tension de la cadena", "kit de arrastre", "embrague", "clutch",
        ],
        "respuesta": (
            "⛓️ *Cadena y transmisión:*\n"
            "• Limpia y *lubrica la cadena* cada 500–1.000 km o tras la lluvia.\n"
            "• Mantén la *tensión* según el manual (ni muy floja ni muy tensa).\n"
            "• Revisa desgaste de *piñón y catalina*: si los dientes están "
            "curvados, cámbialos junto con la cadena (kit de arrastre).\n"
            "• Una cadena mal tensada daña el motor y es peligrosa.\n"
            "• En motos con *embrague*, revisa el juego libre de la maneta."
        ),
    },
    {
        "titulo": "Frenos",
        "palabras": [
            "freno", "frenos", "pastillas", "disco de freno", "liquido de frenos",
            "frenado", "abs",
        ],
        "respuesta": (
            "🛑 *Frenos:*\n"
            "• Revisa el espesor de las *pastillas* y el estado de los *discos*.\n"
            "• Cambia el *líquido de frenos* cada 1–2 años (absorbe humedad).\n"
            "• Si el pedal o la maneta se sienten esponjosos, puede haber aire "
            "en el circuito: purga el sistema.\n"
            "• Frena usando *ambos frenos* de forma progresiva.\n"
            "• El *ABS* evita que las ruedas se bloqueen; no reemplaza frenar bien."
        ),
    },
    {
        "titulo": "Llantas y neumáticos",
        "palabras": [
            "llanta", "llantas", "neumatico", "neumaticos", "presion",
            "presion de las llantas", "caucho", "dibujo", "pinchazo",
        ],
        "respuesta": (
            "🛞 *Llantas y neumáticos:*\n"
            "• Revisa la *presión en frío* al menos una vez por semana "
            "(suele estar entre 28 y 36 PSI según la moto).\n"
            "• Verifica el *dibujo*: si está muy gastado, pierde agarre y es peligroso.\n"
            "• Busca cortes, grietas o objetos incrustados.\n"
            "• Rota o cambia las llantas cuando el desgaste sea irregular.\n"
            "• Una presión incorrecta afecta frenado, consumo y estabilidad."
        ),
    },
    {
        "titulo": "Batería",
        "palabras": [
            "bateria", "bateria descargada", "no carga", "12v", "arranque electrico",
        ],
        "respuesta": (
            "🔋 *Batería:*\n"
            "• Si la moto no arranca y las luces están débiles, revisa la batería.\n"
            "• Mantén los bornes limpios y bien apretados.\n"
            "• Si es de ácido, revisa el nivel de electrolito (sin pasar el máximo).\n"
            "• Cárgala con un cargador adecuado si estuvo mucho tiempo parada.\n"
            "• Una batería con más de 3–4 años suele necesitar cambio."
        ),
    },
    {
        "titulo": "Filtro de aire y bujía",
        "palabras": [
            "filtro de aire", "filtro", "bujia", "bujias", "encendido",
            "chispa", "carburador", "inyeccion",
        ],
        "respuesta": (
            "🧰 *Filtro de aire y bujía:*\n"
            "• Limpia o cambia el *filtro de aire* cada 6.000–12.000 km; "
            "un filtro sucio aumenta el consumo y reduce potencia.\n"
            "• La *bujía* se revisa por color y desgaste; cámbiala según el manual.\n"
            "• Una bujía negra/aceitosa indica mezcla rica; una blanca, mezcla pobre.\n"
            "• En motos de carburador, una limpieza periódica ayuda al arranque."
        ),
    },
    {
        "titulo": "Casco",
        "palabras": [
            "casco", "capacete", "talla de casco", "dot", "ece", "visera",
        ],
        "respuesta": (
            "🪖 *Casco:*\n"
            "• Es el elemento de seguridad más importante: úsalo siempre y abrochado.\n"
            "• Busca certificaciones como *DOT* o *ECE 22.06*.\n"
            "• La talla debe quedar firme pero cómoda; no debe moverse al girar la cabeza.\n"
            "• Cámbialo tras un golpe fuerte o cada 5 años aproximadamente.\n"
            "• Los cascos integrales protegen más que los abiertos."
        ),
    },
    {
        "titulo": "Equipo de protección",
        "palabras": [
            "equipo", "proteccion", "guantes", "chaqueta", "botas", "rodilleras",
            "chaleco", "protecciones", "seguridad al conducir",
        ],
        "respuesta": (
            "🦺 *Equipo de protección:*\n"
            "• *Casco* certificado (obligatorio).\n"
            "• *Guantes*: protegen manos y mejoran el agarre.\n"
            "• *Chaqueta* con protecciones y materiales resistentes a la abrasión.\n"
            "• *Botas* que cubran los tobillos.\n"
            "• *Pantalón* reforzado y, si puedes, protecciones de rodillas.\n\n"
            "La ropa importa tanto como la moto: evita shorts y sandalias."
        ),
    },
    {
        "titulo": "Documentos y licencia",
        "palabras": [
            "licencia", "documentos", "soat", "matricula", "tecnicomecanica",
            "permiso", "papeles", "legal", "comparendo",
        ],
        "respuesta": (
            "📄 *Documentos y normativa (Colombia):*\n"
            "• *Licencia de conducción* vigente para la categoría de la moto (A1/A2).\n"
            "• *SOAT* vigente (seguro obligatorio).\n"
            "• *Revisión técnico-mecánica* cuando la moto la requiera por antigüedad.\n"
            "• *Matrícula* y placas en regla.\n"
            "• Usa casco y respeta las normas de tránsito.\n\n"
            "Verifica siempre la normativa vigente de tu ciudad/país."
        ),
    },
    {
        "titulo": "Cilindraje y motor",
        "palabras": [
            "cilindraje", "cilindrada", "cc", "motor", "caballos", "potencia",
            "torque", "monocilindrico", "bicilindrico", "refrigeracion",
        ],
        "respuesta": (
            "⚙️ *Cilindraje y motor:*\n"
            "• El *cilindraje (cc)* indica el volumen del motor y se relaciona con potencia.\n"
            "• *100–150 cc*: ciudad y bajo consumo.\n"
            "• *200–400 cc*: uso mixto y carretera ligera.\n"
            "• *500 cc o más*: viajes, autopista y más potencia.\n"
            "• La *refrigeración* puede ser por aire o líquida; la líquida maneja mejor "
            "el calor en motores grandes.\n"
            "• Más cilindraje = más potencia, pero también más consumo y costo."
        ),
    },
    {
        "titulo": "Dos tiempos vs cuatro tiempos",
        "palabras": [
            "2 tiempos", "4 tiempos", "dos tiempos", "cuatro tiempos", "2t", "4t",
        ],
        "respuesta": (
            "🔄 *2 tiempos vs 4 tiempos:*\n"
            "• *2 tiempos*: más simple y ligero, pero consume más aceite y contamina más; "
            "típico en motos pequeñas y off-road antiguas.\n"
            "• *4 tiempos*: más eficiente, durable y con mejor consumo; es el estándar actual.\n"
            "• En 2 tiempos se mezcla aceite con la gasolina (según el modelo).\n"
            "• En 4 tiempos el aceite va en el cárter y requiere cambios periódicos."
        ),
    },
    {
        "titulo": "Consumo y rendimiento",
        "palabras": [
            "consumo", "rendimiento", "gasolina", "combustible", "cuanto gasta",
            "kilometros por galon", "ahorrar gasolina",
        ],
        "respuesta": (
            "⛽ *Consumo y rendimiento:*\n"
            "• Un motor bien afinado, llantas con presión correcta y cadena lubricada "
            "mejoran el consumo.\n"
            "• Acelera de forma progresiva y evita frenar/acelerar bruscamente.\n"
            "• El exceso de peso y los accesorios aerodinámicos aumentan el gasto.\n"
            "• Revisa filtro de aire y bujía: afectan directamente el rendimiento.\n"
            "• Motos de 100–150 cc suelen rendir más km por galón."
        ),
    },
    {
        "titulo": "Marcas de motos",
        "palabras": [
            "marca", "marcas", "honda", "yamaha", "suzuki", "kawasaki", "bajaj",
            "akt", "ktm", "bmw", "ducati", "harley", "royal enfield",
        ],
        "respuesta": (
            "🏷️ *Marcas conocidas:*\n"
            "• *Japonesas*: Honda, Yamaha, Suzuki, Kawasaki (fiabilidad y repuestos).\n"
            "• *Indianas*: Bajaj, TVS (buena relación precio-calidad).\n"
            "• *Colombianas/ensamble local*: AKT y otras con amplia red de servicio.\n"
            "• *Europeas*: KTM, BMW, Ducati, Triumph (premium y alto rendimiento).\n"
            "• *Americanas*: Harley-Davidson (custom/cruiser).\n\n"
            "Elige según presupuesto, repuestos disponibles y tipo de uso."
        ),
    },
    {
        "titulo": "Comprar una moto",
        "palabras": [
            "comprar", "compra", "precio", "cuanto cuesta", "moto usada",
            "moto nueva", "presupuesto", "financiacion", "credito",
        ],
        "respuesta": (
            "🛒 *Consejos para comprar una moto:*\n"
            "• Define tu *uso* (ciudad, carretera, off-road) y tu presupuesto real "
            "(moto + SOAT + matrícula + mantenimiento).\n"
            "• Si es *usada*, revisa: papeles al día, número de motor/chasis, "
            "desgaste de llantas, fugas, ruidos y estado de la cadena.\n"
            "• Prueba la moto y, si puedes, llévala a un mecánico de confianza.\n"
            "• Compara precio de repuestos y red de servicio de la marca.\n"
            "• Desconfía de precios demasiado bajos: puede haber deudas o fallas ocultas."
        ),
    },
    {
        "titulo": "La moto no arranca",
        "palabras": [
            "no arranca", "no enciende", "no prende", "se apaga", "falla",
            "problema", "averia", "se calienta", "ruido",
        ],
        "respuesta": (
            "🔎 *Si la moto no arranca, revisa en este orden:*\n"
            "1. *Combustible*: que haya gasolina y que llegue al motor.\n"
            "2. *Batería*: luces débiles o clic al pulsar el arranque.\n"
            "3. *Bujía*: chispa y estado.\n"
            "4. *Filtro de aire* y *admisión* obstruidos.\n"
            "5. *Fusibles* y *llave de encendido*.\n"
            "6. *Interruptor de seguridad* (pata lateral, embrague).\n\n"
            "Si no lo solucionas, es mejor llevarla a un taller."
        ),
    },
    {
        "titulo": "Seguridad al conducir",
        "palabras": [
            "seguridad", "consejos", "manejar", "conducir", "accidente",
            "lluvia", "curva", "distancia", "puntos ciegos",
        ],
        "respuesta": (
            "🛡️ *Seguridad al conducir:*\n"
            "• Usa siempre *casco y equipo de protección*.\n"
            "• Mantén *distancia de seguimiento* y evita los puntos ciegos.\n"
            "• En lluvia: reduce velocidad, frena antes y con suavidad.\n"
            "• En curvas: entra lento y sal acelerando suave.\n"
            "• Hazte visible: luces encendidas y ropa clara/reflectiva.\n"
            "• No uses el celular ni conduzcas cansado o bajo efectos del alcohol."
        ),
    },
    {
        "titulo": "Scooter vs moto",
        "palabras": [
            "scooter", "motoshina", "semiautomatica", "automatica", "variomatic",
            "scooter vs moto",
        ],
        "respuesta": (
            "🛵 *Scooter vs moto:*\n"
            "• *Scooter*: transmisión automática (variador), fácil de manejar, "
            "ideal para ciudad y trayectos cortos.\n"
            "• *Moto*: cambios manuales, más control y mejor desempeño en carretera.\n"
            "• El scooter suele tener menos mantenimiento de cadena (muchos usan correa).\n"
            "• Para ciudad y principiantes, el scooter es muy cómodo; "
            "para viajes largos, una moto suele rendir mejor."
        ),
    },
    {
        "titulo": "Suspensión",
        "palabras": [
            "suspension", "amortiguador", "horquilla", "tijera", "rebote",
        ],
        "respuesta": (
            "🔩 *Suspensión:*\n"
            "• Revisa fugas de aceite en las *horquillas* y amortiguadores.\n"
            "• Ajusta la precarga según tu peso y la carga.\n"
            "• Una suspensión vencida afecta frenado, estabilidad y comodidad.\n"
            "• Haz revisión y cambio de aceite de horquillas según el manual "
            "(aprox. cada 15.000–20.000 km)."
        ),
    },
]

# Precompila los patrones de búsqueda una sola vez.
for _tema in TEMAS:
    _tema["_patrones"] = [_patron(p) for p in _tema["palabras"]]

SALUDOS = {
    "hola", "holaa", "buenas", "buenos dias", "buenas tardes",
    "buenas noches", "hey", "saludos", "que tal", "ola",
}
DESPEDIDAS = {"gracias", "muchas gracias", "chao", "adios", "hasta luego", "bye"}

RESPUESTA_SALUDO = (
    "¡Hola! 🏍️ Soy tu asistente de motos. Puedo ayudarte con *mantenimiento*, "
    "*tipos de motos*, *seguridad*, *documentos*, *aceite* y mucho más.\n\n"
    "Escríbeme tu pregunta o usa /categorias para ver los temas disponibles."
)

RESPUESTA_DESPEDIDA = "¡De nada! 🏍️ Que tengas un excelente viaje. Aquí estaré si tienes más preguntas."

RESPUESTA_FALLBACK = (
    "No encontré una respuesta exacta para eso. 🤔\n\n"
    "Prueba preguntando por alguno de estos temas:\n"
    "• Mantenimiento\n• Aceite\n• Frenos\n• Llantas\n• Casco\n"
    "• Documentos\n• Tipos de motos\n\n"
    "También puedes usar /categorias para ver la lista completa."
)


def responder(texto: str) -> str:
    """Devuelve la mejor respuesta de la base de conocimiento para `texto`."""
    normalizado = normalizar(texto)

    if not normalizado:
        return RESPUESTA_FALLBACK
    if normalizado in SALUDOS:
        return RESPUESTA_SALUDO
    if normalizado in DESPEDIDAS:
        return RESPUESTA_DESPEDIDA

    mejor_tema = None
    mejor_puntaje = 0
    for tema in TEMAS:
        puntaje = sum(1 for p in tema["_patrones"] if p.search(normalizado))
        if puntaje > mejor_puntaje:
            mejor_puntaje = puntaje
            mejor_tema = tema

    if mejor_tema is not None:
        return mejor_tema["respuesta"]
    return RESPUESTA_FALLBACK


def lista_categorias() -> str:
    titulos = "\n".join(f"• {tema['titulo']}" for tema in TEMAS)
    return f"🏍️ *Temas que manejo:*\n{titulos}\n\nEscríbeme tu pregunta con tus palabras."


# --------------------------------------------------------------------------- #
# Teclado rápido
# --------------------------------------------------------------------------- #


def teclado_principal() -> telebot.types.ReplyKeyboardMarkup:
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add(
        "Tipos de motos", "Mantenimiento",
        "Aceite", "Frenos",
        "Llantas", "Casco",
        "Documentos", "Seguridad al conducir",
    )
    return markup


# --------------------------------------------------------------------------- #
# Handlers
# --------------------------------------------------------------------------- #


@bot.message_handler(commands=["start", "help"])
def enviar_bienvenida(message):
    bot.reply_to(
        message,
        "¡Hola! 🏍️ Soy tu asistente de motos. Pregúntame lo que quieras sobre "
        "mantenimiento, tipos de motos, seguridad, documentos y más.\n\n"
        "Usa /categorias para ver todos los temas.",
        reply_markup=teclado_principal(),
    )


@bot.message_handler(commands=["categorias"])
def enviar_categorias(message):
    bot.reply_to(message, lista_categorias())


@bot.message_handler(
    func=lambda message: message.content_type != "text",
    content_types=["photo", "sticker", "video", "audio", "voice", "document", "location"],
)
def responder_no_texto(message):
    bot.reply_to(
        message,
        "Por ahora solo entiendo *texto*. ✍️ Escríbeme tu pregunta sobre motos "
        "y con gusto te ayudo.",
    )


@bot.message_handler(func=lambda message: True, content_types=["text"])
def responder_texto(message):
    logger.info("Mensaje de %s: %s", message.from_user.id, message.text)
    bot.reply_to(message, responder(message.text), parse_mode="Markdown")


if __name__ == "__main__":
    logger.info("Iniciando el bot de motos...")
    bot.infinity_polling()

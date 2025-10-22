# Flask AI Client

Este proyecto es un servicio backend ligero en Flask que permite interactuar con modelos de inteligencia artificial de Google Gemini y Mistral AI mediante endpoints REST. Las respuestas generadas se envían automáticamente a un backend externo mediante un callback.

---

## Requisitos previos

- Python 3.8 o superior
- pip (gestor de paquetes de Python)
- Acceso a las APIs de:
  - Google AI Studio (para obtener GEMINI_API_KEY)
  - Mistral AI (para obtener MISTRAL_API_KEY)

---

## Instrucciones de instalación

### 1. Clonar el repositorio
git clone https://github.com/tu-usuario/flask-ai-client.git
cd flask-ai-client

### 2. Crear y activar un entorno virtual
python3 -m venv venv
source venv/bin/activate  # En Linux/macOS
# En Windows: venv\Scripts\activate

### 3. Instalar las dependencias
pip install -r requirements.txt

> Si no existe el archivo requirements.txt, créalo primero con:
> pip freeze > requirements.txt

### 4. Configurar las variables de entorno

Crea un archivo .env en la raíz del proyecto:

GEMINI_API_KEY=tu_clave_de_gemini_aquí
MISTRAL_API_KEY=tu_clave_de_mistral_aquí
WEBHOOKSECRET=tu_token_secreto_para_callbacks
BACKEND_CALLBACK_URL=http://localhost:8083/api/bots/v1/callback

> Nunca subas tu .env a Git. Ya está incluido en .gitignore por seguridad.

### 5. Ejecutar la aplicación
python app.py

La aplicación se ejecutará en http://127.0.0.1:5000 con modo de depuración activado.

---

## Endpoints disponibles

### POST /ask-gemini
Envía un mensaje a Google Gemini y devuelve la respuesta. También realiza un callback al backend configurado.

Ejemplo de cuerpo (JSON):
{
  "message": "¿Cuál es la capital de Francia?",
  "room_id": "room_123",
  "uuid": "msg_456"
}

### POST /ask-mistral
Envía un mensaje a Mistral AI y devuelve la respuesta, con callback automático.

Ejemplo de cuerpo (JSON):
{
  "message": "Explícame la relatividad en pocas palabras.",
  "conversation_id": "conv_789",
  "message_id": "msg_012"
}

> Ambos endpoints requieren los campos message, room_id/conversation_id y uuid/message_id para poder realizar el callback.

---

## Estructura del proyecto

flask-ai-client/
├── app.py                 # Código principal de la aplicación Flask
├── requirements.txt       # Dependencias de Python
├── .env                   # Variables de entorno (NO subir a Git)
├── .gitignore             # Archivos ignorados por Git
└── README.md              # Este archivo

---

## Pruebas rápidas (con curl)

Ejemplo con Gemini:
curl -X POST http://localhost:5000/ask-gemini \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Hola, ¿cómo estás?",
    "room_id": "test_room",
    "uuid": "test_msg_1"
  }'

---

## Seguridad

- Las claves de API nunca deben exponerse en código ni en repositorios públicos.
- El callback incluye un header Authorization: Bearer <WEBHOOKSECRET> si está definido.
- Asegúrate de usar HTTPS en producción.

---

## Notas adicionales

- El modelo de Gemini usado es gemini-2.5-flash-lite. Puedes cambiarlo en app.py.
- El modelo de Mistral usado es mistral-tiny-latest. Puedes ajustarlo según tus necesidades.
- Si alguna API no está configurada, su endpoint devolverá un error 500.

---

¿Preguntas? ¡Abre un issue o contáctame!
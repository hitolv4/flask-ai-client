import os
from flask import Flask, request, jsonify
from dotenv import load_dotenv
import google.generativeai as genai
from mistralai import Mistral
from functools import wraps


# Cargar las variables de entorno del archivo .env
load_dotenv()

# Configurar la aplicación Flask
app = Flask(__name__)

# --- Configuración de Clientes de IA ---

# Configurar el cliente de Google Gemini
try:
    gemini_api_key = os.getenv("GEMINI_API_KEY")
    if not gemini_api_key:
        raise ValueError("No se encontró la API Key de Gemini en las variables de entorno.")
    genai.configure(api_key=gemini_api_key)
    gemini_model = genai.GenerativeModel('gemini-2.5-flash-lite')
except Exception as e:
    print(f"Error al configurar Gemini: {e}")
    gemini_model = None

# Configurar el cliente de Mistral AI

mistral_client = None  # Empezamos asumiendo que fallará
try:
   
    
    mistral_api_key = os.getenv("MISTRAL_API_KEY")
    
    if not mistral_api_key or mistral_api_key == "":
        print("[DEBUG] 2. ERROR: La variable MISTRAL_API_KEY está vacía o no existe en .env")
    else:
        
        mistral_client = Mistral(api_key=mistral_api_key)
        mistral_model_name = "mistral-tiny-latest"
        
except Exception as e:
    print(f"[DEBUG] ¡OJO! Ocurrió una EXCEPCIÓN inesperada al configurar Mistral: {e}")
    mistral_client = None
# ----- callback ---
weebhook = os.getenv("WEBHOOKSECRET")
backend_callback_url = os.getenv("BACKEND_CALLBACK_URL")
def post_callback(bot_id: str, room_id: str, uuid: str, response_text: str): 
    headers = {"Content-Type": "application/json"} # Si más adelante usas auth tipo Bearer, descomenta: 
    if weebhook:  headers["Authorization"] = f"Bearer {weebhook}"
    payload = {
    "botId": bot_id,
    "conversationId": room_id,
    "parentMessageId": uuid,
    "response": response_text,
    }
    r = request.post(backend_callback_url, json=payload, headers=headers, timeout=15)
    r.raise_for_status()
    return r

# --- auth para endpoint ---

def require_auth(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        expected_token = os.getenv("KEY")
        
        if not expected_token:
            return jsonify({"error": "Token de autenticación no configurado en el servidor."}), 500

        if not auth_header:
            return jsonify({"error": "Se requiere cabecera Authorization."}), 401

        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Formato de Authorization inválido. Use 'Bearer <token>'."}), 401

        token = auth_header.split("Bearer ", 1)[1]
        if token != expected_token:
            return jsonify({"error": "Token inválido."}), 401

        return f(*args, **kwargs)
    return decorated_function

# --- Definición de Endpoints ---

@app.route('/ask-gemini', methods=['POST'])
@require_auth
def ask_gemini():
    if not gemini_model:
        return jsonify({"error": "El cliente de Gemini no está configurado."}), 500
    
    data = request.get_json(silent=True) or {}
    print("[ASK_GEMINI] payload recibido:", data)
    user_message = data.get('message')
    conversation_id = data.get('room_id')
    parent_message_id = data.get('uuid')

    if not user_message:
        print("[ASK_GEMINI][ERR] falta message")
        return jsonify({"error": "El mensaje es requerido."}), 400
    if not conversation_id or not parent_message_id:
        print("[ASK_GEMINI][ERR] faltan IDs para callback", conversation_id, parent_message_id)
        return jsonify({"error": "Faltan 'conversation_id' o 'message_id' para callback."}), 400

    try:
        print("[ASK_GEMINI] llamando a Gemini...")
        ai_resp = gemini_model.generate_content(user_message)
        response_text = getattr(ai_resp, "text", None) or ""
        print("[ASK_GEMINI] respuesta de Gemini:", (response_text[:120] + "...") if len(response_text) > 120 else response_text)
        if not response_text:
            print("[ASK_GEMINI][ERR] Gemini no devolvió texto")
            return jsonify({"error": "Gemini no devolvió texto."}), 502

        # Callback
        try:
            callback_url = os.getenv("BACKEND_CALLBACK_URL", "http://localhost:8083/api/bots/v1/callback")
            token = os.getenv("BACKEND_CALLBACK_TOKEN") or os.getenv("WEBHOOKSECRET") or ""
            headers = {"Content-Type": "application/json"}
            if token:
                headers["Authorization"] = f"Bearer {token}"

            payload_cb = {
                "botId": "gemini",
                "conversationId": conversation_id,
                "parentMessageId": parent_message_id,
                "response": response_text,
            }
            print("[ASK_GEMINI] haciendo callback a:", callback_url, "headers:", {k: ("***" if k.lower()=="authorization" else v) for k,v in headers.items()}, "payload:", payload_cb)
            import requests
            r = requests.post(callback_url, json=payload_cb, headers=headers, timeout=15)
            print("[ASK_GEMINI] callback status:", r.status_code, "body:", r.text)
            r.raise_for_status()
        except Exception as cb_err:
            print("[ASK_GEMINI][ERR] Callback falló:", cb_err)
            return jsonify({"error": f"Callback al backend falló: {cb_err}"}), 502

        return jsonify({"response": response_text}), 200

    except Exception as e:
        print("[ASK_GEMINI][ERR] Gemini error:", e)
        return jsonify({"error": f"Ocurrió un error al contactar a Gemini: {e}"}), 500


@app.route('/ask-mistral', methods=['POST'])
@require_auth
def ask_mistral():
    if not mistral_client:
        return jsonify({"error": "El cliente de Mistral no está configurado."}), 500
    data = request.get_json(silent=True) or {}
    print("[ASK_MISTRAL] payload recibido:", data)
    
    user_message = data.get('message')
    conversation_id = data.get('conversation_id')
    parent_message_id = data.get('message_id')
    
    if not user_message:
        print("[ASK_MISTRAL][ERR] falta message")
        return jsonify({"error": "El mensaje es requerido."}), 400
    if not conversation_id or not parent_message_id:
        print("[ASK_MISTRAL][ERR] faltan IDs para callback", conversation_id, parent_message_id)
        return jsonify({"error": "Faltan 'conversation_id' o 'message_id' para callback."}), 400
    
    try:
        print("[ASK_MISTRAL] llamando a Mistral...")
        messages = [{"role": "user", "content": user_message}]
        chat_response = mistral_client.chat.complete(
            model=mistral_model_name,
            messages=messages,
        )
        print("[ASK_MISTRAL] respuesta cruda de Mistral:", getattr(chat_response, "choices", None))
    
        # Normalizar response_text
        response_text = None
        try:
            resp_content = chat_response.choices[0].message.content
            if isinstance(resp_content, str):
                response_text = resp_content
            elif isinstance(resp_content, list):
                # Algunas versiones devuelven lista de partes
                parts = []
                for part in resp_content:
                    if isinstance(part, dict):
                        parts.append(part.get("text") or part.get("content") or "")
                    else:
                        parts.append(str(part))
                response_text = " ".join(parts).strip()
        except Exception as e:
            print("[ASK_MISTRAL][WARN] no se pudo extraer content directo:", e)
            # fallback si SDK cambia el schema
            try:
                response_text = str(chat_response)
            except Exception:
                response_text = ""
    
        print("[ASK_MISTRAL] texto final:", (response_text[:120] + "...") if response_text and len(response_text) > 120 else response_text)
        if not response_text:
            print("[ASK_MISTRAL][ERR] Mistral no devolvió texto")
            return jsonify({"error": "Mistral no devolvió texto."}), 502
    
        # Callback al backend
        try:
            import requests, os
            callback_url = os.getenv("BACKEND_CALLBACK_URL", "http://localhost:8083/api/bots/v1/callback")
            token = os.getenv("BACKEND_CALLBACK_TOKEN") or os.getenv("WEBHOOKSECRET") or ""
            headers = {"Content-Type": "application/json"}
            if token:
                headers["Authorization"] = f"Bearer {token}"
    
            payload_cb = {
                "botId": "mistral",
                "conversationId": conversation_id,
                "parentMessageId": parent_message_id,
                "response": response_text,
            }
            print("[ASK_MISTRAL] callback ->", callback_url, "headers:", {k: ("***" if k.lower()=="authorization" else v) for k,v in headers.items()}, "payload:", payload_cb)
            r = requests.post(callback_url, json=payload_cb, headers=headers, timeout=15)
            print("[ASK_MISTRAL] callback status:", r.status_code, "body:", r.text)
            r.raise_for_status()
        except Exception as cb_err:
            print("[ASK_MISTRAL][ERR] Callback falló:", cb_err)
            return jsonify({"error": f"Callback al backend falló: {cb_err}"}), 502
    
        return jsonify({"response": response_text}), 200
    
    except Exception as e:
        print("[ASK_MISTRAL][ERR] Mistral error:", e)
        return jsonify({"error": f"Error al contactar a Mistral: {e}"}), 500
    


# Iniciar la aplicación
if __name__ == '__main__':
    app.run(debug=True)
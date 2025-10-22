import os
from mistralai import Mistral
from dotenv import load_dotenv
load_dotenv()



print("Clave cargada:", os.getenv("MISTRAL_API_KEY"))
# Reemplaza con tu API Key (o usa la variable de entorno)
api_key = os.getenv("MISTRAL_API_KEY")  # O ponla directamente: api_key = "tu_api_key_aquí"

# Inicializa el cliente
client = Mistral(api_key=api_key)

# Prueba con un modelo pequeño
try:
    response = client.chat.complete(
        model="mistral-tiny-latest",
        messages=[{"role": "user", "content": "¿Cuál es el queso francés más famoso?"}]
    )
    print("✅ API Key válida. Respuesta:")
    print(response.choices[0].message.content)
except Exception as e:
    print(f"❌ Error: {e}")
    print("La API Key no es válida, está inactiva o hay un problema de conexión.")


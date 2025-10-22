import os
import google.generativeai as genai
from dotenv import load_dotenv

# Cargar la API key del archivo .env
load_dotenv()
gemini_api_key = os.getenv("GEMINI_API_KEY")

if not gemini_api_key:
    print("Error: No se encontró la API Key de Gemini en el archivo .env")
else:
    try:
        print("Conectando a la API de Gemini para listar modelos...")
        genai.configure(api_key=gemini_api_key)

        print("\n--- Modelos Disponibles para 'generateContent' ---")

        model_found = False
        for m in genai.list_models():
            # Verificamos si el modelo soporta el método que necesitamos
            if 'generateContent' in m.supported_generation_methods:
                print(m.name)
                model_found = True

        if not model_found:
            print("No se encontraron modelos compatibles con 'generateContent' para tu API key.")

        print("\n-------------------------------------------------")
        print("Copia uno de los nombres de la lista de arriba y pégalo en tu archivo app.py.")

    except Exception as e:
        print(f"\nOcurrió un error al contactar a la API de Google: {e}")
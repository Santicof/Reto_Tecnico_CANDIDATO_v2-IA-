import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise EnvironmentError("GROQ_API_KEY no encontrada. Copiá .env.example como .env y completá tu API key.")

client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=GROQ_API_KEY,
)

# Modelo principal: mayor calidad, 100k tokens/día en free tier
MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

# Modelo alternativo: más rápido, cuota separada, usar si se agota el principal
MODEL_FAST = "llama-3.1-8b-instant"


from google import genai
from app.config.settings import settings

client = genai.Client(
    api_key=settings.GEMINI_API_KEY
)

for model in client.models.list():
    supported = getattr(model, "supported_actions", []) or []

    if "generateContent" in supported:
        print(model.name)

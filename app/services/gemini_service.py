
from google import genai
from google.genai import types

from app.config.settings import settings
from app.agents.prompts import FINANCIAL_ASSISTANT_PROMPT


client = genai.Client(
    api_key=settings.GEMINI_API_KEY
)


async def generate_response(
    message: str,
    conversation_history: list[dict] | None = None
) -> str:

    contents = []

    # Add previous messages to the conversation
    for item in conversation_history or []:
        role = item["role"]

        # Gemini uses "model" instead of "assistant"
        gemini_role = "model" if role == "assistant" else "user"

        contents.append(
            types.Content(
                role=gemini_role,
                parts=[
                    types.Part.from_text(text=item["content"])
                ]
            )
        )

    # Add the latest user message
    contents.append(
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(text=message)
            ]
        )
    )

    response = await client.aio.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=FINANCIAL_ASSISTANT_PROMPT,
            temperature=0.4
        )
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response")

    return response.text

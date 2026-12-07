
from datetime import date

from google import genai
from google.genai import types

from app.config.settings import settings
from app.agents.prompts import FINANCIAL_ASSISTANT_PROMPT
from app.agents.tool_definitions import financial_tools
from app.tools.analytics_tools import get_spending_summary


client = genai.Client(api_key=settings.GEMINI_API_KEY)


# Only functions registered here can be executed.
AVAILABLE_FUNCTIONS = {
    "get_spending_summary": get_spending_summary
}


async def run_financial_agent(
    user_id: str,
    message: str,
    conversation_history: list[dict] | None = None
) -> str:

    contents = []

    # Reconstruct previous conversation
    for item in conversation_history or []:
        role = "model" if item["role"] == "assistant" else "user"

        contents.append(
            types.Content(
                role=role,
                parts=[
                    types.Part.from_text(text=item["content"])
                ]
            )
        )
 
    contents.append(
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=message)]
        )
    )

    system_prompt = (
        FINANCIAL_ASSISTANT_PROMPT
        + f"\nToday's date is {date.today().isoformat()}."
        + "\nYou can use the registered financial tools when needed."
    )

    # Limit tool-calling rounds to avoid infinite loops.
    for _ in range(3):

        response = await client.aio.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                tools=[financial_tools],
                temperature=0.2
            )
        )

        function_calls = response.function_calls

        # Gemini has finished and returned a normal text response.
        if not function_calls:
            return response.text or "I couldn't generate a response."

        # Preserve Gemini's function-call response in the conversation.
        model_content = response.candidates[0].content
        contents.append(model_content)

        # Execute each requested tool.
        for function_call in function_calls:

            function_name = function_call.name
            arguments = dict(function_call.args or {})

            function = AVAILABLE_FUNCTIONS.get(function_name)

            if function is None:
                result = {
                    "error": f"Unsupported function: {function_name}"
                }

            else:
                try:
                    # The user ID comes from the trusted API context,
                    # never from Gemini's function arguments.
                    result = await function(
                        user_id=user_id,
                        **arguments
                    )

                except Exception:
                    # Do not expose internal errors or credentials.
                    result = {
                        "error": "The spending data could not be retrieved."
                    }

            # Return the tool result to Gemini.
            contents.append(
                types.Content(
                    role="tool",
                    parts=[
                        types.Part.from_function_response(
                            name=function_name,
                            response=result
                        )
                    ]
                )
            )

    return (
        "I couldn't complete that request within the allowed "
        "number of tool calls. Please try a simpler question."
    )

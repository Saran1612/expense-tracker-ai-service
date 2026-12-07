
from google.genai import types


spending_summary_declaration = types.FunctionDeclaration(
    name="get_spending_summary",

    description=(
        "Retrieve the authenticated user's expense summary "
        "for a specified date range. Use this when the user "
        "asks how much they spent, including spending by category."
    ),

    parameters_json_schema={
        "type": "object",
        "properties": {
            "start_date": {
                "type": "string",
                "format": "date",
                "description": "Start date in YYYY-MM-DD format"
            },
            "end_date": {
                "type": "string",
                "format": "date",
                "description": "End date in YYYY-MM-DD format"
            },
            "category": {
                "type": ["string", "null"],
                "description": "Optional expense category"
            }
        },
        "required": [
            "start_date",
            "end_date"
        ]
    }
)


financial_tools = types.Tool(
    function_declarations=[
        spending_summary_declaration
    ]
)

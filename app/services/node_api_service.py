import httpx

from app.config.settings import settings

async def get_spending_summary_from_node(
        user_id: str,
        start_date: str,
        end_date: str,
        category: str | None = None
) -> dict:

    url = (
        f"(settings.NODE_API_URL)"
        "/internal/ai/spending-summary"
    )

    headers = {
        "X-Internal-Token" : settings.NODE_INTERNAL_TOKEN 
    }

    payload = {
        "user_id" : user_id,
        "start_date": start_date,
        "end_date" : end_date,
        "category": category
    }

    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.post(
            url,
            json=payload,
            headers=headers
        )

        response.raise_for_status()
        return response.json()
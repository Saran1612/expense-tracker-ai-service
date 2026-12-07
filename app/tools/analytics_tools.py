from datetime import date
from typing import Optional

from pydantic import BaseModel, Field

from app.services.node_api_service import (
    get_spending_summary_from_node
)

class SpendingSummaryInput(BaseModel):
    start_date: date = Field(
        description="Start date of the spending period"
    )

    end_date: date = Field(
        description = "End date of the spending period"
    )

    category: Optional[str] = Field(
        default = None,
        description = "Optional expense category, such as food or travel"
    )


async def get_spending_summary(
    user_id: str,
    start_date: str,
    end_date: str,
    category: str | None = None
) -> dict:
    """
    Retrieve a user's spending summary for a date range.
    """

    validated = SpendingSummaryInput(
        start_date=start_date,
        end_date=end_date,
        category=category
    )

    if validated.start_date > validated.end_date:
        raise ValueError("Start date cannot be after end date")

    return await get_spending_summary_from_node(
        user_id=user_id,
        start_date=validated.start_date.isoformat(),
        end_date=validated.end_date.isoformat(),
        category=validated.category
    )

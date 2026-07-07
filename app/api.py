import logging
from fastapi import APIRouter, Query, HTTPException

from domain.models import SearchRequest
from app.dependencies import get_search_use_case

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["search"])


@router.get("/search")
async def search(search_string: str = Query(..., description="Search string for directors")):
    use_case = await get_search_use_case()
    request = SearchRequest(search_string=search_string)
    response = await use_case.execute(request)

    return {
        "request": {"search_string": search_string},
        "response": response,
    }

import logging
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from infrastructure.config import settings
from app.api import router
from infrastructure.rmq_consumer import RMQSearchConsumer
from app.dependencies import get_search_use_case
from domain.models import SearchRequest

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

rmq_consumer: RMQSearchConsumer | None = None


async def handle_rmq_message(search_string: str):
    use_case = await get_search_use_case()
    request = SearchRequest(search_string=search_string)
    await use_case.execute(request)


@asynccontextmanager
async def lifespan(app: FastAPI):
    global rmq_consumer
    consumer = RMQSearchConsumer(handler=handle_rmq_message)
    task = asyncio.create_task(consumer.start())

    yield

    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass
    await consumer.close()


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.include_router(router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

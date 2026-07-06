import asyncio
import contextlib
from contextlib import asynccontextmanager

from fastapi import FastAPI

from api.infrastructure.repositories.payment import start_outbox_publisher
from api.presentation.routes.payments import router as payments_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(start_outbox_publisher())
    try:
        yield
    finally:
        task.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await task


app = FastAPI(title="Async Payment Processing Service", lifespan=lifespan)
app.include_router(payments_router)

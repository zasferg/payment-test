from typing import Annotated

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from api.core.config import settings
from api.infrastructure.database.session import get_session


async def require_api_key(x_api_key: str | None = Header(default=None)) -> str:
    if x_api_key != settings.API_KEY:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")
    return x_api_key


APIKeyDependency = Annotated[str, Depends(require_api_key)]
SessionDependency = Annotated[AsyncSession, Depends(get_session)]

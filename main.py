
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.config import settings
from core.database import engine, Base
from api.endpoints import auth, accounts, cards, transfer
from models import User, Account, Transaction, Card, Loan


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Ensure database tables exist when the app starts."""
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    except Exception as exc:
        print(f"Warning: Could not initialize database: {exc}")
    yield
    try:
        await engine.dispose()
    except Exception:
        pass


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_prefix = settings.API_V1_STR
app.include_router(auth.router, prefix=f"{api_prefix}/auth", tags=["auth"])
app.include_router(accounts.router, prefix=f"{api_prefix}/accounts", tags=["accounts"])
app.include_router(cards.router, prefix=f"{api_prefix}/cards", tags=["cards"])
app.include_router(transfer.router, prefix=f"{api_prefix}/transfer", tags=["transfer"])


@app.get("/")
async def root():
    return {"message": "Mobile Banking API", "version": settings.VERSION}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
from fastapi import FastAPI

from app.api.routes import router
from app.api.v2.pvp import router as pvp_router


def create_app() -> FastAPI:
    app = FastAPI(
        title="MMO Damage API",
        version="0.2.0",
        description="Expected damage using BDO v1 and uncapped v2 PvP rules.",
    )
    app.include_router(router)
    app.include_router(pvp_router)
    # Preserve clients using the original double prefix.
    app.include_router(router, prefix="/api", include_in_schema=False)
    return app


app = create_app()

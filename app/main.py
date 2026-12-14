from fastapi import FastAPI

from app.api.routes import router


def create_app() -> FastAPI:
    app = FastAPI(
        title="MMO Damage API",
        version="0.1.0",
        description="Expected damage using the BDO v1 ruleset.",
    )
    app.include_router(router)
    # Preserve clients using the original double prefix.
    app.include_router(router, prefix="/api", include_in_schema=False)
    return app


app = create_app()

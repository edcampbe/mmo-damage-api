from fastapi import FastAPI
from app.api.routes import router as api_router
#from app.observability.logging import configure_logging
#from app.observability.tracing import configure_tracing

def create_app() -> FastAPI:
    #onfigure_logging()
    #configure_tracing(service_name="mmo-damage-api")

    app = FastAPI(
        title="MMO Damage API",
        version="0.1.0",
        description="Damage calculation API with versioned rulesets, caching, and observability.",
    )
    app.include_router(api_router, prefix="/api")
    return app

app = create_app()

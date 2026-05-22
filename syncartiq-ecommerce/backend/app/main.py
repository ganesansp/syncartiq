import logging
import traceback

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.config import get_settings
from app.routers import admin, auth, categories, products, search, cart, checkout, orders, account, reference

logging.basicConfig(level=logging.DEBUG)

settings = get_settings()

app = FastAPI(
    title="SyncArtiq FMCG E-commerce API",
    description="Full-stack FMCG e-commerce platform API",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

class CatchAllMiddleware(BaseHTTPMiddleware):
    """Catch unhandled exceptions and return a JSON 500 response.

    Must be added AFTER CORSMiddleware so that CORS headers are present even on
    error responses (Starlette's @app.exception_handler(Exception) runs outside
    the middleware chain, meaning the CORS middleware never sees those responses).
    """
    async def dispatch(self, request, call_next):
        try:
            return await call_next(request)
        except Exception as exc:
            tb = traceback.format_exc()
            logging.error("Unhandled exception on %s %s:\n%s", request.method, request.url.path, tb)
            return JSONResponse(
                status_code=500,
                content={"detail": str(exc), "type": type(exc).__name__},
            )


app.add_middleware(CatchAllMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

API_PREFIX = "/api/v1"

app.include_router(admin.router, prefix=f"{API_PREFIX}/admin", tags=["Admin"])
app.include_router(auth.router, prefix=f"{API_PREFIX}/auth", tags=["Authentication"])
app.include_router(categories.router, prefix=f"{API_PREFIX}/categories", tags=["Categories"])
app.include_router(products.router, prefix=f"{API_PREFIX}/products", tags=["Products"])
app.include_router(search.router, prefix=f"{API_PREFIX}/search", tags=["Search"])
app.include_router(cart.router, prefix=f"{API_PREFIX}/cart", tags=["Cart"])
app.include_router(checkout.router, prefix=f"{API_PREFIX}/checkout", tags=["Checkout"])
app.include_router(orders.router, prefix=f"{API_PREFIX}/orders", tags=["Orders"])
app.include_router(account.router, prefix=f"{API_PREFIX}/account", tags=["Account"])
app.include_router(reference.router, prefix=f"{API_PREFIX}", tags=["Reference"])


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "ok", "service": "syncartiq-ecommerce-api"}


@app.get("/", tags=["Root"])
async def root():
    return {"message": "SyncArtiq FMCG E-commerce API", "docs": "/api/docs"}

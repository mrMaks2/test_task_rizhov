from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.api.routes import users, products, analytics, health
from app.core.exceptions import BusinessError

app = FastAPI(title="Virtual Economy Service")


@app.exception_handler(BusinessError)
async def business_error_handler(_, exc: BusinessError):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


app.include_router(users.router)
app.include_router(products.router)
app.include_router(analytics.router)
app.include_router(health.router)

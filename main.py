from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from routers import auth, games, reviews
from database import init_db

app = FastAPI(
    title="Game Library & Reviews API",
    description="A REST API to manage a game library and user reviews. Built with FastAPI and SQLite.",
    version="1.0.0",
)

init_db()

app.include_router(auth.router, prefix="/auth", tags=["Auth"])
app.include_router(games.router, prefix="/games", tags=["Games"])
app.include_router(reviews.router, prefix="/reviews", tags=["Reviews"])


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": str(exc)},
    )


@app.get("/", tags=["Health"])
def root():
    return {"message": "Game Library API is running. Visit /docs for Swagger UI."}

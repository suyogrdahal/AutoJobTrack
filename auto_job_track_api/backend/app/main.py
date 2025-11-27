from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routes import api_router
from .services import db
from fastapi.responses import RedirectResponse


app = FastAPI(title="AutoJobTrack API")
app.include_router(api_router, prefix="/api")

# Configure CORS so the frontend dev server can talk to this API with credentials
# Allow common localhost origins and permit override via FRONTEND_URL env var
import os
frontend_env = os.getenv('FRONTEND_URL')
default_origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
allow_origins = [frontend_env] if frontend_env else default_origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


# Convenience redirect: forward any /auth/* requests to the mounted /api/auth/*
@app.get('/auth/{rest:path}')
def auth_redirect(rest: str):
    return RedirectResponse(url=f"/api/auth/{rest}")


@app.on_event('startup')
async def on_startup():
    # Initialize DB connection if configured and create useful indexes
    await db.init_db()
    # attempt to create indexes for users collection if DB available
    try:
        database = db.get_db()
        users = database.get_collection('users')
        # ensure unique index on google_id and email (sparse to allow missing values)
        await users.create_index('google_id', unique=True, sparse=True)
        await users.create_index('email', unique=True, sparse=True)
    except Exception:
        # skip index creation if DB isn't available
        pass


@app.on_event('shutdown')
async def on_shutdown():
    await db.close_db()



@app.get("/")
def read_root():
    return {"message": "AutoJobTrack API running"}

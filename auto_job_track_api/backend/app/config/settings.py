import os
from typing import Optional

try:
    # pydantic v1 or compatible BaseSettings
    from pydantic import BaseSettings

    class Settings(BaseSettings):
        app_name: str = "AutoJobTrack"
        mongodb_uri: Optional[str] = None
        mongodb_db_name: Optional[str] = None
        gmail_client_id: Optional[str] = None
        gmail_client_secret: Optional[str] = None
        # frontend URL where the app runs (used to redirect after auth)
        frontend_url: Optional[str] = "http://localhost:3000"
        # default callback for the mounted API router
        oauth_redirect_uri: Optional[str] = "http://localhost:8000/api/auth/callback"

        class Config:
            env_file = ".env"


    settings = Settings()
except Exception:
    # Fallback for environments without pydantic BaseSettings (tests or minimal setups)
    # try to load a .env file located at the backend root so env values are available
    try:
        print("Loading .env file for settings from fallback...")
        from dotenv import load_dotenv
        env_path = os.path.join(os.path.dirname(__file__), '..', '..', '.env')
        load_dotenv(env_path)
    except Exception:
        print("Could not load .env file for settings fallback.")
        # python-dotenv may not be installed or .env missing; proceed with os.environ
        pass


    class Settings:
        app_name: str = os.getenv("APP_NAME", "AutoJobTrack")
        mongodb_uri: Optional[str] = os.getenv("MONGODB_URI")
        mongodb_db_name: Optional[str] = os.getenv("MONGODB_DB_NAME")
        gmail_client_id: Optional[str] = os.getenv("GMAIL_CLIENT_ID")
        gmail_client_secret: Optional[str] = os.getenv("GMAIL_CLIENT_SECRET")
        # frontend URL where the app runs (used to redirect after auth)
        frontend_url: Optional[str] = os.getenv("FRONTEND_URL", "http://localhost:3000")
        oauth_redirect_uri: Optional[str] = os.getenv("OAUTH_REDIRECT_URI", "http://localhost:8000/api/auth/callback")


    settings = Settings()

from motor.motor_asyncio import AsyncIOMotorClient
from ..config.settings import settings

client: AsyncIOMotorClient | None = None


def get_client() -> AsyncIOMotorClient:
    global client
    if client is None:
        client = AsyncIOMotorClient(settings.mongodb_uri)
    return client


def get_db():
    client = get_client()
    if settings.mongodb_db_name:
        return client[settings.mongodb_db_name]
    return client.get_default_database()


async def init_db():
    """Attempt to initialize DB connection. If `settings.mongodb_uri` is not set, skip initialization.

    This is safe for local development and CI where Mongo may not be available.
    """
    global client
    if not settings.mongodb_uri:
        # no explicit URI configured, skip initialization
        return
    try:
        # ensure client is created
        c = get_client()
        # a lightweight ping to verify connection
        await c.admin.command('ping')
    except Exception:
        # don't raise here; startup should continue even if DB isn't reachable
        client = None


async def close_db():
    """Close the Motor client if it exists."""
    global client
    if client is not None:
        try:
            client.close()
        except Exception:
            pass
        client = None

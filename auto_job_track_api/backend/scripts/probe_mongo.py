import asyncio
from app.config.settings import settings
from app.services import db

print('MONGODB_URI =', settings.mongodb_uri)
print('MONGODB_DB_NAME =', getattr(settings, 'mongodb_db_name', None))

async def probe():
    try:
        await db.init_db()
        database = db.get_db()
        print('Selected database name:', getattr(database, 'name', None))
        try:
            cols = await database.list_collection_names()
            print('Collections:', cols)
        except Exception as e:
            print('Could not list collections:', e)
        # Create users collection if it doesn't exist (will create DB if needed)
        try:
            if 'users' not in (await database.list_collection_names()):
                print("Creating 'users' collection...")
                await database.create_collection('users')
            users = database.get_collection('users')
            # ensure indexes
            await users.create_index('google_id', unique=True, sparse=True)
            await users.create_index('email', unique=True, sparse=True)
            print("Ensured 'users' collection and indexes.")
        except Exception as e:
            print("Could not create users collection or indexes:", e)
    except Exception as e:
        print('Error connecting to MongoDB:', e)

if __name__ == '__main__':
    asyncio.run(probe())


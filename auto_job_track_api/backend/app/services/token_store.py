from typing import Optional
from bson import ObjectId

from .db import get_db


async def save_user_and_token(credentials) -> dict:
    """Save or update a user document and their tokens.

    Expects `credentials` from google.oauth2.credentials.Credentials and optional `idinfo` attached.
    Returns the user document (dict).
    """
    db = get_db()
    users = db.get_collection('users')

    idinfo = getattr(credentials, 'idinfo', None) or {}
    email = idinfo.get('email')
    google_id = idinfo.get('sub')
    name = idinfo.get('name') or idinfo.get('email')

    token_doc = {
        'token': credentials.token,
        'refresh_token': getattr(credentials, 'refresh_token', None),
        'token_uri': getattr(credentials, 'token_uri', None),
        'client_id': getattr(credentials, 'client_id', None),
        'client_secret': getattr(credentials, 'client_secret', None),
        'scopes': getattr(credentials, 'scopes', None),
    }

    query = {'$or': []}
    if google_id:
        query['$or'].append({'google_id': google_id})
    if email:
        query['$or'].append({'email': email})
    if not query['$or']:
        # fallback: insert anonymous user
        user = {
            'email': email,
            'name': name,
            'google_id': google_id,
            'tokens': token_doc,
        }
        result = await users.insert_one(user)
        user['_id'] = str(result.inserted_id)
        return user

    existing = await users.find_one({'$or': query['$or']})
    if existing:
        update = {'$set': {'tokens': token_doc}}
        if name:
            update['$set']['name'] = name
        if google_id:
            update['$set']['google_id'] = google_id
        # existing['_id'] will be an ObjectId; update by that
        await users.update_one({'_id': existing['_id']}, update)
        existing['tokens'] = token_doc
        existing['name'] = name
        existing['google_id'] = google_id
        existing['_id'] = str(existing['_id'])
        return existing

    # not found -> create
    user = {
        'email': email,
        'name': name,
        'google_id': google_id,
        'tokens': token_doc,
    }
    result = await users.insert_one(user)
    user['_id'] = str(result.inserted_id)
    return user


async def get_token_by_user_id(user_id: str) -> Optional[dict]:
    db = get_db()
    users = db.get_collection('users')
    try:
        oid = ObjectId(user_id)
    except Exception:
        return None
    user = await users.find_one({'_id': oid})
    if not user:
        return None
    return user.get('tokens')


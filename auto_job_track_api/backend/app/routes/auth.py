from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import RedirectResponse, JSONResponse
from app.config.settings import settings

from ..services import auth_service, token_store

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get('/login')
async def login(request: Request):
    """Start OAuth2 flow by redirecting the user to Google's consent screen.

    Sets a temporary state cookie to validate the callback.
    """
    # If the user already has a user_id cookie, try to refresh tokens and avoid re-consent
    # (this requires a stored refresh_token in the DB)
    # Note: this is a convenience; in production you'd use a proper session check.
    from ..services import token_store

    # attempt to reuse refresh token
    user_id = None
    try:
        # read from the request's cookies using FastAPI dependency would be better, but
        # since this route doesn't accept Request, we'll rely on the next redirect behavior.
        # Keep the original behavior: always redirect to Google authorization unless client
        # performs a silent refresh via /auth/refresh first.
        # allow forcing consent via query param ?force=1
        force = request.query_params.get('force') in ('1', 'true', 'yes')
        auth_url, state = auth_service.generate_auth_url(force_consent=force)
        response = RedirectResponse(url=auth_url)
        # store state in a cookie for CSRF protection, short-lived
        response.set_cookie("oauth_state", state, httponly=True, max_age=300)
        return response
    except Exception:
        # fallback to redirect if something goes wrong
        auth_url, state = auth_service.generate_auth_url()
        response = RedirectResponse(url=auth_url)
        response.set_cookie("oauth_state", state, httponly=True, max_age=300)
        return response


@router.get('/callback')
async def callback(request: Request, code: str | None = None, state: str | None = None):
    """Handle OAuth2 callback: exchange code for tokens, verify id_token, and persist.

    Returns a simple JSON with user info (do not leak raw tokens in production).
    """
    cookie_state = request.cookies.get("oauth_state")
    if not state or not cookie_state or state != cookie_state:
        raise HTTPException(status_code=400, detail="Invalid or missing OAuth state")

    if not code:
        raise HTTPException(status_code=400, detail="Missing authorization code")

    creds = auth_service.fetch_token(code, state)
    # creds is a google.oauth2.credentials.Credentials instance
    user = await token_store.save_user_and_token(creds)

    # set a cookie with the user id for subsequent requests (demo only)
    # then redirect to the frontend application so the SPA can pick up auth state
    frontend = settings.frontend_url
    response = RedirectResponse(url=frontend)
    # set cookie (not secure for production; use HTTPS, SameSite, HttpOnly appropriately)
    response.set_cookie('user_id', user.get('_id'), httponly=True, max_age=60 * 60 * 24 * 7)
    return response



@router.get('/me')
async def me(request: Request):
    user_id = request.cookies.get('user_id')
    if not user_id:
        raise HTTPException(status_code=401, detail='Not authenticated')
    tokens = await token_store.get_token_by_user_id(user_id)
    if not tokens:
        raise HTTPException(status_code=404, detail='User not found')
    return JSONResponse({'user_id': user_id, 'tokens_present': bool(tokens)})



@router.post('/refresh')
async def refresh(request: Request):
    user_id = request.cookies.get('user_id')
    if not user_id:
        raise HTTPException(status_code=401, detail='Not authenticated')
    tokens = await token_store.get_token_by_user_id(user_id)
    if not tokens:
        raise HTTPException(status_code=404, detail='User not found')
    try:
        creds = auth_service.refresh_credentials(tokens)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f'Could not refresh token: {e}')
    # save refreshed tokens
    await token_store.save_user_and_token(creds)
    return JSONResponse({'status': 'refreshed'})


@router.post('/logout')
async def logout(request: Request):
    user_id = request.cookies.get('user_id')
    response = JSONResponse({'status': 'logged_out'})
    # clear cookie
    response.delete_cookie('user_id')
    if user_id:
        tokens = await token_store.get_token_by_user_id(user_id)
        if tokens:
            # attempt to revoke access token and refresh token
            token = tokens.get('token')
            refresh = tokens.get('refresh_token')
            if token:
                auth_service.revoke_token(token)
            if refresh:
                auth_service.revoke_token(refresh)
    return response

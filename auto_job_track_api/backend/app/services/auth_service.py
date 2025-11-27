import os
import json
import secrets
from typing import Tuple

from google_auth_oauthlib.flow import Flow
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from google.oauth2.credentials import Credentials

from ..config.settings import settings


_SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'openid',
    'https://www.googleapis.com/auth/userinfo.email',
    'https://www.googleapis.com/auth/userinfo.profile',
]


def _load_client_config():
    return {
        "web": {
            "client_id": settings.gmail_client_id,
            "project_id": "AutoJobTrack",
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
            "client_secret": settings.gmail_client_secret,
            "redirect_uris": [settings.oauth_redirect_uri],
        }
    }


def generate_auth_url(force_consent: bool = False) -> Tuple[str, str]:
    """Return (auth_url, state) where state is a random string stored server-side (cookie).

    If `force_consent` is True, include `prompt='consent'` which forces the consent screen
    (useful to re-obtain a refresh token). By default we use a gentler prompt so users who
    already consented won't see the consent screen every login.
    """
    client_config = _load_client_config()
    # google-auth-oauthlib expects a client config dict under 'installed' or 'web'
    flow = Flow.from_client_config(client_config, scopes=_SCOPES, redirect_uri=settings.oauth_redirect_uri)
    # access_type=offline requests a refresh token; include_granted_scopes keeps previously-granted scopes
    prompt = 'consent' if force_consent else 'select_account'
    # include_granted_scopes should be a boolean; using the boolean True ensures the
    # library includes previously-granted scopes when possible.
    auth_url, state = flow.authorization_url(access_type='offline', include_granted_scopes="true", prompt=prompt)
    print("AUTH URL:", auth_url)
    return auth_url, state


def fetch_token(code: str, state: str):
    """Exchange authorization code for credentials and verify id_token.

    Returns google.oauth2.credentials.Credentials
    """
    client_config = _load_client_config()
    flow = Flow.from_client_config(client_config, scopes=_SCOPES, redirect_uri=settings.oauth_redirect_uri)
    # set state to allow verification
    flow.fetch_token(code=code)
    credentials = flow.credentials

    # Verify ID token if present
    if getattr(credentials, 'id_token', None):
        try:
            idinfo = id_token.verify_oauth2_token(credentials.id_token, google_requests.Request(), audience=client_config.get('installed', {}).get('client_id'))
            # attach parsed idinfo for convenience
            credentials.idinfo = idinfo
        except Exception:
            # If verification fails, continue but do not attach idinfo
            credentials.idinfo = None

    return credentials


def refresh_credentials(token_doc: dict) -> Credentials:
    """Given a token document saved in the DB, attempt to refresh the access token.

    Returns a google.oauth2.credentials.Credentials instance with refreshed tokens.
    """
    refresh_token = token_doc.get('refresh_token')
    if not refresh_token:
        raise ValueError('No refresh token available')

    creds = Credentials(
        token=token_doc.get('token'),
        refresh_token=refresh_token,
        client_id=settings.gmail_client_id,
        client_secret=settings.gmail_client_secret,
        token_uri=token_doc.get('token_uri') or 'https://oauth2.googleapis.com/token',
        scopes=token_doc.get('scopes'),
    )
    request = google_requests.Request()
    creds.refresh(request)
    return creds


def revoke_token(token: str) -> bool:
    """Revoke a token via Google's revocation endpoint."""
    try:
        resp = google_requests.Request().session.post(
            'https://oauth2.googleapis.com/revoke', params={'token': token}
        )
        return resp.status_code in (200, 201, 204)
    except Exception:
        return False

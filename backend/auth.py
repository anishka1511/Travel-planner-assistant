import json
import os
from typing import Iterable

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials


def get_google_credentials(scopes: Iterable[str]) -> Credentials:
    """Build OAuth credentials directly from Render environment variables."""
    scope_list = list(scopes)
    token_json = os.getenv("GOOGLE_TOKEN_JSON")
    credentials_json = os.getenv("GOOGLE_CREDENTIALS_JSON")

    if not token_json:
        raise ValueError("Missing GOOGLE_TOKEN_JSON environment variable.")

    try:
        token_info = json.loads(token_json)
    except json.JSONDecodeError as exc:
        raise ValueError("GOOGLE_TOKEN_JSON is not valid JSON.") from exc

    if credentials_json:
        try:
            credentials_info = json.loads(credentials_json)
        except json.JSONDecodeError as exc:
            raise ValueError("GOOGLE_CREDENTIALS_JSON is not valid JSON.") from exc

        installed = credentials_info.get("installed") or credentials_info.get("web") or {}
        token_info.setdefault("client_id", installed.get("client_id"))
        token_info.setdefault("client_secret", installed.get("client_secret"))
        token_info.setdefault("token_uri", installed.get("token_uri", "https://oauth2.googleapis.com/token"))

    creds = Credentials.from_authorized_user_info(token_info, scopes=scope_list)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())

    return creds

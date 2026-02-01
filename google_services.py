"""
Google Services Helper
Centralized credential creation and service building for Gmail and Calendar APIs
"""

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from google_oauth import get_token_manager
from typing import Optional


def get_credentials(user_email: str) -> Credentials:
    """
    Get and refresh credentials for a user.

    Args:
        user_email: User's email address

    Returns:
        Credentials object

    Raises:
        ValueError: If no tokens found for user
    """
    token_manager = get_token_manager()
    tokens = token_manager.get_tokens(user_email)

    if not tokens:
        raise ValueError(f"No tokens found for {user_email}")

    # Create credentials object
    credentials = Credentials(
        token=tokens.get('access_token'),
        refresh_token=tokens.get('refresh_token'),
        token_uri=tokens.get('token_uri'),
        client_id=tokens.get('client_id'),
        client_secret=tokens.get('client_secret'),
        scopes=tokens.get('scopes')
    )

    # Auto-refresh if expired
    if credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())

        # Save updated tokens
        updated_tokens = {
            'access_token': credentials.token,
            'refresh_token': credentials.refresh_token,
            'token_uri': credentials.token_uri,
            'client_id': credentials.client_id,
            'client_secret': credentials.client_secret,
            'scopes': credentials.scopes,
        }
        token_manager.update_tokens(user_email, updated_tokens)

    return credentials


def build_gmail_service(user_email: str):
    """
    Build Gmail API service for user.

    Args:
        user_email: User's email address

    Returns:
        Gmail service object

    Raises:
        ValueError: If credentials cannot be obtained
    """
    credentials = get_credentials(user_email)
    return build('gmail', 'v1', credentials=credentials)


def build_calendar_service(user_email: str):
    """
    Build Calendar API service for user.

    Args:
        user_email: User's email address

    Returns:
        Calendar service object

    Raises:
        ValueError: If credentials cannot be obtained
    """
    credentials = get_credentials(user_email)
    return build('calendar', 'v3', credentials=credentials)

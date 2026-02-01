"""
Google OAuth Routes
Handles Google login, callback, and token management
"""

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import RedirectResponse, JSONResponse
from google_auth_oauthlib.flow import Flow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
import os
import json
from pathlib import Path
from typing import Optional

from google_oauth import get_token_manager

router = APIRouter(prefix="/auth", tags=["auth"])

# Lazy load token manager on first use
_token_manager = None

def get_manager():
    global _token_manager
    if _token_manager is None:
        _token_manager = get_token_manager()
    return _token_manager

# OAuth scopes (read-only for now)
# Note: Google may add 'openid' automatically, which is OK
SCOPES = [
    'openid',  # Required for modern OAuth flows
    'https://www.googleapis.com/auth/calendar.readonly',
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/userinfo.email',
    'https://www.googleapis.com/auth/userinfo.profile',
]

# Store OAuth state temporarily
OAUTH_STATE_FILE = Path("oauth_state.json")


def _get_flow() -> Flow:
    """Create OAuth flow instance"""
    try:
        flow = Flow.from_client_config(
            {
                "installed": {
                    "client_id": os.getenv("GOOGLE_CLIENT_ID"),
                    "client_secret": os.getenv("GOOGLE_CLIENT_SECRET"),
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "redirect_uris": [os.getenv("GOOGLE_REDIRECT_URI")]
                }
            },
            scopes=SCOPES
        )
        flow.redirect_uri = os.getenv("GOOGLE_REDIRECT_URI")
        return flow
    except Exception as e:
        raise ValueError(f"Failed to create OAuth flow: {e}")


def _get_user_email(credentials: Credentials) -> str:
    """Get user's email from credentials or ID token claims"""
    try:
        # Try to get email from ID token claims (preferred method)
        if hasattr(credentials, 'id_token') and credentials.id_token:
            import base64
            import json

            # Decode the ID token to get claims
            parts = credentials.id_token.split('.')
            if len(parts) == 3:
                # Add padding if needed
                payload = parts[1]
                payload += '=' * (4 - len(payload) % 4)
                try:
                    claims = json.loads(base64.urlsafe_b64decode(payload))
                    if 'email' in claims:
                        return claims['email']
                except Exception:
                    pass

        # Fallback: Try using the userinfo API (requires userinfo scope)
        service = build('oauth2', 'v2', credentials=credentials)
        user_info = service.userinfo().get().execute()
        return user_info.get('email')

    except Exception as e:
        raise ValueError(f"Failed to get user email: {e}")


def _save_oauth_state(state: str, request_id: str = "default"):
    """Save OAuth state temporarily"""
    try:
        states = {}
        if OAUTH_STATE_FILE.exists():
            with open(OAUTH_STATE_FILE, "r") as f:
                states = json.load(f)

        states[request_id] = state

        with open(OAUTH_STATE_FILE, "w") as f:
            json.dump(states, f)
    except Exception as e:
        print(f"Warning: Could not save OAuth state: {e}")


def _verify_oauth_state(state: str, request_id: str = "default") -> bool:
    """Verify OAuth state"""
    try:
        if not OAUTH_STATE_FILE.exists():
            return False

        with open(OAUTH_STATE_FILE, "r") as f:
            states = json.load(f)

        if request_id in states and states[request_id] == state:
            del states[request_id]
            with open(OAUTH_STATE_FILE, "w") as f:
                json.dump(states, f)
            return True

        return False
    except Exception as e:
        print(f"Warning: Could not verify OAuth state: {e}")
        return False


# ─────────────────────────────────────────────────────────────────
# ENDPOINTS
# ─────────────────────────────────────────────────────────────────


@router.get("/google/login")
async def google_login():
    """
    Initiate Google OAuth flow
    Redirects user to Google login page
    """
    try:
        flow = _get_flow()

        authorization_url, state = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true',
            prompt='consent'  # Force consent screen every time for testing
        )

        # Save state for verification
        _save_oauth_state(state)

        return RedirectResponse(url=authorization_url)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OAuth setup failed: {str(e)}")


@router.get("/google/callback")
async def google_callback(code: str = Query(None), state: str = Query(None)):
    """
    Handle Google OAuth callback
    Exchanges authorization code for access and refresh tokens
    """
    try:
        # Verify state
        if not state or not _verify_oauth_state(state):
            raise HTTPException(status_code=400, detail="Invalid OAuth state")

        if not code:
            raise HTTPException(status_code=400, detail="Missing authorization code")

        # Exchange code for tokens
        flow = _get_flow()
        flow.fetch_token(code=code)
        credentials = flow.credentials

        # Get user email
        user_email = _get_user_email(credentials)

        # Prepare tokens for storage
        tokens = {
            'access_token': credentials.token,
            'refresh_token': credentials.refresh_token,
            'token_uri': credentials.token_uri,
            'client_id': credentials.client_id,
            'client_secret': credentials.client_secret,
            'scopes': credentials.scopes,
        }

        # Save tokens securely
        if not get_manager().save_tokens(user_email, tokens):
            raise HTTPException(status_code=500, detail="Failed to save tokens")

        # Redirect to frontend success page
        return RedirectResponse(
            url=f"http://localhost:5173/auth/success?email={user_email}",
            status_code=303
        )

    except HTTPException:
        raise
    except Exception as e:
        print(f"OAuth callback error: {e}")
        return RedirectResponse(
            url=f"http://localhost:5173/auth/error?message={str(e)}",
            status_code=303
        )


@router.post("/google/logout")
async def google_logout(email: str):
    """
    Logout user and delete stored tokens

    Args:
        email: User's email address
    """
    try:
        if get_manager().delete_tokens(email):
            return {"status": "success", "message": f"Logged out {email}"}
        else:
            raise HTTPException(status_code=404, detail=f"No tokens found for {email}")

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/google/status")
async def google_status():
    """
    Check OAuth authentication status
    Returns list of authenticated users
    """
    try:
        users = get_manager().get_all_users()
        return {
            "authenticated": len(users) > 0,
            "users": users,
            "count": len(users)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/google/verify/{email}")
async def verify_token(email: str):
    """
    Verify if valid tokens exist for user

    Args:
        email: User's email address
    """
    try:
        tokens = get_manager().get_tokens(email)

        if not tokens:
            return {
                "valid": False,
                "message": f"No tokens found for {email}"
            }

        # Check if tokens are valid (try to use them)
        try:
            credentials = Credentials(
                token=tokens.get('access_token'),
                refresh_token=tokens.get('refresh_token'),
                token_uri=tokens.get('token_uri'),
                client_id=tokens.get('client_id'),
                client_secret=tokens.get('client_secret'),
                scopes=tokens.get('scopes')
            )

            # Try to refresh if expired
            if credentials.expired and credentials.refresh_token:
                credentials.refresh(Request())

            return {
                "valid": True,
                "email": email,
                "expired": credentials.expired,
                "message": "Tokens are valid"
            }

        except Exception as e:
            return {
                "valid": False,
                "email": email,
                "error": str(e),
                "message": "Tokens are invalid or expired"
            }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/google/user-info/{email}")
async def get_user_info(email: str):
    """
    Get user's basic info from Google

    Args:
        email: User's email address
    """
    try:
        tokens = get_manager().get_tokens(email)

        if not tokens:
            raise HTTPException(status_code=404, detail=f"No tokens for {email}")

        # Create credentials
        credentials = Credentials(
            token=tokens.get('access_token'),
            refresh_token=tokens.get('refresh_token'),
            token_uri=tokens.get('token_uri'),
            client_id=tokens.get('client_id'),
            client_secret=tokens.get('client_secret'),
            scopes=tokens.get('scopes')
        )

        # Refresh if needed
        if credentials.expired and credentials.refresh_token:
            credentials.refresh(Request())
            # Update stored tokens
            updated_tokens = {
                'access_token': credentials.token,
                'refresh_token': credentials.refresh_token,
                'token_uri': credentials.token_uri,
                'client_id': credentials.client_id,
                'client_secret': credentials.client_secret,
                'scopes': credentials.scopes,
            }
            get_manager().update_tokens(email, updated_tokens)

        # Get user info
        service = build('userinfo', 'v2', credentials=credentials)
        user_info = service.userinfo().get().execute()

        return {
            "email": user_info.get('email'),
            "name": user_info.get('name'),
            "picture": user_info.get('picture'),
            "verified_email": user_info.get('verified_email')
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─────────────────────────────────────────────────────────────────
# ADMIN ENDPOINTS (for testing/debugging)
# ─────────────────────────────────────────────────────────────────


@router.delete("/admin/delete-all-tokens")
async def admin_delete_all():
    """Delete all stored tokens (admin only)"""
    try:
        if OAUTH_STATE_FILE.exists():
            OAUTH_STATE_FILE.unlink()

        # Delete tokens file
        if Path("google_tokens.json").exists():
            Path("google_tokens.json").unlink()

        return {"status": "success", "message": "All tokens deleted"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/admin/list-tokens")
async def admin_list_tokens():
    """List all stored tokens (admin only - no decryption)"""
    try:
        users = get_manager().get_all_users()
        return {
            "users": users,
            "count": len(users)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

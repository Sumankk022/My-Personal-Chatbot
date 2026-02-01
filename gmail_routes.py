"""
Gmail Routes
Handles Gmail API endpoints for reading emails
"""

from fastapi import APIRouter, HTTPException
from datetime import datetime
from google_services import build_gmail_service
import base64

router = APIRouter(prefix="/gmail", tags=["gmail"])


def extract_email_body(message: dict) -> str:
    """Extract plain text body from message."""
    try:
        payload = message.get('payload', {})

        # Handle simple text messages
        if 'data' in payload.get('body', {}):
            data = payload['body']['data']
            return base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')[:200]

        # Handle multipart messages
        parts = payload.get('parts', [])
        for part in parts:
            if part.get('mimeType') == 'text/plain':
                data = part.get('body', {}).get('data')
                if data:
                    return base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')[:200]

        return ""
    except Exception:
        return ""


@router.get("/{email}/messages")
async def get_messages(email: str, limit: int = 10):
    """
    Get recent emails from user's inbox.

    Args:
        email: User's email address
        limit: Number of messages to fetch (default: 10, max: 50)

    Returns:
        JSON with email list formatted for LLM consumption
    """
    try:
        if limit > 50:
            limit = 50

        # Build service
        service = build_gmail_service(email)

        # Get message IDs
        results = service.users().messages().list(
            userId='me',
            maxResults=limit,
            q='is:inbox'
        ).execute()

        messages = results.get('messages', [])

        if not messages:
            return {
                "emails": [],
                "total": 0,
                "message": "No emails found"
            }

        # Fetch full message details
        email_list = []
        for msg in messages[:limit]:
            try:
                full_message = service.users().messages().get(
                    userId='me',
                    id=msg['id'],
                    format='full'
                ).execute()

                headers = full_message['payload']['headers']
                from_header = next(
                    (h['value'] for h in headers if h['name'] == 'From'),
                    'Unknown'
                )
                subject = next(
                    (h['value'] for h in headers if h['name'] == 'Subject'),
                    '(No Subject)'
                )
                date_str = next(
                    (h['value'] for h in headers if h['name'] == 'Date'),
                    ''
                )

                # Parse date (simplified - just extract date part)
                try:
                    from email.utils import parsedate_to_datetime
                    date_obj = parsedate_to_datetime(date_str)
                    date = date_obj.strftime('%Y-%m-%d')
                except Exception:
                    date = "Unknown"

                # Get email body snippet
                snippet = full_message.get('snippet', '')

                email_list.append({
                    "from": from_header.split('<')[0].strip() if '<' in from_header else from_header,
                    "subject": subject,
                    "snippet": snippet[:100],
                    "date": date
                })

            except Exception as e:
                print(f"Error fetching message {msg['id']}: {e}")
                continue

        return {
            "emails": email_list,
            "total": len(email_list)
        }

    except ValueError as e:
        raise HTTPException(status_code=404, detail=f"Not authenticated: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gmail API error: {str(e)}")


@router.get("/{email}/unread-count")
async def get_unread_count(email: str):
    """
    Get count of unread emails.

    Args:
        email: User's email address

    Returns:
        JSON with unread count
    """
    try:
        service = build_gmail_service(email)

        # Get unread count
        results = service.users().messages().list(
            userId='me',
            q='is:unread'
        ).execute()

        count = results.get('resultSizeEstimate', 0)

        return {
            "unread_count": count,
            "email": email
        }

    except ValueError as e:
        raise HTTPException(status_code=404, detail=f"Not authenticated: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gmail API error: {str(e)}")

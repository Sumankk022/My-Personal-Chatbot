"""
Calendar Routes
Handles Google Calendar API endpoints for reading events
"""

from fastapi import APIRouter, HTTPException
from datetime import datetime, timedelta
from google_services import build_calendar_service
from zoneinfo import ZoneInfo

router = APIRouter(prefix="/calendar", tags=["calendar"])


def format_datetime(dt_string: str) -> str:
    """Format datetime string for display."""
    if not dt_string:
        return "Unknown"

    try:
        # Handle both datetime and date formats
        if 'T' in dt_string:
            dt = datetime.fromisoformat(dt_string.replace('Z', '+00:00'))
            return dt.strftime('%H:%M')
        else:
            return dt_string
    except Exception:
        return dt_string


@router.get("/{email}/events/today")
async def get_today_events(email: str):
    """
    Get today's calendar events.

    Args:
        email: User's email address

    Returns:
        JSON with today's events formatted for LLM consumption
    """
    try:
        service = build_calendar_service(email)

        # Get today's date
        now = datetime.now(ZoneInfo('UTC'))
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
        today_end = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0).isoformat()

        # Fetch events
        events_result = service.events().list(
            calendarId='primary',
            timeMin=today_start,
            timeMax=today_end,
            singleEvents=True,
            orderBy='startTime'
        ).execute()

        events = events_result.get('items', [])

        if not events:
            return {
                "events": [],
                "total": 0,
                "date": datetime.now().strftime('%Y-%m-%d'),
                "message": "No events today"
            }

        event_list = []
        for event in events:
            try:
                summary = event.get('summary', '(No Title)')

                # Get start time
                start = event.get('start', {})
                if 'dateTime' in start:
                    start_time = datetime.fromisoformat(start['dateTime'].replace('Z', '+00:00'))
                    start_str = start_time.strftime('%H:%M')
                else:
                    start_str = start.get('date', 'All day')

                # Get end time
                end = event.get('end', {})
                if 'dateTime' in end:
                    end_time = datetime.fromisoformat(end['dateTime'].replace('Z', '+00:00'))
                    end_str = end_time.strftime('%H:%M')
                else:
                    end_str = end.get('date', '')

                location = event.get('location', '')
                description = event.get('description', '')[:100] if event.get('description') else ''

                event_list.append({
                    "summary": summary,
                    "start": start_str,
                    "end": end_str,
                    "location": location,
                    "description": description
                })

            except Exception as e:
                print(f"Error processing event: {e}")
                continue

        return {
            "events": event_list,
            "total": len(event_list),
            "date": datetime.now().strftime('%Y-%m-%d')
        }

    except ValueError as e:
        raise HTTPException(status_code=404, detail=f"Not authenticated: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Calendar API error: {str(e)}")


@router.get("/{email}/events/upcoming")
async def get_upcoming_events(email: str, days: int = 7, limit: int = 10):
    """
    Get upcoming calendar events.

    Args:
        email: User's email address
        days: Number of days to look ahead (default: 7)
        limit: Maximum number of events to return (default: 10)

    Returns:
        JSON with upcoming events formatted for LLM consumption
    """
    try:
        if days > 90:
            days = 90
        if limit > 50:
            limit = 50

        service = build_calendar_service(email)

        # Get date range
        now = datetime.now(ZoneInfo('UTC'))
        end_date = (now + timedelta(days=days)).isoformat()

        # Fetch events
        events_result = service.events().list(
            calendarId='primary',
            timeMin=now.isoformat(),
            timeMax=end_date,
            singleEvents=True,
            orderBy='startTime',
            maxResults=limit
        ).execute()

        events = events_result.get('items', [])

        if not events:
            return {
                "events": [],
                "total": 0,
                "message": f"No events in next {days} days"
            }

        event_list = []
        for event in events:
            try:
                summary = event.get('summary', '(No Title)')

                # Get start time
                start = event.get('start', {})
                if 'dateTime' in start:
                    start_time = datetime.fromisoformat(start['dateTime'].replace('Z', '+00:00'))
                    start_str = start_time.strftime('%Y-%m-%d %H:%M')
                else:
                    start_str = start.get('date', 'All day')

                # Get end time
                end = event.get('end', {})
                if 'dateTime' in end:
                    end_time = datetime.fromisoformat(end['dateTime'].replace('Z', '+00:00'))
                    end_str = end_time.strftime('%Y-%m-%d %H:%M')
                else:
                    end_str = end.get('date', '')

                location = event.get('location', '')

                event_list.append({
                    "summary": summary,
                    "start": start_str,
                    "end": end_str,
                    "location": location
                })

            except Exception as e:
                print(f"Error processing event: {e}")
                continue

        return {
            "events": event_list,
            "total": len(event_list),
            "days_ahead": days
        }

    except ValueError as e:
        raise HTTPException(status_code=404, detail=f"Not authenticated: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Calendar API error: {str(e)}")

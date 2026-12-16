from datetime import date, timedelta


def resolve_run_date(raw: str, today: date) -> str:
    """Return the day to process as 'YYYY-MM-DD'.

    raw:   the run_date widget value; empty means yesterday.
    today: today's date in Helsinki, passed in so tests don't depend on the clock.
    """
    # A stray space once made the API answer 400 Bad Request.
    raw = raw.strip()
    if not raw:
        # Yesterday, not today: a finished day has final actual times.
        return (today - timedelta(days=1)).isoformat()
    # Raises ValueError for a date that doesn't exist, e.g. month 13.
    return date.fromisoformat(raw).isoformat()
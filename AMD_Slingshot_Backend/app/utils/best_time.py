"""
app/utils/best_time.py — Best time to post algorithm per platform.

Based on aggregated median engagement benchmark data across platforms.
Returns recommended UTC posting windows for the given platform and content type.
"""

from __future__ import annotations

from datetime import datetime, time, timezone
from typing import NamedTuple


class PostingWindow(NamedTuple):
    day_of_week: str  # e.g. "Monday"
    start_utc: time  # UTC time
    end_utc: time
    reason: str


# ── Benchmark data (UTC) ──────────────────────────────────────────────────────
_BENCHMARKS: dict[str, list[PostingWindow]] = {
    "instagram": [
        PostingWindow("Tuesday", time(11, 0), time(14, 0), "Peak lunch scroll time"),
        PostingWindow("Wednesday", time(10, 0), time(13, 0), "Mid-week engagement spike"),
        PostingWindow("Friday", time(10, 0), time(12, 0), "Pre-weekend mood lift"),
        PostingWindow("Sunday", time(9, 0), time(11, 0), "Weekend morning browse"),
    ],
    "twitter": [
        PostingWindow("Monday", time(8, 0), time(10, 0), "Morning news check"),
        PostingWindow("Wednesday", time(9, 0), time(11, 0), "Mid-week topic peaks"),
        PostingWindow("Thursday", time(8, 0), time(10, 0), "Pre-Friday momentum"),
        PostingWindow("Friday", time(7, 0), time(9, 0), "Early morning trending spike"),
    ],
    "linkedin": [
        PostingWindow("Tuesday", time(7, 0), time(9, 0), "Professional commute check"),
        PostingWindow("Wednesday", time(7, 0), time(9, 0), "Peak B2B engagement"),
        PostingWindow("Thursday", time(7, 0), time(9, 0), "Pre-weekend networking"),
    ],
    "facebook": [
        PostingWindow("Wednesday", time(11, 0), time(14, 0), "Lunch algorithm boost"),
        PostingWindow("Thursday", time(12, 0), time(15, 0), "Afternoon family scroll"),
        PostingWindow("Friday", time(10, 0), time(13, 0), "Casual Friday engagement"),
    ],
    "tiktok": [
        PostingWindow("Tuesday", time(7, 0), time(9, 0), "FYP morning surf"),
        PostingWindow("Thursday", time(7, 0), time(9, 0), "Mid-week viral window"),
        PostingWindow("Friday", time(5, 0), time(7, 0), "Early post for evening peak"),
        PostingWindow("Saturday", time(11, 0), time(14, 0), "Weekend explore sessions"),
    ],
}

_DEFAULT_WINDOWS = [
    PostingWindow("Wednesday", time(10, 0), time(13, 0), "General mid-week benchmark"),
    PostingWindow("Friday", time(9, 0), time(12, 0), "Pre-weekend engagement"),
]


def get_best_windows(platform: str) -> list[PostingWindow]:
    """
    Return the list of best posting windows for the given platform.

    Args:
        platform: Social platform slug (instagram, twitter, linkedin, etc.)

    Returns:
        Ordered list of PostingWindow named tuples.
    """
    return _BENCHMARKS.get(platform.lower(), _DEFAULT_WINDOWS)


def get_next_best_time(platform: str) -> datetime:
    """
    Return the next optimal posting datetime (UTC) for the given platform,
    relative to the current UTC time.

    Scans this week's windows; if all have passed, returns the first window
    next week.
    """
    now_utc = datetime.now(timezone.utc)
    windows = get_best_windows(platform)

    _days = {
        "Monday": 0, "Tuesday": 1, "Wednesday": 2, "Thursday": 3,
        "Friday": 4, "Saturday": 5, "Sunday": 6,
    }

    current_weekday = now_utc.weekday()  # 0 = Monday

    candidates: list[datetime] = []
    for window in windows:
        target_weekday = _days.get(window.day_of_week, 2)
        days_ahead = (target_weekday - current_weekday) % 7
        candidate = now_utc.replace(
            hour=window.start_utc.hour,
            minute=window.start_utc.minute,
            second=0,
            microsecond=0,
        )
        if days_ahead == 0 and candidate <= now_utc:
            days_ahead = 7  # already passed today — schedule next week
        from datetime import timedelta
        candidate += timedelta(days=days_ahead)
        candidates.append(candidate)

    return min(candidates) if candidates else now_utc


def get_platform_recommendation(platform: str) -> str:
    """Return a human-readable best time recommendation string."""
    windows = get_best_windows(platform)
    if not windows:
        return "Post during business hours weekdays for best reach."
    top = windows[0]
    return (
        f"Best time on {platform.capitalize()}: "
        f"{top.day_of_week}s at {top.start_utc.strftime('%H:%M')}–"
        f"{top.end_utc.strftime('%H:%M')} UTC. ({top.reason})"
    )

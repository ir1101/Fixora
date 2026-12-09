"""Current date and time, kept in one place so tests can control it."""
from datetime import date, datetime


def now():
    """Return the current local date and time, to the second."""
    return datetime.now().replace(microsecond=0)


def today():
    """Return today's date."""
    return date.today()
